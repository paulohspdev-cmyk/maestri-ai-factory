"""duplicados: R02 (nome unico em TODO .md), conteudo identico (hash) e quase-duplicatas de titulo."""
import re

from common import Result, norm_name


def _key_tokens(stem):
    s = re.sub(r'[^0-9a-z]+', ' ', norm_name(stem)).split()
    return ' '.join(sorted(s))


def run(v, args):
    r = Result('duplicados')
    v.index()
    by = {}
    for n in v.notes.values():
        if n.scope == 'gerada':
            continue
        by.setdefault(norm_name(n.name), []).append(n.rel)
    for k, rels in sorted(by.items()):
        if len(rels) > 1:
            r.erro('R02', rels[0], 'nome duplicado (case/acento-insensitivo) em %d arquivos: %s' % (len(rels), '; '.join(sorted(rels))))
    # near-dup: mesmos tokens (ordem/pontuacao/hifen) com nomes normalizados diferentes
    nd = {}
    for n in v.iter_notes(('ficha', 'fonte')):
        k = _key_tokens(n.name)
        nd.setdefault(k, []).append(n)
    for k, ns in nd.items():
        if len(ns) > 1 and len({norm_name(x.name) for x in ns}) > 1:
            r.aviso('DUP', ns[0].rel, 'titulos quase identicos (ordem/pontuacao): %s' % '; '.join(sorted(x.rel for x in ns)))
    # conteudo identico
    bh = {}
    for n in v.iter_notes(('ficha', 'fonte')):
        if n.body_hash and n.body_len >= 40 and n.tipo != 'moc':
            bh.setdefault(n.body_hash, []).append(n.rel)
    for h, rels in bh.items():
        if len(rels) > 1:
            r.aviso('DUP', rels[0], 'corpo identico em %d notas: %s' % (len(rels), '; '.join(sorted(rels))))
    return r
