"""saude: agrega todas as verificacoes -> relatorio .md + .json (contagens por tipo/validacao/ciclo_vida)."""
import json
import os
import time
from collections import Counter

import cmd_anexos, cmd_consistencia, cmd_duplicados, cmd_estrutura, cmd_ids, cmd_links, cmd_metadados, cmd_segredos
import common
from common import Result, today

STEPS = [('estrutura', cmd_estrutura), ('metadados', cmd_metadados), ('ids', cmd_ids), ('duplicados', cmd_duplicados),
         ('links', cmd_links), ('anexos', cmd_anexos), ('segredos', cmd_segredos), ('consistencia', cmd_consistencia)]


def run(v, args):
    r = Result('saude')
    timings = {}
    t0 = time.perf_counter()
    v.index()
    timings['indexacao'] = round(time.perf_counter() - t0, 3)
    sub = {}
    for name, mod in STEPS:
        t = time.perf_counter()
        rr = mod.run(v, args)
        timings[name] = round(time.perf_counter() - t, 3)
        sub[name] = rr
        r.findings.extend(rr.findings)
    if getattr(args, 'ferramentas', False):
        t = time.perf_counter()
        rr = Result('ferramentas')
        cmd_segredos.run_tools(v, rr)
        timings['ferramentas'] = round(time.perf_counter() - t, 3)
        sub['ferramentas'] = rr
        r.findings.extend(rr.findings)
    fichas = [n for n in v.iter_notes(('ficha', 'fonte')) if n.fm and n.fm.present]
    cnt = {
        'por_tipo': dict(Counter(n.tipo or '(vazio)' for n in fichas)),
        'por_validacao': dict(Counter(str(n.get('validacao') or '(vazio)') for n in fichas)),
        'por_ciclo_vida': dict(Counter(str(n.get('ciclo_vida') or '(vazio)') for n in fichas)),
        'por_confidencialidade': dict(Counter(str(n.get('confidencialidade') or '(vazio)') for n in fichas)),
    }
    timings['total'] = round(time.perf_counter() - t0, 3)
    resumo = {c: {'erros': rr.n_erros, 'avisos': rr.n_avisos} for c, rr in sub.items()}
    r.data = {'data': today(), 'vault': v.root, 'notas_md_total': len(v.notes), 'fichas': len(fichas),
              'arquivos_total': len(v.files), 'contagens': cnt, 'tempos_s': timings, 'resumo': resumo,
              'erros': r.n_erros, 'avisos': r.n_avisos,
              'detalhes': {c: rr.data for c, rr in sub.items() if rr.data}}
    if not getattr(args, 'sem_relatorio', False):
        out = args.saida or os.path.join(v.root, '_QUALIDADE', 'relatorios')
        os.makedirs(out, exist_ok=True)
        base = os.path.join(out, 'saude-%s' % today())
        with open(base + '.json', 'w', encoding='utf-8', newline='\n') as f:
            json.dump({'resumo': r.data, 'achados': [x.to_dict() for x in r.findings if x.nivel != 'info' or True]},
                      f, ensure_ascii=False, indent=1)
        with open(base + '.md', 'w', encoding='utf-8', newline='\n') as f:
            f.write(render_md(r, sub))
        r.info('SAUDE', base + '.md', 'relatorio gravado (.md e .json)')
        r.data['relatorio'] = base + '.md'
    return r


def render_md(r, sub, limite=100):
    d = r.data
    L = ['# Relatório de saúde — %s' % d['data'], '',
         'Vault: `%s` · notas .md: %d · fichas: %d · arquivos: %d' % (d['vault'], d['notas_md_total'], d['fichas'], d['arquivos_total']),
         '', '**Resultado:** %s (%d erro(s), %d aviso(s))' % ('PASS' if d['erros'] == 0 else 'FAIL', d['erros'], d['avisos']), '',
         '## Por verificação', '', '| verificação | erros | avisos | tempo (s) |', '|---|---:|---:|---:|']
    for c, x in d['resumo'].items():
        L.append('| %s | %d | %d | %s |' % (c, x['erros'], x['avisos'], d['tempos_s'].get(c, '')))
    L.append('| indexação | | | %s |' % d['tempos_s']['indexacao'])
    L.append('| **total** | | | %s |' % d['tempos_s']['total'])
    for titulo, k in (('Por tipo', 'por_tipo'), ('Por validação', 'por_validacao'), ('Por ciclo de vida', 'por_ciclo_vida'),
                      ('Por confidencialidade', 'por_confidencialidade')):
        L += ['', '## ' + titulo, '']
        c = d['contagens'][k]
        if not c:
            L.append('_(sem fichas)_')
        for kk, vv in sorted(c.items()):
            L.append('- %s: %d' % (kk, vv))
    L += ['', '## Achados (até %d por verificação; valores sensíveis nunca são impressos)' % limite]
    for c, rr in sub.items():
        fl = [f for f in rr.findings if f.nivel != 'info']
        infos = [f for f in rr.findings if f.nivel == 'info']
        L += ['', '### %s' % c]
        for f in infos[:10]:
            L.append('- ' + f.line())
        for f in fl[:limite]:
            L.append('- ' + f.line())
        if len(fl) > limite:
            L.append('- … e mais %d achado(s)' % (len(fl) - limite))
        if not fl and not infos:
            L.append('- sem achados')
    return '\n'.join(L) + '\n'
