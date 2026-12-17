# -*- coding: utf-8 -*-
"""E/S validada pelo HANDLE (WP-C, correcoes G-02/G-03/G-04). Somente stdlib (ctypes).

Windows nao tem O_NOFOLLOW em os.open: abrir por nome segue symlink/junction nos componentes
intermediarios. Estrategia: abrir (CreateFileW com FILE_FLAG_OPEN_REPARSE_POINT, que abre o proprio
link em vez do alvo no ultimo componente) e validar DEPOIS pelo handle aberto:
  - atributos do handle: nao-reparse, nao-diretorio, st_nlink == 1 (hardlink rejeitado);
  - caminho final do handle (GetFinalPathNameByHandleW) == caminho esperado dentro do vault
    (detecta junction/symlink em QUALQUER componente, pois o caminho final resolve o link);
  - volume+file id devolvidos para comparacao com a varredura.
Leitura le pelo handle validado. Escrita cria com CREATE_NEW (nunca sobrescreve), valida o
caminho final do arquivo recem criado e, se escapou, o remove pelo proprio handle (disposition).
Risco residual (Windows, sem openat/NtCreateFile relativo): entre a validacao do diretorio e a
criacao do arquivo existe uma janela; ela e fechada por validacao+remocao POSTERIOR pelo handle,
mas o arquivo pode existir fora do vault por microssegundos antes de ser removido, e uma pasta
diaria vazia criada via componente trocado e removida apenas se criada por nos.
Fora do Windows: os.open com O_NOFOLLOW + fstat.
"""
import os
import sys

_WIN = sys.platform == "win32"
_hook_antes_abrir = None   # somente testes: chamado com o caminho antes de abrir
_hook_antes_criar = None   # somente testes: chamado com o caminho antes de criar arquivo
_hook_escrita_audit = None  # somente testes: chamado com os bytes antes de gravar o registro de auditoria
_hook_antes_dir = None     # somente testes: chamado com o caminho antes de CreateDirectoryW


class ErroIO(Exception):
    def __init__(self, motivo):
        super().__init__(motivo)
        self.motivo = motivo


def _norm(p):
    return os.path.normcase(os.path.normpath(p)).casefold()


