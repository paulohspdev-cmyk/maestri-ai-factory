#!/usr/bin/env python3
"""Scanner local minimo de segredos (complemento ao gitleaks, que exige instalacao autorizada).
Saida MASCARADA (nunca imprime o valor). Codigo 1 se achar algo. Ignora .git, node_modules, backups, binarios.
Uso: python -I scripts/secret_scan.py [pasta] [--git-staged]"""
import re, subprocess, sys
from pathlib import Path
RULES = {
    "aws-access-key": r"\bAKIA[0-9A-Z]{16}\b",
    "github-token": r"\bgh[pousr]_[A-Za-z0-9]{30,}\b",
    "openai-like-key": r"\bsk-[A-Za-z0-9_-]{20,}\b",
    "google-api-key": r"\bAIza[0-9A-Za-z_-]{35}\b",
    "slack-token": r"\bxox[abprs]-[A-Za-z0-9-]{10,}\b",
    "private-key": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    "jwt": r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}",
    "credential-assignment": r"(?i)\b(password|passwd|secret|api[_-]?key|access[_-]?token)\b\s*[:=]\s*['\"][^'\"\s]{12,}['\"]",
}
SKIP = {".git", "node_modules", "__pycache__", ".venv", "dist", "build"}
def scan(root: Path, files=None):
    hits = []
    paths = files if files is not None else [p for p in root.rglob("*") if p.is_file()]
    for p in paths:
        if any(part in SKIP or part.startswith("backup-config") for part in p.parts) or p.stat().st_size > 2_000_000: continue
        try: text = p.read_text(encoding="utf-8")
        except Exception: continue
        for n, line in enumerate(text.splitlines(), 1):
            if "SEGREDO" in line or "scan:ignore" in line: continue  # placeholders de teste explicitos
            for name, rx in RULES.items():
                if re.search(rx, line): hits.append((str(p), n, name))
    return hits
if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]; root = Path(args[0] if args else ".").resolve()
    files = None
    if "--git-staged" in sys.argv:
        out = subprocess.run(["git", "-C", str(root), "diff", "--cached", "--name-only", "-z"], capture_output=True, text=True).stdout
        files = [root / f for f in out.split("\0") if f and (root / f).is_file()]
    hits = scan(root, files)
    for f, n, r in hits: print(f"SEGREDO-CANDIDATO {r}: {f}:{n} (valor oculto)")
    print(f"{len(hits)} achado(s)"); sys.exit(1 if hits else 0)
