#!/usr/bin/env python3
"""Atualiza cotas observadas no factoryctl sem GUI, so com leituras reais (nada e inventado).
Fontes: Antigravity = `agy usage`; Codex = ultimo evento rate_limits em ~/.codex/sessions (hora do evento);
Claude = ~/.claude/af-rate-limits.json (gravado pelo statusLine claude_statusline_cache.py).
Cursor continua exigindo leitura do rodape/painel. Fonte ausente => conta fica STALE/UNKNOWN (bloqueia claim).
Uso: python -I scripts/refresh_quotas.py <raiz do projeto com .factory> [--codex-account codex-a] [--claude-account claude-principal]"""
import argparse, datetime, json, os, re, subprocess, sys
from pathlib import Path
ap = argparse.ArgumentParser(); ap.add_argument("project")
ap.add_argument("--codex-account", default="codex-a"); ap.add_argument("--claude-account", default="claude-principal"); ap.add_argument("--codex2-account", default="codex-b")
a = ap.parse_args(); HOME = Path(os.environ.get("USERPROFILE") or Path.home())
CTL = Path(__file__).resolve().parent / "factoryctl.py"
def iso(e): return datetime.datetime.fromtimestamp(e, datetime.timezone.utc).isoformat(timespec="seconds")
def setq(acc, win, used, obs, reset=None):
    cmd = [sys.executable, "-I", str(CTL), "--project", a.project, "quota-set", "--account", acc, "--window", win,
           "--used", str(used), "--observed-at", obs]
    if reset: cmd += ["--reset-at", reset]
    r = subprocess.run(cmd, capture_output=True, text=True)
    print(f"{acc} {win} {used}% usado", "" if r.returncode == 0 else f"[ERRO {r.stderr.strip()[:80]}]")
def antigravity():
    try: out = subprocess.run(["agy", "usage"], capture_output=True, text=True, encoding="utf-8", timeout=60).stdout
    except Exception as e: return print("antigravity: indisponivel", e)
    now = datetime.datetime.now().astimezone().isoformat(timespec="seconds"); seen = {}
    for line in out.splitlines():
        m = re.match(r"(.+?)\t(Weekly|Five Hour) Limit Remaining\t(\d+)%\t?(\S*)", line)
        if m and m.group(1).startswith("Gemini"): seen["week" if m.group(2) == "Weekly" else "5h"] = (100 - int(m.group(3)), m.group(4))
    for w, (u, r) in seen.items(): setq("antigravity", w, u, now, r or None)
    if not seen: print("antigravity: sem leitura")
WIN = {300: "5h", 10080: "week", 43200: "month"}
def codex(home=".codex", account=None):
    account = account or a.codex_account
    files = sorted((HOME / home / "sessions").glob("*/*/*/rollout-*.jsonl"), key=lambda p: p.stat().st_mtime, reverse=True)[:5]
    for f in files:
        last = None
        for line in f.read_text(encoding="utf-8", errors="ignore").splitlines():
            if '"rate_limits"' in line and '"primary"' in line:
                try:
                    d = json.loads(line)
                    if d["payload"].get("rate_limits"): last = d
                except Exception: pass
        if last:
            rl = last["payload"]["rate_limits"]; ts = datetime.datetime.fromisoformat(last["timestamp"].replace("Z", "+00:00")).isoformat(timespec="seconds")
            for key in ("primary", "secondary"):
                w = rl.get(key)
                if w: setq(account, WIN.get(w.get("window_minutes"), "5h" if key == "primary" else "week"), w["used_percent"], ts, iso(w["resets_at"]) if w.get("resets_at") else None)
            return
    print(f"{account}: sem rate_limits nos logs de sessao de {home}")
def claude():
    p = HOME / ".claude" / "af-rate-limits.json"
    if not p.exists(): return print("claude: sem cache (statusLine ainda nao rodou numa sessao com assinatura)")
    d = json.loads(p.read_text()); obs = iso(d["observed_epoch"])
    for key, win in (("five_hour", "5h"), ("seven_day", "week")):
        if key in d: setq(a.claude_account, win, d[key]["used"], obs, iso(d[key]["resets_at"]) if d[key].get("resets_at") else None)
antigravity(); codex(); claude()
if (HOME / '.codex2' / 'sessions').exists(): codex('.codex2', a.codex2_account)
