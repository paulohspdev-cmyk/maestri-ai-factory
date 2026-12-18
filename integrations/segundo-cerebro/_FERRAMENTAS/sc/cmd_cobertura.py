"""cobertura [--apply]: audita _GOVERNANCA/cobertura/cobertura.json (v2) e gera a Matriz Mestra de Cobertura
(categorias fisicas x areas x fabricantes x familias x tecnologias x tipos) e as lacunas. Sem --apply nada e gravado.
Cobertura = fichas (nao MOC) com tags area/pNN, fab/<slug>, tec/<slug>, tipo/<slug>, fam/<slug>. Familia de produto =
campo 'familia' das notas 'equipamento' (slug) cruzado com tag fab/<slug> do fabricante."""
import datetime
import json
import os
import re
import unicodedata
from collections import defaultdict

import common
from common import Result, today, write_atomic

ORDEM = {'alta': 0, 'media': 1, 'baixa': 2}
VAL = ['rascunho', 'a_validar', 'documentado', 'testado_laboratorio', 'validado_campo']
PENDENTES = ('nao_confirmado', 'site_inacessivel', 'divergente')
KINDS = (('fabricantes', 'fab', 'Fabricante'), ('tecnologias', 'tec', 'Tecnologia'), ('tipos', 'tipo', 'Tipo'),
         ('ferramentas', 'fer', 'Ferramenta'), ('solucoes', 'sol', 'Solucao'), ('organizacoes', 'org', 'Organizacao'))
MEDIDOS = KINDS[:5]
ID_PREFIXO = {'fabricantes': 'FAB', 'tecnologias': 'TEC', 'tipos': 'TIP', 'ferramentas': 'FER', 'solucoes': 'SOL', 'organizacoes': 'ORG'}
ID_RE = re.compile(r'^(FAB|TEC|TIP|FER|SOL|ORG)-[0-9A-HJKMNP-TV-Z]{8}$')
ESTADOS_MANUT = ('ativo', 'legado', 'substituido', 'removido', 'descontinuado', 'desconhecido')
RISCOS = ('baixo', 'medio', 'alto', 'critico', 'nao_avaliado')
DOMINIOS = ('conhecimento_geral', 'defesa', 'teste_autorizado', 'laboratorio', 'operacao_industrial_real')
CONFID = ('publico', 'interno', 'confidencial', 'restrito')
ESTADOS_COB = ('nao_iniciado', 'mapeado', 'em_pesquisa', 'fichado', 'revisado')
DOM_OFENSIVO = ('teste_autorizado', 'laboratorio')
OFENSIVAS = ('P17.1', 'P17.2', 'P17.3', 'P17.4', 'P17.5')


def sinal_kali(e):
    """Qualquer indicio de origem no catalogo Kali (a classificacao nao depende de um unico campo declarado)."""
    vf = e.get('verificacao') if isinstance(e.get('verificacao'), dict) else {}
    return bool(e.get('no_kali') is not False or e.get('pacote_kali') or e.get('url_kali') or e.get('metapacotes_kali')
                or vf.get('status') == 'listado_catalogo_oficial_kali' or 'fonte_kali' in vf)


def area_tag(aid):
    return 'area/' + aid.lower().replace('.', '-')


def slug(s):
    s = unicodedata.normalize('NFKD', str(s)).encode('ascii', 'ignore').decode()
    return re.sub(r'-+', '-', re.sub(r'[^a-z0-9]+', '-', s.lower())).strip('-')


def best(vals):
    return max(vals, key=lambda x: VAL.index(x) if x in VAL else 0) if vals else '-'


def _strs(x):
    return isinstance(x, list) and all(isinstance(i, str) for i in x)


