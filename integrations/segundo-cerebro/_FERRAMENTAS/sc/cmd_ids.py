"""ids: R01 unicidade de id no vault; id reservado da Home."""
from common import HOME_ID, HOME_NAME, Result


def run(v, args):
    r = Result('ids')
    v.index()
    seen = {}
    for n in v.notes.values():
        if n.scope in ('ignorada', 'gerada') or not n.id:
            continue
        seen.setdefault(n.id, []).append(n.rel)
    dups = 0
    for i, rels in sorted(seen.items()):
        if len(rels) > 1:
            dups += 1
            r.erro('R01', rels[0], 'id duplicado %s em %d notas: %s' % (i, len(rels), '; '.join(rels)))
    for rel in seen.get(HOME_ID, []):
        if rel != HOME_NAME:
            r.erro('R01', rel, 'id reservado da Home (%s) usado fora de %s' % (HOME_ID, HOME_NAME))
    r.data.update({'ids': len(seen), 'duplicados': dups})
    return r
