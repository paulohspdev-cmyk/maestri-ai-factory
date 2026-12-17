"""consistencia: MOCs (categoria/subcategoria), templates (frontmatter completo, sem fabricantes) e Bases (.base)."""
import os
import re

import fm as fmmod
from common import HOME_NAME, Result, norm_name

FORBIDDEN_TERMS = [
    'mikrotik', 'routeros', 'winbox', 'eq-mikrotik', 'siemens', 'schneider', 'rockwell', 'allen-bradley', 'omron',
    'mitsubishi', 'cisco', 'huawei', 'moxa', 'phoenix contact', 'beckhoff', 'yokogawa', 'honeywell', 'emerson',
    'fortinet', 'ubiquiti', 'tp-link', 'd-link', 'hikvision', 'dahua', 'intelbras', 'schweitzer', 'sel-751',
    'altus', 'weg', 'danfoss', 'eaton', 'delta electronics', 'teltonika', 'cummins', 'deep sea',
]
FORBIDDEN_RE = re.compile(r'(?i)(?<![\w-])(%s)(?![\w-])' % '|'.join(re.escape(t) for t in FORBIDDEN_TERMS))
MODEL_RE = re.compile(r'\b(RB\d{3,4}\w*|EQ-[A-Z]+-[A-Z0-9]+|SC-(?!AAA-X{8})[A-Z]{3}-[0-9A-HJKMNP-TV-Z]{8})\b')
TEMPLATE_AVISO = 'Não preencher valores críticos sem fonte oficial'
ADR_KEYS = ['decisao_id', 'titulo', 'data', 'estado', 'responsaveis', 'escopo', 'confidencialidade', 'template_versao']
FILE_PROPS = {'name', 'ext', 'path', 'folder', 'ctime', 'mtime', 'size', 'tags', 'links', 'backlinks', 'embeds',
              'basename', 'hasProperty', 'hasTag', 'hasLink', 'inFolder', 'asLink', 'properties'}
KEYWORDS = {'true', 'false', 'and', 'or', 'not', 'null'}
VIEW_TYPES = {'table', 'cards', 'list', 'map'}


def check_mocs(v, r):
    cbc = v.cat_by_code
    n_moc = 0
    home = v.notes.get(HOME_NAME)
    if not home:
        r.erro('MOC', HOME_NAME, 'Home ausente')
    elif home.tipo != 'moc':
        r.erro('MOC', HOME_NAME, 'Home deve ser tipo moc')
    home_links = set()
    if home:
        home_links = {norm_name(v.link_target(i)) for i, e, l in home.links}
    for c in v.tax['categorias']:
        cod, pasta = c['codigo'], c['pasta']
        cat_mocs = [n for n in v.notes.values() if n.top == pasta and n.rel.count('/') == 1 and n.name.startswith('MOC %s ' % cod)]
        if len(cat_mocs) != 1:
            r.erro('MOC', pasta, 'esperado exatamente 1 "MOC %s ..." na pasta (achei %d)' % (cod, len(cat_mocs)))
            continue
        cm = cat_mocs[0]
        n_moc += 1
        _check_moc_fm(cm, cod, '00', r)
        if norm_name(cm.name) not in home_links:
            r.aviso('MOC', HOME_NAME, 'Home nao liga para %s' % cm.name)
        cm_links = {norm_name(v.link_target(i)) for i, e, l in cm.links}
        for s in c['sub']:
            ss = s.split('_', 1)[0]
            sp = '%s/%s' % (pasta, s)
            sm = [n for n in v.notes.values() if n.rel.startswith(sp + '/') and n.rel.count('/') == 2 and n.name.startswith('MOC %s.%s ' % (cod, ss))]
            if len(sm) != 1:
                r.erro('MOC', sp, 'esperado exatamente 1 "MOC %s.%s ..." (achei %d)' % (cod, ss, len(sm)))
                continue
            n_moc += 1
            _check_moc_fm(sm[0], cod, ss, r)
            if norm_name(sm[0].name) not in cm_links:
                r.erro('MOC', cm.rel, 'MOC da categoria nao liga para %s' % sm[0].name)
            if norm_name(cm.name) not in {norm_name(v.link_target(i)) for i, e, l in sm[0].links}:
                r.aviso('MOC', sm[0].rel, 'MOC da subcategoria nao liga de volta para %s' % cm.name)
    expected = len(v.tax['categorias']) + sum(len(c['sub']) for c in v.tax['categorias'])
    extra = [n.rel for n in v.notes.values() if n.tipo == 'moc' and n.scope == 'ficha' and n.rel != HOME_NAME]
    r.data['mocs'] = {'esperados_cat_sub': expected, 'verificados': n_moc, 'tipo_moc_total': len(extra) + (1 if home else 0)}
    r.info('MOC', '', 'MOCs: %d de categoria/subcategoria esperados, %d verificados; %d notas tipo moc (incl. Home)' % (
        expected, n_moc, len(extra) + (1 if home else 0)))