if _WIN:
    import ctypes
    from ctypes import wintypes

    _k = ctypes.WinDLL("kernel32", use_last_error=True)
    HANDLE = ctypes.c_void_p
    INVALID = ctypes.c_void_p(-1).value

    class _BHFI(ctypes.Structure):
        _fields_ = [("dwFileAttributes", wintypes.DWORD), ("ftCreationTime", wintypes.FILETIME),
                    ("ftLastAccessTime", wintypes.FILETIME), ("ftLastWriteTime", wintypes.FILETIME),
                    ("dwVolumeSerialNumber", wintypes.DWORD), ("nFileSizeHigh", wintypes.DWORD),
                    ("nFileSizeLow", wintypes.DWORD), ("nNumberOfLinks", wintypes.DWORD),
                    ("nFileIndexHigh", wintypes.DWORD), ("nFileIndexLow", wintypes.DWORD)]

    _k.CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p,
                               wintypes.DWORD, wintypes.DWORD, HANDLE]
    _k.CreateFileW.restype = HANDLE
    _k.CloseHandle.argtypes = [HANDLE]
    _k.CloseHandle.restype = wintypes.BOOL
    _k.GetFileInformationByHandle.argtypes = [HANDLE, ctypes.POINTER(_BHFI)]
    _k.GetFileInformationByHandle.restype = wintypes.BOOL
    _k.GetFinalPathNameByHandleW.argtypes = [HANDLE, wintypes.LPWSTR, wintypes.DWORD, wintypes.DWORD]
    _k.GetFinalPathNameByHandleW.restype = wintypes.DWORD
    _k.ReadFile.argtypes = [HANDLE, ctypes.c_void_p, wintypes.DWORD, ctypes.POINTER(wintypes.DWORD), ctypes.c_void_p]
    _k.ReadFile.restype = wintypes.BOOL
    _k.WriteFile.argtypes = [HANDLE, ctypes.c_void_p, wintypes.DWORD, ctypes.POINTER(wintypes.DWORD), ctypes.c_void_p]
    _k.WriteFile.restype = wintypes.BOOL
    _k.CreateDirectoryW.argtypes = [wintypes.LPCWSTR, ctypes.c_void_p]
    _k.CreateDirectoryW.restype = wintypes.BOOL
    _k.SetFileInformationByHandle.argtypes = [HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD]
    _k.SetFileInformationByHandle.restype = wintypes.BOOL

    GENERIC_READ, GENERIC_WRITE, DELETE = 0x80000000, 0x40000000, 0x00010000
    SHARE_ALL = 7
    CREATE_NEW, OPEN_EXISTING = 1, 3
    F_REPARSE, F_BACKUP = 0x00200000, 0x02000000
    A_DIR, A_REPARSE = 0x10, 0x400

    def _fechar(h):
        _k.CloseHandle(h)

    def _abrir(caminho, acesso, disposicao, flags):
        h = _k.CreateFileW("\\\\?\\" + os.path.abspath(caminho) if not caminho.startswith("\\\\?\\") else caminho,
                           acesso, SHARE_ALL, None, disposicao, flags, None)
        if h is None or h == INVALID:
            raise ErroIO("abrir_falhou:%d" % ctypes.get_last_error())
        return h

    def _info(h):
        i = _BHFI()
        if not _k.GetFileInformationByHandle(h, ctypes.byref(i)):
            raise ErroIO("info_falhou")
        return i

    def _caminho_final(h):
        buf = ctypes.create_unicode_buffer(32768)
        n = _k.GetFinalPathNameByHandleW(h, buf, 32768, 0)
        if n == 0 or n >= 32768:
            raise ErroIO("caminho_final_falhou")
        p = buf.value
        if p.startswith("\\\\?\\UNC\\"):
            return "\\\\" + p[8:]
        if p.startswith("\\\\?\\"):
            return p[4:]
        return p

    def _validar_handle(h, esperado, eh_dir):
        i = _info(h)
        if i.dwFileAttributes & A_REPARSE:
            raise ErroIO("reparse_point")
        if bool(i.dwFileAttributes & A_DIR) != eh_dir:
            raise ErroIO("tipo_inesperado")
        if not eh_dir and i.nNumberOfLinks != 1:
            raise ErroIO("hardlink")
        if _norm(_caminho_final(h)) != _norm(esperado):
            raise ErroIO("caminho_final_fora_do_esperado")
        return (i.dwVolumeSerialNumber, (i.nFileIndexHigh << 32) | i.nFileIndexLow)

    def abrir_leitura(caminho, raiz, max_bytes):
        """Retorna (bytes, (volume, fileid)). `caminho` deve ser o caminho esperado dentro de `raiz`."""
        if not _norm(caminho).startswith(_norm(raiz) + os.sep):
            raise ErroIO("fora_do_vault")
        if _hook_antes_abrir:
            _hook_antes_abrir(caminho)
        h = _abrir(caminho, GENERIC_READ, OPEN_EXISTING, F_REPARSE)
        try:
            fid = _validar_handle(h, caminho, False)
            dados, buf = bytearray(), ctypes.create_string_buffer(65536)
            n = wintypes.DWORD(0)
            while len(dados) <= max_bytes:
                if not _k.ReadFile(h, buf, 65536, ctypes.byref(n), None) or n.value == 0:
                    break
                dados += buf.raw[:n.value]
            if len(dados) > max_bytes:
                raise ErroIO("grande")
            return bytes(dados), fid
        finally:
            _fechar(h)

    def _dispor(h):
        flag = ctypes.c_int(1)  # FILE_DISPOSITION_INFO(DeleteFile=TRUE)
        return bool(_k.SetFileInformationByHandle(h, 4, ctypes.byref(flag), 4))

    # ---- criacao RELATIVA a handle do pai (NtCreateFile com RootDirectory) -------------------
    # Rodada 2 (N-G18/N-G19): em vez de CreateDirectoryW(caminho) -- que atravessa componentes
    # trocados -- cada nivel e criado/aberto RELATIVO ao handle do nivel anterior, ja validado
    # (nao-reparse, caminho final == esperado) e mantido ABERTO sem FILE_SHARE_DELETE: enquanto
    # a chamada dura, o pai nao pode ser renomeado/removido/substituido por junction. Assim nada
    # e criado fora do vault; a validacao do caminho final + remocao pelo handle fica como
    # defesa em profundidade.
    _nt = ctypes.WinDLL("ntdll")

    class _US(ctypes.Structure):
        _fields_ = [("Length", ctypes.c_ushort), ("MaximumLength", ctypes.c_ushort), ("Buffer", ctypes.c_void_p)]

    class _OA(ctypes.Structure):
        _fields_ = [("Length", ctypes.c_ulong), ("RootDirectory", HANDLE), ("ObjectName", ctypes.POINTER(_US)),
                    ("Attributes", ctypes.c_ulong), ("SecurityDescriptor", ctypes.c_void_p),
                    ("SecurityQualityOfService", ctypes.c_void_p)]

    class _IOSB(ctypes.Structure):
        _fields_ = [("Status", ctypes.c_void_p), ("Information", ctypes.c_void_p)]

    _nt.NtCreateFile.argtypes = [ctypes.POINTER(HANDLE), wintypes.DWORD, ctypes.POINTER(_OA), ctypes.POINTER(_IOSB),
                                 ctypes.c_void_p, wintypes.ULONG, wintypes.ULONG, wintypes.ULONG, wintypes.ULONG,
                                 ctypes.c_void_p, wintypes.ULONG]
    _nt.NtCreateFile.restype = ctypes.c_long
    COLISAO = -1073741771  # STATUS_OBJECT_NAME_COLLISION (0xC0000035)
    FILE_OPEN, FILE_CREATE, FILE_OPEN_IF = 1, 2, 3
    O_DIR, O_NAODIR, O_SYNC, O_REPARSE = 0x1, 0x40, 0x20, 0x00200000
    SYNCHRONIZE = 0x00100000

    def _nt_abrir(pai, nome, acesso, disposicao, opcoes, share):
        if not nome or "\\" in nome or "/" in nome or ":" in nome or nome in (".", ".."):
            raise ErroIO("nome_invalido")
        buf = ctypes.create_unicode_buffer(nome)
        us = _US(len(nome) * 2, len(nome) * 2 + 2, ctypes.cast(buf, ctypes.c_void_p))
        oa = _OA(ctypes.sizeof(_OA), pai, ctypes.pointer(us), 0x40, None, None)
        h, io = HANDLE(), _IOSB()
        st = _nt.NtCreateFile(ctypes.byref(h), acesso | SYNCHRONIZE, ctypes.byref(oa), ctypes.byref(io), None, 0,
                              share, disposicao, opcoes | O_SYNC | O_REPARSE, None, 0)
        return (h.value if st >= 0 else None), st

    class _Cadeia:
        """Mantem abertos (sem SHARE_DELETE) raiz -> subpastas, cada nivel criado relativo ao pai."""

        def __init__(self, raiz, subdirs):
            self.hs, self.fechar_em_erro = [], True
            self.raiz = raiz
            esperado = raiz
            h = _k.CreateFileW("\\\\?\\" + os.path.abspath(raiz), GENERIC_READ, 3, None, OPEN_EXISTING,
                               F_BACKUP | F_REPARSE, None)
            if h is None or h == INVALID:
                raise ErroIO("abrir_falhou")
            self.hs.append(h)
            try:
                _validar_handle(h, raiz, True)
                for comp in subdirs:
                    esperado = os.path.join(esperado, comp)
                    if _hook_antes_dir:
                        _hook_antes_dir(esperado)
                    criado = True
                    nh, st = _nt_abrir(self.hs[-1], comp, GENERIC_READ | DELETE, FILE_CREATE, O_DIR, 3)
                    if nh is None and st == COLISAO:
                        criado = False
                        nh, st = _nt_abrir(self.hs[-1], comp, GENERIC_READ | DELETE, FILE_OPEN, O_DIR, 3)
                    if nh is None:
                        raise ErroIO("abrir_falhou:%x" % (st & 0xFFFFFFFF))
                    self.hs.append(nh)
                    try:
                        _validar_handle(nh, esperado, True)
                    except ErroIO:
                        if criado:
                            _dispor(nh)
                        raise
                self.esperado = esperado
            except BaseException:
                self.fechar()
                raise

        def fechar(self):
            while self.hs:
                _fechar(self.hs.pop())

        def __enter__(self):
            return self

        def __exit__(self, *a):
            self.fechar()

        def _arquivo(self, nome, disposicao, acesso, share):
            h, st = _nt_abrir(self.hs[-1], nome, acesso, disposicao, O_NAODIR, share)
            if h is None:
                if st == COLISAO:
                    raise FileExistsError(nome)
                raise ErroIO("abrir_falhou:%x" % (st & 0xFFFFFFFF))
            return h

    def _escrever(h, dados):
        n = wintypes.DWORD(0)
        buf = ctypes.create_string_buffer(dados, len(dados))
        if not _k.WriteFile(h, buf, len(dados), ctypes.byref(n), None) or n.value != len(dados):
            raise ErroIO("escrita_falhou")

    def criar_arquivo_exclusivo(raiz, subdirs, nome, dados):
        """Cria raiz/subdirs/nome (CREATE_NEW) relativo a handles validados. Nunca sobrescreve."""
        with _Cadeia(raiz, subdirs) as c:
            alvo = os.path.join(c.esperado, nome)
            if _hook_antes_criar:
                _hook_antes_criar(alvo)
            h = c._arquivo(nome, FILE_CREATE, GENERIC_WRITE | GENERIC_READ | DELETE, 1)
            try:
                try:
                    _validar_handle(h, alvo, False)
                    _escrever(h, dados)
                    _validar_handle(h, alvo, False)
                except ErroIO:
                    _dispor(h)
                    raise
            finally:
                _fechar(h)

    def contar_md(raiz, subdirs):
        with _Cadeia(raiz, subdirs) as c:
            return len([f for f in os.listdir(c.esperado) if f.endswith(".md")])

    def anexar_arquivo(raiz, subdirs, nome, dados):
        """Anexa a raiz/subdirs/nome (cria se preciso), relativo a handles validados (auditoria)."""
        with _Cadeia(raiz, subdirs) as c:
            alvo = os.path.join(c.esperado, nome)
            h = c._arquivo(nome, FILE_OPEN_IF, 0x00000004 | 0x80, 3)  # FILE_APPEND_DATA|READ_ATTRIBUTES
            try:
                _validar_handle(h, alvo, False)
                _escrever(h, dados)
            finally:
                _fechar(h)

    def verificar_cadeia(raiz, subdirs):
        with _Cadeia(raiz, subdirs):
            return True

    class Anexo:
        """Sessao de anexo: cadeia validada + handle do arquivo ABERTOS ate fechar(); grava pelo mesmo handle."""

        def __init__(self, raiz, subdirs, nome):
            self.c = _Cadeia(raiz, subdirs)
            try:
                alvo = os.path.join(self.c.esperado, nome)
                self.h = self.c._arquivo(nome, FILE_OPEN_IF, 0x00000004 | 0x80, 3)
                try:
                    _validar_handle(self.h, alvo, False)
                except ErroIO:
                    _fechar(self.h)
                    raise
            except BaseException:
                self.c.fechar()
                raise

        def escrever(self, dados):
            if _hook_escrita_audit:
                _hook_escrita_audit(dados)
            _escrever(self.h, dados)

        def fechar(self):
            if self.h:
                _fechar(self.h)
                self.h = None
            self.c.fechar()

    def remover_arquivo(raiz, subdirs, nome):
        """Remove raiz/subdirs/nome pelo HANDLE (relativo a cadeia validada). Retorna True se removeu."""
        with _Cadeia(raiz, subdirs) as c:
            h, st = _nt_abrir(c.hs[-1], nome, DELETE | 0x80, FILE_OPEN, O_NAODIR, 7)
            if h is None:
                return False
            try:
                return _dispor(h)
            finally:
                _fechar(h)
