"""estrutura: pastas do vault vs taxonomia.json (2 niveis) + areas administrativas + Home."""
import os

from common import HOME_NAME, Result


def run(v, args):
    r = Result('estrutura')
    root = v.root
    try:
        top_dirs = {e.name for e in os.scandir(root) if e.is_dir(follow_symlinks=False)}
    except OSError as e:
        r.erro('EST', '', 'nao consigo listar o vault: %s' % e)
        return r
    known = set()
    for c in v.tax['categorias']:
        known.add(c['pasta'])
        p = os.path.join(root, c['pasta'])
        if not os.path.isdir(p):
            r.erro('EST', c['pasta'], 'pasta de categoria ausente')
            continue
        want = set(c['sub'])
        have = {e.name for e in os.scandir(p) if e.is_dir(follow_symlinks=False) and not e.name.startswith('.')}
        for s in sorted(want - have):
            r.erro('EST', '%s/%s' % (c['pasta'], s), 'subcategoria ausente')
        for s in sorted(have - want):
            r.erro('R07', '%s/%s' % (c['pasta'], s), 'subpasta fora da taxonomia')
        for s in sorted(have & want):
            sp = os.path.join(p, s)
            for e in os.scandir(sp):
                if e.is_dir(follow_symlinks=False) and not e.name.startswith('.'):
                    r.erro('R07', '%s/%s/%s' % (c['pasta'], s, e.name), 'terceiro nivel de pastas nao permitido (max 2 niveis)')
    for a in v.tax['administrativas']:
        known.add(a['pasta'])
        if not os.path.isdir(os.path.join(root, a['pasta'])):
            r.erro('EST', a['pasta'], 'pasta administrativa ausente')
    for d in sorted(top_dirs):
        if d.startswith('.') or d in known:
            continue
        r.aviso('EST', d, 'pasta na raiz fora da taxonomia e das areas administrativas')
    if not os.path.isfile(os.path.join(root, HOME_NAME)):
        r.erro('EST', HOME_NAME, 'Home ausente na raiz')
    r.data['categorias'] = len(v.tax['categorias'])
    r.data['subcategorias'] = sum(len(c['sub']) for c in v.tax['categorias'])
    return r
