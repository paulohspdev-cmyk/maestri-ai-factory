"""reparar: propoe correcoes (dry-run por padrao). Com --apply: renomeia arquivo (R03) e ajusta metadados. Jamais remove."""
import json
import os
import re
import time

import common
import newid
from common import FORBIDDEN_NAME, HOME_NAME, Result, nfc, today, write_atomic

DEFAULTS = {'aliases': '[]', 'tags': '[]', 'relacionados': '[]', 'fontes': '[]', 'revisado': '', 'revisor': '',
            'validacao': 'rascunho', 'confidencialidade': 'interno', 'ciclo_vida': 'desconhecido', 'template_versao': '1'}


def _fm_split(text):
    """Devolve (eol, linhas_fm, indice_fim_fm) em linhas SEM terminador; None se nao ha frontmatter."""
    eol = '\r\n' if '\r\n' in text else '\n'
    lines = text.replace('\r\n', '\n').split('\n')
    if not lines or lines[0] != '---':
        return None
    for i in range(1, len(lines)):
        if lines[i] == '---':
            return eol, lines, i
    return None


def _key_idx(lines, end, key):
    for i in range(1, end):
        if re.match(r'^%s\s*:' % re.escape(key), lines[i]):
            return i
    return None


def plan_note(v, n, r):
    """Retorna lista de acoes [(tipo, descricao, func(lines,end)->None)] e eventual rename."""
    acts = []
    if n.text_error or not n.fm or not n.fm.present or n.fm.errors:
        return acts, None
    d = n.d
    rel = n.rel
    parts = rel.split('/')
    cbc = v.cat_by_code
    # categoria/subcategoria derivadas da pasta
    exp_cat = exp_sub = None
    if n.scope == 'ficha' and rel != HOME_NAME and parts[0] in v.cat_folders:
        c = v.cat_folders[parts[0]]
        exp_cat = c['codigo']
        if len(parts) == 2:
            exp_sub = '00'
        elif len(parts) == 3:
            exp_sub = parts[1].split('_', 1)[0] if parts[1] in c['sub'] else None
    for k, exp in (('categoria', exp_cat), ('subcategoria', exp_sub)):
        if exp is None:
            continue
        cur = d.get(k)
        if k not in d:
            acts.append(('meta', 'adicionar %s: "%s" (derivado da pasta)' % (k, exp), ('set', k, '"%s"' % exp)))
        elif isinstance(cur, str) and cur != exp:
            acts.append(('meta', '%s: %r -> "%s" (pasta manda, R07)' % (k, cur, exp), ('set', k, '"%s"' % exp)))
        elif isinstance(cur, str) and cur == exp and type(cur).__name__ != 'QStr':
            acts.append(('meta', '%s: colocar entre aspas ("%s")' % (k, exp), ('set', k, '"%s"' % exp)))
    # titulo
    tit = d.get('titulo')
    if isinstance(tit, str) and tit == '' or 'titulo' not in d:
        if not any(c in FORBIDDEN_NAME for c in n.name):
            acts.append(('meta', 'titulo vazio/ausente -> "%s"' % n.name, ('set', 'titulo', '"%s"' % n.name)))
    # campos obrigatorios ausentes
    for k, val in DEFAULTS.items():
        if k not in d:
            acts.append(('meta', 'adicionar campo ausente %s: %s' % (k, val or '(vazio)'), ('add', k, val)))
    for k in ('aliases', 'tags', 'relacionados', 'fontes'):
        pass
    if 'criado' not in d:
        dt = time.strftime('%Y-%m-%d', time.localtime(n.mtime)) if n.mtime else today()
        acts.append(('meta', 'adicionar criado: %s (data de modificacao do arquivo)' % dt, ('add', 'criado', dt)))
    if 'id' not in d or d.get('id') == '':
        if n.tipo in v.schema['tipos']:
            acts.append(('id', 'gerar id novo para tipo %s' % n.tipo, ('id',)))
    if 'tipo' not in d:
        r.aviso('REP', rel, 'tipo ausente: correcao manual (nao inferido)')
    # rename R03
    ren = None
    if isinstance(tit, str) and tit and nfc(tit) != nfc(n.name) and rel != HOME_NAME and not any(c in FORBIDDEN_NAME for c in tit):
        ren = tit
    return acts, ren


