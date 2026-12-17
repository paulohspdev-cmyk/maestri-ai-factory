"""Gera um vault SINTETICO (somente dados ficticios) em D:\\SC-Sandbox. Recusa qualquer destino fora do sandbox.

Uso: python -I gen_sintetico.py --n 5000 [--dest D:\\SC-Sandbox\\vault5000] [--seed 1] [--templates-de PASTA_VAULT_REAL]
Todo conteudo e marcado como SINTETICO; nenhum dado tecnico real.
"""
import argparse
import json
import os
import random
import shutil
import sys

SANDBOX = r'D:\SC-Sandbox'
CROCKFORD = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"
HERE = os.path.dirname(os.path.abspath(__file__))
REAL = os.path.dirname(os.path.dirname(HERE))
TYPE_POOL = ['equipamento', 'protocolo', 'norma', 'software', 'procedimento', 'erro', 'ferramenta', 'codigo',
             'instrumento', 'manual', 'checklist', 'projeto', 'funcao_ansi', 'calculadora', 'registrador_modbus',
             'vulnerabilidade']
TIPOS = None


def inside_sandbox(path):
    p = os.path.normcase(os.path.realpath(path))
    s = os.path.normcase(os.path.realpath(SANDBOX))
    return p == s or p.startswith(s + os.sep)


def mkid(rng, prefix, used):
    while True:
        i = 'SC-%s-%s' % (prefix, ''.join(rng.choice(CROCKFORD) for _ in range(8)))
        if i not in used:
            used.add(i)
            return i


def fm_text(d):
    def q(x):
        return '"%s"' % x

    def lst(items):
        return '[' + ', '.join(q(i) for i in items) + ']' if items else '[]'
    L = ['---', 'id: %s' % d['id'], 'titulo: %s' % q(d['titulo']), 'aliases: []', 'tipo: %s' % d['tipo'],
         'categoria: %s' % q(d['cat']), 'subcategoria: %s' % q(d['sub']), 'fabricante: ', 'familia: ', 'modelo: ',
         'revisao_hardware: ', 'versao_firmware: ', 'tags: [%s]' % ', '.join(d.get('tags', ['sintetico'])),
         'relacionados: %s' % lst(d.get('rel', [])), 'fontes: %s' % lst(d.get('fontes', [])),
         'criado: %s' % d.get('criado', '2026-01-15'), 'revisado: %s' % d.get('revisado', ''),
         'validacao: %s' % d.get('validacao', 'rascunho'), 'revisor: %s' % d.get('revisor', ''),
         'confidencialidade: %s' % d.get('conf', 'interno'), 'ciclo_vida: %s' % d.get('ciclo', 'desconhecido'),
         'template_versao: 1', '---', '']
    return '\n'.join(L)


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)


