"""verificar-instalacao: Python, git, Obsidian(.com), .obsidian/*.json, gitleaks, semgrep, MCP."""
import glob
import json
import os
import shutil
import subprocess
import sys

from common import Result
from cmd_segredos import GITLEAKS_DEFAULT, SEMGREP_DEFAULT, SEMGREP_RULES_DEFAULT


def _run(cmd, timeout=20, stdin=None):
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, encoding='utf-8', errors='replace', input=stdin)
        return p.returncode, (p.stdout or '').strip(), (p.stderr or '').strip()
    except (OSError, subprocess.TimeoutExpired) as e:
        return -1, '', str(e)


def find_obsidian_com():
    cands = []
    w = shutil.which('Obsidian.com')
    if w:
        cands.append(w)
    for base in (os.environ.get('LOCALAPPDATA', ''), os.environ.get('ProgramFiles', ''), os.environ.get('ProgramFiles(x86)', '')):
        if base:
            cands += glob.glob(os.path.join(base, 'Programs', 'Obsidian', 'Obsidian.com'))
            cands += glob.glob(os.path.join(base, 'Obsidian', 'Obsidian.com'))
    for c in cands:
        if os.path.isfile(c):
            return c
    return None


def mcp_handshake(path, vault):
    req = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
        "protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "sc-verificar", "version": "1"}}},
        ]
    payload = json.dumps(req[0]) + '\n' + json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}) + '\n' + \
        json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list"}) + '\n'
    env = dict(os.environ, SC_VAULT=vault, SC_MODO='leitura')
    try:
        p = subprocess.run([sys.executable, '-I', path, '--vault', vault], input=payload, capture_output=True, text=True,
                           timeout=20, encoding='utf-8', errors='replace', env=env)
    except (OSError, subprocess.TimeoutExpired) as e:
        return None, 'falha ao executar: %s' % e
    msgs = []
    for l in p.stdout.splitlines():
        l = l.strip()
        if l.startswith('{'):
            try:
                msgs.append(json.loads(l))
            except ValueError:
                pass
    init = next((m for m in msgs if m.get('id') == 1 and 'result' in m), None)
    tl = next((m for m in msgs if m.get('id') == 2 and 'result' in m), None)
    if not init:
        return None, 'sem resposta initialize (stderr: %s)' % p.stderr.strip()[:200]
    tools = [t.get('name') for t in (tl or {}).get('result', {}).get('tools', [])]
    return {'protocolVersion': init['result'].get('protocolVersion'), 'tools': tools}, None


def run(v, args):
    r = Result('verificar-instalacao')
    st = {}
    st['python'] = sys.version.split()[0]
    if sys.version_info < (3, 10):
        r.erro('INST', 'python', 'Python %s (< 3.10)' % st['python'])
    else:
        r.info('INST', 'python', 'Python %s (%s)' % (st['python'], sys.executable))
    g = shutil.which('git')
    if not g:
        r.erro('INST', 'git', 'git ausente no PATH')
    else:
        rc, out, _ = _run([g, '--version'])
        r.info('INST', 'git', out or g)
        if os.path.isdir(os.path.join(v.root, '.git')):
            rc, out, _ = _run([g, '-C', v.root, 'rev-parse', '--abbrev-ref', 'HEAD'])
            r.info('INST', 'git', 'repositorio ok; branch %s' % out)
        else:
            r.aviso('INST', 'git', 'vault sem repositorio .git')
    ob = find_obsidian_com()
    if ob:
        r.info('INST', 'obsidian', 'Obsidian.com encontrado: %s' % ob)
        st['obsidian_com'] = ob
    else:
        r.aviso('INST', 'obsidian', 'Obsidian.com (CLI) nao encontrado no PATH nem em Programs/Obsidian')
    exe = ''
    for base in (os.environ.get('LOCALAPPDATA', ''), os.environ.get('ProgramFiles', '')):
        c = os.path.join(base, 'Programs', 'Obsidian', 'Obsidian.exe') if base else ''
        if c and os.path.isfile(c):
            exe = c
    if exe:
        r.info('INST', 'obsidian', 'Obsidian.exe: %s' % exe)
    # .obsidian
    od = os.path.join(v.root, '.obsidian')
    if not os.path.isdir(od):
        r.erro('INST', '.obsidian', 'pasta .obsidian ausente')
    else:
        n = 0
        for dp, dn, fn in os.walk(od):
            dn[:] = [d for d in dn if d not in ('plugins', 'cache')]
            for f in fn:
                if f.endswith('.json'):
                    n += 1
                    p = os.path.join(dp, f)
                    rel = os.path.relpath(p, v.root).replace('\\', '/')
                    try:
                        with open(p, encoding='utf-8-sig') as fh:
                            json.load(fh)
                    except (ValueError, OSError) as e:
                        r.erro('INST', rel, 'JSON invalido: %s' % e)
        r.info('INST', '.obsidian', '%d arquivo(s) .json verificado(s)' % n)
    # gitleaks / semgrep
    gl = os.environ.get('SC_GITLEAKS') or GITLEAKS_DEFAULT
    if not os.path.isfile(gl):
        gl = shutil.which('gitleaks') or gl
    if os.path.isfile(gl):
        rc, out, err = _run([gl, 'version'])
        r.info('INST', 'gitleaks', 'gitleaks %s (%s)' % (out or err, gl))
    else:
        r.aviso('INST', 'gitleaks', 'gitleaks ausente: %s' % gl)
    sg = os.environ.get('SC_SEMGREP') or SEMGREP_DEFAULT
    rules = os.environ.get('SC_SEMGREP_RULES') or SEMGREP_RULES_DEFAULT
    if os.path.isfile(sg):
        rc, out, err = _run([sg, '--version'], timeout=60, stdin=None)
        r.info('INST', 'semgrep', 'semgrep %s (%s)' % (out.splitlines()[-1] if out else err[:80], sg))
    else:
        r.aviso('INST', 'semgrep', 'semgrep ausente: %s' % sg)
    if os.path.isfile(rules):
        r.info('INST', 'semgrep', 'regras: %s' % rules)
    else:
        r.aviso('INST', 'semgrep', 'arquivo de regras ausente: %s' % rules)
    # MCP
    mcp = os.path.join(v.root, '_FERRAMENTAS', 'mcp', 'sc_mcp.py')
    if not os.path.isfile(mcp):
        r.aviso('INST', 'mcp', 'servidor MCP ausente: _FERRAMENTAS/mcp/sc_mcp.py (WP-C)')
    else:
        res, err = mcp_handshake(mcp, v.root)
        if res is None:
            r.erro('INST', 'mcp', 'MCP nao respondeu ao initialize: %s' % err)
        else:
            r.info('INST', 'mcp', 'MCP ok (protocolo %s; %d ferramentas: %s)' % (res['protocolVersion'], len(res['tools']), ', '.join(res['tools'])))
            st['mcp_tools'] = res['tools']
    r.data = st
    return r
