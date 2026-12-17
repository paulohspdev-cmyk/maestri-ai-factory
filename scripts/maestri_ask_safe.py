#!/usr/bin/env python3
"""Envio confiavel ao recruta: espera o terminal ficar pronto, envia, confere que a mensagem apareceu
na tela (via `maestri check`) e reenvia UMA vez se foi perdida (caso observado logo apos `recruit`).
Uso: python -I scripts/maestri_ask_safe.py "AF-Nome" "mensagem" [--ready-timeout 60]"""
import argparse, os, re, subprocess, sys, time
ap = argparse.ArgumentParser(); ap.add_argument("name"); ap.add_argument("msg"); ap.add_argument("--ready-timeout", type=int, default=60)
a = ap.parse_args(); env = dict(os.environ, MSYS_NO_PATHCONV="1")
def run(args, t):
    try: r = subprocess.run(["maestri", *args], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=t, env=env); return r.stdout + r.stderr
    except subprocess.TimeoutExpired: return ""
def norm(s): return re.sub(r"\s+", " ", s)
def screen(): return norm(run(["check", a.name], 30))
def ready(s): return bool(re.search(r"for shortcuts|Build · [^|]*(?:ms|Free)|Ask anything|ctrl\+p menu|^\s*[>›❯]\s*$|Add a follow-up|esc to interrupt", s)) and "Trust" not in s
t0 = time.time()
while time.time() - t0 < a.ready_timeout:
    s = screen()
    if "not found" in s.lower(): sys.exit(f"BLOCKED: terminal {a.name} nao encontrado")
    if ready(s): break
    time.sleep(3)
else: sys.exit("BLOCKED: terminal nao ficou pronto no prazo (prompt de confianca/login pendente?)")
probe = norm(a.msg)[:30]
for attempt in (1, 2):
    out = run(["ask", a.name, a.msg], 110)
    time.sleep(2)
    if probe in screen() or probe in norm(out):
        print(f"ENTREGUE (tentativa {attempt})"); print(out[-1500:]); sys.exit(0)
print("FAIL: mensagem nao apareceu no terminal apos 2 tentativas"); sys.exit(1)