else:  # pragma: no cover - fallback POSIX
    def abrir_leitura(caminho, raiz, max_bytes):
        if not _norm(caminho).startswith(_norm(raiz) + os.sep):
            raise ErroIO("fora_do_vault")
        if _hook_antes_abrir:
            _hook_antes_abrir(caminho)
        try:
            fd = os.open(caminho, os.O_RDONLY | os.O_NOFOLLOW)
        except OSError:
            raise ErroIO("abrir_falhou")
        try:
            st = os.fstat(fd)
            if st.st_nlink != 1:
                raise ErroIO("hardlink")
            if _norm(os.path.realpath(caminho)) != _norm(caminho):
                raise ErroIO("caminho_final_fora_do_esperado")
            dados = os.read(fd, max_bytes + 1)
            if len(dados) > max_bytes:
                raise ErroIO("grande")
            return dados, (st.st_dev, st.st_ino)
        finally:
            os.close(fd)

    def _seguro(raiz, subdirs):
        p = raiz
        for comp in subdirs:
            p = os.path.join(p, comp)
            os.makedirs(p, exist_ok=True)
            if os.path.islink(p) or _norm(os.path.realpath(p)) != _norm(p):
                raise ErroIO("reparse_point")
        return p

    def verificar_cadeia(raiz, subdirs):
        _seguro(raiz, subdirs)
        return True

    def contar_md(raiz, subdirs):
        return len([f for f in os.listdir(_seguro(raiz, subdirs)) if f.endswith(".md")])

    def criar_arquivo_exclusivo(raiz, subdirs, nome, dados):
        alvo = os.path.join(_seguro(raiz, subdirs), nome)
        if _hook_antes_criar:
            _hook_antes_criar(alvo)
        fd = os.open(alvo, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
        try:
            os.write(fd, dados)
        finally:
            os.close(fd)

    class Anexo:
        def __init__(self, raiz, subdirs, nome):
            self.alvo = os.path.join(_seguro(raiz, subdirs), nome)

        def escrever(self, dados):
            if _hook_escrita_audit:
                _hook_escrita_audit(dados)
            fd = os.open(self.alvo, os.O_WRONLY | os.O_CREAT | os.O_APPEND | os.O_NOFOLLOW, 0o600)
            try:
                os.write(fd, dados)
            finally:
                os.close(fd)

        def fechar(self):
            pass

    def remover_arquivo(raiz, subdirs, nome):
        try:
            os.unlink(os.path.join(_seguro(raiz, subdirs), nome))
            return True
        except OSError:
            return False

    def anexar_arquivo(raiz, subdirs, nome, dados):
        alvo = os.path.join(_seguro(raiz, subdirs), nome)
        fd = os.open(alvo, os.O_WRONLY | os.O_CREAT | os.O_APPEND | os.O_NOFOLLOW, 0o600)
        try:
            os.write(fd, dados)
        finally:
            os.close(fd)
