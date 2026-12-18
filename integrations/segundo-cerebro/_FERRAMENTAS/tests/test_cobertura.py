import json
import os
import unittest

from helpers import make_vault, notes_of, read, rm_tree, sc, write
import common


def reg(**kw):
    base = {'versao': 2, 'secoes_prompt': [{'id': 'P%02d' % i, 'titulo': 't', 'natureza': 'projeto'} for i in range(1, 34)],
            'areas': [{'id': 'P99', 'titulo': 'Sintetica', 'prioridade': 'alta', 'destino': []}],
            'fabricantes': [{'nome': 'Acme Sintetico', 'aliases': ['Acme'], 'areas': ['P99'], 'familias': [{'nome': 'Linha Z'}],
                             'verificacao': {'status': 'confirmado_site'}}],
            'tecnologias': [{'nome': 'Proto X', 'areas': ['P99'], 'verificacao': {'status': 'confirmado_site'}}],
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
        cob['fabricantes'].append({'nome': 'Acme', 'areas': ['P98'], 'verificacao': {'status': 'confirmado_site'}})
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
        cob['fabricantes'].append({'nome': 'Outra', 'slug': 'acme-sintetico', 'areas': ['P99'], 'verificacao': {'status': 'confirmado_site'}})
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

    def test_registro_ausente(self):
        c, d = sc(self.v, 'cobertura')
        self.assertEqual(c, 1)


if __name__ == '__main__':
    unittest.main()
