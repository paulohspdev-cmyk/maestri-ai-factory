#!/usr/bin/env python3
"""Aplica autonomia global segura (Claude, Codex, Cursor, Antigravity) no perfil do usuario.

- Faz BACKUP antes (pasta --backup, padrao ./backup-config-<data>); idempotente; so MESCLA (nunca remove chaves/credenciais).
- Nao usa bypass/yolo/dangerously-*: apenas modos automaticos com classificador/sandbox de cada CLI.
- Modo padrao e simulacao (--apply grava). Presets Maestri: use --presets para emitir comandos (maestri preset set).
Uso: python -I scripts/apply_global_autonomy.py [--apply] [--backup DIR] [--presets]
"""
import argparse, datetime, json, os, shutil, subprocess, sys
from pathlib import Path

HOME = Path(os.environ.get("USERPROFILE") or Path.home())
CFG = json.load(open(Path(__file__).resolve().parent.parent / "config" / "global-autonomy.json", encoding="utf-8"))
FILES = {
    "claude": HOME / ".claude" / "settings.json",
    "codex": Path(os.environ.get("CODEX_HOME") or (HOME / ".codex")) / "config.toml",
    "cursor": HOME / ".cursor" / "cli-config.json",
    "antigravity": HOME / ".gemini" / "antigravity-cli" / "settings.json",
}
MARK_B, MARK_E = "# >>> maestri-ai-factory global autonomy >>>", "# <<< maestri-ai-factory global autonomy <<<"

def union(old, new):
    out = list(old or [])
    out += [x for x in new if x not in out]
    return out

def load_json(p):
    return json.load(open(p, encoding="utf-8")) if p.exists() else {}

def plan_claude():
    d = load_json(FILES["claude"]); c = CFG["claude"]
    perm = d.setdefault("permissions", {})
    for k in ("allow", "ask", "deny"):
        perm[k] = union(perm.get(k), c[k])
    perm["ask"] = [x for x in perm["ask"] if x not in c.get("ask_remove", [])]  # ask vence allow: remove o que foi liberado
    perm.setdefault("defaultMode", c["defaultMode"])
    # statusLine que grava rate_limits (cotas Claude); nunca sobrescreve um statusLine existente do usuario
    if "statusLine" not in d:
        script = (Path(__file__).resolve().parent / "claude_statusline_cache.py").as_posix()
        d["statusLine"] = {"type": "command", "command": f'python "{script}"'}
    return json.dumps(d, indent=2, ensure_ascii=False)

def plan_cursor():
    d = load_json(FILES["cursor"]); c = CFG["cursor"]
    perm = d.setdefault("permissions", {"allow": [], "deny": []})
    perm["allow"] = union(perm.get("allow"), c["allow"]); perm["deny"] = union(perm.get("deny"), c["deny"])
    return json.dumps(d, indent=2, ensure_ascii=False)

def plan_antigravity():
    d = load_json(FILES["antigravity"])
    d["trustedWorkspaces"] = union(d.get("trustedWorkspaces"), CFG["antigravity"]["trustedWorkspaces"])
    return json.dumps(d, indent=2, ensure_ascii=False)

def plan_codex():
    p = FILES["codex"]; txt = p.read_text(encoding="utf-8") if p.exists() else ""
    if MARK_B in txt:  # remove bloco anterior para reaplicar
        a, b = txt.index(MARK_B), txt.index(MARK_E) + len(MARK_E)
        txt = (txt[:a] + txt[b:]).lstrip("\n")
    existing = {k for k in CFG["codex"] if any(l.strip().startswith(k) and "=" in l for l in txt.splitlines())}
    lines = [f'{k} = "{v}"' for k, v in CFG["codex"].items() if k not in existing]  # nao sobrescreve valor do usuario
    block = "\n".join([MARK_B, *lines, MARK_E]) + "\n\n" if lines else ""
    return block + txt  # chaves de topo precisam vir antes das tabelas

PLANS = {"claude": plan_claude, "codex": plan_codex, "cursor": plan_cursor, "antigravity": plan_antigravity}

def preset_cmds():
    pr = CFG["presets"]; out = []
    for name, cmd in pr.items():
        if name in ("dirExpr", "note"): continue
        out.append((name, cmd.replace("{DIR}", pr["dirExpr"])))
    return out

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--apply", action="store_true"); ap.add_argument("--backup")
    ap.add_argument("--presets", action="store_true"); a = ap.parse_args()
    bdir = Path(a.backup or f"backup-config-{datetime.datetime.now():%Y%m%d-%H%M%S}")
    for tool, path in FILES.items():
        new = PLANS[tool]()
        old = path.read_text(encoding="utf-8") if path.exists() else ""
        if new.strip() == old.strip(): print(f"{tool}: sem mudanca"); continue
        print(f"{tool}: {'APLICANDO' if a.apply else 'simulacao'} -> {path}")
        if a.apply:
            if path.exists():
                (bdir / tool).mkdir(parents=True, exist_ok=True); shutil.copy2(path, bdir / tool / path.name)
            path.parent.mkdir(parents=True, exist_ok=True); path.write_text(new, encoding="utf-8")
    if a.presets:
        for name, cmd in preset_cmds():
            print(f"preset {name}: {'aplicando' if a.apply else 'simulacao'}")
            if a.apply:
                r = subprocess.run(["maestri", "preset", "set", name, "--command", cmd], capture_output=True, text=True, encoding="utf-8")
                print("  ", (r.stdout + r.stderr).strip().splitlines()[0] if (r.stdout + r.stderr).strip() else r.returncode)
    if a.apply: print(f"backup em {bdir.resolve()}")

if __name__ == "__main__":
    sys.exit(main())
