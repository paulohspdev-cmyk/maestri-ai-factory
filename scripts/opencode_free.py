#!/usr/bin/env python3
"""Controle dos modelos GRATUITOS do OpenCode (provedor nativo). Nunca usa modelo pago.
Comandos: list | probe [id] | pick | guard <provider/model> | budget <projeto> [--account opencode-free]
Estado local: ~/.config/opencode/af-free-state.json (so ids, horarios e contagens; sem segredos).
pick: primeiro modelo validado (por prioridade) que esta no catalogo e nao marcado indisponivel; o Maestro decide o uso."""
import argparse, datetime, json, os, re, shutil, subprocess, sys, time
from pathlib import Path
CFG = json.load(open(Path(__file__).resolve().parent.parent / "config" / "opencode-free.json", encoding="utf-8"))
HOME = Path(os.environ.get("USERPROFILE") or Path.home()); STATE = HOME / ".config" / "opencode" / "af-free-state.json"
OC = shutil.which("opencode") or str(HOME / "AppData/Roaming/npm/opencode.cmd")
def state(): return json.loads(STATE.read_text()) if STATE.exists() else {"models": {}, "requests": {}}
def save(s): STATE.parent.mkdir(parents=True, exist_ok=True); STATE.write_text(json.dumps(s, indent=1))
def catalog():
    r = subprocess.run([OC, "models"], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=90)
    return set(re.findall(r"^opencode/(\S+)", re.sub(r"\x1b\[[0-9;]*m", "", r.stdout), re.M))
def ok_id(mid): return mid.endswith("-free") and any(m["id"] == mid for m in CFG["validated"])
def probe(mid):
    s = state(); t = time.time()
    r = subprocess.run([OC, "run", "--model", f"opencode/{mid}", "Responda apenas: OK"], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
    out = re.sub(r"\x1b\[[0-9;]*m", "", r.stdout + r.stderr)
    good = r.returncode == 0 and "Error" not in out and "OK" in out
    rate = bool(re.search(r"429|rate.?limit|quota", out, re.I))
    day = datetime.date.today().isoformat(); s["requests"][day] = s["requests"].get(day, 0) + 1
    s["models"][mid] = {"ok": good, "rate_limited": rate, "at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"), "secs": round(time.time() - t, 1)}
    save(s); return good, rate
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["list", "probe", "pick", "guard", "budget"]); ap.add_argument("arg", nargs="?")
    ap.add_argument("--account", default=CFG["localBudget"]["account"]); a = ap.parse_args()
    if a.cmd == "guard":
        m = (a.arg or "").split("/", 1)
        if len(m) == 2 and m[0] == "opencode" and ok_id(m[1]): print("OK: modelo gratuito validado"); return 0
        print("BLOCKED: so ids -free validados do provedor opencode (config/opencode-free.json)"); return 1
    if a.cmd == "list":
        s = state()
        for m in CFG["validated"]: print(m["priority"], m["id"], "|", m["privacy"], "|", s["models"].get(m["id"], {}).get("ok", "nao sondado")); return 0
    if a.cmd == "probe":
        ids = [a.arg] if a.arg else [m["id"] for m in CFG["validated"]]
        for mid in ids:
            if not ok_id(mid): print("BLOCKED", mid); continue
            g, r = probe(mid); print(mid, "OK" if g else ("LIMITE/INDISPONIVEL" if r else "FALHOU"))
        return 0
    if a.cmd == "pick":
        cat = catalog(); s = state(); today = datetime.date.today().isoformat()
        if s["requests"].get(today, 0) >= CFG["localBudget"]["requestsPerDay"]: print("BLOCKED: orcamento local diario atingido; encaminhe a outro agente"); return 2
        for m in sorted(CFG["validated"], key=lambda x: x["priority"]):
            st = s["models"].get(m["id"], {})
            if m["id"] in cat and not (st.get("ok") is False): print("opencode/" + m["id"], "|", m["preset"], "|", m["privacy"]); return 0
        print("BLOCKED: nenhum modelo gratuito validado disponivel; encaminhe a outro agente (sem modelo pago)"); return 2
    if a.cmd == "budget":
        r = subprocess.run([OC, "stats", "--days", "0", "--cost", "--json"], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=90)
        txt = re.sub(r"\x1b\[[0-9;]*m", "", r.stdout); st = json.loads(txt[txt.find("{"):])
        n = int(st.get("steps", 0)); cost = st.get("cost", None)   # passos = chamadas ao modelo, medidos pelo OpenCode
        if cost not in (0, 0.0, None): print(f"ALERTA: custo calculado {cost} > 0; revise modelos usados (somente -free)"); return 3
        pct = round(100 * n / CFG["localBudget"]["requestsPerDay"], 1)
        ctl = Path(__file__).resolve().parent / "factoryctl.py"; now = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
        for win in ("5h", "week"):
            subprocess.run([sys.executable, "-I", str(ctl), "--project", a.arg, "quota-set", "--account", a.account, "--window", win, "--used", str(pct), "--observed-at", now], check=True, capture_output=True)
        print(f"{a.account}: {n} chamadas ao modelo hoje (opencode stats), custo={cost} -> {pct}% do orcamento LOCAL"); return 0
sys.exit(main())
