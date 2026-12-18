"""estrutura, metadados (R01-R08), ids, duplicados, links, anexos, consistencia - todos em sandbox sintetico."""
import os
import re
import shutil
import unittest

import helpers
from helpers import edit, make_vault, msgs, notes_of, read, rm_tree, sc, write


class Base(unittest.TestCase):
    def setUp(self):
        self.v = make_vault(480)

    def tearDown(self):
        rm_tree(self.v)

    def one(self, tipo=None):
        return [p for p in notes_of(self.v, tipo) if '_FONTES' not in p][0]


class TestEstrutura(Base):
    def test_ok(self):
        c, d = sc(self.v, 'estrutura')
        self.assertEqual(c, 0, d['achados'])
        self.assertEqual(d['erros'], 0)

    def test_ausentes(self):
        shutil.rmtree(os.path.join(self.v, '09_MIKROTIK', '03_Wireless_e_Radio'))
        shutil.rmtree(os.path.join(self.v, '12_PROGRAMACAO'))
        shutil.rmtree(os.path.join(self.v, '_TEMPLATES'))
        os.remove(os.path.join(self.v, '00 Início.md'))
        c, d = sc(self.v, 'estrutura')
        self.assertEqual(c, 1)
        txt = ' | '.join(a['arquivo'] + ' ' + a['msg'] for a in d['achados'])
        for esperado in ('03_Wireless_e_Radio', '12_PROGRAMACAO', '_TEMPLATES', 'Home ausente'):
            self.assertIn(esperado, txt)

    def test_pasta_fora_da_taxonomia(self):
        os.makedirs(os.path.join(self.v, '02_ENGENHARIA_ELETRICA', '99_Intrusa'))
        os.makedirs(os.path.join(self.v, '02_ENGENHARIA_ELETRICA', '01_Fundamentos', 'terceiro_nivel'))
        c, d = sc(self.v, 'estrutura')
        self.assertEqual(c, 1)
        self.assertEqual(len(msgs(d, 'R07')), 2)