def tipos_ok(cob, r):
    F = 'cobertura.json'
    ok = isinstance(cob, dict)
    if not ok:
        r.erro('COB01', F, 'raiz deve ser objeto')
        return False
    def bad(msg):
        nonlocal ok
        ok = False
        r.erro('COB01', F, 'tipo invalido: ' + msg)
    for k in ('secoes_prompt', 'areas', 'fabricantes', 'tecnologias', 'tipos', 'ferramentas', 'solucoes', 'organizacoes'):
        if not isinstance(cob.get(k, []), list) or not all(isinstance(i, dict) for i in cob.get(k, [])):
            bad('%s deve ser lista de objetos' % k)
    if not ok:
        return False
    for s in cob.get('secoes_prompt', []):
        if not all(isinstance(s.get(k), str) for k in ('id', 'titulo', 'natureza')):
            bad('secao %r' % (s.get('id'),))
    for a in cob.get('areas', []):
        if not (isinstance(a.get('id'), str) and isinstance(a.get('titulo'), str) and isinstance(a.get('prioridade'), str) and _strs(a.get('destino', []))):
            bad('area %r' % (a.get('id'),))
    for k in ('fabricantes', 'tecnologias', 'tipos', 'ferramentas', 'solucoes', 'organizacoes'):
        for e in cob.get(k, []):
            if not isinstance(e.get('nome'), str) or not e['nome'].strip():
                bad('%s: nome deve ser texto nao vazio (%r)' % (k, e.get('nome')))
                continue
            if not _strs(e.get('aliases', [])) or not _strs(e.get('areas', [])):
                bad('%s "%s": aliases/areas devem ser listas de texto' % (k, e['nome']))
            if 'slug' in e and not isinstance(e['slug'], str):
                bad('%s "%s": slug deve ser texto' % (k, e['nome']))
            vf = e.get('verificacao', {})
            if not isinstance(vf, dict) or not isinstance(vf.get('status', ''), str):
                bad('%s "%s": verificacao deve ser objeto com status em texto' % (k, e['nome']))
            if k == 'ferramentas':
                for fk in ('exige_autorizacao', 'dominio_provisorio', 'no_kali'):
                    if fk in e and not isinstance(e[fk], bool) and not (fk == 'no_kali' and e[fk] is None):
                        bad('ferramentas "%s": %s deve ser booleano (true/false), nao %r' % (e['nome'], fk, e[fk]))
                for fk in ('mantenedor', 'site', 'repositorio', 'licenca', 'versao', 'destino', 'substituido_por', 'dominio', 'risco',
                           'estado_manutencao', 'confidencialidade', 'estado_cobertura', 'revisao_prevista'):
                    if e.get(fk) is not None and not isinstance(e[fk], str):
                        bad('ferramentas "%s": %s deve ser texto ou nulo' % (e['nome'], fk))
                for fk in ('plataformas', 'dependencias', 'integracoes', 'metapacotes_kali'):
                    if fk in e and not _strs(e[fk]):
                        bad('ferramentas "%s": %s deve ser lista de texto' % (e['nome'], fk))
            if k == 'solucoes':
                if not _strs(e.get('componentes', [])):
                    bad('solucoes "%s": componentes deve ser lista de texto' % e['nome'])
                dm = e.get('dimensoes', {})
                if not isinstance(dm, dict) or not all(isinstance(v, str) for v in dm.values()):
                    bad('solucoes "%s": dimensoes deve ser objeto de textos' % e['nome'])
            fams = e.get('familias', [])
            if not isinstance(fams, list) or not all(isinstance(f, dict) and isinstance(f.get('nome'), str) and f['nome'].strip() for f in fams):
                bad('%s "%s": familias invalidas' % (k, e['nome']))
    return ok


