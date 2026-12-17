"""Rodada 2 (Codex-reteste): N-G13/14/15 (segredos), N-G16 (testzip), N-G17 (conjunto exato + registro externo)."""
import json
import os
import shutil
import time
import unittest
import zipfile

import helpers
from helpers import make_vault, msgs, read, rm_tree, sc, write
import cmd_segredos
import common


def achados(txt, code=False):
    r = common.Result('x')
    cmd_segredos.scan_text('a', txt, code, r, ips=False)
    return len([f for f in r.findings if f.nivel == 'erro'])


class TestSegredosRodada2(unittest.TestCase):
    def test_N_G13_prefixos_e_codigo(self):
        for t, code in (('DB_PASSWORD=Abcd1234', False), ('API_TOKEN=Abcd1234', False), ('OPENAI_API_KEY=Abcd1234', False),  # sc:allow-segredo
                        ("PASSWORD='Abcd1234'", True), ("db_password = 'Abcd1234'", True), ('$env:SECRET_KEY = "Abcd1234xx"', True),  # sc:allow-segredo
                        ('"DB_PASSWORD": "Abcd1234",', False), ('app_secret: Abcd1234', False), ('const apiKey = "Abcd1234xyz";', True),  # sc:allow-segredo
                        ("os.environ['STRIPE_SECRET_KEY'] = 'Abcd1234xyz'", True)):  # sc:allow-segredo
            self.assertEqual(achados(t, code), 1, t)

    def test_N_G13_codigo_sem_literal_nao_e_achado(self):
        for t in ('password = args.password', 'db_password = get_pw()', 'token = os.environ["TOKEN"]', 'self.token = token',
                  'api_key: <sua_chave>', 'password = "<senha>"', 'SECRET_KEY=${SECRET_KEY}'):
            self.assertEqual(achados(t, True), 0, t)

    def test_N_G15_prosa(self):
        for t in ('Documentation: password: managed by administrator.', 'A senha: definida pelo administrador do sistema',
                  'token: nao armazenar aqui nunca', 'monkey: abcdefgh'):
            self.assertEqual(achados(t), 0, t)
        self.assertEqual(achados('senha: 12345678'), 1)
        self.assertEqual(achados('senha: 12345678  # comentario'), 1)

    def test_N_G14_linha_longa_nao_truncada(self):
        self.assertEqual(achados('x' * 4500 + ' ' + 'password=Abcd1234'), 1)  # sc:allow-segredo
        self.assertEqual(achados(('lixo ' * 3000) + ' DB_PASSWORD="Abcd1234zz" ' + ('mais ' * 2000)), 1)  # sc:allow-segredo

    def test_N_G14_arquivo_grande_em_streaming_e_inconclusivo(self):
        v = make_vault(480)
        try:
            big = os.path.join(v, '_GOVERNANCA', 'grande.txt')
            with open(big, 'w', encoding='utf-8') as f:
                for _ in range(120000):
                    f.write('linha de preenchimento sintetica para volume\n')
                f.write('DB_PASSWORD=Abcd1234\n')  # sc:allow-segredo
            self.assertGreater(os.path.getsize(big), 5 << 20)
            c, d = sc(v, 'segredos')
            self.assertEqual(c, 1)
            ach = [a for a in d['achados'] if a['arquivo'].endswith('grande.txt') and a['nivel'] == 'erro']
            self.assertEqual(len(ach), 1)
            self.assertEqual(ach[0]['linha'], 120001)
            # acima do limite de streaming: aviso INCONCLUSIVO (nunca "limpo")
            old = cmd_segredos.MAX_STREAM
            cmd_segredos.MAX_STREAM = 1 << 20
            try:
                c, d = sc(v, 'segredos')
            finally:
                cmd_segredos.MAX_STREAM = old
            self.assertTrue(any('INCONCLUSIVO' in a['msg'] and a['nivel'] == 'aviso' for a in d['achados']))
            self.assertGreaterEqual(d['dados']['inconclusivos'], 1)
        finally:
            rm_tree(v)


