import subprocess, sys, tempfile, unittest
from pathlib import Path
S = Path(__file__).resolve().parent / "secret_scan.py"
class T(unittest.TestCase):
    def run_scan(self, text):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "a.js").write_text(text)
            return subprocess.run([sys.executable, "-I", str(S), d], capture_output=True, text=True)
    def test_detects_and_masks(self):
        fake = "AKIA" + "ABCDEFGHIJKLMNOP"; r = self.run_scan(f'const k = "{fake}";\n')
        self.assertEqual(r.returncode, 1); self.assertIn("aws-access-key", r.stdout); self.assertNotIn(fake, r.stdout)
    def test_detects_github_token_and_credential(self):
        r = self.run_scan('t = "ghp_' + "a" * 36 + '"\npassword = "umasenhalonga123"\n'); self.assertEqual(r.stdout.count("SEGREDO-CANDIDATO"), 2)  # gitleaks:allow
    def test_clean_file_passes(self):
        self.assertEqual(self.run_scan('const x = 1; // sem segredos\n').returncode, 0)
if __name__ == "__main__": unittest.main(verbosity=2)