def audit(v, cob, r):
    """Estrutura, duplicidades e inconsistencias do registro. Devolve (areas_by_id, entidades)."""
    F = 'cobertura.json'
    subs = {'%s.%s' % (c['codigo'], s.split('_', 1)[0]) for c in v.tax['categorias'] for s in c['sub']}
    if cob.get('versao') != 2:
        r.erro('COB01', F, 'versao do registro deve ser 2')
    areas = {}
    for a in cob.get('areas', []):
        if a['id'] in areas:
            r.erro('COB02', F, 'area duplicada %s' % a['id'])
        areas[a['id']] = a
        if not a.get('destino'):
            r.erro('COB03', F, '%s sem destino fisico' % a['id'])
        for d in a.get('destino', []):
            if d not in subs:
                r.erro('COB03', F, '%s: destino %s nao existe na taxonomia' % (a['id'], d))
        if a.get('prioridade') not in ORDEM:
            r.erro('COB03', F, '%s: prioridade invalida' % a['id'])
    for a in areas.values():
        if not any(a['id'] in e.get('areas', []) for k in ('fabricantes', 'tecnologias', 'tipos', 'ferramentas', 'solucoes') for e in cob.get(k, [])):
            r.info('COB13', F, '%s sem fabricante, tecnologia, tipo, ferramenta ou solucao registrado' % a['id'])
    secs = [s['id'] for s in cob.get('secoes_prompt', [])]
    esperado = ['P%02d' % i for i in range(1, 34)]
    if secs != esperado:
        r.erro('COB08', F, 'secoes_prompt deve listar P01..P33 uma vez cada, em ordem')
    for s in cob.get('secoes_prompt', []):
        if s.get('natureza') == 'cobertura' and s['id'] not in areas:
            r.erro('COB08', F, '%s e secao de cobertura mas nao tem area' % s['id'])
        if s.get('natureza') == 'nao_disponivel':
            r.aviso('COB09', F, '%s: texto da secao nao estava disponivel; cobertura NAO VERIFICADA' % s['id'])
    ent = {}
    for key, pref, rot in KINDS:
        seen = {}
        lst = cob.get(key, [])
        ent[key] = lst
        for e in lst:
            s = e.get('slug') or slug(e['nome'])
            if s != slug(s) or not s:
                r.erro('COB05', F, '%s "%s": slug "%s" invalido (use minusculas, a-z0-9 e hifen)' % (rot, e['nome'], s))
            e['_slug'] = s
            for nm in [e['nome'], s] + e.get('aliases', []):
                k = slug(nm)
                if k in seen and seen[k] is not e:
                    r.erro('COB05', F, '%s duplicado/ambiguo: "%s" colide com "%s"' % (rot, nm, seen[k]['nome']))
                seen[k] = e
            if key != 'organizacoes':
                if not e.get('areas'):
                    r.erro('COB06', F, '%s "%s" sem area' % (rot, e['nome']))
                for ai in e.get('areas', []):
                    if ai not in areas:
                        r.erro('COB04', F, '%s "%s": area %s inexistente' % (rot, e['nome'], ai))
            vs = (e.get('verificacao') or {}).get('status')
            if vs is None:
                r.aviso('COB07', F, '%s "%s" sem verificacao' % (rot, e['nome']))
            elif vs in PENDENTES:
                r.aviso('COB07', F, '%s "%s": verificacao pendente (%s)' % (rot, e['nome'], vs))
        for e in lst:
            fs = set()
            for fam in e.get('familias', []):
                fam['_slug'] = slug(fam.get('slug') or fam['nome'])
                if fam['_slug'] in fs:
                    r.erro('COB05', F, 'familia duplicada em "%s": %s' % (e['nome'], fam['nome']))
                fs.add(fam['_slug'])
    permit = {}
    for x in cob.get('colisoes_permitidas', []):
        if not (isinstance(x, dict) and isinstance(x.get('nome'), str) and _strs(x.get('tipos')) and len(x.get('tipos', [])) >= 2
                and set(x['tipos']) <= {k for k, _, _ in KINDS} and isinstance(x.get('motivo'), str) and x['motivo'].strip()):
            r.erro('COB19', F, 'colisoes_permitidas: item invalido (exige nome, >=2 tipos validos e motivo nao vazio): %r' % (x,))
        else:
            permit[slug(x['nome'])] = x
    global_seen = {}
    avisados = set()
    for key, pref, rot in KINDS:
        for e in ent.get(key, []):
            for nm in [e['nome'], e['_slug']] + e.get('aliases', []):
                k = slug(nm)
                o = global_seen.get(k)
                if o and o[0] != key and not (k in permit and {o[0], key} <= set(permit[k].get('tipos', []))) and (k, o[0], key) not in avisados:
                    avisados.add((k, o[0], key))
                    r.erro('COB19', F, 'identidade ambigua entre tipos de entidade: "%s" (%s) e "%s" (%s); consolidar ou declarar em colisoes_permitidas com motivo' % (nm, rot, o[1], o[2]))
                elif not o:
                    global_seen[k] = (key, e['nome'], rot)
    ids = {}
    for key, pref, rot in KINDS:
        for e in ent.get(key, []):
            i = e.get('id')
            if not isinstance(i, str) or not ID_RE.match(i) or not i.startswith(ID_PREFIXO[key] + '-'):
                r.erro('COB15', F, '%s "%s": id ausente ou invalido (esperado %s-XXXXXXXX Crockford)' % (rot, e['nome'], ID_PREFIXO[key]))
            elif i in ids:
                r.erro('COB15', F, 'id duplicado %s: "%s" e "%s"' % (i, e['nome'], ids[i]))
            else:
                ids[i] = e['nome']
    nomes_fer = {slug(e['nome']) for e in ent.get('ferramentas', [])}
    ids_fer = {e.get('id') for e in ent.get('ferramentas', [])}
    perm_real = set()
    for x in cob.get('ferramentas_permitidas_em_operacao_real', []):
        if not (isinstance(x, dict) and isinstance(x.get('id'), str) and x['id'] in ids_fer and isinstance(x.get('motivo'), str) and x['motivo'].strip()):
            r.erro('COB16', F, 'ferramentas_permitidas_em_operacao_real: item invalido (exige id existente de ferramenta e motivo nao vazio): %r' % (x,))
        else:
            perm_real.add(x['id'])
    for e in ent.get('ferramentas', []):
        n = e['nome']
        for k, vals in (('estado_manutencao', ESTADOS_MANUT), ('risco', RISCOS), ('dominio', DOMINIOS),
                        ('confidencialidade', CONFID), ('estado_cobertura', ESTADOS_COB)):
            if e.get(k) is not None and e.get(k) not in vals:
                r.erro('COB16', F, 'ferramenta "%s": %s invalido (%r)' % (n, k, e.get(k)))
        if e.get('destino') is not None and e['destino'] not in subs:
            r.erro('COB16', F, 'ferramenta "%s": destino %r inexistente na taxonomia' % (n, e['destino']))
        rv = e.get('revisao_prevista')
        if rv is not None:
            try:
                datetime.date.fromisoformat(rv)
                if not re.match(r'^\d{4}-\d{2}-\d{2}$', rv):
                    raise ValueError
            except ValueError:
                r.erro('COB16', F, 'ferramenta "%s": revisao_prevista deve ser data valida AAAA-MM-DD' % n)
        if e.get('exige_autorizacao') is True and e.get('dominio') not in DOM_OFENSIVO:
            r.erro('COB16', F, 'ferramenta "%s": exige autorizacao mas dominio nao e teste_autorizado/laboratorio (separar conhecimento, defesa, teste, laboratorio e operacao real)' % n)
        if e.get('dominio') == 'operacao_industrial_real':
            ofensiva = sinal_kali(e) or any(a in OFENSIVAS for a in e.get('areas', []))
            if ofensiva:
                r.erro('COB16', F, 'ferramenta "%s": do catalogo Kali ou de P17.1-P17.5 (potencialmente ofensiva) nunca pode ter dominio operacao_industrial_real' % n)
            elif e.get('id') not in perm_real:
                r.erro('COB16', F, 'ferramenta "%s": operacao_industrial_real exige entrada explicita (id + motivo) em ferramentas_permitidas_em_operacao_real' % n)
        if e.get('dominio') == 'operacao_industrial_real' and e.get('exige_autorizacao') is not False:
            r.erro('COB16', F, 'ferramenta "%s": ferramenta ofensiva nao pode ter dominio de operacao industrial real' % n)
        if any(a.startswith('P17') or a == 'P18' for a in e.get('areas', [])) and not e.get('dominio'):
            r.erro('COB16', F, 'ferramenta "%s" (P17/P18) sem dominio de uso' % n)
        sp = e.get('substituido_por')
        if sp and slug(sp) not in nomes_fer:
            r.aviso('COB17', F, 'ferramenta "%s": substituido_por "%s" nao esta no registro' % (n, sp))
        if e.get('estado_manutencao') == 'substituido' and not sp:
            r.aviso('COB17', F, 'ferramenta "%s": substituida sem substituido_por' % n)
    nomes_tt = {slug(x['nome']) for k in ('tecnologias', 'tipos', 'ferramentas', 'fabricantes') for x in ent.get(k, [])}
    for e in ent.get('solucoes', []):
        for c in e.get('componentes', []):
            if slug(c) not in nomes_tt:
                r.aviso('COB18', F, 'solucao "%s": componente "%s" nao esta no registro' % (e['nome'], c))
    return areas, ent


