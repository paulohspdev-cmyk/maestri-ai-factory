"""segredos: varredura local por regex (sem imprimir valores) + etapa opcional --ferramentas (gitleaks/semgrep)."""
import json
import os
import re
import subprocess
import tempfile

from common import Result

GITLEAKS_DEFAULT = r'C:\\Users\\<USUARIO>\AppData\Local\Microsoft\WinGet\Packages\Gitleaks.Gitleaks_Microsoft.Winget.Source_8wekyb3d8bbwe\gitleaks.exe'
SEMGREP_DEFAULT = r'D:\maestri\tools\semgrep-venv\Scripts\semgrep.exe'
SEMGREP_RULES_DEFAULT = r'D:\maestri\maestri-ai-factory\config\semgrep-local.yml'

TEXT_EXT = {'.md', '.txt', '.json', '.yml', '.yaml', '.py', '.base', '.canvas', '.toml', '.ini', '.cfg', '.conf',
            '.env', '.ps1', '.sh', '.bat', '.cmd', '.js', '.ts', '.csv', '.xml', '.html', '.rsc', '.log', ''}
SENSITIVE_NAMES = re.compile(r'(^\.env(\..*)?$|\.pem$|\.key$|\.pfx$|\.p12$|\.kdbx$|^id_(rsa|dsa|ecdsa|ed25519)$|^credenciais|^secrets?\b)', re.I)

_PRIV = '-----BEGIN ' + r'(?:[A-Z0-9]+ )*' + 'PRIVATE KEY' + r'(?: BLOCK)?-----'
RULES = [
    ('chave_privada', re.compile(_PRIV)),
    ('aws_access_key', re.compile(r'\b(?:AKIA|ASIA)[0-9A-Z]{16}\b')),
    ('github_token', re.compile(r'\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,})\b')),
    ('slack_token', re.compile(r'\bxox[baprs]-[A-Za-z0-9-]{10,}')),
    ('google_api_key', re.compile(r'\bAIza[0-9A-Za-z_\-]{35}\b')),
    ('jwt', re.compile(r'\beyJ[A-Za-z0-9_-]{8,}\.eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}')),
    ('chave_sk', re.compile(r'\bsk-[A-Za-z0-9_-]{20,}')),
    ('bearer', re.compile(r'(?i)\bbearer\s+[A-Za-z0-9._~+/=-]{24,}')),
    ('url_credenciais', re.compile(r'\b[a-z][a-z0-9+.-]*://[^\s/:@<>{}\[\]]+:([^\s/@<>{}\[\]]+)@')),
]
_KW = r'(?:senha|password|passwd|passphrase|pwd|secret|segredo|token|api[_-]?key|apikey|access[_-]?key|private[_-]?key|client[_-]?secret|credential|credencial|chave[_ -]?secreta|[a-z0-9]_key)'
# identificador (com prefixo/sufixo: DB_PASSWORD, OPENAI_API_KEY, secret_token...) + operador + valor
_NAME = r'(?P<nome>[A-Za-z0-9_.\-]{0,40}' + _KW + r'(?:_[A-Za-z0-9_]{0,20}|\d{0,3})(?![A-Za-z0-9]))'
ASSIGN_Q = re.compile(r'(?i)(?<![A-Za-z0-9])' + _NAME + r'["\'\]]*\s*(?::=|=>|[:=])\s*(?P<v>"[^"\s]{4,}"|\'[^\'\s]{4,}\')')
# valor sem aspas: so se for o ultimo token da linha (distingue prosa "password: managed by administrator")
ASSIGN_U = re.compile(r'(?i)(?<![A-Za-z0-9])' + _NAME + r'["\'\]]*\s*(?::=|=>|[:=])\s*(?P<v>[^\s"\'<>{}\[\]`,;()]{4,})\s*[,;]?\s*(?:(?:#|//|--).*)?$')
CODE_EXT = {'.py', '.ps1', '.js', '.ts', '.sh', '.bat', '.cmd'}
WINDOW, OVERLAP = 4000, 600
# Lista EXPLICITA de placeholders. Nada e inferido pela composicao do valor (G-05): '12345678' e 'abcdefgh' sao achados.
PLACEHOLDER = re.compile(r'(?i)^(x+|\*+|\.+|_+|-+|changeme|change_me|placeholder|exemplo|example|sua[_-]?senha|seu[_-]?token|minha[_-]?senha|senha[_-]?aqui|password|senha|token|segredo|secret|valor|value|string|nenhum|none|null|vazio|redacted|omitido|\$.*|%.*|\{.*|<.*)$')
IPV4 = re.compile(r'\b(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)\b')
IP_OK = re.compile(r'^(0\.0\.0\.0|127\.|255\.|192\.0\.2\.|198\.51\.100\.|203\.0\.113\.)')
ALLOW = ('sc:allow-segredo', 'gitleaks:allow')


