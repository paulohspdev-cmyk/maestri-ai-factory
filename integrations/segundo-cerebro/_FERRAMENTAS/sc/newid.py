"""Gerador de ids SC-XXX-NNNNNNNN (Crockford base32, aleatorio, nunca reutilizado).

Reserva atomica: lock O_EXCL + ledger append-only em <vault>/_QUALIDADE/ids_emitidos.txt.
Duas execucoes simultaneas nunca emitem o mesmo id.
"""
import json
import os
import secrets
import socket
import threading
import time

import common
from common import CROCKFORD, HOME_ID, ID_RE, Result


def ledger_paths(vault_root):
    d = os.path.join(vault_root, '_QUALIDADE')
    return os.path.join(d, 'ids_emitidos.txt'), os.path.join(d, 'ids_emitidos.lock')


def pid_alive(pid):
    if pid <= 0:
        return False
    if os.name == 'nt':
        import ctypes
        k = ctypes.WinDLL('kernel32', use_last_error=True)
        k.OpenProcess.restype = ctypes.c_void_p
        k.CloseHandle.argtypes = [ctypes.c_void_p]
        k.GetExitCodeProcess.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_ulong)]
        h = k.OpenProcess(0x1000, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION
        if not h:
            return ctypes.get_last_error() == 5  # acesso negado = processo existe
        try:
            code = ctypes.c_ulong()
            if not k.GetExitCodeProcess(h, ctypes.byref(code)):
                return True
            return code.value == 259  # STILL_ACTIVE
        finally:
            k.CloseHandle(h)
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


class Lock:
    """Lock por arquivo com dono (pid + host + token) e heartbeat (mtime renovado a cada `beat` s).
    So e roubado se o dono nao existe mais: mesmo host -> pid morto; outro host -> heartbeat parado ha > remote_stale s."""

    def __init__(self, path, timeout=60.0, beat=1.0, remote_stale=300.0):
        self.path, self.timeout, self.beat, self.remote_stale = path, timeout, beat, remote_stale
        self.fd = None
        self.token = '%d-%s' % (os.getpid(), secrets.token_hex(8))
        self._stop = None

    def _owner(self):
        try:
            with open(self.path, encoding='utf-8') as f:
                return json.load(f)
        except (OSError, ValueError):
            return None

    def _try_steal(self):
        o = self._owner()
        try:
            age = time.time() - os.path.getmtime(self.path)
        except OSError:
            return True
        if o is None:
            return age > 5.0  # arquivo vazio/ilegivel: dono ainda escrevendo; so apos 5 s
        if o.get('host') == socket.gethostname():
            dead = not pid_alive(int(o.get('pid', 0)))
        else:
            dead = age > self.remote_stale
        if not dead:
            return False
        tomb = self.path + '.dead-%s' % secrets.token_hex(4)
        try:
            os.replace(self.path, tomb)  # atomico: so um ladrao vence
        except OSError:
            return True
        try:
            os.unlink(tomb)
        except OSError:
            pass
        return True

    def __enter__(self):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        t0 = time.time()
        while True:
            try:
                self.fd = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_RDWR)
                os.write(self.fd, json.dumps({'pid': os.getpid(), 'host': socket.gethostname(), 'token': self.token}).encode())
                os.close(self.fd)
                self.fd = None
                break
            except (FileExistsError, PermissionError):
                if self._try_steal():
                    continue
                if time.time() - t0 > self.timeout:
                    raise TimeoutError("lock de ids ocupado por processo ativo: %s" % self.path)
                time.sleep(0.005)
        self._stop = threading.Event()

        def hb():
            while not self._stop.wait(self.beat):
                try:
                    os.utime(self.path, None)
                except OSError:
                    pass
        self._t = threading.Thread(target=hb, daemon=True)
        self._t.start()
        return self

    def __exit__(self, *a):
        self._stop.set()
        self._t.join(timeout=2)
        o = self._owner()
        if o and o.get('token') != self.token:
            return  # lock foi tomado por outro (nao devia ocorrer); nunca remove lock alheio
        for _ in range(200):
            try:
                os.unlink(self.path)
                break
            except FileNotFoundError:
                break
            except PermissionError:
                time.sleep(0.005)


def _random_code():
    return ''.join(secrets.choice(CROCKFORD) for _ in range(8))


def _bootstrap_ids(vault):
    ids = set()
    vault.index()
    for n in vault.notes.values():
        if n.id and ID_RE.match(n.id):
            ids.add(n.id)
    return ids


def reserve(vault, tipo, quantidade=1):
    """Reserva `quantidade` ids para o tipo. Deve ser chamado com o vault ja indexado OU sem indexar
    (indexa so no bootstrap do ledger)."""
    prefix = vault.schema['tipos'].get(tipo)
    if not prefix:
        raise ValueError("tipo desconhecido: %s (validos: %s)" % (tipo, ', '.join(sorted(vault.schema['tipos']))))
    ledger, lock = ledger_paths(vault.root)
    out = []
    with Lock(lock):
        if os.path.exists(ledger):
            with open(ledger, encoding='utf-8') as f:
                used = set(l.strip() for l in f if l.strip())
            fresh = False
        else:
            used = _bootstrap_ids(vault)
            used.add(HOME_ID)
            fresh = True
        new = []
        while len(new) < quantidade:
            cand = 'SC-%s-%s' % (prefix, _random_code())
            if cand in used or cand == HOME_ID:
                continue
            used.add(cand)
            new.append(cand)
        with open(ledger, 'a', encoding='utf-8', newline='\n') as f:
            if fresh:
                for i in sorted(used - set(new)):
                    f.write(i + '\n')
            for i in new:
                f.write(i + '\n')
            f.flush()
            os.fsync(f.fileno())
        out = new
    return out


def run(v, args):
    """Sem --apply: apenas PREVIA (id de exemplo, nada reservado, nada gravado). Com --apply: reserva no ledger."""
    r = Result('newid')
    q = getattr(args, 'quantidade', 1) or 1
    if args.tipo not in v.schema['tipos']:
        r.erro('USO', '', "tipo desconhecido: %s (validos: %s)" % (args.tipo, ', '.join(sorted(v.schema['tipos']))))
        return r
    if not getattr(args, 'apply', False):
        prefix = v.schema['tipos'][args.tipo]
        ids = ['SC-%s-%s' % (prefix, _random_code()) for _ in range(q)]
        r.data.update({'ids': ids, 'reservado': False})
        for i in ids:
            r.info('PREVIA', '', '%s (previa; NAO reservado - use --apply para reservar)' % i)
        return r
    ids = reserve(v, args.tipo, q)
    r.data.update({'ids': ids, 'reservado': True})
    for i in ids:
        r.info('ID', '', i)
    return r
