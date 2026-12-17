"""Nucleo comum: Vault (indice dos arquivos), Finding/Result, normalizacao, E/S segura."""
import hashlib
import json
import os
import re
import sys
import unicodedata
from datetime import date

import fm as fmmod

SC_VERSION = "1.0.0"
ID_RE = re.compile(r'^SC-[A-Z]{3}-[0-9A-HJKMNP-TV-Z]{8}$')
FNT_RE = re.compile(r'^SC-FNT-[0-9A-HJKMNP-TV-Z]{8}$')
DATE_RE = re.compile(r'^\d{4}-\d{2}-\d{2}$')
TAG_RE = re.compile(r'^[a-z0-9/_-]+$')
FORBIDDEN_NAME = set('\\/:*?"<>|#^[]')
HOME_NAME = "00 Início.md"
HOME_ID = "SC-MOC-00000001"
CROCKFORD = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"
ATTACH_EXT = {'.png', '.jpg', '.jpeg', '.gif', '.webp', '.svg', '.bmp', '.tif', '.tiff', '.pdf', '.docx', '.doc',
              '.xlsx', '.xls', '.pptx', '.ppt', '.zip', '.7z', '.rar', '.mp3', '.mp4', '.wav', '.mov', '.mkv',
              '.csv', '.drawio', '.vsdx', '.dwg', '.dxf', '.step', '.stp'}
WIKI_RE = re.compile(r'(!?)\[\[([^\[\]\n]*)\]\]')
MDLINK_RE = re.compile(r'(!?)\[[^\]\n]*\]\(([^)\n]+)\)')
_CODE_FENCE = re.compile(r'^(```|~~~).*?^\1[^\n]*$', re.S | re.M)
_CODE_INLINE = re.compile(r'`[^`\n]*`')
_COMMENT = re.compile(r'%%.*?%%', re.S)


def norm_name(s):
    s = unicodedata.normalize('NFKD', s)
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return ' '.join(s.casefold().split())


def nfc(s):
    return unicodedata.normalize('NFC', s)


def sha256_file(path, chunk=1 << 20):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        while True:
            b = f.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def blank_non_content(text):
    """Substitui blocos de codigo, codigo inline e comentarios %% %% por espacos (mantem quebras de linha)."""
    def blank(m):
        return re.sub(r'[^\n]', ' ', m.group(0))
    text = _CODE_FENCE.sub(blank, text)
    text = _COMMENT.sub(blank, text)
    text = _CODE_INLINE.sub(blank, text)
    return text


class Finding:
    __slots__ = ('cmd', 'regra', 'nivel', 'arquivo', 'linha', 'msg')

    def __init__(self, cmd, regra, nivel, arquivo, msg, linha=None):
        self.cmd, self.regra, self.nivel, self.arquivo, self.msg, self.linha = cmd, regra, nivel, arquivo, msg, linha

    def to_dict(self):
        return {'cmd': self.cmd, 'regra': self.regra, 'nivel': self.nivel, 'arquivo': self.arquivo,
                'linha': self.linha, 'msg': self.msg}

    def line(self):
        loc = self.arquivo or ''
        if self.linha:
            loc += ':%s' % self.linha
        tag = {'erro': 'ERRO', 'aviso': 'AVISO', 'info': 'INFO'}[self.nivel]
        return '[%s] %s %s%s' % (tag, self.regra, (loc + ' - ') if loc else '', self.msg)


class Result:
    def __init__(self, cmd):
        self.cmd = cmd
        self.findings = []
        self.data = {}

    def erro(self, regra, arquivo, msg, linha=None):
        self.findings.append(Finding(self.cmd, regra, 'erro', arquivo, msg, linha))

    def aviso(self, regra, arquivo, msg, linha=None):
        self.findings.append(Finding(self.cmd, regra, 'aviso', arquivo, msg, linha))

    def info(self, regra, arquivo, msg, linha=None):
        self.findings.append(Finding(self.cmd, regra, 'info', arquivo, msg, linha))

    def extend(self, other):
        self.findings.extend(other.findings)

    @property
    def n_erros(self):
        return sum(1 for f in self.findings if f.nivel == 'erro')

    @property
    def n_avisos(self):
        return sum(1 for f in self.findings if f.nivel == 'aviso')