def generate(dest, n, seed=1, templates_from=REAL):
    if not inside_sandbox(dest):
        raise SystemExit('RECUSADO: destino fora de %s: %s' % (SANDBOX, dest))
    rng = random.Random(seed)
    tax = json.load(open(os.path.join(templates_from, '_GOVERNANCA', 'taxonomia.json'), encoding='utf-8'))
    esq = json.load(open(os.path.join(templates_from, '_GOVERNANCA', 'esquema.json'), encoding='utf-8'))
    tipos = esq['tipos']
    os.makedirs(dest, exist_ok=True)
    if os.listdir(dest):
        raise SystemExit('RECUSADO: destino nao vazio (apague/recrie a pasta do sandbox): %s' % dest)
    gov = os.path.join(dest, '_GOVERNANCA')
    os.makedirs(gov)
    shutil.copy(os.path.join(templates_from, '_GOVERNANCA', 'taxonomia.json'), gov)
    shutil.copy(os.path.join(templates_from, '_GOVERNANCA', 'esquema.json'), gov)
    for a in tax['administrativas']:
        os.makedirs(os.path.join(dest, a['pasta']), exist_ok=True)
    tsrc = os.path.join(templates_from, '_TEMPLATES')
    if os.path.isdir(tsrc):
        for f in os.listdir(tsrc):
            if f.endswith('.md'):
                shutil.copy(os.path.join(tsrc, f), os.path.join(dest, '_TEMPLATES', f))
    used = {'SC-MOC-00000001'}
    # estrutura + MOCs
    slots = []
    cat_moc = {}
    for c in tax['categorias']:
        for s in c['sub']:
            os.makedirs(os.path.join(dest, c['pasta'], s))
            slots.append((c, s))
    home_links = []
    for c in tax['categorias']:
        cname = 'MOC %s %s' % (c['codigo'], c['pasta'].split('_', 1)[1].replace('_', ' ').title())
        cat_moc[c['codigo']] = cname
        links = []
        for s in c['sub']:
            ss, sname = s.split('_', 1)
            sn = 'MOC %s.%s %s' % (c['codigo'], ss, sname.replace('_', ' '))
            links.append(sn)
            write(os.path.join(dest, c['pasta'], s, sn + '.md'),
                  fm_text({'id': mkid(rng, 'MOC', used), 'titulo': sn, 'tipo': 'moc', 'cat': c['codigo'], 'sub': ss,
                           'tags': ['moc'], 'ciclo': 'nao_aplicavel'}) + '\n# %s\n\nSINTETICO. Volta: [[%s]]\n' % (sn, cname))
        write(os.path.join(dest, c['pasta'], cname + '.md'),
              fm_text({'id': mkid(rng, 'MOC', used), 'titulo': cname, 'tipo': 'moc', 'cat': c['codigo'], 'sub': '00',
                       'tags': ['moc'], 'ciclo': 'nao_aplicavel'}) + '\n# %s\n\nSINTETICO.\n\n' % cname + '\n'.join('- [[%s]]' % x for x in links) + '\n')
        home_links.append(cname)
    write(os.path.join(dest, '00 Início.md'),
          fm_text({'id': 'SC-MOC-00000001', 'titulo': '00 Início', 'tipo': 'moc', 'cat': '01', 'sub': '00',
                   'tags': ['moc'], 'ciclo': 'nao_aplicavel'}) + '\n# Home SINTETICO\n\n' + '\n'.join('- [[%s]]' % x for x in home_links) + '\n')
    # fontes
    n_fnt = max(3, n // 20)
    fnt_ids, fnt_names = [], []
    for i in range(n_fnt):
        nm = 'Fonte sintetica %05d' % i
        fid = mkid(rng, tipos['fonte'], used)
        fnt_ids.append(fid)
        fnt_names.append(nm)
        write(os.path.join(dest, '_FONTES', nm + '.md'),
              fm_text({'id': fid, 'titulo': nm, 'tipo': 'fonte', 'cat': '25', 'sub': '00', 'ciclo': 'nao_aplicavel',
                       'tags': ['sintetico', 'fonte']}) + '\n# %s\n\nDocumento ficticio SINTETICO.\n' % nm)
    # evidencias (lab/exp)
    n_ev = max(2, n // 50)
    ev_names = []
    for i in range(n_ev):
        tp = 'laboratorio' if i % 2 == 0 else 'experiencia_campo'
        c, s = slots[rng.randrange(len(slots))]
        nm = '%s sintetico %05d' % ('Laboratorio' if tp == 'laboratorio' else 'Experiencia', i)
        ev_names.append(nm)
        write(os.path.join(dest, c['pasta'], s, nm + '.md'),
              fm_text({'id': mkid(rng, tipos[tp], used), 'titulo': nm, 'tipo': tp, 'cat': c['codigo'], 'sub': s.split('_')[0],
                       'rel': ['[[%s]]' % cat_moc[c['codigo']]], 'tags': ['sintetico']}) + '\n# %s\n\nEvidencia ficticia SINTETICA.\n' % nm)
    # fichas
    n_rest = max(0, n - n_fnt - n_ev - len(home_links) - sum(len(c['sub']) for c in tax['categorias']) - 1)
    names = []
    for i in range(n_rest):
        tp = TYPE_POOL[i % len(TYPE_POOL)]
        c, s = slots[rng.randrange(len(slots))]
        nm = '%s sintetico %05d' % (tp.replace('_', ' ').capitalize(), i)
        r = rng.random()
        meta = {'id': mkid(rng, tipos[tp], used), 'titulo': nm, 'tipo': tp, 'cat': c['codigo'], 'sub': s.split('_')[0],
                'ciclo': rng.choice(['ativo', 'legado', 'desconhecido', 'nao_aplicavel']),
                'tags': ['sintetico', tp.replace('_', '-')]}
        rel = ['[[%s]]' % cat_moc[c['codigo']]]
        if names and rng.random() < 0.5:
            rel.append('[[%s]]' % rng.choice(names))
        meta['rel'] = rel
        if r < 0.55:
            meta['validacao'] = 'rascunho'
        else:
            meta['fontes'] = rng.sample(fnt_ids, min(len(fnt_ids), 1 + rng.randrange(2)))
            meta['revisor'] = 'Revisor Sintetico'
            meta['revisado'] = '2026-02-%02d' % (1 + rng.randrange(27))
            if r < 0.8:
                meta['validacao'] = rng.choice(['a_validar', 'documentado'])
            else:
                meta['validacao'] = rng.choice(['testado_laboratorio', 'validado_campo'])
                meta['rel'] = rel + ['[[%s]]' % rng.choice(ev_names)]
        body = '# %s\n\n> SINTETICO: conteudo ficticio para teste de desempenho.\n\n' % nm + \
               '\n'.join('Linha sintetica %d da nota %05d com texto de preenchimento.' % (k, i) for k in range(12)) + '\n'
        write(os.path.join(dest, c['pasta'], s, nm + '.md'), fm_text(meta) + '\n' + body)
        names.append(nm)
    # anexos sinteticos
    for k in range(5):
        write(os.path.join(dest, '_ANEXOS', 'anexo-sintetico-%d.csv' % k), 'a,b\n%d,%d\n' % (k, k * 7))
    with open(os.path.join(dest, '00 Início.md'), 'a', encoding='utf-8', newline='\n') as f:
        f.write('\nAnexos sinteticos: ' + ' '.join('[[anexo-sintetico-%d.csv]]' % k for k in range(5)) + '\n')
    return {'dest': dest, 'notas_total': n, 'fontes': n_fnt, 'evidencias': n_ev, 'fichas': n_rest}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--n', type=int, default=5000)
    ap.add_argument('--dest', default=os.path.join(SANDBOX, 'vault-sintetico'))
    ap.add_argument('--seed', type=int, default=1)
    a = ap.parse_args()
    print(json.dumps(generate(a.dest, a.n, a.seed), ensure_ascii=False))


if __name__ == '__main__':
    main()
