"""Testa apply_global_autonomy.py em um perfil de usuario FALSO (nao toca no perfil real)."""
import json, os, subprocess, sys, tempfile, tomllib, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "apply_global_autonomy.py"
CFG = json.loads((ROOT / "config" / "global-autonomy.json").read_text(encoding="utf-8"))

class GlobalAutonomyTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.home = Path(self.tmp.name)
        (self.home / ".cursor").mkdir(); (self.home / ".codex").mkdir(); (self.home / ".claude").mkdir()
        (self.home / ".cursor/cli-config.json").write_text(json.dumps({"permissions": {"allow": ["Shell(ls)"], "deny": []}, "authInfo": {"userId": "SEGREDO"}}))
        (self.home / ".codex/config.toml").write_text('[windows]\nsandbox = "elevated"\n')
        (self.home / ".claude/settings.json").write_text(json.dumps({"model": "sonnet", "permissions": {"allow": ["Bash(custom *)"]}}))
    def tearDown(self): self.tmp.cleanup()
    def run_script(self, *a):
        env = dict(os.environ, USERPROFILE=str(self.home))
        return subprocess.run([sys.executable, "-I", str(SCRIPT), "--backup", str(self.home / "bk"), *a], capture_output=True, text=True, env=env, encoding="utf-8")
    def test_dry_run_changes_nothing(self):
        before = (self.home / ".claude/settings.json").read_text(); self.run_script()
        self.assertEqual(before, (self.home / ".claude/settings.json").read_text())
    def test_apply_merges_preserves_and_is_idempotent(self):
        r = self.run_script("--apply"); self.assertEqual(r.returncode, 0, r.stderr)
        c = json.loads((self.home / ".claude/settings.json").read_text())
        self.assertEqual(c["model"], "sonnet"); self.assertIn("Bash(custom *)", c["permissions"]["allow"])
        self.assertIn("Bash(rm -rf *)", c["permissions"]["deny"]); self.assertEqual(c["permissions"]["defaultMode"], "auto")
        u = json.loads((self.home / ".cursor/cli-config.json").read_text()); self.assertEqual(u["authInfo"]["userId"], "SEGREDO")
        t = tomllib.loads((self.home / ".codex/config.toml").read_text())
        self.assertEqual(t["approval_policy"], "on-request"); self.assertEqual(t["windows"]["sandbox"], "elevated")
        self.assertTrue((self.home / "bk/claude/settings.json").exists())
        self.assertIn("sem mudanca", self.run_script("--apply").stdout)
    def test_no_bypass_flags(self):
        blob = json.dumps([CFG["claude"]["allow"], CFG["claude"]["ask"], CFG["cursor"]["allow"], CFG["presets"], CFG["codex"]]).lower()  # deny pode citar --force
        for bad in ("dangerously", "--yolo", "--force", "bypasspermissions", "danger-full-access"):
            self.assertNotIn(bad, blob)
    def test_codex_preset_has_no_conflicting_sandbox_flag(self):
        for k, v in CFG["presets"].items():
            if "--approve-for-me" in v: self.assertNotIn("--sandbox", v, k)

    def test_statusline_added_but_never_overwritten(self):
        self.run_script("--apply")
        self.assertIn("claude_statusline_cache.py", json.loads((self.home / ".claude/settings.json").read_text())["statusLine"]["command"])
        (self.home / ".claude/settings.json").write_text(json.dumps({"statusLine": {"type": "command", "command": "meu"}}))
        self.run_script("--apply")
        self.assertEqual(json.loads((self.home / ".claude/settings.json").read_text())["statusLine"]["command"], "meu")
    def test_statusline_cache_keeps_only_percentages(self):
        env = dict(os.environ, USERPROFILE=str(self.home))
        payload = json.dumps({"model": {"display_name": "S"}, "session_id": "SEGREDO", "rate_limits": {"five_hour": {"used_percentage": 7, "resets_at": 1}, "seven_day": {"used_percentage": 9, "resets_at": 2}}})
        r = subprocess.run([sys.executable, "-I", str(ROOT / "scripts/claude_statusline_cache.py")], input=payload, capture_output=True, text=True, env=env)
        self.assertEqual(r.returncode, 0, r.stderr)
        raw = (self.home / ".claude/af-rate-limits.json").read_text(); d = json.loads(raw)
        self.assertEqual((d["five_hour"]["used"], d["seven_day"]["used"]), (7, 9)); self.assertNotIn("SEGREDO", raw)

if __name__ == "__main__": unittest.main(verbosity=2)
