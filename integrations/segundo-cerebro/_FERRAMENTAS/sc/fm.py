"""Parser do subconjunto YAML estrito usado no frontmatter e nas Bases (.base).

Suporta: mapas por indentacao, listas em bloco ("- x"), listas inline ([a, "b"]),
escalares (aspas duplas/simples ou sem aspas), "key:" vazio, blocos literais (| e >).
NAO suporta: ancoras, tags, mapas inline {..}, multi-documento, tabs na indentacao.
Todos os escalares sao devolvidos como str; os entre aspas sao QStr (subclasse de str).
"""
import re


class QStr(str):
    """Escalar que veio entre aspas no texto original."""


class YamlError(Exception):
    def __init__(self, line, msg):
        super().__init__("linha %s: %s" % (line, msg))
        self.line = line
        self.msg = msg


_KEY_RE = re.compile(r'^("(?:[^"\\]|\\.)*"|\'[^\']*\'|[^\s:#\[\]{}"\'\-][^:#]*?|-[^\s:][^:#]*?)\s*:(?:\s+(.*))?$')
_DQ_ESC = {'n': '\n', 't': '\t', '"': '"', '\\': '\\', 'r': '\r', '0': '\0', '/': '/'}


def _unquote_dq(s, line):
    out = []
    i = 0
    while i < len(s):
        c = s[i]
        if c == '\\':
            i += 1
            if i >= len(s):
                raise YamlError(line, "escape incompleto")
            out.append(_DQ_ESC.get(s[i], '\\' + s[i]))
        else:
            out.append(c)
        i += 1
    return ''.join(out)


def _strip_comment(s):
    """Remove ' #comentario' de um escalar sem aspas."""
    m = re.search(r'\s#', s)
    return s[:m.start()].rstrip() if m else s.rstrip()


def _split_flow(inner, line):
    items, cur, i, n = [], [], 0, len(inner)
    while i < n:
        c = inner[i]
        if c in '"\'':
            q = c
            j = i + 1
            while j < n:
                if q == '"' and inner[j] == '\\':
                    j += 2
                    continue
                if inner[j] == q:
                    if q == "'" and j + 1 < n and inner[j + 1] == "'":
                        j += 2
                        continue
                    break
                j += 1
            if j >= n:
                raise YamlError(line, "aspas nao fechadas em lista")
            cur.append(inner[i:j + 1])
            i = j + 1
            continue
        if c == ',':
            items.append(''.join(cur).strip())
            cur = []
        else:
            cur.append(c)
        i += 1
    last = ''.join(cur).strip()
    if last or items:
        items.append(last)
    return [x for x in items if x != '']


def parse_scalar(s, line=0):
    s = s.strip()
    if s == '':
        return ''
    if s[0] == '"':
        m = re.match(r'^"((?:[^"\\]|\\.)*)"\s*(#.*)?$', s)
        if not m:
            raise YamlError(line, "string entre aspas duplas mal formada")
        return QStr(_unquote_dq(m.group(1), line))
    if s[0] == "'":
        m = re.match(r"^'((?:[^']|'')*)'\s*(#.*)?$", s)
        if not m:
            raise YamlError(line, "string entre aspas simples mal formada")
        return QStr(m.group(1).replace("''", "'"))
    if s[0] == '[':
        s2 = _strip_comment(s) if not re.search(r'["\']', s) else s
        if not s2.endswith(']'):
            m = re.match(r'^(\[.*\])\s*(#.*)?$', s)
            if not m:
                raise YamlError(line, "lista inline nao fechada")
            s2 = m.group(1)
        inner = s2[1:-1]
        out = []
        for it in _split_flow(inner, line):
            if it[0] in '"\'':
                out.append(parse_scalar(it, line))
            else:
                if any(ch in it for ch in '[]{}'):
                    raise YamlError(line, "item de lista inline com [ ] { } precisa de aspas (ex.: \"[[Nota]]\")")
                out.append(it)
        return out
    if s[0] == '{':
        raise YamlError(line, "mapa inline { } nao suportado")
    if s[0] in '&*!%@`':
        raise YamlError(line, "ancora/tag/indicador YAML nao suportado: %r" % s[0])
    return _strip_comment(s)


def _tokens(text):
    toks = []
    for i, raw in enumerate(text.split('\n'), 1):
        l = raw.rstrip('\r')
        lead = l[:len(l) - len(l.lstrip(' \t'))]
        if '\t' in lead:
            raise YamlError(i, "tab na indentacao")
        s = l.strip()
        if not s or s.startswith('#'):
            continue
        toks.append([len(lead), s, i])
    return toks


def _is_item(s):
    return s == '-' or s.startswith('- ')


def _parse_block(toks, idx, indent):
    if idx >= len(toks):
        return None, idx
    if _is_item(toks[idx][1]):
        return _parse_list(toks, idx, indent)
    return _parse_map(toks, idx, indent)