class TestBackupRodada2(unittest.TestCase):
    def setUp(self):
        self.v = make_vault(480)
        self.dest = self.v + '-bkp'
        os.makedirs(self.dest)
        c, d = sc(self.v, 'backup', '--dest', self.dest)
        self.z, self.h = d['dados']['zip'], d['dados']['sha256']
        self.reg = os.path.join(self.v, '_QUALIDADE', 'backups.jsonl')
        self.ext = os.path.join(self.dest, 'registro-hashes.jsonl')

    def tearDown(self):
        rm_tree(self.v)
        shutil.rmtree(self.dest, ignore_errors=True)

    def reescreve(self, extra=None, remove=None):
        """Reconstroi o ZIP (conteudo original +/- entradas) e recalcula .sha256 (o ataque do Codex)."""
        z2 = self.z + '.novo'
        with zipfile.ZipFile(self.z) as zin, zipfile.ZipFile(z2, 'w', zipfile.ZIP_DEFLATED) as zout:
            for i in zin.infolist():
                if remove and i.filename == remove:
                    continue
                zout.writestr(i, zin.read(i.filename)) if not i.is_dir() else zout.writestr(i.filename, '')
            if extra:
                zout.writestr(extra, 'conteudo-nao-declarado')
        os.replace(z2, self.z)
        h = common.sha256_file(self.z)
        open(self.z + '.sha256', 'w').write('%s  x\n' % h)
        return h

    def atualiza_registros(self, h):
        nome = os.path.basename(self.z)
        for p in (self.reg, self.ext):
            with open(p, 'a', encoding='utf-8') as f:   # atacante acrescenta (ou reescreve) o hash novo
                f.write(json.dumps({'zip': nome, 'sha256': h}) + '\n')

    def test_registro_externo_gravado_e_exigido(self):
        self.assertTrue(os.path.isfile(self.ext))
        self.assertEqual(json.loads(read(self.ext).splitlines()[-1])['sha256'], self.h)
        c, d = sc(self.v, 'restaurar-teste', '--zip', self.z)
        self.assertEqual(c, 0, d['achados'][-4:])
        os.remove(self.ext)
        c, d = sc(self.v, 'restaurar-teste', '--zip', self.z)
        self.assertEqual(c, 1)
        self.assertTrue(any('registro externo' in a['msg'] for a in d['achados'] if a['nivel'] == 'erro'))
        c, d = sc(self.v, 'restaurar-teste', '--zip', self.z, '--hash-esperado', self.h)   # canal independente -> aviso
        self.assertEqual(c, 0)

    def test_registros_discordantes(self):
        with open(self.ext, 'w', encoding='utf-8') as f:
            f.write(json.dumps({'zip': os.path.basename(self.z), 'sha256': '0' * 64}) + '\n')
        c, d = sc(self.v, 'restaurar-teste', '--zip', self.z)
        self.assertEqual(c, 1)

    def test_N_G17_ataque_do_codex_arquivo_extra_com_hashes_recalculados(self):
        h = self.reescreve(extra='UNMANIFESTED-ATTACK.txt')
        self.atualiza_registros(h)          # sidecar + AMBOS os registros coerentes com o ZIP adulterado
        c, d = sc(self.v, 'restaurar-teste', '--zip', self.z, '--hash-esperado', h)
        self.assertEqual(c, 1)
        self.assertTrue(any('NAO consta no manifesto' in a['msg'] for a in d['achados']), d['achados'][-4:])
        self.assertFalse(any('conferidos' in a['msg'] for a in d['achados']))   # nada foi extraido/conferido

    def test_N_G17_arquivo_ausente_do_zip(self):
        with zipfile.ZipFile(self.z) as zf:
            alvo = [n for n in zf.namelist() if n.endswith('.md')][0]
        h = self.reescreve(remove=alvo)
        self.atualiza_registros(h)
        c, d = sc(self.v, 'restaurar-teste', '--zip', self.z, '--hash-esperado', h)
        self.assertEqual(c, 1)
        self.assertTrue(any('AUSENTE no ZIP' in a['msg'] for a in d['achados']))

    def test_N_G16_limites_antes_de_qualquer_descompressao_e_sem_testzip(self):
        bomba = os.path.join(self.dest, 'sc-20000101-000077.zip')
        with zipfile.ZipFile(bomba, 'w', zipfile.ZIP_DEFLATED) as zf:
            zf.writestr('MANIFEST.json', '{"arquivos": []}')
            zf.writestr('b.bin', b'\0' * 80_000_000)
        h = common.sha256_file(bomba)
        open(bomba + '.sha256', 'w').write(h + '  x\n')
        orig_test, orig_open = zipfile.ZipFile.testzip, zipfile.ZipFile.open

        def proibido(*a, **k):
            raise AssertionError('descompressao/testzip antes dos limites')
        zipfile.ZipFile.testzip, zipfile.ZipFile.open = proibido, proibido
        try:
            c, d = sc(self.v, 'restaurar-teste', '--zip', bomba, '--hash-esperado', h)
        finally:
            zipfile.ZipFile.testzip, zipfile.ZipFile.open = orig_test, orig_open
        self.assertEqual(c, 1)
        self.assertTrue(any('zip bomb' in a['msg'] for a in d['achados']), d['achados'])
        import inspect, cmd_backup
        self.assertNotIn('.testzip(', inspect.getsource(cmd_backup))

    def test_N_G16_crc_verificado_no_fluxo(self):
        z = os.path.join(self.dest, 'sc-20000101-000078.zip')
        conteudo = b'ABCDEFGHIJ' * 100
        man = {'arquivos': [{'caminho': 'n.md', 'sha256': common.hashlib.sha256(conteudo).hexdigest(), 'bytes': len(conteudo)}], 'diretorios': []}
        with zipfile.ZipFile(z, 'w', zipfile.ZIP_STORED) as zf:
            zf.writestr('MANIFEST.json', json.dumps(man))
            zf.writestr('n.md', conteudo)
        raw = bytearray(open(z, 'rb').read())
        pos = raw.find(conteudo) + 10
        raw[pos] ^= 0x01                               # 1 byte do dado: CRC deixa de bater
        open(z, 'wb').write(bytes(raw))
        h = common.sha256_file(z)
        open(z + '.sha256', 'w').write(h + '  x\n')
        c, d = sc(self.v, 'restaurar-teste', '--zip', z, '--hash-esperado', h)
        self.assertEqual(c, 1)
        self.assertTrue(any('corrompido' in a['msg'] or 'CRC' in a['msg'] for a in d['achados']), d['achados'][-3:])


if __name__ == '__main__':
    unittest.main()
