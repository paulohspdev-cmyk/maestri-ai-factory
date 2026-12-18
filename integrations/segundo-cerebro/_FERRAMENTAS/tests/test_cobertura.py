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

    def test_registro_ausente(self):
        c, d = sc(self.v, 'cobertura')
        self.assertEqual(c, 1)


if __name__ == '__main__':
    unittest.main()
