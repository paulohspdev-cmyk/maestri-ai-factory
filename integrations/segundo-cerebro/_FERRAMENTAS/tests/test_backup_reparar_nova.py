import hashlib
import json
import os
import shutil
import unittest
import zipfile

import helpers
from helpers import edit, make_vault, msgs, notes_of, read, rm_tree, sc, write
import common


class TestBackup(unittest.TestCase):
    def setUp(self):
        self.v = make_vault(480)
        self.dest = self.v + '-bkp'
        os.makedirs(self.dest)
        write(os.path.join(self.v, '.obsidian', 'app.json'), '{"a": 1}')
        write(os.path.join(self.v, '.obsidian', 'workspace.json'), '{"estado": 1}')
        write(os.path.join(self.v, '.git', 'x'), 'git')
        write(os.path.join(self.v, '_FERRAMENTAS', '__pycache__', 'a.pyc'), 'x')

    def tearDown(self):
        rm_tree(self.v)
        shutil.rmtree(self.dest, ignore_errors=True)

    def backup(self):
        c, d = sc(self.v, 'backup', '--dest', self.dest)
        self.assertEqual(c, 0, d)
        return d['dados']['zip']

    def test_backup_conteudo_e_restauracao(self):
        z = self.backup()
        self.assertTrue(os.path.isfile(z) and os.path.isfile(z + '.sha256') and os.path.isfile(z[:-4] + '.manifest.json'))
        with zipfile.ZipFile(z) as zf:
            nomes = zf.namelist()
        self.assertIn('.obsidian/app.json', nomes)
        self.assertIn('MANIFEST.json', nomes)
        self.assertFalse(any(n.startswith('.git/') or 'workspace' in n or '__pycache__' in n for n in nomes))
        c, d = sc(self.v, 'restaurar-teste', '--dest', self.dest)
        self.assertEqual(c, 0, d['achados'][-5:])
        self.assertTrue(d['dados']['copia_removida'])
        self.assertEqual(d['dados']['estrutura_erros'], 0)
        self.assertEqual(d['dados']['metadados_erros'], 0)

    def test_corrupcao_de_1_byte_no_zip_detectada(self):
        z = self.backup()
        c, d = sc(self.v, 'restaurar-teste', '--zip', z)
        self.assertEqual(c, 0)
        # (a) 1 byte alterado, .sha256 antigo -> falha pelo hash do ZIP
        raw = bytearray(open(z, 'rb').read())
        raw[len(raw) // 2] ^= 0x01
        z2 = os.path.join(self.dest, 'sc-20000101-000001.zip')
        open(z2, 'wb').write(bytes(raw))
        shutil.copy(z + '.sha256', z2 + '.sha256')
        c, d = sc(self.v, 'restaurar-teste', '--zip', z2, '--hash-esperado', common.sha256_file(z2))
        self.assertEqual(c, 1)
        self.assertTrue(any('sha256 do ZIP diverge' in a['msg'] for a in d['achados']))
        # (b) atacante/erro recalcula o .sha256 -> falha por CRC/manifesto
        h = hashlib.sha256(bytes(raw)).hexdigest()
        open(z2 + '.sha256', 'w').write('%s  %s\n' % (h, os.path.basename(z2)))
        c, d = sc(self.v, 'restaurar-teste', '--zip', z2, '--hash-esperado', h)
        self.assertEqual(c, 1)
        self.assertTrue(any(a['regra'] == 'RST' and a['nivel'] == 'erro' for a in d['achados']), d['achados'])

    def test_corrupcao_semantica_detectada_pelo_manifesto(self):
        """ZIP integro (CRC ok) mas com 1 byte de uma nota trocado: manifesto/hash acusa."""
        z = self.backup()
        z2 = os.path.join(self.dest, 'sc-20000101-000002.zip')
        with zipfile.ZipFile(z) as zin, zipfile.ZipFile(z2, 'w', zipfile.ZIP_DEFLATED) as zout:
            for i, info in enumerate(zin.infolist()):
                data = zin.read(info.filename)
                if info.filename.endswith('.md') and i == 5:
                    data = bytearray(data)
                    data[-1] ^= 0x01
                    data = bytes(data)
                zout.writestr(info.filename, data)
        h = common.sha256_file(z2)
        open(z2 + '.sha256', 'w').write('%s  %s\n' % (h, os.path.basename(z2)))
        c, d = sc(self.v, 'restaurar-teste', '--zip', z2, '--hash-esperado', h)
        self.assertEqual(c, 1)
        self.assertTrue(any('hash diverge do manifesto' in a['msg'] for a in d['achados']), d['achados'][-3:])

    def test_zip_slip_recusado(self):
        z = os.path.join(self.dest, 'sc-20000101-000003.zip')
        with zipfile.ZipFile(z, 'w') as zf:
            zf.writestr('MANIFEST.json', '{"arquivos": []}')
            zf.writestr('../fuga.txt', 'x')
        open(z + '.sha256', 'w').write('%s  x\n' % common.sha256_file(z))
        c, d = sc(self.v, 'restaurar-teste', '--zip', z, '--hash-esperado', common.sha256_file(z))
        self.assertEqual(c, 1)
        self.assertFalse(os.path.exists(os.path.join(os.path.dirname(self.dest), 'fuga.txt')))

    def test_retencao(self):
        import time
        for i in range(3):
            c, d = sc(self.v, 'backup', '--dest', self.dest, '--manter', '2')
            self.assertEqual(c, 0)
            time.sleep(1.1)
        zips = [f for f in os.listdir(self.dest) if f.endswith('.zip')]
        self.assertEqual(len(zips), 2)


class TestReparar(unittest.TestCase):
    def setUp(self):
        self.v = make_vault(480)

    def tearDown(self):
        rm_tree(self.v)

    def estraga(self):
        a, c3 = notes_of(self.v, 'equipamento')[:2]
        c, d = sc(self.v, 'nova-nota', 'equipamento', 'Isolada Para Renomear', '--cat', '02', '--sub', '01', '--apply')
        b = os.path.join(self.v, '02_ENGENHARIA_ELETRICA', '01_Fundamentos', 'Isolada Para Renomear.md')
        edit(a, 'ciclo_vida: ', 'xciclo: ')           # remove ciclo_vida
        edit(b, 'titulo: "Isolada', 'titulo: "Isolada Renomeada')
        os.remove(os.path.join(self.v, '_QUALIDADE', 'ids_emitidos.txt'))
        edit(c3, 'id: ', 'idx: ')                       # id ausente
        import re
        d = notes_of(self.v, 'norma')[0]
        t = read(d)
        m = re.search(r'categoria: "(\d\d)"', t)
        edit(d, m.group(0), 'categoria: 7')           # categoria divergente da pasta
        return a, b, c3, d

    def test_dry_run_nao_altera_nada(self):
        self.estraga()
        antes = common.tree_hash(self.v)
        c, d = sc(self.v, 'reparar')
        self.assertEqual(antes, common.tree_hash(self.v))
        self.assertGreater(d['dados']['acoes_metadados'], 0)
        self.assertGreaterEqual(d['dados']['renomeacoes'], 1)
        self.assertFalse(d['dados']['aplicado'])
        # id existente de nota sem id: nada reservado no dry-run
        self.assertFalse(os.path.exists(os.path.join(self.v, '_QUALIDADE', 'ids_emitidos.txt')))

    def test_apply_corrige_e_nao_remove(self):
        self.estraga()
        def arquivos():
            return {os.path.relpath(os.path.join(dp, f), self.v) for dp, _, fs in os.walk(self.v) for f in fs}
        antes = arquivos()
        c, d = sc(self.v, 'reparar', '--apply', '--saida', self.v + '-rep')
        self.assertEqual(c, 0, d['achados'][-5:])
        depois = arquivos()
        removidos = antes - depois
        # unico "desaparecimento" permitido: o rename (arquivo reaparece com o novo nome); nada e apagado
        self.assertEqual(len(removidos), 1, removidos)
        self.assertEqual(len(depois - antes), 2)  # novo nome + ids_emitidos.txt (ledger recriado)
        self.assertTrue(os.path.isfile(os.path.join(self.v, '02_ENGENHARIA_ELETRICA', '01_Fundamentos', 'Isolada Renomeada Para Renomear.md')))
        c, d = sc(self.v, 'metadados')
        self.assertEqual(c, 0, d['achados'][:5])
        c, d = sc(self.v, 'reparar')
        self.assertEqual(d['dados']['acoes_metadados'], 0)
        self.assertEqual(d['dados']['renomeacoes'], 0)
        shutil.rmtree(self.v + '-rep', ignore_errors=True)


class TestNovaNota(unittest.TestCase):
    def setUp(self):
        self.v = make_vault(480)

    def tearDown(self):
        rm_tree(self.v)

    def test_dry_run_e_apply(self):
        antes = common.tree_hash(self.v)
        c, d = sc(self.v, 'nova-nota', 'equipamento', 'Equipamento Teste Novo', '--cat', '09', '--sub', '01')
        self.assertEqual(c, 0)
        self.assertEqual(antes, common.tree_hash(self.v))
        c, d = sc(self.v, 'nova-nota', 'equipamento', 'Equipamento Teste Novo', '--cat', '09', '--sub', '01', '--apply')
        self.assertEqual(c, 0, d)
        p = os.path.join(self.v, '09_MIKROTIK', '01_Roteadores', 'Equipamento Teste Novo.md')
        t = read(p)
        self.assertIn('id: SC-EQP-', t)
        self.assertIn('categoria: "09"', t)
        self.assertNotIn('\r', t)
        c, d = sc(self.v, 'metadados')
        self.assertEqual(c, 0, d['achados'][:3])
        # duplicado recusado, nada sobrescrito
        c, d = sc(self.v, 'nova-nota', 'equipamento', 'equipamento teste novo', '--cat', '02', '--sub', '01', '--apply')
        self.assertEqual(c, 1)
        self.assertTrue(msgs(d, 'R02'))

    def test_validacoes_de_entrada(self):
        for args in (('equipamento', 'Titulo/ruim', '--cat', '09'), ('equipamento', 'T', '--cat', '77'),
                     ('equipamento', 'T', '--cat', '09', '--sub', '99'), ('inexistente', 'T', '--cat', '09')):
            c, d = sc(self.v, 'nova-nota', *args, '--apply')
            self.assertIn(c, (1, 2), args)
        self.assertEqual(len(notes_of(self.v, 'inexistente')), 0)

    def test_fonte_em__FONTES(self):
        c, d = sc(self.v, 'nova-nota', 'fonte', 'Fonte Nova X', '--apply')
        self.assertEqual(c, 0, d)
        self.assertTrue(os.path.isfile(os.path.join(self.v, '_FONTES', 'Fonte Nova X.md')))
        c, d = sc(self.v, 'metadados')
        self.assertEqual(c, 0, d['achados'][:3])


if __name__ == '__main__':
    unittest.main()
