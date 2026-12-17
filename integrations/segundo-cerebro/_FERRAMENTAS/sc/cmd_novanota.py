"""nova-nota TIPO "Titulo" --cat NN --sub SS [--apply]: cria a nota a partir do template, com id novo."""
import os
import re

import common
import newid
from common import FORBIDDEN_NAME, Result, norm_name, nfc, today


def find_template(v, tipo):
    tdir = os.path.join(v.root, '_TEMPLATES')
    if not os.path.isdir(tdir):
        return None
    for fn in sorted(os.listdir(tdir)):
        if not fn.endswith('.md'):
            continue
        p = os.path.join(tdir, fn)
        with open(p, encoding='utf-8-sig') as f:
            t = f.read()
        import fm
        d = fm.parse_note(t).data
        if d.get('tipo') == tipo and 'decisao_id' not in d:
            return p, t
    return None


def _set_line(lines, key, value):
    pat = re.compile(r'^%s:' % re.escape(key))
    for i, l in enumerate(lines):
        if pat.match(l):
            lines[i] = '%s: %s' % (key, value)
            return True
    return False


def run(v, args):
    r = Result('nova-nota')
    v.index()
    tipo, titulo = args.tipo, args.titulo.strip()
    if tipo not in v.schema['tipos']:
        r.erro('USO', '', 'tipo desconhecido: %s' % tipo)
        return r
    bad = [c for c in titulo if c in FORBIDDEN_NAME]
    if not titulo or bad:
        r.erro('R03', '', 'titulo invalido (vazio ou com caracteres proibidos %s)' % ''.join(sorted(set(bad))))
        return r
    if titulo != nfc(titulo):
        titulo = nfc(titulo)
    if titulo.endswith('.') or titulo.endswith(' ') or titulo.upper().split('.')[0] in (
            'CON', 'PRN', 'AUX', 'NUL', 'COM1', 'COM2', 'LPT1', 'LPT2'):
        r.erro('R03', '', 'titulo incompativel com nome de arquivo do Windows')
        return r
    if tipo == 'fonte':
        dest_dir = os.path.join(v.root, '_FONTES')
        cat = args.cat or ''
        sub = args.sub or ''
        if cat and cat not in v.cat_by_code:
            r.erro('R07', '', 'categoria inexistente: %s' % cat)
            return r
        if not cat:
            cat, sub = '25', '01'
        if not sub:
            sub = '00'
    else:
        cat, sub = args.cat, args.sub or '00'
        if not cat or cat not in v.cat_by_code:
            r.erro('R07', '', 'categoria inexistente na taxonomia: %r' % cat)
            return r
        c = v.cat_by_code[cat]
        subs = v.sub_codes(c)
        if sub != '00' and sub not in subs:
            r.erro('R07', '', 'subcategoria %r inexistente na categoria %s' % (sub, cat))
            return r
        dest_dir = os.path.join(v.root, c['pasta'], subs[sub]) if sub != '00' else os.path.join(v.root, c['pasta'])
    if tipo == 'fonte' and sub != '00' and cat in v.cat_by_code:
        if sub not in v.sub_codes(v.cat_by_code[cat]):
            sub = '00'
    key = norm_name(titulo)
    if key in v.by_mdname:
        r.erro('R02', v.by_mdname[key][0], 'ja existe nota com esse nome: %s' % v.by_mdname[key][0])
        return r
    tpl = find_template(v, tipo)
    if not tpl:
        r.erro('TPL', '_TEMPLATES', 'template do tipo %s nao encontrado' % tipo)
        return r
    dest = os.path.join(dest_dir, titulo + '.md')
    rel = os.path.relpath(dest, v.root).replace('\\', '/')
    r.data.update({'destino': rel, 'tipo': tipo, 'aplicado': False})
    if not args.apply:
        r.info('DRY', rel, 'dry-run: criaria %s (use --apply para gravar)' % rel)
        return r
    new_id = newid.reserve(v, tipo)[0]
    text = tpl[1].replace('\r\n', '\n')
    raw, body, n = (None, None, 0)
    parts = text.split('\n')
    end = None
    for i in range(1, len(parts)):
        if parts[i] == '---':
            end = i
            break
    head = parts[1:end]
    _set_line(head, 'id', new_id)
    _set_line(head, 'titulo', '"%s"' % titulo)
    _set_line(head, 'categoria', '"%s"' % cat)
    _set_line(head, 'subcategoria', '"%s"' % sub)
    _set_line(head, 'criado', today())
    rest = '\n'.join(parts[end + 1:]).replace('{{title}}', titulo).replace('{{date}}', today())
    content = '---\n' + '\n'.join(head) + '\n---\n' + rest
    os.makedirs(dest_dir, exist_ok=True)
    try:
        with open(dest, 'x', encoding='utf-8', newline='\n') as f:
            f.write(content)
    except FileExistsError:
        r.erro('R02', rel, 'arquivo ja existe (nada sobrescrito)')
        return r
    r.data.update({'aplicado': True, 'id': new_id})
    r.info('NOVA', rel, 'nota criada: %s (id %s)' % (rel, new_id))
    return r
