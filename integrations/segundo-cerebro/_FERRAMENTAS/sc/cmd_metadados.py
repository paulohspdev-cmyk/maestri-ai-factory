"""metadados: regras R01-R05, R07 (e R03/R04) por ficha. R06/R08/R09 estao em `links`."""
import datetime
import os

from common import (DATE_RE, FNT_RE, FORBIDDEN_NAME, HOME_NAME, ID_RE, TAG_RE, Result, nfc)

OPTIONAL = {'fabricante', 'familia', 'modelo', 'revisao_hardware', 'versao_firmware'}


def _valid_date(s):
    if not DATE_RE.match(s):
        return False
    try:
        datetime.date.fromisoformat(s)
        return True
    except ValueError:
        return False


def check_note(v, n, r):
    S = v.schema
    campos = S['campos']
    rel = n.rel
    if n.text_error:
        r.erro('R04', rel, n.text_error)
        return
    if n.bom:
        r.aviso('R04', rel, 'arquivo com BOM (esperado UTF-8 sem BOM)')
    if n.crlf:
        r.aviso('R04', rel, 'fim de linha CRLF (esperado LF)')
    fm = n.fm
    if not fm.present:
        for ln, msg in fm.errors:
            r.erro('R04', rel, msg, ln)
        r.erro('R04', rel, 'sem frontmatter de ficha')
        return
    for ln, msg in fm.errors:
        r.erro('R04', rel, 'frontmatter invalido: ' + msg, ln)
    d = fm.data
    # R04 presenca
    for k, spec in campos.items():
        if spec['obrigatorio'] and k not in d:
            r.erro('R04', rel, "campo obrigatorio ausente: %s" % k)
    for k in d:
        if k not in campos:
            r.aviso('R04', rel, "campo fora do esquema: %s" % k)
    # tipos de dado
    for k in ('aliases', 'tags', 'relacionados', 'fontes'):
        if k in d and not isinstance(d[k], list):
            r.erro('R04', rel, "campo %s deve ser lista" % k)
    for k in ('id', 'titulo', 'tipo', 'categoria', 'subcategoria', 'criado', 'revisado', 'validacao', 'revisor',
              'confidencialidade', 'ciclo_vida', 'template_versao', 'fabricante', 'familia', 'modelo',
              'revisao_hardware', 'versao_firmware'):
        if k in d and not isinstance(d[k], str):
            r.erro('R04', rel, "campo %s deve ser texto simples" % k)
    g = lambda k: d.get(k, '') if isinstance(d.get(k, ''), str) else ''
    # R01
    tipo = g('tipo')
    tipos = S['tipos']
    if 'id' in d:
        i = g('id')
        if not i:
            r.erro('R01', rel, 'id vazio')
        elif not ID_RE.match(i):
            r.erro('R01', rel, 'id com formato invalido (esperado SC-AAA-XXXXXXXX Crockford base32)')
        elif tipo in tipos and i[3:6] != tipos[tipo]:
            r.erro('R01', rel, 'prefixo do id (%s) incoerente com tipo %s (esperado %s)' % (i[3:6], tipo, tipos[tipo]))
    # enums (R04)
    if 'tipo' in d and tipo not in tipos:
        r.erro('R04', rel, 'tipo invalido: %r' % tipo)
    for k, ek in (('validacao', 'validacao'), ('ciclo_vida', 'ciclo_vida'), ('confidencialidade', 'confidencialidade')):
        if k in d and g(k) not in S[ek]:
            r.erro('R04', rel, '%s invalido: %r (validos: %s)' % (k, g(k), ', '.join(S[ek])))
    # datas
    if 'criado' in d:
        if not g('criado'):
            r.erro('R04', rel, 'criado vazio')
        elif not _valid_date(g('criado')):
            r.erro('R04', rel, 'criado com data invalida: %r' % g('criado'))
    if g('revisado') and not _valid_date(g('revisado')):
        r.erro('R04', rel, 'revisado com data invalida: %r' % g('revisado'))
    tv = g('template_versao')
    if 'template_versao' in d and not (tv.isdigit() and int(tv) >= 1):
        r.erro('R04', rel, 'template_versao deve ser inteiro >= 1')
    # tags/fontes/relacionados
    if isinstance(d.get('tags'), list):
        for t in d['tags']:
            if not isinstance(t, str) or not TAG_RE.match(t):
                r.erro('R04', rel, 'tag invalida (minusculas, sem acento, a-z0-9/_-): %r' % (t,))
    if isinstance(d.get('fontes'), list):
        for f in d['fontes']:
            if not isinstance(f, str) or not FNT_RE.match(f):
                r.erro('R05', rel, 'item de fontes nao e um id SC-FNT-*: %r' % (f,))
    if isinstance(d.get('relacionados'), list):
        for x in d['relacionados']:
            if not (isinstance(x, str) and x.startswith('[[') and x.endswith(']]') and len(x) > 4):
                r.erro('R04', rel, 'item de relacionados nao e wikilink [[Nota]]: %r' % (x,))
    fab = g('fabricante')
    if fab and not (fab.startswith('[[') and fab.endswith(']]')):
        r.erro('R04', rel, 'fabricante deve ser wikilink [[Nome]] ou vazio')
    # R05
    val = g('validacao')
    if val in S['validacao'] and val != 'rascunho':
        fontes = d.get('fontes') if isinstance(d.get('fontes'), list) else []
        if not fontes:
            r.erro('R05', rel, 'validacao=%s exige fontes nao vazias' % val)
        if not g('revisor'):
            r.erro('R05', rel, 'validacao=%s exige revisor' % val)
        if not g('revisado'):
            r.erro('R05', rel, 'validacao=%s exige data revisado' % val)
    # R03
    stem = nfc(n.name)
    tit = nfc(g('titulo'))
    if not tit:
        r.erro('R03', rel, 'titulo vazio')
    elif tit != stem:
        r.erro('R03', rel, 'nome do arquivo (%s) difere do titulo (%s)' % (stem, tit))
    bad = sorted(set(c for c in stem if c in FORBIDDEN_NAME))
    if bad:
        r.erro('R03', rel, 'nome de arquivo com caracteres proibidos: %s' % ' '.join(bad))
    # R07
    cat, sub = g('categoria'), g('subcategoria')
    cbc = v.cat_by_code
    for k in ('categoria', 'subcategoria'):
        if k in d and isinstance(d[k], str) and d[k] != '' and type(d[k]).__name__ != 'QStr':
            r.aviso('R04', rel, '%s deve estar entre aspas ("%s")' % (k, d[k]))
    if cat not in cbc:
        r.erro('R07', rel, 'categoria inexistente na taxonomia: %r' % cat)
        return
    subs = v.sub_codes(cbc[cat])
    if sub != '00' and sub not in subs:
        r.erro('R07', rel, 'subcategoria %r inexistente na categoria %s' % (sub, cat))
        return
    if n.scope == 'fonte' or rel == HOME_NAME:
        if n.scope == 'fonte' and tipo != 'fonte':
            r.erro('R07', rel, 'nota em _FONTES deve ter tipo fonte')
        return
    parts = rel.split('/')
    exp_top = cbc[cat]['pasta']
    if parts[0] != exp_top:
        r.erro('R07', rel, 'categoria %s exige pasta %s (nota esta em %s)' % (cat, exp_top, parts[0]))
        return
    if sub == '00':
        if len(parts) != 2:
            r.erro('R07', rel, 'subcategoria 00 exige a nota diretamente em %s' % exp_top)
    else:
        if len(parts) != 3 or parts[1] != subs[sub]:
            r.erro('R07', rel, 'subcategoria %s exige pasta %s/%s' % (sub, exp_top, subs[sub]))


def run(v, args):
    r = Result('metadados')
    v.index()
    n_checked = 0
    for n in v.iter_notes(('ficha', 'fonte')):
        n_checked += 1
        check_note(v, n, r)
    r.data['notas_verificadas'] = n_checked
    return r