def _parse_list(toks, idx, indent):
    out = []
    while idx < len(toks) and toks[idx][0] == indent and _is_item(toks[idx][1]):
        ind, s, ln = toks[idx]
        rest = s[1:].strip()
        if rest == '':
            if idx + 1 < len(toks) and toks[idx + 1][0] > indent:
                val, idx = _parse_block(toks, idx + 1, toks[idx + 1][0])
            else:
                val, idx = '', idx + 1
            out.append(val)
            continue
        if _KEY_RE.match(rest) and rest[0] not in '"\'[':
            off = len(s) - len(rest)
            toks[idx] = [indent + off, rest, ln]
            val, idx = _parse_map(toks, idx, indent + off)
            out.append(val)
            continue
        if _KEY_RE.match(rest) and rest[0] in '"\'' and re.match(r'^("(?:[^"\\]|\\.)*"|\'[^\']*\')\s*:(\s|$)', rest):
            off = len(s) - len(rest)
            toks[idx] = [indent + off, rest, ln]
            val, idx = _parse_map(toks, idx, indent + off)
            out.append(val)
            continue
        out.append(parse_scalar(rest, ln))
        idx += 1
    return out, idx


def _parse_map(toks, idx, indent):
    out = {}
    while idx < len(toks) and toks[idx][0] == indent and not _is_item(toks[idx][1]):
        ind, s, ln = toks[idx]
        m = _KEY_RE.match(s)
        if not m:
            raise YamlError(ln, "sintaxe invalida (esperado 'chave: valor'): %r" % s[:60])
        key = m.group(1).strip()
        if key and key[0] == '"':
            key = _unquote_dq(key[1:-1], ln)
        elif key and key[0] == "'":
            key = key[1:-1]
        if key in out:
            raise YamlError(ln, "chave duplicada: %s" % key)
        val = m.group(2)
        idx += 1
        if val is None or val.strip() == '' or val.strip().startswith('#'):
            if idx < len(toks) and toks[idx][0] > indent:
                v, idx = _parse_block(toks, idx, toks[idx][0])
            elif idx < len(toks) and toks[idx][0] == indent and _is_item(toks[idx][1]):
                v, idx = _parse_list(toks, idx, indent)
            else:
                v = ''
        elif val.strip() in ('|', '>', '|-', '>-', '|+', '>+'):
            parts = []
            while idx < len(toks) and toks[idx][0] > indent:
                parts.append(toks[idx][1])
                idx += 1
            v = QStr(('\n' if val.strip()[0] == '|' else ' ').join(parts))
        else:
            v = parse_scalar(val, ln)
        out[key] = v
    if idx < len(toks) and toks[idx][0] > indent:
        raise YamlError(toks[idx][2], "indentacao inesperada")
    return out, idx


def parse_yaml(text):
    toks = _tokens(text)
    if not toks:
        return {}
    val, idx = _parse_block(toks, 0, toks[0][0])
    if idx < len(toks):
        raise YamlError(toks[idx][2], "conteudo apos o fim do documento / indentacao inconsistente")
    return val


class FM:
    """Resultado do parse do frontmatter de uma nota."""
    __slots__ = ('present', 'data', 'raw', 'errors', 'body', 'fm_lines')

    def __init__(self):
        self.present = False
        self.data = {}
        self.raw = ''
        self.errors = []
        self.body = ''
        self.fm_lines = 0


def split_frontmatter(text):
    """Devolve (raw_fm | None, body, n_linhas_fm_incluindo_delimitadores)."""
    if text.startswith('\ufeff'):
        text = text[1:]
    if not (text.startswith('---\n') or text.startswith('---\r\n')):
        return None, text, 0
    lines = text.split('\n')
    for i in range(1, len(lines)):
        if lines[i].rstrip('\r') == '---':
            raw = '\n'.join(lines[1:i])
            body = '\n'.join(lines[i + 1:])
            return raw, body, i + 1
    return None, text, 0


def parse_note(text):
    r = FM()
    raw, body, n = split_frontmatter(text)
    r.body = body
    if raw is None:
        if text.lstrip('\ufeff').startswith('---'):
            r.errors.append((1, "frontmatter nao fechado (falta '---' final)"))
        return r
    r.present = True
    r.raw = raw
    r.fm_lines = n
    try:
        d = parse_yaml(raw)
        if d is None or d == '':
            d = {}
        if not isinstance(d, dict):
            r.errors.append((2, "frontmatter deve ser um mapa chave: valor"))
            d = {}
        r.data = d
        for k, v in d.items():
            if isinstance(v, dict) or (isinstance(v, list) and any(isinstance(x, (dict, list)) for x in v)):
                r.errors.append((2, "campo '%s' com estrutura aninhada nao permitida no frontmatter" % k))
    except YamlError as e:
        r.errors.append((e.line + 1, e.msg))
    return r
