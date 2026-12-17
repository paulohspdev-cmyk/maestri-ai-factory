"""Correcoes da revisao independente: G-05, G-07, G-08, G-09, G-10 + ruido (anexos/relatorios)."""
import json
import os
import shutil
import subprocess
import sys
import time
import unittest
import zipfile

import helpers
from helpers import make_vault, msgs, read, rm_tree, sc, write
import cmd_segredos
import common
import newid


class TestG05(unittest.TestCase):
    def achados(self, texto):
        r = common.Result('x')
        cmd_segredos.scan_text('a.md', texto, False, r, ips=False)
        return [f for f in r.findings if f.nivel == 'erro']

    def test_valores_curtos_simples_sao_achados(self):
        for t in ('senha: 12345678', 'senha: abcdefgh', 'password = 00000000', 'token: aaaaaaaa', 'senha: 1234', 'secret: qwerty'):
            self.assertEqual(len(self.achados(t)), 1, t)

    def test_placeholders_explicitos_nao_sao_achados(self):
        for t in ('senha: <sua_senha>', 'senha: changeme', 'password = xxxxxxxx', 'token: {{token}}', 'api_key = $API_KEY',
                  'senha: ********', 'senha: placeholder', 'password: exemplo', 'secret: %SEGREDO%'):
            self.assertEqual(self.achados(t), [], t)

    def test_cli_nao_imprime_valor(self):
        v = make_vault(480)
        try:
            write(os.path.join(v, '_GOVERNANCA', 'a.md'), 'senha: 12345678\n')
            c, d = sc(v, 'segredos')
            self.assertEqual(c, 1)
            self.assertNotIn('12345678', json.dumps(d))
        finally:
            rm_tree(v)


class TestG07(unittest.TestCase):
    def setUp(self):
        self.v = make_vault(480)
        self.dest = self.v + '-bkp'
        os.makedirs(self.dest)

    def tearDown(self):
        rm_tree(self.v)
        shutil.rmtree(self.dest, ignore_errors=True)

    def mkzip(self, nome, entradas):
        z = os.path.join(self.dest, nome)
        with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zf:
            zf.writestr('MANIFEST.json', '{"arquivos": [], "diretorios": []}')
            for n, b in entradas:
                zf.writestr(n, b)
        write(z + '.sha256', '%s  x\n' % common.sha256_file(z)) if False else open(z + '.sha256', 'w').write('%s  x\n' % common.sha256_file(z))
        return z

    def test_zip_bomb_recusado_antes_de_extrair(self):
        z = self.mkzip('sc-20000101-000001.zip', [('bomba.bin', b'\0' * 60_000_000)])
        self.assertLess(os.path.getsize(z), 200_000)
        c, d = sc(self.v, 'restaurar-teste', '--zip', z, '--hash-esperado', common.sha256_file(z))
        self.assertEqual(c, 1)
        self.assertTrue(any('zip bomb' in a['msg'] for a in d['achados']), d['achados'])
        self.assertFalse(any('conferidos' in a['msg'] for a in d['achados']))

    def test_limite_de_bytes_e_entradas_configuraveis(self):
        z = self.mkzip('sc-20000101-000002.zip', [('a%d.txt' % i, os.urandom(2000)) for i in range(30)])
        c, d = sc(self.v, 'restaurar-teste', '--zip', z, '--hash-esperado', common.sha256_file(z), '--max-entradas', '10')
        self.assertEqual(c, 1)
        self.assertTrue(any('entradas' in a['msg'] for a in d['achados']))
        c, d = sc(self.v, 'restaurar-teste', '--zip', z, '--hash-esperado', common.sha256_file(z), '--max-bytes', '5000')
        self.assertEqual(c, 1)
        self.assertTrue(any('descomprimiria' in a['msg'] for a in d['achados']))

    def test_cabecalho_forjado_abortado_por_contagem_real(self):
        z = self.mkzip('sc-20000101-000003.zip', [('x.bin', b'A' * 5000)])
        raw = bytearray(open(z, 'rb').read())
        # forja file_size (central directory e local header) para 10 bytes
        import struct
        for sig, off in ((b'PK\x01\x02', 24), (b'PK\x03\x04', 22)):
            pos = 0
            while True:
                pos = raw.find(sig, pos)
                if pos < 0:
                    break
                if raw[pos + 30:pos + 30 + 5] != b'' and sig == b'PK\x03\x04' and b'x.bin' not in raw[pos + 30:pos + 40]:
                    pos += 4
                    continue
                if sig == b'PK\x01\x02' and b'x.bin' not in raw[pos + 46:pos + 56]:
                    pos += 4
                    continue
                struct.pack_into('<I', raw, pos + off, 10)
                pos += 4
        open(z, 'wb').write(bytes(raw))
        open(z + '.sha256', 'w').write('%s  x\n' % common.sha256_file(z))
        c, d = sc(self.v, 'restaurar-teste', '--zip', z, '--hash-esperado', common.sha256_file(z))
        self.assertEqual(c, 1)

    def test_backup_legitimo_passa_com_limites_padrao(self):
        c, d = sc(self.v, 'backup', '--dest', self.dest)
        self.assertEqual(c, 0)
        c, d = sc(self.v, 'restaurar-teste', '--dest', self.dest)
        self.assertEqual(c, 0, d['achados'][-4:])


