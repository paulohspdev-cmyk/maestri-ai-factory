import json
import os
import unittest

from helpers import make_vault, notes_of, read, rm_tree, sc, write
import common


def reg(**kw):
    base = {'versao': 2, 'secoes_prompt': [{'id': 'P%02d' % i, 'titulo': 't', 'natureza': 'projeto'} for i in range(1, 34)],
            'areas': [{'id': 'P99', 'titulo': 'Sintetica', 'prioridade': 'alta', 'destino': []}],
            'fabricantes': [{'id': 'FAB-00000001', 'nome': 'Acme Sintetico', 'aliases': ['Acme'], 'areas': ['P99'], 'familias': [{'nome': 'Linha Z'}],
                             'verificacao': {'status': 'confirmado_site'}}],
            'tecnologias': [{'id': 'TEC-00000001', 'nome': 'Proto X', 'areas': ['P99'], 'verificacao': {'status': 'confirmado_site'}}],
            'tipos': [], 'organizacoes': []}
    base.update(kw)
    return base


class TestCobertura(unittest.TestCase):
    def setUp(self):
        self.v = make_vault(60)
        c = common.Vault(self.v).tax['categorias'][5]
        self.sub = '%s.%s' % (c['codigo'], c['sub'][0].split('_', 1)[0])

    def tearDown(self):
        rm_tree(self.v)

    def put(self, cob):
        for a in cob['areas']:
            a['destino'] = a['destino'] or [self.sub]
        write(os.path.join(self.v, '_GOVERNANCA', 'cobertura', 'cobertura.json'), json.dumps(cob))

    def test_dry_run_e_apply(self):
        self.put(reg())
        c, d = sc(self.v, 'cobertura')
        self.assertEqual(c, 0, d)
        self.assertEqual(d['dados']['lacunas'], 2)
        self.assertFalse(os.path.exists(os.path.join(self.v, '_QUALIDADE', 'cobertura')))
        c, d = sc(self.v, 'cobertura', '--apply')
        self.assertEqual(c, 0, d)
        self.assertTrue(os.path.isfile(os.path.join(self.v, '_QUALIDADE', 'cobertura', 'Matriz Mestra de Cobertura.md')))

    def test_destino_invalido_e_secoes(self):
        cob = reg()
        cob['areas'][0]['destino'] = ['99.99']
        write(os.path.join(self.v, '_GOVERNANCA', 'cobertura', 'cobertura.json'), json.dumps(cob))
        c, d = sc(self.v, 'cobertura', '--apply')
        self.assertEqual(c, 1)
        self.assertFalse(os.path.exists(os.path.join(self.v, '_QUALIDADE', 'cobertura')))
        cob = reg(secoes_prompt=[])
        self.put(cob)
        c, d = sc(self.v, 'cobertura')
        self.assertTrue(any(a['regra'] == 'COB08' for a in d['achados']))

    def test_duplicidade_de_alias_e_area_inexistente(self):
        cob = reg()
        cob['fabricantes'].append({'id': 'FAB-00000002', 'nome': 'Acme', 'areas': ['P98'], 'verificacao': {'status': 'confirmado_site'}})
        self.put(cob)
        c, d = sc(self.v, 'cobertura')
        regras = {a['regra'] for a in d['achados']}
        self.assertEqual(c, 1)
        self.assertIn('COB05', regras)
        self.assertIn('COB04', regras)

    def test_medicao_por_familia(self):
        rm_tree(self.v)
        self.v = make_vault(480)
        self.put(reg())
        cat = common.Vault(self.v).tax['categorias'][5]
        eq = [p for p in notes_of(self.v, 'equipamento') if '_FONTES' not in p][0]
        t = read(eq)
        import re
        t = re.sub(r'^tags: .*$', 'tags: [fab/acme-sintetico, area/p99]', t, flags=re.M)
        t = re.sub(r'^familia: .*$', 'familia: "Linha Z"', t, flags=re.M) if re.search(r'^familia:', t, re.M) else t.replace('\ntags:', '\nfamilia: "Linha Z"\ntags:', 1)
        write(eq, t)
        c, d = sc(self.v, 'cobertura')
        self.assertEqual(d['dados']['familias_registradas'], 1)
        self.assertEqual(d['dados']['familias_com_ficha'], 1)
        write(eq, t.replace('Linha Z', 'Outra Linha'))
        c, d = sc(self.v, 'cobertura')
        self.assertEqual(d['dados']['familias_com_ficha'], 0)
        self.assertEqual(d['dados']['familias_fora_registro'], 1)
        self.assertTrue(any(a['regra'] == 'COB12' for a in d['achados']))

    def test_tipos_invalidos_sem_traceback(self):
        for mut in (lambda c: c['fabricantes'][0].update(nome=7), lambda c: c['fabricantes'][0].update(aliases=[{'x': 1}]),
                    lambda c: c['areas'][0].update(destino='05.01'), lambda c: c.update(tipos={'a': 1})):
            cob = reg()
            mut(cob)
            write(os.path.join(self.v, '_GOVERNANCA', 'cobertura', 'cobertura.json'), json.dumps(cob))
            c, d = sc(self.v, 'cobertura', '--apply')
            self.assertEqual(c, 1, d)
            self.assertTrue(any(a['regra'] == 'COB01' for a in d['achados']))
            self.assertFalse(os.path.exists(os.path.join(self.v, '_QUALIDADE', 'cobertura')))

    def test_slug_explicito_colide_ou_invalido(self):
        cob = reg()
        cob['fabricantes'][0]['slug'] = 'Acme X'
        self.put(cob)
        c, d = sc(self.v, 'cobertura')
        self.assertEqual(c, 1)
        cob = reg()
        cob['fabricantes'].append({'id': 'FAB-00000003', 'nome': 'Outra', 'slug': 'acme-sintetico', 'areas': ['P99'], 'verificacao': {'status': 'confirmado_site'}})
        self.put(cob)
        c, d = sc(self.v, 'cobertura')
        self.assertTrue(any(a['regra'] == 'COB05' for a in d['achados']))

    def test_familia_via_alias_do_fabricante(self):
        rm_tree(self.v)
        self.v = make_vault(480)
        self.put(reg())
        eq = [p for p in notes_of(self.v, 'equipamento') if '_FONTES' not in p][0]
        import re
        t = read(eq)
        t = re.sub(r'^tags: .*$', 'tags: [fab/acme]', t, flags=re.M)
        t = re.sub(r'^familia: .*$', 'familia: "Linha Z"', t, flags=re.M) if re.search(r'^familia:', t, re.M) else t.replace('\ntags:', '\nfamilia: "Linha Z"\ntags:', 1)
        write(eq, t)
        c, d = sc(self.v, 'cobertura')
        self.assertEqual(d['dados']['familias_com_ficha'], 1, d['achados'][:3])
        self.assertEqual(d['dados']['familias_fora_registro'], 0)

    def test_status_invalido_e_contagem_unica(self):
        cob = reg()
        cob['fabricantes'][0]['verificacao'] = {'status': ['x']}
        self.put(cob)
        c, d = sc(self.v, 'cobertura')
        self.assertEqual(c, 1)
        self.assertTrue(any(a['regra'] == 'COB01' for a in d['achados']))

    def test_falha_na_segunda_troca_reverte(self):
        self.put(reg())
        c, d = sc(self.v, 'cobertura', '--apply')
        self.assertEqual(c, 0, d)
        dd = os.path.join(self.v, '_QUALIDADE', 'cobertura')
        a0 = read(os.path.join(dd, 'Matriz Mestra de Cobertura.md'))
        b0 = read(os.path.join(dd, 'Lacunas e Prioridades.md'))
        cob = reg()
        cob['fabricantes'][0]['aliases'] = ['Acme', 'Acme Novo']  # muda a matriz
        self.put(cob)
        real = os.replace
        n = {'i': 0}

        def falha(a, b, *k):
            if str(b).endswith('Lacunas e Prioridades.md'):
                raise OSError('simulado')
            return real(a, b, *k)
        import unittest.mock as m
        with m.patch('cmd_cobertura.os.replace', falha):
            c, d = sc(self.v, 'cobertura', '--apply')
        self.assertEqual(c, 1)
        self.assertTrue(any(a['regra'] == 'COB14' for a in d['achados']))
        self.assertEqual(read(os.path.join(dd, 'Matriz Mestra de Cobertura.md')), a0)
        self.assertEqual(read(os.path.join(dd, 'Lacunas e Prioridades.md')), b0)
        self.assertFalse([f for f in os.listdir(dd) if f.endswith('.novo')])

    def test_tag_canonica_e_alias_contam_uma_vez(self):
        rm_tree(self.v)
        self.v = make_vault(480)
        self.put(reg())
        import re
        eq = [p for p in notes_of(self.v, 'equipamento') if '_FONTES' not in p][0]
        t = re.sub(r'^tags: .*$', 'tags: [fab/acme, fab/acme-sintetico]', read(eq), flags=re.M)
        write(eq, t)
        c, d = sc(self.v, 'cobertura', '--apply')
        self.assertEqual(c, 0, d)
        m = read(os.path.join(self.v, '_QUALIDADE', 'cobertura', 'Matriz Mestra de Cobertura.md'))
        linha = [l for l in m.splitlines() if l.startswith('| Acme Sintetico |')][0]
        self.assertIn('| 1 |', linha)

    def test_prioridade_invalida_sem_traceback(self):
        cob = reg()
        cob['areas'][0]['prioridade'] = 'urgente'
        self.put(cob)
        c, d = sc(self.v, 'cobertura', '--apply')
        self.assertEqual(c, 1, d)
        self.assertTrue(any(a['regra'] == 'COB03' for a in d['achados']))
        self.assertFalse(os.path.exists(os.path.join(self.v, '_QUALIDADE', 'cobertura')))

    def ferr(self, **kw):
        f = {'id': 'FER-00000001', 'nome': 'Ferramenta Sintetica', 'areas': ['P99'], 'dominio': 'defesa', 'verificacao': {'status': 'confirmado_site'}}
        f.update(kw)
        return f

    def test_ids_ausente_e_duplicado(self):
        cob = reg()
        del cob['fabricantes'][0]['id']
        self.put(cob)
        c, d = sc(self.v, 'cobertura')
        self.assertEqual(c, 1)
        self.assertTrue(any(a['regra'] == 'COB15' for a in d['achados']))
        cob = reg(ferramentas=[self.ferr(id='FAB-00000001')])
        self.put(cob)
        c, d = sc(self.v, 'cobertura')
        self.assertTrue(any(a['regra'] == 'COB15' for a in d['achados']))  # prefixo errado
        cob = reg(ferramentas=[self.ferr(id='TEC-00000001')])
        self.put(cob)
        c, d = sc(self.v, 'cobertura')
        self.assertEqual(c, 1)

    def test_dominio_e_autorizacao(self):
        for kw in ({'exige_autorizacao': True, 'dominio': 'defesa'},
                   {'exige_autorizacao': True, 'dominio': 'operacao_industrial_real'},
                   {'dominio': 'invalido'}, {'risco': 'extremo'}, {'revisao_prevista': '2027/01/01'}):
            self.put(reg(ferramentas=[self.ferr(**kw)]))
            c, d = sc(self.v, 'cobertura')
            self.assertEqual(c, 1, kw)
            self.assertTrue(any(a['regra'] == 'COB16' for a in d['achados']), kw)
        self.put(reg(ferramentas=[self.ferr(exige_autorizacao=True, dominio='teste_autorizado')]))
        c, d = sc(self.v, 'cobertura')
        self.assertEqual(c, 0, d['achados'][:3])

    def test_p17_exige_dominio(self):
        f = self.ferr(areas=['P17.1'])
        del f['dominio']
        cob = reg(ferramentas=[f])
        cob['areas'].append({'id': 'P17.1', 'titulo': 'Sub', 'prioridade': 'media', 'destino': []})
        self.put(cob)
        c, d = sc(self.v, 'cobertura')
        self.assertEqual(c, 1)
        self.assertTrue(any(a['regra'] == 'COB16' and 'dominio' in a['msg'] for a in d['achados']))

    def test_substituida_e_solucao_e_catalogo(self):
        cob = reg(ferramentas=[self.ferr(estado_manutencao='substituido')],
                  solucoes=[{'id': 'SOL-00000001', 'nome': 'A para B', 'areas': ['P99'], 'componentes': ['Proto X', 'Inexistente'], 'verificacao': {'status': 'n/a_conceito'}}])
        self.put(cob)
        c, d = sc(self.v, 'cobertura', '--apply')
        self.assertEqual(c, 0, d['achados'][:3])
        regras = {a['regra'] for a in d['achados']}
        self.assertIn('COB17', regras)
        self.assertIn('COB18', regras)
        cat = read(os.path.join(self.v, '_QUALIDADE', 'cobertura', 'Catalogo de Ferramentas e Solucoes.md'))
        self.assertIn('FER-00000001', cat)
        self.assertIn('A para B', cat)

    def test_area_com_ponto_e_tag(self):
        rm_tree(self.v)
        self.v = make_vault(480)
        cob = reg()
        cob['areas'][0]['id'] = 'P99.1'
        cob['fabricantes'][0]['areas'] = ['P99.1']
        cob['tecnologias'][0]['areas'] = ['P99.1']
        self.put(cob)
        import re
        eq = [p for p in notes_of(self.v, 'equipamento') if '_FONTES' not in p][0]
        write(eq, re.sub(r'^tags: .*$', 'tags: [area/p99-1]', read(eq), flags=re.M))
        c, d = sc(self.v, 'cobertura')
        self.assertEqual(c, 0, d['achados'][:3])
        self.assertFalse(any(a['regra'] == 'COB10' for a in d['achados']))

    def test_autorizacao_booleano_estrito(self):
        for v in ('false', 'true', 1, 0, []):
            self.put(reg(ferramentas=[self.ferr(exige_autorizacao=v, dominio='operacao_industrial_real')]))
            c, d = sc(self.v, 'cobertura')
            self.assertEqual(c, 1, v)
            self.assertTrue(any(a['regra'] == 'COB01' for a in d['achados']), v)
        self.put(reg(ferramentas=[self.ferr(exige_autorizacao=None, dominio='operacao_industrial_real')]))
        c, d = sc(self.v, 'cobertura')
        self.assertEqual(c, 1)  # nulo nao e false: ambiguo -> reprovado
        self.put(reg(ferramentas=[self.ferr(exige_autorizacao=False, dominio='conhecimento_geral')]))
        c, d = sc(self.v, 'cobertura')
        self.assertEqual(c, 0, d['achados'][:3])

    def test_colisao_entre_tipos_de_entidade(self):
        cob = reg(ferramentas=[self.ferr(nome='Proto X')])
        self.put(cob)
        c, d = sc(self.v, 'cobertura')
        self.assertEqual(c, 1)
        self.assertTrue(any(a['regra'] == 'COB19' for a in d['achados']))
        cob['colisoes_permitidas'] = [{'nome': 'Proto X', 'tipos': ['tecnologias', 'ferramentas'], 'motivo': 'teste'}]
        self.put(cob)
        c, d = sc(self.v, 'cobertura')
        self.assertEqual(c, 0, d['achados'][:3])

    def test_campos_novos_invalidos(self):
        for kw in ({'plataformas': 'linux'}, {'mantenedor': 5}, {'revisao_prevista': '2027-02-31'}, {'revisao_prevista': 20270101}):
            self.put(reg(ferramentas=[self.ferr(**kw)]))
            c, d = sc(self.v, 'cobertura')
            self.assertEqual(c, 1, kw)
        for comp in ([None], [{'a': 1}], 'texto'):
            self.put(reg(solucoes=[{'id': 'SOL-00000001', 'nome': 'S', 'areas': ['P99'], 'componentes': comp, 'verificacao': {}}]))
            c, d = sc(self.v, 'cobertura')
            self.assertEqual(c, 1, comp)

    def test_area_com_ferramenta_nao_e_vazia(self):
        self.put(reg(fabricantes=[], tecnologias=[], ferramentas=[self.ferr()]))
        c, d = sc(self.v, 'cobertura')
        self.assertFalse(any(a['regra'] == 'COB13' for a in d['achados']))

    def test_rollback_incompleto_e_reportado(self):
        self.put(reg())
        c, d = sc(self.v, 'cobertura', '--apply')
        self.assertEqual(c, 0, d)
        real = os.replace
        import unittest.mock as m

        def falha(a, b, *k):
            if str(b).endswith('Lacunas e Prioridades.md'):
                raise OSError('simulado')
            return real(a, b, *k)
        cob = reg()
        cob['fabricantes'][0]['aliases'] = ['Acme', 'Acme Outro']
        self.put(cob)
        with m.patch('cmd_cobertura.os.replace', falha), m.patch('cmd_cobertura.write_atomic', side_effect=OSError('rollback falhou')):
            c, d = sc(self.v, 'cobertura', '--apply')
        self.assertEqual(c, 1)
        msg = ' '.join(a['msg'] for a in d['achados'] if a['regra'] == 'COB14')
        self.assertIn('rollback incompleto', msg)

    def test_operacao_real_exige_lista_explicita(self):
        # ferramenta comum com autorizacao falsa em operacao real: so com entrada explicita
        f = self.ferr(exige_autorizacao=False, dominio='operacao_industrial_real', no_kali=False)
        self.put(reg(ferramentas=[f]))
        c, d = sc(self.v, 'cobertura')
        self.assertEqual(c, 1)
        self.put(reg(ferramentas=[f], ferramentas_permitidas_em_operacao_real=[{'id': 'FER-00000001', 'motivo': 'ferramenta de programacao de IHM'}]))
        c, d = sc(self.v, 'cobertura')
        self.assertEqual(c, 0, d['achados'][:3])
        self.put(reg(ferramentas=[f], ferramentas_permitidas_em_operacao_real=[{'id': 'FER-00000001', 'motivo': '  '}]))
        c, d = sc(self.v, 'cobertura')
        self.assertEqual(c, 1)
        self.put(reg(ferramentas=[f], ferramentas_permitidas_em_operacao_real=[{'id': 'FER-99999999', 'motivo': 'x'}]))
        c, d = sc(self.v, 'cobertura')
        self.assertEqual(c, 1)

    def test_ofensiva_nunca_em_operacao_real_mesmo_na_lista(self):
        for kw in ({'no_kali': True}, {'areas': ['P17.3']}):
            f = self.ferr(exige_autorizacao=False, dominio='operacao_industrial_real', **kw)
            cob = reg(ferramentas=[f], ferramentas_permitidas_em_operacao_real=[{'id': 'FER-00000001', 'motivo': 'tentativa'}])
            cob['areas'].append({'id': 'P17.3', 'titulo': 'X', 'prioridade': 'media', 'destino': []})
            self.put(cob)
            c, d = sc(self.v, 'cobertura')
            self.assertEqual(c, 1, kw)
            self.assertTrue(any(a['regra'] == 'COB16' and 'ofensiva' in a['msg'] for a in d['achados']), kw)

    def test_excecao_de_colisao_exige_motivo_e_forma(self):
        for exc in ({'nome': 'Proto X', 'tipos': ['tecnologias', 'ferramentas'], 'motivo': ''}, {'nome': 'Proto X', 'tipos': ['tecnologias'], 'motivo': 'm'},
                    {'nome': 'Proto X', 'tipos': ['tecnologias', 'inventada'], 'motivo': 'm'}, 'texto'):
            cob = reg(ferramentas=[self.ferr(nome='Proto X')])
            cob['colisoes_permitidas'] = [exc]
            self.put(cob)
            c, d = sc(self.v, 'cobertura')
            self.assertEqual(c, 1, exc)

    def test_origem_kali_por_varios_sinais_bloqueia_operacao_real(self):
        base = dict(exige_autorizacao=False, dominio='operacao_industrial_real')
        perm = [{'id': 'FER-00000001', 'motivo': 'tentativa de contorno'}]
        casos = [dict(base),                                    # sem no_kali explicito: presumido Kali
                 dict(base, no_kali=None),
                 dict(base, no_kali=False, pacote_kali='nmap'),
                 dict(base, no_kali=False, url_kali='https://x/'),
                 dict(base, no_kali=False, metapacotes_kali=['kali-tools-web']),
                 dict(base, no_kali=False, verificacao={'status': 'listado_catalogo_oficial_kali'}),
                 dict(base, no_kali=False, verificacao={'status': 'confirmado_site', 'fonte_kali': {'status': 'listado_catalogo_oficial_kali'}})]
        for kw in casos:
            self.put(reg(ferramentas=[self.ferr(**kw)], ferramentas_permitidas_em_operacao_real=perm))
            c, d = sc(self.v, 'cobertura')
            self.assertEqual(c, 1, kw)
        for kw in (dict(base, no_kali='false'), dict(base, no_kali=0)):
            self.put(reg(ferramentas=[self.ferr(**kw)], ferramentas_permitidas_em_operacao_real=perm))
            c, d = sc(self.v, 'cobertura')
            self.assertEqual(c, 1, kw)
            self.assertTrue(any(a['regra'] == 'COB01' for a in d['achados']), kw)

    def test_registro_ausente(self):
        c, d = sc(self.v, 'cobertura')
        self.assertEqual(c, 1)


if __name__ == '__main__':
    unittest.main()