def _check_moc_fm(n, cod, ss, r):
    if n.tipo != 'moc':
        r.erro('MOC', n.rel, 'tipo deve ser moc')
    if n.get('categoria') != cod or n.get('subcategoria') != ss:
        r.erro('MOC', n.rel, 'categoria/subcategoria do frontmatter (%s/%s) diferem do esperado (%s/%s)' % (
            n.get('categoria'), n.get('subcategoria'), cod, ss))


def check_templates(v, r):
    S = v.schema
    tdir = os.path.join(v.root, '_TEMPLATES')
    if not os.path.isdir(tdir):
        r.erro('TPL', '_TEMPLATES', 'pasta ausente')
        return
    files = sorted(f for f in os.listdir(tdir) if f.endswith('.md'))
    by_tipo = {}
    n_ok = 0
    for fn in files:
        rel = '_TEMPLATES/' + fn
        with open(os.path.join(tdir, fn), encoding='utf-8-sig', newline='') as fh:
            text = fh.read()
        p = fmmod.parse_note(text)
        for ln, msg in p.errors:
            r.erro('TPL', rel, 'frontmatter invalido: ' + msg, ln)
        for m in FORBIDDEN_RE.finditer(text):
            r.erro('TPL', rel, 'identificador de fabricante/produto em template: %r' % m.group(0))
        for m in MODEL_RE.finditer(text):
            r.erro('TPL', rel, 'exemplo/modelo/id real em template: %r' % m.group(0))
        if not p.present:
            if fn.startswith('LEIA-ME'):
                continue
            r.erro('TPL', rel, 'template sem frontmatter')
            continue
        d = p.data
        if 'decisao_id' in d:  # Registro de Decisao (ADR) - esquema proprio
            for k in ADR_KEYS:
                if k not in d:
                    r.erro('TPL', rel, 'campo ausente no template ADR: %s' % k)
            n_ok += 1
            continue
        t = d.get('tipo', '')
        if t not in S['tipos']:
            r.erro('TPL', rel, 'tipo invalido no template: %r' % (t,))
            continue
        by_tipo.setdefault(t, []).append(rel)
        for k in S['campos']:
            if k not in d:
                r.erro('TPL', rel, 'campo do esquema ausente no template: %s' % k)
        for k in d:
            if k not in S['campos']:
                r.aviso('TPL', rel, 'campo fora do esquema: %s' % k)
        if d.get('id', '') != '':
            r.erro('TPL', rel, 'id do template deve ser vazio (gerado por nova-nota)')
        if d.get('template_versao') != '1':
            r.erro('TPL', rel, 'template_versao deve ser 1')
        if d.get('validacao') not in (None, 'rascunho'):
            r.erro('TPL', rel, 'validacao do template deve ser rascunho')
        if '{{title}}' not in text:
            r.aviso('TPL', rel, 'sem {{title}} no titulo')
        if TEMPLATE_AVISO not in text:
            r.erro('TPL', rel, 'falta o aviso final "%s"' % TEMPLATE_AVISO)
        n_ok += 1
    for t in S['tipos']:
        c = by_tipo.get(t, [])
        if len(c) != 1:
            r.erro('TPL', '_TEMPLATES', 'tipo %s: esperado 1 template, achei %d' % (t, len(c)))
    r.data['templates'] = {'arquivos_md': len(files), 'tipos_cobertos': len(by_tipo)}
    r.info('TPL', '', 'templates: %d arquivos .md em _TEMPLATES; %d tipos do esquema cobertos de %d' % (len(files), len(by_tipo), len(S['tipos'])))


def _expr_props(expr):
    s = re.sub(r'"(?:[^"\\]|\\.)*"|\'(?:[^\'\\]|\\.)*\'', '""', expr)
    out = []
    for m in re.finditer(r'(?<![\w.])([A-Za-z_][\w]*(?:\.[A-Za-z_]\w*)*)(\s*\()?', s):
        tok, call = m.group(1), m.group(2)
        if call and '.' not in tok:
            continue
        out.append((tok, bool(call)))
    return out


def _check_expr(expr, campos, where, r, rel):
    if not isinstance(expr, str):
        return
    for tok, call in _expr_props(expr):
        parts = tok.split('.')
        h = parts[0]
        if h in KEYWORDS:
            continue
        if h == 'file':
            if len(parts) > 1 and parts[1] not in FILE_PROPS:
                r.erro('BASE', rel, '%s: propriedade file.%s desconhecida' % (where, parts[1]))
        elif h in ('formula', 'note', 'this'):
            continue
        elif h not in campos:
            r.erro('BASE', rel, '%s: propriedade "%s" nao existe no esquema' % (where, h))


