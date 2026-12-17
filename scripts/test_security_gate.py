import json, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path
G = Path(__file__).resolve().parent / "security_gate.py"
def gate(d):
    r = subprocess.run([sys.executable, "-I", str(G), str(d)], capture_output=True, text=True, encoding="utf-8")
    return r.returncode, json.loads(r.stdout)
class T(unittest.TestCase):
    def test_planted_findings_fail_clean_passes_or_blocked(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "ok.js").write_text("const x = document.createTextNode('a');\n")
            code, res = gate(d)
            self.assertIn(res["state"], ("PASS", "BLOCKED")); self.assertEqual(code, {"PASS": 0, "BLOCKED": 2}[res["state"]])
            (Path(d) / "bad.js").write_text("eval(code);\nconst k = '" + "AKIA" + "ABCDEFGHIJKLMNOP';\n")
            code, res = gate(d)
            self.assertIn(res["state"], ("FAIL",)); self.assertEqual(code, 1)
            self.assertEqual(res["tools"]["secret_scan"]["state"], "FAIL")
            self.assertNotIn("AKIAABCDEFGHIJKLMNOP", json.dumps(res))  # scan:ignore gitleaks:allow
if __name__ == "__main__": unittest.main(verbosity=2)