class Note:
    __slots__ = ('rel', 'abs', 'name', 'top', 'scope', 'fm', 'links', 'mdlinks', 'body_hash', 'body_len',
                 'text_error', 'crlf', 'bom', 'size', 'mtime')

    @property
    def d(self):
        return self.fm.data if self.fm is not None else {}

    def get(self, k, default=''):
        v = self.d.get(k, default)
        return v

    @property
    def id(self):
        v = self.d.get('id', '')
        return str(v) if isinstance(v, str) else ''

    @property
    def tipo(self):
        v = self.d.get('tipo', '')
        return str(v) if isinstance(v, str) else ''


class FileEntry:
    __slots__ = ('rel', 'abs', 'name', 'ext', 'top', 'size')


def _is_link_or_junction(path):
    try:
        if os.path.islink(path):
            return True
        isj = getattr(os.path, 'isjunction', None)
        return bool(isj and isj(path))
    except OSError:
        return True


def real_vault_default():
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.dirname(os.path.dirname(here))


class Vault:
    """Indice em memoria do vault. Constroi uma unica vez e e compartilhado entre os comandos."""

    def __init__(self, root):
        self.root = os.path.abspath(root)
        if not os.path.isdir(self.root):
            raise SystemExit("vault inexistente: %s" % self.root)
        self._schema = None
        self._tax = None
        self._indexed = False
        self.files = []
        self.notes = {}
        self.skipped_links = []

    # ---- esquema / taxonomia -------------------------------------------------
    def _load_json(self, name):
        for base in (os.path.join(self.root, '_GOVERNANCA'), os.path.join(real_vault_default(), '_GOVERNANCA')):
            p = os.path.join(base, name)
            if os.path.isfile(p):
                with open(p, encoding='utf-8') as f:
                    return json.load(f)
        raise SystemExit("nao encontrei %s em _GOVERNANCA" % name)

    @property
    def schema(self):
        if self._schema is None:
            self._schema = self._load_json('esquema.json')
        return self._schema

    @property
    def tax(self):
        if self._tax is None:
            self._tax = self._load_json('taxonomia.json')
        return self._tax

    @property
    def cat_by_code(self):
        return {c['codigo']: c for c in self.tax['categorias']}

    @property
    def cat_folders(self):
        return {c['pasta']: c for c in self.tax['categorias']}

    @property
    def admin_folders(self):
        return [a['pasta'] for a in self.tax['administrativas']]

    def sub_codes(self, cat):
        return {s.split('_', 1)[0]: s for s in cat['sub']}

    # ---- indexacao ---------------------------------------------------------------
    def _walk(self):
        stack = [self.root]
        while stack:
            d = stack.pop()
            try:
                it = list(os.scandir(d))
            except OSError:
                continue
            for e in it:
                name = e.name
                if e.is_dir(follow_symlinks=False):
                    if name.startswith('.') or name == '__pycache__' or _is_link_or_junction(e.path):
                        continue
                    stack.append(e.path)
                elif e.is_file(follow_symlinks=False):
                    yield e

    def scope_of(self, rel):
        if rel.startswith('_QUALIDADE/relatorios/'):
            return 'gerada'
        parts = rel.split('/')
        top = parts[0]
        if len(parts) == 1:
            return 'ficha' if rel == HOME_NAME else 'admin'
        if top in self.cat_folders:
            return 'ficha'
        if top == '_FONTES':
            return 'fonte'
        if top in ('_TEMPLATES', '_REVISAO'):
            return 'ignorada'
        return 'admin'

    def index(self):
        if self._indexed:
            return self
        self.by_fullname = {}
        self.by_mdname = {}
        self.by_rel = {}
        cats = self.cat_folders
        for e in self._walk():
            rel = os.path.relpath(e.path, self.root).replace('\\', '/')
            fe = FileEntry()
            fe.rel, fe.abs, fe.name = rel, e.path, e.name
            fe.ext = os.path.splitext(e.name)[1].lower()
            fe.top = rel.split('/')[0] if '/' in rel else ''
            try:
                fe.size = e.stat(follow_symlinks=False).st_size
            except OSError:
                fe.size = 0
            self.files.append(fe)
            self.by_rel[norm_name(rel)] = rel
            self.by_fullname.setdefault(norm_name(e.name), []).append(rel)
            if fe.ext == '.md':
                self.by_mdname.setdefault(norm_name(e.name[:-3]), []).append(rel)
                self._load_note(fe)
        self._indexed = True
        return self

    def _load_note(self, fe):
        n = Note()
        n.rel, n.abs, n.name = fe.rel, fe.abs, fe.name[:-3]
        n.top = fe.top
        n.scope = self.scope_of(fe.rel)
        n.size = fe.size
        n.text_error = None
        n.crlf = False
        n.bom = False
        n.links = []
        n.mdlinks = []
        n.fm = None
        n.body_hash = None
        n.body_len = 0
        n.mtime = 0
        try:
            n.mtime = os.stat(fe.abs).st_mtime
            with open(fe.abs, 'rb') as f:
                raw = f.read()
            n.bom = raw.startswith(b'\xef\xbb\xbf')
            text = raw.decode('utf-8-sig')
        except UnicodeDecodeError as ex:
            n.text_error = 'nao e UTF-8 valido (%s)' % ex.reason
            self.notes[fe.rel] = n
            return
        except OSError as ex:
            n.text_error = 'erro de leitura: %s' % ex
            self.notes[fe.rel] = n
            return
        n.crlf = '\r\n' in text
        n.fm = fmmod.parse_note(text)
        body = n.fm.body if n.fm.present else text
        body_s = body.strip()
        n.body_len = len(body_s)
        if body_s:
            n.body_hash = hashlib.sha256(' '.join(body_s.split()).encode('utf-8')).hexdigest()
        if n.scope not in ('ignorada', 'gerada'):
            clean = blank_non_content(text)
            offs = None
            for m in WIKI_RE.finditer(clean):
                inner = m.group(2)
                if offs is None:
                    offs = _line_offsets(text)
                n.links.append((inner, bool(m.group(1)), _lineno(offs, m.start())))
            for m in MDLINK_RE.finditer(clean):
                if offs is None:
                    offs = _line_offsets(text)
                n.mdlinks.append((m.group(2).strip(), bool(m.group(1)), _lineno(offs, m.start())))
        self.notes[fe.rel] = n

    # ---- resolucao de links ---------------------------------------------------------
    @staticmethod
    def link_target(inner):
        t = inner.split('|', 1)[0]
        t = t.split('#', 1)[0]
        return t.strip().replace('\\', '/')

    def resolve(self, target):
        """Devolve lista de rels candidatos para um alvo de wikilink (sem #/|)."""
        if not target:
            return []
        t = norm_name(target)
        if '/' in t:
            base = t.rsplit('/', 1)[1]
            out = []
            for cand in self.by_fullname.get(base, []) + self.by_mdname.get(base, []) + \
                    self.by_fullname.get(base + '.md', []):
                cn = norm_name(cand)
                if cn == t or cn == t + '.md' or cn.endswith('/' + t) or cn.endswith('/' + t + '.md'):
                    if cand not in out:
                        out.append(cand)
            return out
        c = self.by_fullname.get(t)
        if c:
            return list(c)
        return list(self.by_mdname.get(t, []))

    def iter_notes(self, scopes=('ficha', 'fonte')):
        for n in self.notes.values():
            if n.scope in scopes:
                yield n


def _line_offsets(text):
    offs = [0]
    for m in re.finditer('\n', text):
        offs.append(m.end())
    return offs


def _lineno(offs, pos):
    import bisect
    return bisect.bisect_right(offs, pos)


def today():
    return date.today().isoformat()


def write_atomic(path, data_bytes):
    d = os.path.dirname(path)
    os.makedirs(d, exist_ok=True)
    tmp = path + '.sc-tmp-%d' % os.getpid()
    with open(tmp, 'wb') as f:
        f.write(data_bytes)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def tree_hash(root, skip_dirs=('.git',)):
    """Hash estavel de uma arvore (usado em testes: dry-run nao altera nada)."""
    h = hashlib.sha256()
    for dp, dn, fn in os.walk(root):
        dn[:] = sorted(d for d in dn if d not in skip_dirs)
        for f in sorted(fn):
            p = os.path.join(dp, f)
            h.update(os.path.relpath(p, root).replace('\\', '/').encode('utf-8'))
            h.update(sha256_file(p).encode())
    return h.hexdigest()


def setup_stdout():
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding='utf-8', errors='replace')
        except Exception:
            pass
