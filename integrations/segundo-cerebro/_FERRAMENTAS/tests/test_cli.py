import subprocess
import sys
import unittest

import helpers
from helpers import SC_PY, make_vault, rm_tree


def cli(*a):
    return subprocess.run([sys.executable, '-I', SC_PY] + list(a), capture_output=True, text=True, encoding='utf-8')


class TestCLI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.v = make_vault(480)

    @classmethod
    def tearDownClass(cls):
        rm_tree(cls.v)

    def test_exit_codes(self):
        self.assertEqual(cli('estrutura', '--vault', self.v).returncode, 0)
        self.assertEqual(cli('nada').returncode, 2)
        self.assertEqual(cli().returncode, 2)
        self.assertEqual(cli('estrutura', '--vault', self.v + '-nao-existe').returncode, 2)
        self.assertEqual(cli('newid', 'tipo_x', '--vault', self.v).returncode, 2)
        self.assertEqual(cli('nova-nota', 'equipamento', 'X', '--cat', '99x', '--vault', self.v).returncode, 1)

    def test_saude_cli_sem_relatorio_nao_escreve(self):
        import os
        r = cli('saude', '--vault', self.v, '--sem-relatorio')
        self.assertEqual(r.returncode, 0, r.stdout[-500:])
        self.assertFalse(os.path.exists(os.path.join(self.v, '_QUALIDADE', 'relatorios')))

    def test_instalacao(self):
        r = cli('verificar-instalacao', '--vault', self.v)
        self.assertIn('Python', r.stdout)
        self.assertIn('gitleaks', r.stdout)


if __name__ == '__main__':
    unittest.main()
