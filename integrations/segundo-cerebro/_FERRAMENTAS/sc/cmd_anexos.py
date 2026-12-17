"""anexos: referenciados inexistentes, nao referenciados, hash duplicado."""
import os
import posixpath
import re
from urllib.parse import unquote

from common import ATTACH_EXT, Result, norm_name, sha256_file


def run(v, args):
    r = Result('anexos')
    v.index()
    atts = [f for f in v.files if f.ext in ATTACH_EXT and not f.rel.startswith('_QUALIDADE/evidencias/')]
    referenced = set()
    for n in v.notes.values():
        if n.scope in ('ignorada', 'gerada') or n.rel.startswith('_QUALIDADE/evidencias/'):
            continue
        strict = n.scope in ('ficha', 'fonte')
        lvl = r.erro if strict else r.aviso
        for inner, embed, ln in n.links:
            t = v.link_target(inner)
            if not t:
                continue
            ext = os.path.splitext(t)[1].lower()
            if ext in ATTACH_EXT:
                c = v.resolve(t)
                if not c:
                    lvl('ANX', n.rel, 'anexo referenciado inexistente: [[%s]]' % inner, ln)
                else:
                    referenced.update(c)
        for target, embed, ln in n.mdlinks:
            t = target.split(' "')[0].strip().strip('<>')
            if re.match(r'^[a-zA-Z][a-zA-Z0-9+.-]*:', t) or t.startswith('#') or t.startswith('//'):
                continue
            t = unquote(t.split('#', 1)[0])
            if not t:
                continue
            cands = [posixpath.normpath(posixpath.join(posixpath.dirname(n.rel), t)), posixpath.normpath(t)]
            found = None
            for c in cands:
                k = v.by_rel.get(norm_name(c))
                if k:
                    found = k
                    break
            if found:
                referenced.add(found)
            elif os.path.splitext(t)[1].lower() in ATTACH_EXT or embed:
                lvl('ANX', n.rel, 'anexo referenciado inexistente: (%s)' % target, ln)
    hashes = {}
    names = {}
    for f in atts:
        if f.rel not in referenced:
            r.aviso('ANX', f.rel, 'anexo nao referenciado por nenhuma nota')
        if f.top != '_ANEXOS':
            r.aviso('ANX', f.rel, 'anexo fora de _ANEXOS')
        try:
            hashes.setdefault(sha256_file(f.abs), []).append(f.rel)
        except OSError as e:
            r.erro('ANX', f.rel, 'nao consegui ler: %s' % e)
        names.setdefault(norm_name(f.name), []).append(f.rel)
    for h, rels in hashes.items():
        if len(rels) > 1:
            r.aviso('ANX', rels[0], 'conteudo identico (hash) em %d anexos: %s' % (len(rels), '; '.join(sorted(rels))))
    for k, rels in names.items():
        if len(rels) > 1:
            r.aviso('ANX', rels[0], 'mesmo nome de anexo em %d pastas (embeds ficam ambiguos): %s' % (len(rels), '; '.join(sorted(rels))))
    r.data.update({'anexos': len(atts), 'referenciados': len(referenced & {f.rel for f in atts})})
    return r