def _is_placeholder(val):
    return bool(PLACEHOLDER.match(val.strip('\'"')))


def _scan_line(rel, line, ln, is_code, r, ips, seen):
    n = 0
    for name, rx in RULES:
        m = rx.search(line)
        if m:
            if name == 'url_credenciais' and _is_placeholder(m.group(1)):
                continue
            if (ln, name) not in seen:
                seen.add((ln, name))
                r.erro('R10', rel, 'possivel segredo (%s) - valor omitido' % name, ln)
                n += 1
    hit = None
    m = ASSIGN_Q.search(line)
    if m and not _is_placeholder(m.group('v')):
        hit = m
    elif not is_code:  # codigo exige literal entre aspas; config/prosa aceitam valor sem aspas no fim da linha
        m = ASSIGN_U.search(line)
        if m and not _is_placeholder(m.group('v')):
            hit = m
    if hit and (ln, 'atrib') not in seen:
        seen.add((ln, 'atrib'))
        r.erro('R10', rel, 'possivel segredo (atribuicao %s) - valor omitido' % hit.group('nome').lower(), ln)
        n += 1
    if ips:
        for m in IPV4.finditer(line):
            if not IP_OK.match(m.group(0)):
                if (ln, 'ip') not in seen:
                    seen.add((ln, 'ip'))
                    r.aviso('R10', rel, 'endereco IPv4 fora das faixas de documentacao (use placeholders) - valor omitido', ln)
                    n += 1
                break
    return n


def scan_text(rel, text, is_code, r, ips=True, first_line=1):
    """Varre TODAS as linhas; linhas longas sao examinadas inteiras em janelas sobrepostas (nada e truncado)."""
    n = 0
    seen = set()
    for ln, line in enumerate(text.split('\n'), first_line):
        if any(a in line for a in ALLOW):
            continue
        if len(line) <= WINDOW:
            n += _scan_line(rel, line, ln, is_code, r, ips, seen)
        else:
            i = 0
            while i < len(line):
                win = line[i:i + WINDOW]
                # janela que nao termina a linha nao pode ancorar em "fim de linha" (ASSIGN_U): so verificada na ultima
                n += _scan_line(rel, win, ln, is_code, r, ips, seen)
                if i + WINDOW >= len(line):
                    break
                i += WINDOW - OVERLAP
    return n


MAX_STREAM = 256 << 20
BLOCK = 4 << 20


def scan_file(f, r, ips=True):
    """Streaming por blocos alinhados a linha. Retorna True se varrido por completo; senao registra INCONCLUSIVO."""
    is_code = f.ext in CODE_EXT
    if f.size > MAX_STREAM:
        r.aviso('R10', f.rel, 'INCONCLUSIVO: arquivo de %d bytes excede o limite de varredura (%d) - NAO foi verificado' % (f.size, MAX_STREAM))
        return False
    try:
        fh = open(f.abs, 'rb')
    except OSError as e:
        r.aviso('R10', f.rel, 'INCONCLUSIVO: nao consegui ler (%s)' % e)
        return False
    with fh:
        head = fh.read(4096)
        if b'\x00' in head:
            return True  # binario
        fh.seek(0)
        carry = b''
        ln = 1
        while True:
            blk = fh.read(BLOCK)
            if not blk and not carry:
                break
            data = carry + blk
            if blk:
                cut = data.rfind(b'\n')
                if cut < 0:
                    carry = data
                    if len(carry) > 64 << 20:
                        r.aviso('R10', f.rel, 'INCONCLUSIVO: linha unica gigante (>64 MiB) - NAO verificada integralmente', ln)
                        return False
                    continue
                carry, data = data[cut + 1:], data[:cut + 1]
            else:
                carry = b''
            text = data.decode('utf-8', errors='replace')
            scan_text(f.rel, text.rstrip('\n') if text.endswith('\n') else text, is_code, r, ips=ips, first_line=ln)
            ln += data.count(b'\n')
            if not blk:
                break
    return True


