"""Executa a suíte offline de validação da Factory (sem rede)."""
import subprocess
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parent.parent
def main():
    for script in ("validate_factory.py","validate_partituras.py","test_runtime.py","test_quality.py","test_routing.py","test_tooling_design.py","test_global_autonomy.py","test_secret_scan.py","test_security_gate.py","test_opencode_free.py"):
        subprocess.run([sys.executable,str(ROOT/"scripts"/script)],cwd=ROOT,check=True)
    print("PASS: validação integrada da Factory. Execução Maestri/GUI ainda exige ambiente real.")
if __name__=="__main__":
    main()