class TestG08(unittest.TestCase):
    def setUp(self):
        self.v = make_vault(480)
        self.dest = self.v + '-bkp'
        os.makedirs(self.dest)

    def tearDown(self):
        rm_tree(self.v)
        shutil.rmtree(self.dest, ignore_errors=True)

    def test_registro_append_only(self):
        c, d1 = sc(self.v, 'backup', '--dest', self.dest)
        reg = os.path.join(self.v, '_QUALIDADE', 'backups.jsonl')
        l1 = read(reg)
        time.sleep(1.1)
        c, d2 = sc(self.v, 'backup', '--dest', self.dest)
        l2 = read(reg)
        self.assertTrue(l2.startswith(l1))
        linhas = [json.loads(x) for x in l2.splitlines()]
        self.assertEqual(len(linhas), 2)
        self.assertEqual(linhas[0]['sha256'], d1['dados']['sha256'])
        self.assertEqual(linhas[1]['sha256'], d2['dados']['sha256'])

    def test_hash_esperado_e_adulteracao_coordenada(self):
        c, d = sc(self.v, 'backup', '--dest', self.dest)
        z, h = d['dados']['zip'], d['dados']['sha256']
        c, d = sc(self.v, 'restaurar-teste', '--zip', z, '--hash-esperado', h)
        self.assertEqual(c, 0)
        c, d = sc(self.v, 'restaurar-teste', '--zip', z, '--hash-esperado', '0' * 64)
        self.assertEqual(c, 1)
        self.assertTrue(any('hash-esperado' in a['msg'] for a in d['achados']))
        # adulteracao coordenada: ZIP novo + sidecar + manifesto recalculados (autoconsistente). Registro/hash externo detecta.
        z2 = os.path.join(self.dest, os.path.basename(z))
        with zipfile.ZipFile(z) as zin, zipfile.ZipFile(z2 + '.novo', 'w', zipfile.ZIP_DEFLATED) as zout:
            for info in zin.infolist():
                zout.writestr(info.filename, zin.read(info.filename))
            zout.writestr('extra-malicioso.txt', 'x')
        os.replace(z2 + '.novo', z2)
        open(z2 + '.sha256', 'w').write('%s  x\n' % common.sha256_file(z2))
        c, d = sc(self.v, 'restaurar-teste', '--zip', z2)
        self.assertEqual(c, 1)
        self.assertTrue(any('registro' in a['msg'] for a in d['achados'] if a['nivel'] == 'erro'))
        # sem registro algum e sem hash esperado: ERRO (antes era so aviso)
        c, d = sc(self.v, 'restaurar-teste', '--zip', z2, '--registro', os.path.join(self.dest, 'inexistente.jsonl'),
                  '--registro-externo', os.path.join(self.dest, 'inexistente2.jsonl'))
        self.assertEqual(c, 1)