def run(v, args):
    r = Result('cobertura')
    p = os.path.join(v.root, '_GOVERNANCA', 'cobertura', 'cobertura.json')
    try:
        with open(p, encoding='utf-8') as f:
            cob = json.load(f)
    except (OSError, ValueError) as e:
        r.erro('COB01', '_GOVERNANCA/cobertura/cobertura.json', 'ilegivel: %s' % e)
        return r
    v.index()
    if not tipos_ok(cob, r):
        return r
    try:
        areas, ent = audit(v, cob, r)
    except (KeyError, TypeError, AttributeError) as e:
        r.erro('COB01', 'cobertura.json', 'estrutura invalida: %r' % (e,))
        return r
    if r.n_erros:  # registro inconsistente: nao gerar matriz sobre dados invalidos
        return r
    # ---- fichas
    tagv = defaultdict(list)      # tag -> validacoes
    subn = defaultdict(list)      # 'cat.sub' -> validacoes (fichas nao MOC)
    fam_found = defaultdict(set)  # fab slug -> {fam slug}
    famn = defaultdict(lambda: defaultdict(list))
    n_eqp = n_eqp_sem_fam = 0
    reg_fab = {}
    for e in ent['fabricantes']:
        reg_fab[e['_slug']] = e
        for al in e.get('aliases', []):
            reg_fab[slug(al)] = e
    for n in v.iter_notes(('ficha',)):
        if n.tipo == 'moc' or n.rel == common.HOME_NAME:
            continue
        d = n.d
        val = d.get('validacao', 'rascunho')
        tg = [str(t) for t in (d.get('tags') or [])] if isinstance(d.get('tags'), list) else []
        for t in tg:
            tagv[t].append((n.rel, val))
        subn['%s.%s' % (d.get('categoria', ''), d.get('subcategoria', ''))].append(val)
        if n.tipo == 'equipamento':
            n_eqp += 1
            fabs = list(dict.fromkeys((reg_fab[t[4:]]['_slug'] if t[4:] in reg_fab else t[4:]) for t in tg if t.startswith('fab/')))
            fam = slug(d.get('familia', '')) if d.get('familia') else ''
            if fabs and not fam:
                n_eqp_sem_fam += 1
                r.info('COB11', n.rel, 'equipamento com fabricante e sem campo familia (nao medido por familia)')
            for fb in fabs:
                if fam:
                    fam_found[fb].add(fam)
                    famn[fb][fam].append(val)
    for t in tagv:
        for pref, key in (('fab/', 'fabricantes'), ('tec/', 'tecnologias'), ('tipo/', 'tipos'), ('fer/', 'ferramentas'), ('sol/', 'solucoes')):
            if t.startswith(pref):
                known = {e['_slug'] for e in ent[key]} | {slug(a) for e in ent[key] for a in e.get('aliases', [])}
                if t[len(pref):] not in known:
                    r.aviso('COB10', '', 'tag %s fora do registro (deriva de cobertura)' % t)
        if t.startswith('area/') and t not in {area_tag(i) for i in areas}:
            r.aviso('COB10', '', 'tag %s fora do registro (deriva de cobertura)' % t)

    alias_of = {}  # tag -> tags equivalentes (slug canonico + aliases)
    for key, pref, _ in MEDIDOS:
        for e in ent[key]:
            alias_of[pref + '/' + e['_slug']] = [pref + '/' + e['_slug']] + [pref + '/' + slug(a) for a in e.get('aliases', [])]

    def cel(tag):
        d = {}  # uma ficha conta uma vez, mesmo com tag canonica e alias
        for t in alias_of.get(tag, [tag]):
            for rel, val in tagv.get(t, []):
                d[rel] = val
        return len(d), best(list(d.values()))

    # ---- matriz mestra
    L = ['# Matriz Mestra de Cobertura', '',
         'Gerada por `sc cobertura --apply` em %s. Uma unica matriz: secoes do prompt, categorias fisicas, areas, fabricantes, '
         'familias, tecnologias, tipos e organizacoes. Sem fichas: `0` e `-` sao o estado esperado desta fase. Nomes = escopo, nao fatos tecnicos.' % today(), '',
         '## 1. Secoes do prompt (P01-P33)', '', '| Secao | Titulo | Natureza | Destino/Area | Estado |', '|---|---|---|---|---|']
    for s in cob['secoes_prompt']:
        L.append('| %s | %s | %s | %s | %s |' % (s['id'], s['titulo'], s['natureza'], s.get('destino', ''), s.get('estado', '')))
    cover = defaultdict(list)
    for a in areas.values():
        for d in a['destino']:
            cover[d].append(a['id'])
    L += ['', '## 2. Categorias fisicas (MAPA_MESTRE) x areas', '',
          '| Categoria.Sub | Titulo | Areas que mapeiam | Fichas | Melhor validacao |', '|---|---|---|---|---|']
    sem_area = 0
    for c in v.tax['categorias']:
        for s in c['sub']:
            n_, nome = s.split('_', 1)
            k = '%s.%s' % (c['codigo'], n_)
            lst = subn.get(k, [])
            if not cover.get(k):
                sem_area += 1
            L.append('| %s | %s / %s | %s | %d | %s |' % (k, c['titulo'], nome.replace('_', ' '), ', '.join(cover.get(k, [])) or '(base da categoria)', len(lst), best(lst)))
    L += ['', '## 3. Areas', '', '| Area | Titulo | Prioridade | Origem | Fichas | Fabricantes | Tecnologias | Tipos | Ferramentas | Solucoes |', '|---|---|---|---|---|---|---|---|---|---|']
    tot = defaultdict(lambda: [0, 0])
    lac = []
    for a in sorted(areas.values(), key=lambda x: (ORDEM[x['prioridade']], x['id'])):
        na, _ = cel(area_tag(a['id']))
        cnt = []
        for key, pref, rot in MEDIDOS:
            items = [e for e in ent[key] if a['id'] in e.get('areas', [])]
            hit = sum(1 for e in items if cel(pref + '/' + e['_slug'])[0])
            cnt.append('%d/%d' % (hit, len(items)))
            tot[key][0] += hit
            tot[key][1] += len(items)
            lac += [(a['prioridade'], a['id'], rot, e['nome']) for e in items if not cel(pref + '/' + e['_slug'])[0]]
        L.append('| %s | %s | %s | %s | %d | %s |' % (a['id'], a['titulo'], a['prioridade'], a.get('origem', 'prompt'), na, ' | '.join(cnt)))
    L += ['', '## 4. Fabricantes e familias de produtos', '',
          '| Fabricante | Areas | Fichas | Familias registradas | Familias com ficha | Familias fora do registro | Verificacao |', '|---|---|---|---|---|---|---|']
    n_fam_reg = n_fam_cov = n_fam_out = 0
    for e in sorted(ent['fabricantes'], key=lambda x: x['nome'].lower()):
        nf, _ = cel('fab/' + e['_slug'])
        regs = {f['_slug'] for f in e.get('familias', [])}
        achadas = fam_found.get(e['_slug'], set())
        cov, fora = len(regs & achadas), achadas - regs
        n_fam_reg += len(regs)
        n_fam_cov += cov
        n_fam_out += len(fora)
        for fo in sorted(fora):
            r.aviso('COB12', '', 'familia "%s" de %s existe em fichas mas nao esta no registro' % (fo, e['nome']))
        L.append('| %s | %s | %d | %d | %d | %s | %s |' % (e['nome'], ', '.join(e['areas']), nf, len(regs), cov,
                                                      ', '.join(sorted(fora)) or '-', (e.get('verificacao') or {}).get('status', '-')))
    for title, key, pref in (('5. Tecnologias e protocolos', 'tecnologias', 'tec'), ('6. Tipos de equipamento', 'tipos', 'tipo')):
        L += ['', '## ' + title, '', '| Item | Areas | Fichas | Melhor validacao | Verificacao |', '|---|---|---|---|---|']
        for e in sorted(ent[key], key=lambda x: x['nome'].lower()):
            n_, b = cel(pref + '/' + e['_slug'])
            L.append('| %s | %s | %d | %s | %s |' % (e['nome'], ', '.join(e['areas']), n_, b, (e.get('verificacao') or {}).get('status', '-')))
    C = ['# Catalogo de Ferramentas e Solucoes', '',
         'Gerado por `sc cobertura --apply` em %s. Indice do catalogo extensivel (P21): id estavel, dominio de uso (P22), manutencao, risco e cobertura. Nomes = escopo, nao fatos tecnicos; campos vazios (`-`) ainda nao foram pesquisados.' % today(), '']
    por_dom = defaultdict(int)
    for e in ent['ferramentas']:
        por_dom[e.get('dominio') or '(sem dominio)'] += 1
    C += ['Ferramentas: %d | por dominio: %s' % (len(ent['ferramentas']), ', '.join('%s=%d' % kv for kv in sorted(por_dom.items()))), '',
          '## Ferramentas', '', '| Id | Nome | Areas | Dominio | Autorizacao | Manutencao | Risco | Cobertura | Fichas | Verificacao |', '|---|---|---|---|---|---|---|---|---|---|']
    for e in sorted(ent['ferramentas'], key=lambda x: (x.get('areas', [''])[0], x['nome'].lower())):
        nf, _ = cel('fer/' + e['_slug'])
        C.append('| %s | %s | %s | %s | %s | %s | %s | %s | %d | %s |' % (
            e.get('id', '-'), e['nome'], ', '.join(e.get('areas', [])), e.get('dominio') or '-',
            'sim' if e.get('exige_autorizacao') else '-', e.get('estado_manutencao') or '-', e.get('risco') or '-',
            e.get('estado_cobertura') or 'nao_iniciado', nf, (e.get('verificacao') or {}).get('status', '-')))
    C += ['', '## Solucoes de integracao (P20) e relacionamentos', '', '| Id | Solucao | Areas | Componentes | Fichas |', '|---|---|---|---|---|']
    for e in sorted(ent['solucoes'], key=lambda x: x['nome'].lower()):
        nf, _ = cel('sol/' + e['_slug'])
        C.append('| %s | %s | %s | %s | %d |' % (e.get('id', '-'), e['nome'], ', '.join(e.get('areas', [])), ', '.join(e.get('componentes', [])) or '-', nf))
    subst = [(e['nome'], e.get('substituido_por') or '-', e.get('estado_manutencao')) for e in ent['ferramentas'] if e.get('estado_manutencao') in ('substituido', 'removido', 'descontinuado')]
    C += ['', '## Ferramentas removidas ou substituidas', ''] + (['| Ferramenta | Substituida por | Estado |', '|---|---|---|'] + ['| %s | %s | %s |' % x for x in subst] if subst else ['Nenhuma registrada ainda (campo `estado_manutencao` e `substituido_por`; catalogo vivo).'])
    L += ['', '## 7. Organizacoes e fontes de descoberta', '', '| Organizacao | Sigla | Grupo | Site oficial | Verificacao |', '|---|---|---|---|---|']
    for e in sorted(ent['organizacoes'], key=lambda x: x['nome'].lower()):
        vf = e.get('verificacao') or {}
        L.append('| %s | %s | %s | %s | %s |' % (e['nome'], e.get('sigla', ''), e.get('grupo', ''), e.get('site', ''), vf.get('status', '-')))
    st = defaultdict(int)
    for key, _, _ in KINDS:
        for e in ent[key]:
            st[(e.get('verificacao') or {}).get('status', 'sem')] += 1
    pend = [(rot, e['nome'], (e.get('verificacao') or {}).get('status')) for key, _, rot in KINDS for e in ent[key]
            if (e.get('verificacao') or {}).get('status') in PENDENTES]
    L += ['', '## 8. Pendencias de verificacao (nome/fonte oficial)', '', '| Eixo | Item | Estado |', '|---|---|---|']
    L += ['| %s | %s | %s |' % x for x in sorted(pend)]
    L += ['', '## 9. Auditoria de abrangencia (resultado)', '',
          '- Erros do registro: %d | avisos: %d' % (r.n_erros, r.n_avisos),
          '- Subcategorias sem area de secao (cobertas so pelo mapa original): %d' % sem_area,
          '- Verificacao de nomes/fontes: %s' % ', '.join('%s=%d' % kv for kv in sorted(st.items())),
          '- Familias: registradas %d, com ficha %d, fora do registro %d; equipamentos sem campo familia: %d de %d' % (n_fam_reg, n_fam_cov, n_fam_out, n_eqp_sem_fam, n_eqp)]
    lac_t = ['# Lacunas e Prioridades de Pesquisa', '',
             'Gerada por `sc cobertura --apply` em %s. Ordem: prioridade da area, area, eixo.' % today(), '']
    ni = sum(t[1] for t in tot.values())
    nc = sum(t[0] for t in tot.values())
    lac_t += ['Itens com area: %d | com ao menos 1 ficha: %d | lacunas: %d | familias registradas sem ficha: %d' % (ni, nc, len(lac), n_fam_reg - n_fam_cov), '',
              '| Prioridade | Area | Eixo | Item |', '|---|---|---|---|']
    for pr, ai, ex, it in sorted(lac, key=lambda x: (ORDEM[x[0]], x[1], x[2], x[3].lower())):
        lac_t.append('| %s | %s | %s | %s |' % (pr, ai, ex, it))
    r.data.update({'secoes': len(cob['secoes_prompt']), 'areas': len(areas), 'fabricantes': len(ent['fabricantes']), 'ferramentas': len(ent['ferramentas']), 'solucoes': len(ent['solucoes']),
                   'tecnologias': len(ent['tecnologias']), 'tipos': len(ent['tipos']), 'organizacoes': len(ent['organizacoes']),
                   'itens': ni, 'cobertos': nc, 'lacunas': len(lac), 'familias_registradas': n_fam_reg,
                   'familias_com_ficha': n_fam_cov, 'familias_fora_registro': n_fam_out, 'verificacao': dict(st),
                   'subs_sem_area': sem_area})
    if getattr(args, 'apply', False) and not r.n_erros:
        dd = os.path.join(v.root, '_QUALIDADE', 'cobertura')
        os.makedirs(dd, exist_ok=True)
        pares = [(os.path.join(dd, 'Matriz Mestra de Cobertura.md'), ('\n'.join(L) + '\n').encode('utf-8')),
                 (os.path.join(dd, 'Lacunas e Prioridades.md'), ('\n'.join(lac_t) + '\n').encode('utf-8')),
                 (os.path.join(dd, 'Catalogo de Ferramentas e Solucoes.md'), ('\n'.join(C) + '\n').encode('utf-8'))]
        tmps = []
        orig = {}
        try:  # prepara os dois temporarios antes de publicar qualquer um
            for dst, data in pares:
                if os.path.exists(dst):
                    with open(dst, 'rb') as f:
                        orig[dst] = f.read()
                tp = dst + '.novo'
                with open(tp, 'wb') as f:
                    f.write(data)
                tmps.append((tp, dst))
            feitos = []
            try:
                for tp, dst in tmps:
                    os.replace(tp, dst)
                    feitos.append(dst)
            except OSError as e:  # tenta reverter o que ja foi publicado (melhor esforco; nao ha atomicidade entre arquivos)
                falhas = []
                for dst in feitos:
                    try:
                        if dst in orig:
                            write_atomic(dst, orig[dst])
                        else:
                            os.remove(dst)
                    except OSError as e2:
                        falhas.append('%s (%s)' % (os.path.basename(dst), e2))
                if falhas:
                    r.erro('COB14', '_QUALIDADE/cobertura', 'falha ao publicar (%s) E rollback incompleto: %s; rode --apply novamente' % (e, '; '.join(falhas)))
                else:
                    r.erro('COB14', '_QUALIDADE/cobertura', 'falha ao publicar os relatorios; revertido (%s)' % e)
        finally:
            for tp, _ in tmps:
                if os.path.exists(tp):
                    os.remove(tp)
        if not r.n_erros:
            r.info('COB00', '_QUALIDADE/cobertura', 'matriz mestra e lacunas gravadas')
    elif not getattr(args, 'apply', False):
        r.info('COB00', '', 'dry-run: nada gravado (use --apply)')
    return r
