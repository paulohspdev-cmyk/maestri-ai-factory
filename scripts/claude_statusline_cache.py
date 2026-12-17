#!/usr/bin/env python3
"""statusLine do Claude Code: grava rate_limits (uso da assinatura) em ~/.claude/af-rate-limits.json.
Le o JSON da stdin; guarda SOMENTE percentuais e resets (sem credenciais/conversa). Imprime uma linha curta."""
import json, os, sys, time
from pathlib import Path
try:
    d = json.load(sys.stdin)
except Exception:
    d = {}
rl = d.get("rate_limits") or {}
out = {"observed_epoch": int(time.time())}
for k in ("five_hour", "seven_day"):
    w = rl.get(k) or {}
    if "used_percentage" in w:
        out[k] = {"used": w["used_percentage"], "resets_at": w.get("resets_at")}
if len(out) > 1:
    p = Path(os.environ.get("USERPROFILE") or Path.home()) / ".claude" / "af-rate-limits.json"
    tmp = p.with_suffix(".tmp"); tmp.write_text(json.dumps(out)); os.replace(tmp, p)
m = (d.get("model") or {}).get("display_name", "")
f = out.get("five_hour", {}).get("used"); s = out.get("seven_day", {}).get("used")
print(f"{m} | 5h {f}% | sem {s}%" if f is not None else m)