class TestG09(unittest.TestCase):
    def setUp(self):
        self.d = make_vault(480)
        self.lk = os.path.join(self.d, '_QUALIDADE', 'x.lock')
        os.makedirs(os.path.dirname(self.lk), exist_ok=True)

    def tearDown(self):
        rm_tree(self.d)

    def test_lock_de_processo_vivo_nao_e_roubado_mesmo_velho(self):
        import socket
        write(self.lk, json.dumps({'pid': os.getpid(), 'host': socket.gethostname(), 'token': 'outro'}))  # sc:allow-segredo
        os.utime(self.lk, (time.time() - 5000,) * 2)
        with self.assertRaises(TimeoutError):
            with newid.Lock(self.lk, timeout=0.5):
                pass
        self.assertTrue(os.path.exists(self.lk))

    def test_lock_de_processo_morto_e_roubado(self):
        import socket
        p = subprocess.Popen([sys.executable, '-c', 'pass'])
        p.wait()
        write(self.lk, json.dumps({'pid': p.pid, 'host': socket.gethostname(), 'token': 'morto'}))  # sc:allow-segredo
        self.assertFalse(newid.pid_alive(p.pid))
        t0 = time.time()
        with newid.Lock(self.lk, timeout=5):
            self.assertLess(time.time() - t0, 2)
            self.assertEqual(json.loads(read(self.lk))['pid'], os.getpid())
        self.assertFalse(os.path.exists(self.lk))

    def test_lock_de_outro_host_so_apos_heartbeat_parado(self):
        write(self.lk, json.dumps({'pid': 1, 'host': 'outra-maquina-xyz', 'token': 't'}))
        with self.assertRaises(TimeoutError):
            with newid.Lock(self.lk, timeout=0.3, remote_stale=300):
                pass
        os.utime(self.lk, (time.time() - 1000,) * 2)
        with newid.Lock(self.lk, timeout=3, remote_stale=300):
            pass

    def test_heartbeat_renova_mtime(self):
        with newid.Lock(self.lk, beat=0.1):
            os.utime(self.lk, (time.time() - 1000,) * 2)
            time.sleep(0.6)
            self.assertLess(time.time() - os.path.getmtime(self.lk), 5)

    def test_pid_alive(self):
        self.assertTrue(newid.pid_alive(os.getpid()))
        self.assertFalse(newid.pid_alive(0))


class TestG10(unittest.TestCase):
    def setUp(self):
        self.v = make_vault(480)

    def tearDown(self):
        rm_tree(self.v)

    def test_newid_sem_apply_nao_reserva(self):
        antes = common.tree_hash(self.v)
        c, d = sc(self.v, 'newid', 'equipamento', '--quantidade', '3')
        self.assertEqual(c, 0)
        self.assertEqual(len(d['dados']['ids']), 3)
        self.assertFalse(d['dados']['reservado'])
        self.assertTrue(all('previa' in a['msg'] for a in d['achados']))
        self.assertEqual(antes, common.tree_hash(self.v))
        self.assertFalse(os.path.exists(os.path.join(self.v, '_QUALIDADE', 'ids_emitidos.txt')))

    def test_newid_apply_reserva(self):
        c, d = sc(self.v, 'newid', 'equipamento', '--apply')
        self.assertEqual(c, 0)
        self.assertTrue(d['dados']['reservado'])
        led = read(os.path.join(self.v, '_QUALIDADE', 'ids_emitidos.txt')).split()
        self.assertIn(d['dados']['ids'][0], led)

    def test_tipo_invalido_sem_apply_e_uso(self):
        c, d = sc(self.v, 'newid', 'xx')
        self.assertEqual(c, 2)


class TestRuido(unittest.TestCase):
    def test_evidencias_e_relatorios_ignorados(self):
        v = make_vault(480)
        try:
            write(os.path.join(v, '_QUALIDADE', 'evidencias', 'img.png'), 'PNG')
            write(os.path.join(v, '_QUALIDADE', 'evidencias', 'E.md'), 'texto ![[faltando.png]] [[Fantasma]]\n')
            write(os.path.join(v, '_QUALIDADE', 'relatorios', 'saude-1.md'), 'quebrado [[MOC 08 Redes IT/OT]] ![[x.png]]\n')
            write(os.path.join(v, '_QUALIDADE', 'relatorios', 'saude-1.json'), '{}')
            c, d = sc(v, 'anexos')
            self.assertEqual(c, 0, d['achados'])
            self.assertEqual(d['avisos'], 0, d['achados'])
            c, d = sc(v, 'links')
            self.assertEqual(c, 0)
            self.assertFalse([a for a in d['achados'] if a['arquivo'].startswith('_QUALIDADE/relatorios')], d['achados'])
            c, d = sc(v, 'duplicados')
            self.assertEqual(c, 0)
            c, d = sc(v, 'saude', '--sem-relatorio')
            self.assertEqual(c, 0, [a for a in d['achados'] if a['nivel'] == 'erro'])
        finally:
            rm_tree(v)


if __name__ == '__main__':
    unittest.main()
