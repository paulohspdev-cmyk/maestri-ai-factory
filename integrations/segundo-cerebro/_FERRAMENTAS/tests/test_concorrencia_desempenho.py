"""Concorrencia (newid/nova-nota simultaneos) e desempenho (saude com 5000 notas; tempos em D:\\SC-Sandbox\\tempos.json)."""
import json
import os
import subprocess
import sys
import time
import unittest

import helpers
from helpers import SC_PY, make_vault, rm_tree, sc, write
import gen_sintetico


def spawn(vault, *argv):
    return subprocess.Popen([sys.executable, '-I', SC_PY] + list(argv) + ['--vault', vault, '--json'],
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding='utf-8')


class TestConcorrencia(unittest.TestCase):
    def setUp(self):
        self.v = make_vault(480)

    def tearDown(self):
        rm_tree(self.v)

    def test_newid_simultaneo_sem_colisao(self):
        # 4 processos simultaneos x 60 ids cada, usando --quantidade (reserva atomica sob lock) e chamadas repetidas
        procs = [spawn(self.v, 'newid', 'equipamento', '--quantidade', '60', '--apply') for _ in range(4)]
        procs += [spawn(self.v, 'newid', 'protocolo', '--apply') for _ in range(12)]
        ids = []
        for p in procs:
            out, err = p.communicate(timeout=120)
            self.assertEqual(p.returncode, 0, err)
            ids += json.loads(out)['dados']['ids']
        self.assertEqual(len(ids), 4 * 60 + 12)
        self.assertEqual(len(set(ids)), len(ids), 'ids duplicados entre processos simultaneos!')
        ledger = open(os.path.join(self.v, '_QUALIDADE', 'ids_emitidos.txt'), encoding='utf-8').read().split()
        self.assertEqual(len(ledger), len(set(ledger)), 'ledger com duplicatas')
        for i in ids:
            self.assertIn(i, ledger)
        self.assertNotIn('SC-MOC-00000001', ids)
        self.assertFalse(os.path.exists(os.path.join(self.v, '_QUALIDADE', 'ids_emitidos.lock')))

    def test_nova_nota_simultanea(self):
        procs = []
        for k in range(8):
            procs.append(spawn(self.v, 'nova-nota', 'equipamento', 'Concorrente %d' % k, '--cat', '02', '--sub', '01', '--apply'))
        # mesma nota disputada por 4 processos: exatamente 1 vence
        for k in range(4):
            procs.append(spawn(self.v, 'nova-nota', 'protocolo', 'Disputada Unica', '--cat', '07', '--sub', '01', '--apply'))
        res = []
        for p in procs:
            out, err = p.communicate(timeout=180)
            res.append((p.returncode, out))
        ok_unicas = [r for r in res[:8] if r[0] == 0]
        self.assertEqual(len(ok_unicas), 8, [r for r in res[:8] if r[0] != 0])
        disputa = [r for r in res[8:] if r[0] == 0]
        self.assertEqual(len(disputa), 1, res[8:])
        ids = []
        for dp, dn, fn in os.walk(self.v):
            for f in fn:
                if f.startswith('Concorrente') or f == 'Disputada Unica.md':
                    for l in open(os.path.join(dp, f), encoding='utf-8'):
                        if l.startswith('id: '):
                            ids.append(l.strip())
        self.assertEqual(len(ids), 9)
        self.assertEqual(len(set(ids)), 9)
        c, d = sc(self.v, 'ids')
        self.assertEqual(c, 0)
        c, d = sc(self.v, 'metadados')
        self.assertEqual(c, 0, d['achados'][:3])


class TestDesempenho(unittest.TestCase):
    def test_saude_5000_notas(self):
        os.makedirs(helpers.TESTS_DIR, exist_ok=True)
        dest = os.path.join(gen_sintetico.SANDBOX, 'vault5000-teste')
        if os.path.isdir(dest):
            import shutil
            shutil.rmtree(dest)
        t0 = time.perf_counter()
        info = gen_sintetico.generate(dest, 5000, seed=3)
        t_gen = time.perf_counter() - t0
        t0 = time.perf_counter()
        c, d = sc(dest, 'saude', '--saida', os.path.join(gen_sintetico.SANDBOX, 'rel5000-teste'))
        t_cli = time.perf_counter() - t0
        t0 = time.perf_counter()
        c2, d2 = sc(dest, 'saude', '--sem-relatorio')
        t_warm = time.perf_counter() - t0
        tempos = {'notas_md': d['dados']['notas_md_total'], 'geracao_s': round(t_gen, 2), 'saude_total_s_incl_relatorio': round(t_cli, 2),
                  'saude_segunda_execucao_s': round(t_warm, 2), 'por_etapa_s': d['dados']['tempos_s'],
                  'erros': d['erros'], 'avisos': d['avisos'], 'meta_s': 60}
        with open(os.path.join(gen_sintetico.SANDBOX, 'tempos.json'), 'w', encoding='utf-8') as f:
            json.dump(tempos, f, indent=1)
        print('\nTEMPOS', json.dumps(tempos))
        self.assertEqual(c, 0, d['achados'][:3])
        self.assertGreaterEqual(d['dados']['notas_md_total'], 5000)
        self.assertLess(t_cli, 60.0)
        self.assertLess(t_warm, 60.0)

    def test_gerador_recusa_fora_do_sandbox(self):
        with self.assertRaises(SystemExit):
            gen_sintetico.generate(os.path.join(os.environ.get('TEMP', 'C:\\Temp'), 'fora-do-sandbox-sc'), 10)
        with self.assertRaises(SystemExit):
            gen_sintetico.generate(gen_sintetico.SANDBOX + '-irmao', 10)


if __name__ == '__main__':
    unittest.main()