def scan_vault(v, r, ips=True):
    v.index()
    n_files = inconc = 0
    for f in v.files:
        if SENSITIVE_NAMES.search(f.name):
            r.erro('R10', f.rel, 'arquivo com nome tipico de segredo (chave/credencial/env)')
        if f.ext not in TEXT_EXT or f.size == 0:
            continue
        n_files += 1
        if not scan_file(f, r, ips=ips):
            inconc += 1
    r.data['inconclusivos'] = inconc
    return n_files


# ---- ferramentas externas -----------------------------------------------------------
def _env(name, default):
    return os.environ.get(name) or default


def run_gitleaks(target, label, r, config=None):
    exe = _env('SC_GITLEAKS', GITLEAKS_DEFAULT)
    if not os.path.isfile(exe):
        r.aviso('FERR', label, 'gitleaks ausente: %s' % exe)
        return None
    with tempfile.TemporaryDirectory(prefix='sc-gl-') as td:
        rep = os.path.join(td, 'rep.json')
        cmd = [exe, 'dir', target, '--redact', '--no-banner', '--report-format', 'json', '--report-path', rep,
               '--exit-code', '0', '--log-level', 'error']
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=900, encoding='utf-8', errors='replace')
        found = []
        if os.path.isfile(rep):
            try:
                with open(rep, encoding='utf-8') as f:
                    found = json.load(f) or []
            except ValueError:
                found = []
        if p.returncode != 0:
            r.erro('FERR', label, 'gitleaks falhou (exit %s): %s' % (p.returncode, p.stderr.strip()[:300]))
            return None
        for x in found:
            r.erro('R10', os.path.relpath(x.get('File', ''), target).replace('\\', '/') if x.get('File') else label,
                   'gitleaks: %s - valor omitido' % x.get('RuleID'), x.get('StartLine'))
        r.info('FERR', label, 'gitleaks (%s): %d achado(s)' % (label, len(found)))
        return len(found)


def run_semgrep(target, label, r):
    exe = _env('SC_SEMGREP', SEMGREP_DEFAULT)
    rules = _env('SC_SEMGREP_RULES', SEMGREP_RULES_DEFAULT)
    if not os.path.isfile(exe) or not os.path.isfile(rules):
        r.aviso('FERR', label, 'semgrep ou regras ausentes: %s | %s' % (exe, rules))
        return None
    env = dict(os.environ, PYTHONUTF8='1', SEMGREP_SEND_METRICS='off', SEMGREP_ENABLE_VERSION_CHECK='0')
    cmd = [exe, '--config', rules, '--json', '--quiet', '--metrics=off', '--disable-version-check', target]
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=900, encoding='utf-8', errors='replace', env=env)
    try:
        data = json.loads(p.stdout or '{}')
    except ValueError:
        r.erro('FERR', label, 'semgrep: saida nao-JSON (exit %s): %s' % (p.returncode, (p.stderr or p.stdout).strip()[:300]))
        return None
    res = data.get('results', [])
    errs = data.get('errors', [])
    for x in res:
        r.erro('SAST', os.path.relpath(x.get('path', ''), target).replace('\\', '/'),
               'semgrep %s: %s' % (x.get('check_id', '?').split('.')[-1], (x.get('extra', {}).get('message', '') or '')[:120]),
               x.get('start', {}).get('line'))
    r.info('FERR', label, 'semgrep (%s): %d achado(s), %d erro(s) de execucao' % (label, len(res), len(errs)))
    return len(res)


def run_tools(v, r):
    scripts = os.path.join(v.root, '_FERRAMENTAS')
    run_gitleaks(v.root, 'vault', r)
    if os.path.isdir(scripts):
        run_gitleaks(scripts, 'scripts', r)
        run_semgrep(scripts, 'scripts', r)
    run_semgrep(v.root, 'vault', r)


def run(v, args):
    r = Result('segredos')
    n = scan_vault(v, r, ips=not getattr(args, 'sem_ips', False))
    r.data['arquivos_varridos'] = n
    if getattr(args, 'ferramentas', False):
        run_tools(v, r)
    return r
