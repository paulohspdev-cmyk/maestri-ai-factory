import json, subprocess, sys, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
CFG = json.loads((ROOT / "config/opencode-free.json").read_text(encoding="utf-8"))
def guard(model): return subprocess.run([sys.executable, "-I", str(ROOT / "scripts/opencode_free.py"), "guard", model], capture_output=True, text=True).returncode
class T(unittest.TestCase):
    def test_only_free_ids_validated(self):
        for m in CFG["validated"]: self.assertTrue(m["id"].endswith("-free"), m["id"])
    def test_presets_registered_and_pinned_to_free(self):
        pr = json.loads((ROOT / "config/global-autonomy.json").read_text(encoding="utf-8"))["presets"]
        for m in CFG["validated"]: self.assertIn(f"opencode/{m['id']}", pr[m["preset"]])
        self.assertTrue(pr["AF Nemotron OpenRouter"].endswith(":free"))
    def test_guard_blocks_paid_and_unknown(self):
        self.assertEqual(guard("opencode/deepseek-v4.1-flash-free"), 0)
        for bad in ("openrouter/nvidia/nemotron-3-ultra-550b-a55b", "opencode/big-pickle", "opencode/claude-sonnet-5-5", "deepseek-v4.1-flash-free"):
            self.assertEqual(guard(bad), 1, bad)
    def test_no_secrets_in_config(self):
        self.assertNotRegex(json.dumps(CFG), r"sk-or-|nvapi-")
if __name__ == "__main__": unittest.main(verbosity=2)