class TestMetadados(Base):
    def run_md(self):
        return sc(self.v, 'metadados')

    def test_limpo(self):
        c, d = self.run_md()
        self.assertEqual(c, 0, d['achados'][:5])
        self.assertGreater(d["dados"]["notas_verificadas"], 200)

    def test_R01_formato_e_prefixo(self):
        p = self.one('equipamento')
        txt = read(p)
        i = [l for l in txt.split('\n') if l.startswith('id: ')][0]
        edit(p, i, 'id: SC-EQP-abc')
        c, d = self.run_md()
        self.assertTrue(any('formato invalido' in a['msg'] for a in msgs(d, 'R01')))
        edit(p, 'id: SC-EQP-abc', 'id: SC-PRO-ABCDEFGH')
        c, d = self.run_md()
        self.assertTrue(any('prefixo' in a['msg'] for a in msgs(d, 'R01')))
        edit(p, 'id: SC-PRO-ABCDEFGH', 'id: SC-EQP-ABCDEFGI')  # I nao existe em Crockford? (I excluido)
        c, d = self.run_md()
        self.assertTrue(any('formato invalido' in a['msg'] for a in msgs(d, 'R01')))

    def test_R03_nome_titulo(self):
        p = self.one('equipamento')
        os.rename(p, os.path.join(os.path.dirname(p), 'Outro nome.md'))
        c, d = self.run_md()
        self.assertEqual(len(msgs(d, 'R03')), 1)
        p2 = self.one('protocolo')
        edit(p2, 'titulo: "', 'titulo: "Com#hash ', 1)
        os.rename(p2, os.path.join(os.path.dirname(p2), 'Com#hash X.md'))
        c, d = self.run_md()
        self.assertTrue(any('proibidos' in a['msg'] for a in msgs(d, 'R03')))

    def test_R04_campos_enums_datas(self):
        p = self.one('norma')
        edit(p, 'ciclo_vida: ', 'ciclo_vida: inventado\nxx: ')  # enum invalido + campo fora do esquema
        edit(p, 'criado: 2026-01-15', 'criado: 2026-13-45')
        edit(p, 'tags: [', 'tags: [Maiusculo, ')
        c, d = self.run_md()
        m = ' | '.join(a['msg'] for a in msgs(d, 'R04'))
        self.assertIn('ciclo_vida invalido', m)
        self.assertIn('data invalida', m)
        self.assertIn('tag invalida', m)
        q = self.one('erro')
        txt = read(q)
        edit(q, 'confidencialidade: interno\n', '')
        edit(q, 'tipo: erro\n', 'tipo: invalido\n')
        c, d = self.run_md()
        m = ' | '.join(a['msg'] for a in msgs(d, 'R04'))
        self.assertIn('campo obrigatorio ausente: confidencialidade', m)
        self.assertIn('tipo invalido', m)

    def test_R04_frontmatter_ausente_e_sintaxe(self):
        p = self.one('software')
        write(p, '# sem frontmatter\n')
        q = self.one('ferramenta')
        edit(q, 'tags: [', 'tags: [[')
        c, d = self.run_md()
        m = ' | '.join(a['msg'] for a in msgs(d, 'R04'))
        self.assertIn('sem frontmatter', m)
        self.assertIn('frontmatter invalido', m)

    def test_R05_validacao_sem_fonte(self):
        import re
        p = self.one('procedimento')
        t = read(p)
        t = re.sub(r'validacao: \w+', 'validacao: documentado', t)
        t = re.sub(r'fontes: \[.*\]', 'fontes: []', t)
        t = re.sub(r'revisor: .*', 'revisor: ', t)
        t = re.sub(r'revisado: .*', 'revisado: ', t)
        write(p, t)
        c, d = self.run_md()
        self.assertEqual(len(msgs(d, 'R05')), 3, d['achados'][:5])

    def test_R07_pasta_e_categoria(self):
        p = self.one('codigo')
        edit(p, 'categoria: "', 'categoria: "9', 1)  # '9xx' inexistente
        c, d = self.run_md()
        self.assertTrue(any('inexistente' in a['msg'] for a in msgs(d, 'R07')))
        q = self.one('manual')
        dest = os.path.join(self.v, '31_FABRICANTES_E_FORNECEDORES', '01_Fabricantes', os.path.basename(q))
        shutil.move(q, dest)
        c, d = self.run_md()
        self.assertTrue(any('exige pasta' in a['msg'] for a in msgs(d, 'R07')))

    def test_admin_e_templates_nao_exigem_ficha(self):
        write(os.path.join(self.v, '_GOVERNANCA', 'Nota livre.md'), '# livre\nsem frontmatter\n')
        write(os.path.join(self.v, '_TEMPLATES', 'Qualquer.md'), 'sem fm')
        write(os.path.join(self.v, '_REVISAO', 'p.md'), 'sem fm')
        write(os.path.join(self.v, '.obsidian', 'x.md'), 'sem fm')
        write(os.path.join(self.v, '_FERRAMENTAS', 'doc.md'), 'sem fm')
        c, d = self.run_md()
        self.assertEqual(c, 0, d['achados'][:3])

    def test_fonte_sem_frontmatter_e_erro(self):
        write(os.path.join(self.v, '_FONTES', 'Sem fm.md'), 'oi')
        c, d = self.run_md()
        self.assertEqual(c, 1)

    def test_aspas_categoria_aviso(self):
        p = self.one('checklist')
        txt = read(p)
        import re
        m = re.search(r'categoria: "(\d\d)"', txt)
        edit(p, m.group(0), 'categoria: ' + m.group(1))
        c, d = self.run_md()
        self.assertTrue(any('entre aspas' in a['msg'] for a in msgs(d, 'R04', 'aviso')))


