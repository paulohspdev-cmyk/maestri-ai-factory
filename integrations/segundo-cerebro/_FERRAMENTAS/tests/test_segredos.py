"""segredos: padroes SINTETICOS montados em tempo de execucao (nenhum segredo literal neste arquivo)."""
import json
import os
import random
import shutil
import string
import subprocess
import unittest

import helpers
from helpers import make_vault, msgs, notes_of, rm_tree, sc, write

R = random.Random(42)


def rnd(n, alpha=string.ascii_letters + string.digits):
    return ''.join(R.choice(alpha) for _ in range(n))


def amostras():
    """Retorna {nome_regra: texto_com_segredo_sintetico}. Montados por concatenacao: sem literal no repo."""
    return {
        'chave_privada': '-----' + 'BEGIN ' + 'RSA PRIVATE' + ' KEY-----\n' + rnd(40) + '\n',
        'aws_access_key': 'chave = ' + 'AK' + 'IA' + rnd(16, string.ascii_uppercase + string.digits),
        'github_token': 'tok ' + 'gh' + 'p_' + rnd(36),
        'slack_token': 'x' + 'oxb-' + rnd(24, string.digits),
        'jwt': 'ey' + 'J' + rnd(20) + '.ey' + 'J' + rnd(20) + '.' + rnd(20),
        'url_credenciais': 'db: postgres' + '://usuario:' + rnd(12) + '@host.invalido/db',
        'atribuicao': 'pass' + 'word' + ' = ' + rnd(6, string.ascii_letters) + rnd(3, string.digits) + 'Zz',
        'bearer': 'Authorization: Bear' + 'er ' + rnd(40),
    }


class TestSegredos(unittest.TestCase):
    def setUp(self):
        self.v = make_vault(480)

    def tearDown(self):
        rm_tree(self.v)

    def test_limpo(self):
        c, d = sc(self.v, 'segredos')
        self.assertEqual(c, 0, d['achados'][:3])

    def test_detecta_cada_padrao_sem_imprimir_valor(self):
        am = amostras()
        for i, (nome, texto) in enumerate(am.items()):
            write(os.path.join(self.v, '_GOVERNANCA', 'amostra%d.md' % i), 'linha antes\n' + texto + '\n')
        c, d = sc(self.v, 'segredos')
        self.assertEqual(c, 1)
        achados = [a for a in d['achados'] if a['regra'] == 'R10' and a['nivel'] == 'erro']
        self.assertEqual(len(achados), len(am), [a['msg'] for a in achados])
        saida_json = json.dumps(d)
        for nome, texto in am.items():
            # nenhum fragmento longo do valor sintetico pode aparecer na saida
            for frag in [x for x in texto.replace('\n', ' ').split() if len(x) >= 16]:
                self.assertNotIn(frag, saida_json, nome)
        # texto do CLI tambem
        r = subprocess.run(['python', '-I', helpers.SC_PY, 'segredos', '--vault', self.v], capture_output=True, text=True, encoding='utf-8')
        self.assertEqual(r.returncode, 1)
        for nome, texto in am.items():
            for frag in [x for x in texto.replace('\n', ' ').split() if len(x) >= 16]:
                self.assertNotIn(frag, r.stdout)

    def test_placeholders_nao_disparam(self):
        write(os.path.join(self.v, '_GOVERNANCA', 'ok.md'),
              'senha: <sua_senha>\npassword = xxxxxxxx\ntoken: {{token}}\napi_key = $API_KEY\nsenha: changeme\n'
              'url: https://usuario:<senha>@host/x\nIP doc: 192.0.2.10 e 203.0.113.5\n')
        c, d = sc(self.v, 'segredos')
        self.assertEqual(c, 0, d['achados'])
        self.assertEqual(d['avisos'], 0)

    def test_allow_marker_e_ip_aviso(self):
        write(os.path.join(self.v, '_GOVERNANCA', 'm.md'), 'password = ' + rnd(10) + '9Q sc:allow-segredo\nhost 10.20.30.40\n')
        c, d = sc(self.v, 'segredos')
        self.assertEqual(c, 0)
        self.assertEqual(len(msgs(d, 'R10', 'aviso')), 1)

    def test_arquivo_sensivel_por_nome(self):
        write(os.path.join(self.v, '_ANEXOS', 'deploy.pem'), 'x')
        write(os.path.join(self.v, '_ANEXOS', '.env'), 'x')
        c, d = sc(self.v, 'segredos')
        self.assertEqual(c, 1)
        self.assertEqual(len(msgs(d, 'R10', 'erro')), 2)

    def test_ferramentas_gitleaks_semgrep(self):
        import cmd_segredos
        if not (os.path.isfile(cmd_segredos.GITLEAKS_DEFAULT) and os.path.isfile(cmd_segredos.SEMGREP_DEFAULT)):
            self.skipTest('gitleaks/semgrep nao instalados neste host')
        am = amostras()
        write(os.path.join(self.v, '_GOVERNANCA', 'k.txt'), am['aws_access_key'] + '\n' + am['github_token'] + '\n')
        write(os.path.join(self.v, '_FERRAMENTAS', 'sc', 'ruim.py'), 'import subprocess\nsubprocess.run("ls", shell=True)\n')
        c, d = sc(self.v, 'segredos', '--ferramentas')
        self.assertEqual(c, 1)
        regras = {a['regra'] for a in d['achados']}
        self.assertIn('SAST', regras)  # semgrep achou shell=True
        infos = [a['msg'] for a in d['achados'] if a['regra'] == 'FERR']
        self.assertTrue(any('gitleaks (vault)' in m for m in infos), infos)
        self.assertTrue(any('semgrep (scripts)' in m for m in infos), infos)


if __name__ == '__main__':
    unittest.main()
