"""links: R08 (quebrados/ambiguos), relacoes invalidas, R06 (evidencia), R09 (orfas), fontes inexistentes."""
from common import FNT_RE, Result


def run(v, args):
    r = Result('links')
    v.index()
    inbound = {}
    fonte_ids = {n.id: n.rel for n in v.notes.values() if n.tipo == 'fonte' and n.id}
    nq = na = nb = 0
    for n in v.notes.values():
        if n.scope in ('ignorada', 'gerada'):
            continue
        strict = n.scope in ('ficha', 'fonte')
        for inner, embed, ln in n.links:
            t = v.link_target(inner)
            if not t:
                continue  # [[#Secao]] / [[]]: link interno
            c = v.resolve(t)
            if not c:
                nb += 1
                (r.erro if strict else r.aviso)('R08', n.rel, 'link quebrado: [[%s]]' % inner, ln)
            elif len(c) > 1:
                na += 1
                (r.erro if strict else r.aviso)('R08', n.rel, 'link ambiguo [[%s]] -> %s' % (inner, '; '.join(sorted(c))), ln)
            else:
                if c[0] != n.rel:
                    inbound.setdefault(c[0], set()).add(n.rel)
    # relacoes / R06 / fontes
    for n in v.iter_notes(('ficha', 'fonte')):
        d = n.d
        rels = d.get('relacionados') if isinstance(d.get('relacionados'), list) else []
        ev = False
        for x in rels:
            if not (isinstance(x, str) and x.startswith('[[') and x.endswith(']]')):
                continue
            t = v.link_target(x[2:-2])
            c = v.resolve(t)
            if len(c) == 1:
                if c[0] == n.rel:
                    r.aviso('R08', n.rel, 'relacionados aponta para a propria nota: %s' % x)
                tn = v.notes.get(c[0])
                if tn and tn.tipo in ('laboratorio', 'experiencia_campo'):
                    ev = True
            elif not c:
                r.erro('R08', n.rel, 'relacionados com link quebrado: %s' % x)
            else:
                r.erro('R08', n.rel, 'relacionados com link ambiguo: %s' % x)
        fab = d.get('fabricante')
        if isinstance(fab, str) and fab.startswith('[[') and fab.endswith(']]'):
            c = v.resolve(v.link_target(fab[2:-2]))
            if len(c) != 1:
                r.erro('R08', n.rel, 'fabricante nao resolve para exatamente um arquivo: %s' % fab)
            else:
                tn = v.notes.get(c[0])
                if tn and tn.tipo and tn.tipo != 'fabricante':
                    r.aviso('R08', n.rel, 'fabricante aponta para nota de tipo %s' % tn.tipo)
        if d.get('validacao') in ('testado_laboratorio', 'validado_campo') and not ev:
            r.erro('R06', n.rel, 'validacao=%s exige relacionados com nota de evidencia (laboratorio/experiencia_campo)' % d.get('validacao'))
        fl = d.get('fontes') if isinstance(d.get('fontes'), list) else []
        for f in fl:
            if isinstance(f, str) and FNT_RE.match(f) and f not in fonte_ids:
                r.erro('R05', n.rel, 'fonte %s nao existe no vault (nenhuma nota tipo fonte com esse id)' % f)
    # R09 orfas
    orf = 0
    for n in v.iter_notes(('ficha',)):
        if n.tipo in ('moc', 'fonte') or not n.fm or not n.fm.present:
            continue
        rels = n.d.get('relacionados')
        if n.rel not in inbound and not (isinstance(rels, list) and rels):
            orf += 1
            r.aviso('R09', n.rel, 'nota orfa (sem link de entrada e sem relacionados)')
    r.data.update({'quebrados': nb, 'ambiguos': na, 'orfas': orf})
    return r