class TestIdsDuplicados(Base):
    def test_ids_duplicados(self):
        a, b = notes_of(self.v)[:2]
        ida = [l for l in read(a).split('\n') if l.startswith('id: ')][0]
        idb = [l for l in read(b).split('\n') if l.startswith('id: ')][0]
        edit(b, idb, ida)
        c, d = sc(self.v, 'ids')
        self.assertEqual(c, 1)
        self.assertEqual(d['dados']['duplicados'], 1)

    def test_id_reservado_da_home(self):
        a = notes_of(self.v)[0]
        i = [l for l in read(a).split('\n') if l.startswith('id: ')][0]
        edit(a, i, 'id: SC-MOC-00000001')
        c, d = sc(self.v, 'ids')
        self.assertEqual(c, 1)

    def test_limpo(self):
        c, d = sc(self.v, 'ids')
        self.assertEqual(c, 0)

    def test_nomes_duplicados_R02(self):
        p = notes_of(self.v)[0]
        base = os.path.basename(p)
        # mesmo nome em outra pasta (maiusculas/acentos) inclusive administrativa
        write(os.path.join(self.v, '_GOVERNANCA', base.upper().replace('.MD', '.md')), 'x')
        c, d = sc(self.v, 'duplicados')
        self.assertEqual(c, 1)
        self.assertEqual(len(msgs(d, 'R02')), 1)

    def test_nomes_duplicados_acento(self):
        write(os.path.join(self.v, '_GOVERNANCA', 'Início Teste.md'), 'a')
        write(os.path.join(self.v, '_INDICES', 'INICIO TESTE.md'), 'b')
        c, d = sc(self.v, 'duplicados')
        self.assertEqual(len(msgs(d, 'R02')), 1)

    def test_conteudo_identico_e_quase_duplicata(self):
        a, b = notes_of(self.v)[:2]
        corpo = 'Texto longo identico para teste de duplicidade de conteudo entre duas notas.\n' * 3
        for p in (a, b):
            t = read(p)
            fmend = t.index('\n---\n', 4) + 5
            write(p, t[:fmend] + '\n' + corpo)
        write(os.path.join(self.v, '_FONTES', 'Alfa Beta.md'),
              read(os.path.join(self.v, '_FONTES', sorted(os.listdir(os.path.join(self.v, '_FONTES')))[0])).replace('Fonte sintetica 00000', 'Alfa Beta'))
        c, d = sc(self.v, 'duplicados')
        self.assertTrue(any('corpo identico' in a['msg'] for a in msgs(d, 'DUP')))


class TestLinks(Base):
    def test_limpo(self):
        c, d = sc(self.v, 'links')
        self.assertEqual(c, 0, d['achados'][:5])

    def test_quebrado_e_ambiguo(self):
        p = self.one('equipamento')
        with open(p, 'a', encoding='utf-8', newline='') as f:
            f.write('\nlink quebrado [[Nao Existe Aqui]] e [[MOC 02.01 Fundamentos|alias]] e [[MOC 02 Engenharia Eletrica#Sec]]\n')
        c, d = sc(self.v, 'links')
        self.assertEqual(c, 1)
        self.assertEqual(len(msgs(d, 'R08', 'erro')), 1)
        # ambiguo: duas notas com o mesmo nome base em pastas diferentes
        q = self.one('protocolo')
        nome = os.path.basename(q)[:-3]
        write(os.path.join(self.v, '_INDICES', nome + '.md'), 'dup')
        with open(p, 'a', encoding='utf-8', newline='') as f:
            f.write('[[%s]]\n' % nome)
        c, d = sc(self.v, 'links')
        self.assertTrue(any('ambiguo' in a['msg'] for a in msgs(d, 'R08')))
        # caminho qualificado desfaz a ambiguidade
        edit(p, '[[%s]]\n' % nome, '[[_INDICES/%s]]\n' % nome)
        c, d = sc(self.v, 'links')
        rel_p = os.path.relpath(p, self.v).replace('\\', '/')
        self.assertFalse(any('ambiguo' in a['msg'] and nome in a['msg'] and a['arquivo'] == rel_p for a in msgs(d, 'R08')))

    def test_links_em_codigo_e_comentario_ignorados(self):
        p = self.one('equipamento')
        with open(p, 'a', encoding='utf-8', newline='') as f:
            f.write('\n`[[inline quebrado]]`\n```\n[[bloco quebrado]]\n```\n%% [[comentario quebrado]] %%\n')
        c, d = sc(self.v, 'links')
        self.assertEqual(c, 0, d['achados'][:3])

    def test_orfa_e_relacoes_invalidas(self):
        p = self.one('equipamento')
        t = read(p)
        t = re.sub(r'relacionados: \[.*\]', 'relacionados: []', t)
        write(p, t)
        alvo = os.path.basename(p)[:-3]
        for q in notes_of(self.v):  # remove links de entrada gerados aleatoriamente
            if q != p and '[[%s' % alvo in read(q):
                write(q, re.sub(r'\[\[%s(\|[^\]]*)?\]\]' % re.escape(alvo), 'x', read(q)))
        c, d = sc(self.v, 'links')
        self.assertTrue(any(a['arquivo'] == os.path.relpath(p, self.v).replace('\\', '/') for a in msgs(d, 'R09')))
        edit(p, 'relacionados: []', 'relacionados: ["[[Fantasma]]", "texto solto"]\nfabricante: "[[Fab Inexistente]]"' if False else 'relacionados: ["[[Fantasma]]"]')
        edit(p, 'fabricante: ', 'fabricante: "[[Fab Inexistente]]"')
        c, d = sc(self.v, 'links')
        m = ' | '.join(a['msg'] for a in msgs(d, 'R08'))
        self.assertIn('relacionados com link quebrado', m)
        self.assertIn('fabricante nao resolve', m)

    def test_R06_evidencia(self):
        p = self.one('equipamento')
        import re
        t = read(p)
        t = re.sub(r'validacao: \w+', 'validacao: validado_campo', t)
        t = re.sub(r'relacionados: \[.*\]', 'relacionados: ["[[MOC 02 Engenharia Eletrica]]"]', t)
        t = re.sub(r'fontes: \[.*\]', 'fontes: []', t)
        write(p, t)
        c, d = sc(self.v, 'links')
        self.assertTrue(msgs(d, 'R06'))
        ev = [x for x in notes_of(self.v) if 'Laboratorio' in x][0]
        nome = os.path.basename(ev)[:-3]
        edit(p, 'relacionados: [', 'relacionados: ["[[%s]]", ' % nome)
        c, d = sc(self.v, 'links')
        self.assertFalse(msgs(d, 'R06'))

    def test_fonte_inexistente(self):
        p = self.one('equipamento')
        import re
        t = re.sub(r'fontes: \[.*\]', 'fontes: ["SC-FNT-ZZZZZZZZ"]', read(p))
        write(p, t)
        c, d = sc(self.v, 'links')
        self.assertTrue(any('nao existe no vault' in a['msg'] for a in msgs(d, 'R05')))