def run(v, args):
    r = Result('reparar')
    v.index()
    inbound = {}
    for n in v.notes.values():
        for inner, e, l in n.links:
            t = v.link_target(inner)
            for c in v.resolve(t):
                inbound.setdefault(c, set()).add(n.rel)
    n_acts = n_ren = 0
    journal = []
    for n in sorted(v.iter_notes(('ficha', 'fonte')), key=lambda x: x.rel):
        acts, ren = plan_note(v, n, r)
        if acts:
            n_acts += len(acts)
            for kind, desc, _ in acts:
                r.info('REP', n.rel, ('aplicar: ' if args.apply else 'propor: ') + desc)
        if ren:
            new_rel = '/'.join(n.rel.split('/')[:-1] + [ren + '.md'])
            from common import norm_name
            if norm_name(ren) in v.by_mdname and norm_name(ren) != norm_name(n.name):
                r.aviso('REP', n.rel, 'renomear para "%s": destino ja existe (manual)' % ren)
                ren = None
            elif inbound.get(n.rel, set()) - {n.rel}:
                r.aviso('REP', n.rel, 'renomear para "%s": ha %d nota(s) com link para o nome atual (manual, para nao quebrar links)' % (
                    ren, len(inbound[n.rel] - {n.rel})))
                ren = None
            else:
                n_ren += 1
                r.info('REP', n.rel, ('renomear -> ' if args.apply else 'propor renomear -> ') + new_rel)
        if args.apply and (acts or ren):
            _apply(v, n, acts, ren, r, journal)
    r.data.update({'acoes_metadados': n_acts, 'renomeacoes': n_ren, 'aplicado': bool(args.apply)})
    if not args.apply and (n_acts or n_ren):
        r.info('REP', '', 'dry-run: nada foi alterado. Use --apply para executar.')
    if args.apply and journal:
        jdir = args.saida or os.path.join(v.root, '_QUALIDADE', 'relatorios')
        os.makedirs(jdir, exist_ok=True)
        jp = os.path.join(jdir, 'reparo-%s.json' % time.strftime('%Y%m%d-%H%M%S'))
        with open(jp, 'w', encoding='utf-8') as f:
            json.dump(journal, f, ensure_ascii=False, indent=1)
        r.info('REP', jp, 'diario de reparo gravado')
    return r


def _apply(v, n, acts, ren, r, journal):
    with open(n.abs, 'rb') as f:
        before = f.read()
    text = before.decode('utf-8-sig')
    sp = _fm_split(text)
    if sp is None:
        return
    eol, lines, end = sp
    bom = before.startswith(b'\xef\xbb\xbf')
    for kind, desc, spec in acts:
        if spec[0] == 'id':
            val = newid.reserve(v, n.tipo)[0]
            op = ('set', 'id', val)
        else:
            op = spec
        key = op[1]
        val = op[2]
        i = _key_idx(lines, end, key)
        if op[0] == 'set' or i is not None:
            if i is None:
                lines.insert(end, '%s: %s' % (key, val))
                end += 1
            else:
                lines[i] = '%s: %s' % (key, val)
        else:
            lines.insert(end, ('%s: %s' % (key, val)).rstrip() if val else '%s: ' % key)
            end += 1
    out = eol.join(lines)
    data = (b'\xef\xbb\xbf' if bom else b'') + out.encode('utf-8')
    if acts and data != before:
        write_atomic(n.abs, data)
    entry = {'arquivo': n.rel, 'sha256_antes': common.hashlib.sha256(before).hexdigest(),
             'sha256_depois': common.hashlib.sha256(data).hexdigest(), 'acoes': [a[1] for a in acts]}
    if ren:
        newp = os.path.join(os.path.dirname(n.abs), ren + '.md')
        if os.path.exists(newp):
            r.aviso('REP', n.rel, 'destino do rename apareceu; nada renomeado')
        else:
            os.rename(n.abs, newp)
            entry['renomeado_para'] = os.path.relpath(newp, v.root).replace('\\', '/')
    journal.append(entry)