def _walk_filters(node, campos, where, r, rel):
    if isinstance(node, str):
        _check_expr(node, campos, where, r, rel)
    elif isinstance(node, list):
        for x in node:
            _walk_filters(x, campos, where, r, rel)
    elif isinstance(node, dict):
        for k, x in node.items():
            if k not in ('and', 'or', 'not'):
                r.erro('BASE', rel, '%s: operador de filtro desconhecido %r' % (where, k))
            _walk_filters(x, campos, where, r, rel)


def _prop_ref(name, campos, where, r, rel, formulas):
    if not isinstance(name, str):
        r.erro('BASE', rel, '%s: referencia de propriedade invalida' % where)
        return
    parts = name.split('.')
    if parts[0] == 'file':
        if len(parts) < 2 or parts[1] not in FILE_PROPS:
            r.erro('BASE', rel, '%s: propriedade %s desconhecida' % (where, name))
    elif parts[0] in ('formula', 'note'):
        if parts[0] == 'formula' and len(parts) > 1 and parts[1] not in formulas:
            r.erro('BASE', rel, '%s: formula %s nao definida' % (where, name))
    elif parts[0] not in campos:
        r.erro('BASE', rel, '%s: propriedade "%s" nao existe no esquema' % (where, name))


def check_bases(v, r, expected=None):
    campos = set(v.schema['campos'])
    bases = sorted((f for f in v.files if f.ext == '.base'), key=lambda f: f.rel)
    ok = 0
    for f in bases:
        rel = f.rel
        try:
            with open(f.abs, encoding='utf-8-sig') as fh:
                data = fmmod.parse_yaml(fh.read())
        except fmmod.YamlError as e:
            r.erro('BASE', rel, 'YAML invalido: %s' % e)
            continue
        except OSError as e:
            r.erro('BASE', rel, 'nao consegui ler: %s' % e)
            continue
        if not isinstance(data, dict):
            r.erro('BASE', rel, 'raiz da Base deve ser um mapa')
            continue
        nerr0 = r.n_erros
        for k in data:
            if k not in ('filters', 'formulas', 'properties', 'views', 'summaries'):
                r.aviso('BASE', rel, 'chave de topo desconhecida: %s' % k)
        formulas = data.get('formulas') if isinstance(data.get('formulas'), dict) else {}
        if 'filters' in data:
            _walk_filters(data['filters'], campos, 'filters', r, rel)
        for k, ex in formulas.items():
            _check_expr(ex, campos | set(), 'formulas.%s' % k, r, rel)
        views = data.get('views')
        if not isinstance(views, list) or not views:
            r.erro('BASE', rel, 'Base sem views')
            views = []
        names = set()
        for i, vw in enumerate(views):
            w = 'views[%d]' % i
            if not isinstance(vw, dict):
                r.erro('BASE', rel, '%s deve ser mapa' % w)
                continue
            if vw.get('type') not in VIEW_TYPES:
                r.erro('BASE', rel, '%s: type invalido %r' % (w, vw.get('type')))
            nm = vw.get('name')
            if not nm:
                r.erro('BASE', rel, '%s sem name' % w)
            elif nm in names:
                r.erro('BASE', rel, '%s: nome de view duplicado %r' % (w, nm))
            names.add(nm)
            if 'filters' in vw:
                _walk_filters(vw['filters'], campos, w + '.filters', r, rel)
            order = vw.get('order', [])
            if not isinstance(order, list):
                r.erro('BASE', rel, '%s.order deve ser lista' % w)
                order = []
            for o in order:
                _prop_ref(o, campos, w + '.order', r, rel, formulas)
            srt = vw.get('sort', [])
            if isinstance(srt, list):
                for s in srt:
                    if isinstance(s, dict):
                        _prop_ref(s.get('property'), campos, w + '.sort', r, rel, formulas)
                        if s.get('direction', 'ASC') not in ('ASC', 'DESC'):
                            r.erro('BASE', rel, '%s.sort: direction invalida' % w)
                    else:
                        r.erro('BASE', rel, '%s.sort: item deve ser mapa' % w)
        if r.n_erros == nerr0:
            ok += 1
    r.data['bases'] = {'arquivos': len(bases), 'validas': ok}
    r.info('BASE', '', 'Bases: %d arquivos .base, %d validos (YAML + propriedades)' % (len(bases), ok))


def run(v, args):
    r = Result('consistencia')
    v.index()
    check_mocs(v, r)
    check_templates(v, r)
    check_bases(v, r)
    return r