class TestAnexos(Base):
    def test_anexos(self):
        a = os.path.join(self.v, '_ANEXOS')
        write(os.path.join(a, 'x.png'), 'AAAA')
        write(os.path.join(a, 'y.png'), 'AAAA')   # hash duplicado
        write(os.path.join(a, 'orfao.pdf'), 'PDF')
        p = self.one('equipamento')
        with open(p, 'a', encoding='utf-8', newline='') as f:
            f.write('\n![[x.png]] ![[faltando.png]] ![](../../_ANEXOS/y.png) ![](nada/existe.jpg)\n')
        c, d = sc(self.v, 'anexos')
        self.assertEqual(c, 1)
        m = ' | '.join(a_['msg'] for a_ in d['achados'])
        self.assertIn('inexistente: [[faltando.png]]', m)
        self.assertIn('inexistente: (nada/existe.jpg)', m)
        self.assertIn('nao referenciado', m)
        self.assertIn('conteudo identico', m)
        self.assertEqual(len([x for x in d['achados'] if x['nivel'] == 'erro']), 2)


class TestConsistencia(Base):
    def test_moc_ausente_e_template_com_fabricante(self):
        c, d = sc(self.v, 'consistencia')
        self.assertEqual(c, 0, [a for a in d['achados'] if a['nivel'] != 'info'][:5])
        os.remove(os.path.join(self.v, '09_MIKROTIK', 'MOC 09 Mikrotik.md'))
        tp = os.path.join(self.v, '_TEMPLATES', 'Template - Equipamento.md')
        with open(tp, 'a', encoding='utf-8', newline='') as f:
            f.write('\nExemplo: ' + 'Mikro' + 'Tik ' + 'Router' + 'OS\n')
        c, d = sc(self.v, 'consistencia')
        self.assertEqual(c, 1)
        m = ' | '.join(a['msg'] for a in d['achados'])
        self.assertIn('MOC 09', m)
        self.assertIn('fabricante/produto', m)

    def test_base_invalida(self):
        write(os.path.join(self.v, '_INDICES', 'Ok.base'), 'filters:\n  and:\n    - tipo == "x"\nviews:\n  - type: table\n    name: "A"\n    order:\n      - file.name\n      - validacao\n')
        write(os.path.join(self.v, '_INDICES', 'PropRuim.base'), 'views:\n  - type: table\n    name: "A"\n    order:\n      - propriedade_inexistente\n')
        write(os.path.join(self.v, '_INDICES', 'YamlRuim.base'), 'views:\n  - type: table\n  name: [\n')
        c, d = sc(self.v, 'consistencia')
        m = [a for a in d['achados'] if a['regra'] == 'BASE' and a['nivel'] == 'erro']
        arqs = {a['arquivo'] for a in m}
        self.assertIn('_INDICES/PropRuim.base', arqs)
        self.assertIn('_INDICES/YamlRuim.base', arqs)
        self.assertNotIn('_INDICES/Ok.base', arqs)


if __name__ == '__main__':
    unittest.main()
