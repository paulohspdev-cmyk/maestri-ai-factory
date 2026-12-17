#!/usr/bin/env python3
"""Gate de seguranca LOCAL: gitleaks (segredos) + semgrep (regras em config/semgrep-local.yml) + secret_scan.
Nada e enviado a servicos externos: gitleaks roda offline com --redact; semgrep usa --metrics=off, so regras locais
e --disable-version-check (nunca `--config auto`/registry). Saida mascarada. Evidencia: <projeto>/.factory/local/security-gate.json
Estados: PASS | FAIL (achados) | BLOCKED (ferramenta ausente: instale com autorizacao; nao ha PASS sem executar).
Uso: python -I scripts/security_gate.py [projeto]   (codigo 0=PASS, 1=FAIL, 2=BLOCKED)"""
import glob, json, os, shutil, subprocess, sys, datetime
from pathlib import Path
KIT = Path(__file__).resolve().parent.parent
proj = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
HOME = Path(os.environ.get("USERPROFILE") or Path.home())
def find(name, extra):
    env = os.environ.get("AF_" + name.upper())
    for c in [env, shutil.which(name), *extra]:
        if c and Path(c).exists(): return str(c)
    return None
gl = find("gitleaks", glob.glob(str(HOME / "AppData/Local/Microsoft/WinGet/Packages/Gitleaks*/gitleaks.exe")))
sg = find("semgrep", [str(KIT.parent / "tools/semgrep-venv/Scripts/semgrep.exe"), str(KIT / ".venv-semgrep/Scripts/semgrep.exe")])
res = {"project": str(proj), "at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"), "tools": {}}
def run(cmd, cwd=None):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=cwd, timeout=600,
                          env=dict(os.environ, SEMGREP_SEND_METRICS="off", PYTHONUTF8="1"))
if gl:
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        rep = Path(td) / "gl.json"
        r = run([gl, "dir", ".", "--redact", "--no-banner", "--no-color", "--exit-code", "1", "--gitleaks-ignore-path", str(proj / ".gitleaksignore"), "--report-format", "json", "--report-path", str(rep)], cwd=str(proj))
        try: items = [{"rule": x["RuleID"], "path": x["File"], "line": x["StartLine"]} for x in json.loads(rep.read_text(encoding="utf-8") or "[]")]
        except Exception: items = None
    if items is None and r.returncode not in (0, 1): res["tools"]["gitleaks"] = {"state": "BLOCKED", "reason": r.stderr.strip()[-160:]}
    else:
        res["tools"]["gitleaks"] = {"state": "FAIL" if (items or r.returncode == 1) else "PASS", "findings": len(items or []), "items": (items or [])[:50],
                                    "version": run([gl, "version"]).stdout.strip()}
else: res["tools"]["gitleaks"] = {"state": "BLOCKED", "reason": "gitleaks ausente"}
if sg:
    r = run([sg, "scan", "--config", str(KIT / "config/semgrep-local.yml"), "--metrics=off", "--disable-version-check", "--json", "--quiet",
             "--exclude", "node_modules", "--exclude", ".git", "--exclude", ".factory", str(proj)])
    try: out = json.loads(r.stdout)
    except Exception: out = None
    if out is None: res["tools"]["semgrep"] = {"state": "BLOCKED", "reason": "saida invalida: " + r.stderr.strip()[-160:]}
    else:
        f = [{"rule": x["check_id"].split(".")[-1], "path": x["path"], "line": x["start"]["line"]} for x in out.get("results", [])]
        res["tools"]["semgrep"] = {"state": "FAIL" if f else "PASS", "findings": len(f), "items": f[:50], "errors": len(out.get("errors", []))}
else: res["tools"]["semgrep"] = {"state": "BLOCKED", "reason": "semgrep ausente"}
r = run([sys.executable, "-I", str(KIT / "scripts/secret_scan.py"), str(proj)])
res["tools"]["secret_scan"] = {"state": "PASS" if r.returncode == 0 else "FAIL", "summary": r.stdout.strip().splitlines()[-1]}
states = [t["state"] for t in res["tools"].values()]
res["state"] = "FAIL" if "FAIL" in states else "BLOCKED" if "BLOCKED" in states else "PASS"
out_dir = proj / ".factory" / "local"
if out_dir.parent.exists():
    out_dir.mkdir(parents=True, exist_ok=True); (out_dir / "security-gate.json").write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
print(json.dumps(res, indent=2, ensure_ascii=False)); sys.exit({"PASS": 0, "FAIL": 1, "BLOCKED": 2}[res["state"]])
