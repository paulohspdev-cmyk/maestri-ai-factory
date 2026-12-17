"""Rodada 3 (N-G21/N-G17): aceite de risco com mitigacao - hash guardado fora, autenticidade explicita."""
import json
import os
import shutil
import subprocess
import sys
import unittest

import helpers
from helpers import SC_PY, make_vault, msgs, read, rm_tree, sc
import common


class TestAutenticidade(unittest.TestCase):
    def setUp(self):
        self.v = make_vault(480)
        self.dest = self.v + '-bkp'
        os.makedirs(self.dest)
        self.indep = self.v + '-indep'       # "midia independente" simulada
        os.makedirs(self.indep)

    def tearDown(self):
        rm_tree(self.v)
        shutil.rmtree(self.dest, ignore_errors=True)
        shutil.rmtree(self.indep, ignore_errors=True)

    def backup(self):
        c, d = sc(self.v, 'backup', '--dest', self.dest)
        self.assertEqual(c, 0)
        return d

    def test_backup_imprime_em_destaque_e_grava_instrucao(self):
        r = subprocess.run([sys.executable, '-I', SC_PY, 'backup', '--vault', self.v, '--dest', self.dest],
                           capture_output=True, text=True, encoding='utf-8')
        self.assertEqual(r.returncode, 0, r.stderr)
        h = [l for l in r.stdout.splitlines() if 'GUARDE FORA DA MAQUINA' in l]
        self.assertEqual(len(h), 1, r.stdout)
        self.assertRegex(h[0], r'sha256 [0-9a-f]{64}')
        self.assertIn('papel, outro PC, cofre', h[0])
        self.assertIn('--hash-esperado', r.stdout)
        ent = json.loads(read(os.path.join(self.v, '_QUALIDADE', 'backups.jsonl')).splitlines()[-1])
        self.assertIn(ent['sha256'], h[0])
        self.assertIn('GUARDE FORA DA MAQUINA', ent['guardar_fora'])
        self.assertIn(ent['sha256'], ent['guardar_fora'])

    def test_sem_canal_independente_avisa_e_exit_0(self):
        d = self.backup()
        c, r = sc(self.v, 'restaurar-teste', '--zip', d['dados']['zip'])
        self.assertEqual(c, 0, r['achados'][-3:])
        av = [a['msg'] for a in msgs(r, 'RST', 'aviso')]
        self.assertTrue(any('so detecta corrupcao acidental' in m and 'NAO autentica' in m for m in av), av)
        self.assertEqual(r['dados']['autenticidade'], 'NAO VERIFICADA')
        self.assertTrue(any(a['msg'] == 'autenticidade: NAO VERIFICADA' for a in r['achados']))

    def test_cli_resumo_texto(self):
        d = self.backup()
        out = subprocess.run([sys.executable, '-I', SC_PY, 'restaurar-teste', '--vault', self.v, '--zip', d['dados']['zip']],
                             capture_output=True, text=True, encoding='utf-8')
        self.assertEqual(out.returncode, 0)
        self.assertIn('autenticidade: NAO VERIFICADA', out.stdout)

    def test_hash_esperado_correto_confirma(self):
        d = self.backup()
        c, r = sc(self.v, 'restaurar-teste', '--zip', d['dados']['zip'], '--hash-esperado', d['dados']['sha256'])
        self.assertEqual(c, 0)
        self.assertEqual(r['dados']['autenticidade'], 'confirmada pelo hash informado')
        self.assertTrue(any(a['msg'] == 'autenticidade: confirmada pelo hash informado' for a in r['achados']))
        self.assertFalse(any('NAO autentica' in a['msg'] for a in r['achados']))

    def test_hash_esperado_errado_falha(self):
        d = self.backup()
        c, r = sc(self.v, 'restaurar-teste', '--zip', d['dados']['zip'], '--hash-esperado', 'f' * 64)
        self.assertEqual(c, 1)
        self.assertNotIn('confirmada', r['dados']['autenticidade'])

    def test_registro_externo_informado_em_midia_independente(self):
        d = self.backup()
        ext = os.path.join(self.indep, 'meus-hashes.jsonl')
        shutil.copy(os.path.join(self.dest, 'registro-hashes.jsonl'), ext)       # copia levada para fora
        os.remove(os.path.join(self.dest, 'registro-hashes.jsonl'))               # o da pasta de backups sumiu/foi adulterado
        c, r = sc(self.v, 'restaurar-teste', '--zip', d['dados']['zip'], '--registro-externo', ext)
        self.assertEqual(c, 0, r['achados'][-3:])
        self.assertEqual(r['dados']['autenticidade'], 'confirmada pelo registro externo informado')
        self.assertFalse(any('NAO autentica' in a['msg'] for a in r['achados']))
        # registro independente com hash diferente -> falha
        with open(ext, 'w', encoding='utf-8') as f:
            f.write(json.dumps({'zip': os.path.basename(d['dados']['zip']), 'sha256': '0' * 64}) + '\n')
        c, r = sc(self.v, 'restaurar-teste', '--zip', d['dados']['zip'], '--registro-externo', ext)
        self.assertEqual(c, 1)


if __name__ == '__main__':
    unittest.main()
