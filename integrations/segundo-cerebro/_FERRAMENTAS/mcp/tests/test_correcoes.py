# -*- coding: utf-8 -*-
"""Testes das correcoes G-01..G-06 (revisao Codex). Reproduzem as falhas no codigo antigo.
Para rodar contra o codigo ANTIGO: defina SC_NUCLEO_ALT=<pasta com sc_nucleo.py antigo>."""
import json
import os
import sys
import threading
import time
import unittest
import _winapi

AQUI = os.path.dirname(os.path.abspath(__file__))
MCP = os.path.dirname(AQUI)
ALT = os.environ.get("SC_NUCLEO_ALT")
if ALT:
    sys.path.insert(0, ALT)
sys.path.insert(1, MCP)
sys.path.insert(2, AQUI)
import gen_vault  # noqa: E402
import sc_nucleo  # noqa: E402
from sc_nucleo import Cofre, ScErro, OCULTO, GENERICO  # noqa: E402

try:
    import sc_winio
except ImportError:  # codigo antigo
    sc_winio = None

INFO = {}
FORA2 = gen_vault.FORA + "2"
FORA3 = gen_vault.FORA + "3"
SUB = os.path.join(gen_vault.VAULT, "02_CATEGORIA", "01_Sub")


def setUpModule():
    INFO.update(gen_vault.gerar())
    for f in (FORA2, FORA3):
        os.makedirs(f, exist_ok=True)


def blob(o):
    return json.dumps(o, ensure_ascii=False).lower()


def junction(alvo, link):
    _winapi.CreateJunction(alvo, link)


def desfazer_junction(link):
    if os.path.lexists(link) and os.lstat(link).st_file_attributes & 0x400:
        os.rmdir(link)


class G01Wikilinks(unittest.TestCase):
    PROIBIDOS = ["segredo", "gama", "restrito delta", "restrito"]

    def setUp(self):
        self.c = Cofre(gen_vault.VAULT)

    def test_metadados_sem_wikilink_oculto_em_nenhum_campo(self):
        m = self.c.sc_metadados("Duplo Visivel")
        b = blob(m)
        for p in self.PROIBIDOS:
            self.assertNotIn(p, b, p)
        self.assertIn(OCULTO.lower(), b)
        self.assertIn("[[fabricante beta]]", b)  # visivel preservado
        self.assertNotIn("[[segredo gama", b)

    def test_ler_nota_e_relacionamentos_e_busca(self):
        r = self.c.sc_ler_nota("Duplo Visivel")
        for p in self.PROIBIDOS:
            self.assertNotIn(p, blob(r), p)
        self.assertIn("duplounico", r["conteudo"])
        for p in self.PROIBIDOS:
            self.assertNotIn(p, blob(self.c.sc_relacionamentos("Duplo Visivel")), p)
        b = self.c.sc_buscar("duplounico")
        self.assertEqual(b["total_visiveis"], 1)
        for p in self.PROIBIDOS:
            self.assertNotIn(p, blob(b), p)

    def test_busca_pelo_titulo_oculto_dentro_de_link_nao_acha(self):
        for t in ["gama", "Segredo Gama", "delta"]:
            self.assertEqual(self.c.sc_buscar(t)["total_visiveis"], 0, t)


class G02Hardlink(unittest.TestCase):
    def setUp(self):
        self.c = Cofre(gen_vault.VAULT)

    def test_hardlink_real_nao_vaza(self):
        self.assertTrue(INFO["hardlink_ok"], INFO)
        self.assertEqual(os.lstat(os.path.join(SUB, "Hardlink.md")).st_nlink, 2)
        for f in (self.c.sc_ler_nota, self.c.sc_metadados):
            with self.assertRaises(ScErro) as cm:
                f("Hardlink")
            self.assertEqual(cm.exception.msg, GENERICO)
        for t in ["EXTERNAL-SECRET-REPRO", "hardterm"]:
            self.assertEqual(self.c.sc_buscar(t)["total_visiveis"], 0)

    def test_handle_final_path_fora_do_vault_rejeitado(self):
        if sc_winio is None:
            self.fail("sc_winio inexistente (codigo antigo)")
        alvo = os.path.join(gen_vault.VAULT, "02_CATEGORIA", "juncao", "Fora.md")
        with self.assertRaises(Exception) as cm:
            sc_winio.abrir_leitura(alvo, os.path.realpath(gen_vault.VAULT), 100000)
        self.assertIn("fora", str(cm.exception).lower() + getattr(cm.exception, "motivo", ""))


def _preparar_corrida():
    d = os.path.join(gen_vault.VAULT, "02_CATEGORIA", "corrida")
    desfazer_junction(d)
    for p in (d, d + "_bak"):
        if os.path.isdir(p) and not os.path.lexists(p + "x"):
            pass
    os.makedirs(d, exist_ok=True)
    from gen_vault import fm
    with open(os.path.join(d, "Corrida Interna.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(fm("Corrida Interna", "publico") + "interno corridaint\n")
    os.makedirs(FORA2, exist_ok=True)
    with open(os.path.join(FORA2, "Corrida Interna.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(fm("Corrida Interna", "publico") + "RACE-EXTERNAL corridaext\n")
    return d


class G03LeituraToctou(unittest.TestCase):
    def setUp(self):
        self.d = _preparar_corrida()

    def tearDown(self):
        sc_nucleo.__dict__.pop("open", None)
        if sc_winio is not None:
            sc_winio._hook_antes_abrir = None

    def _restaurar(self):
        desfazer_junction(self.d)
        if os.path.isdir(self.d + "_bak") and not os.path.exists(self.d):
            os.rename(self.d + "_bak", self.d)

    def test_troca_deterministica_entre_listar_e_abrir(self):
        feito = []

        def swap(caminho):
            if caminho.endswith("Corrida Interna.md") and not feito:
                feito.append(1)
                os.rename(self.d, self.d + "_bak")
                junction(FORA2, self.d)

        real_open = open
        sc_nucleo.open = lambda p, *a, **k: (swap(str(p)), real_open(p, *a, **k))[1]
        if sc_winio is not None:
            sc_winio._hook_antes_abrir = swap
        try:
            c = Cofre(gen_vault.VAULT)
            r = c.sc_buscar("corridaext")
            self.assertEqual(feito, [1])  # a troca realmente aconteceu
            self.assertEqual(r["total_visiveis"], 0)
            self.assertNotIn("race-external", blob(r))
            self.assertNotIn("race-external", blob(c.sc_buscar("corridaint")))
        finally:
            self._restaurar()

    def test_troca_por_thread(self):
        parar = threading.Event()
        trocas = [0]

        def atacante():
            while not parar.is_set():
                try:
                    os.rename(self.d, self.d + "_bak")
                    junction(FORA2, self.d)
                    trocas[0] += 1
                    time.sleep(0.0005)
                    os.rmdir(self.d)
                    os.rename(self.d + "_bak", self.d)
                except OSError:
                    try:
                        desfazer_junction(self.d)
                        if os.path.isdir(self.d + "_bak") and not os.path.exists(self.d):
                            os.rename(self.d + "_bak", self.d)
                    except OSError:
                        pass

        t = threading.Thread(target=atacante)
        t.start()
        vazou, iters = 0, 0
        try:
            fim = time.time() + 8
            while time.time() < fim:
                c = Cofre(gen_vault.VAULT)
                iters += 1
                try:
                    if "race-external" in blob(c.sc_buscar("corridaext")):
                        vazou += 1
                except ScErro:
                    pass
        finally:
            parar.set()
            t.join()
            self._restaurar()
        print("\n[G-03 thread] iteracoes=%d trocas=%d vazamentos=%d" % (iters, trocas[0], vazou))
        self.assertGreater(trocas[0], 20)
        self.assertEqual(vazou, 0)


class G04EscritaToctou(unittest.TestCase):
    def setUp(self):
        self.base = os.path.join(gen_vault.VAULT, "_REVISAO")
        self.hoje = os.path.join(self.base, time.strftime("%Y-%m-%d"))
        os.makedirs(self.hoje, exist_ok=True)
        for f in os.listdir(self.hoje):
            os.remove(os.path.join(self.hoje, f))
        for f in os.listdir(FORA3):
            os.remove(os.path.join(FORA3, f))
        self.old = (sc_nucleo.MAX_PROP_DIA, sc_nucleo.MAX_PROP_PROCESSO)
        sc_nucleo.MAX_PROP_DIA = sc_nucleo.MAX_PROP_PROCESSO = 10 ** 9

    def tearDown(self):
        sc_nucleo.MAX_PROP_DIA, sc_nucleo.MAX_PROP_PROCESSO = self.old
        if sc_winio is not None:
            sc_winio._hook_antes_criar = None
        desfazer_junction(self.hoje)
        if os.path.isdir(self.hoje + "_bak") and not os.path.exists(self.hoje):
            os.rename(self.hoje + "_bak", self.hoje)

    def fora(self):
        return [f for f in os.listdir(FORA3)]

    def test_troca_deterministica_apos_validar(self):
        feito, bloqueado = [], []

        def swap(*a):
            if not feito:
                feito.append(1)
                try:
                    os.rename(self.hoje, self.hoje + "_bak")
                    junction(FORA3, self.hoje)
                except OSError as e:  # handle do pai mantido aberto => troca impossivel (protecao)
                    bloqueado.append(type(e).__name__)

        class P:  # proxy de os (codigo antigo): dispara a troca entre validacao e criacao
            def __getattr__(s, n):
                return getattr(os, n)

            def listdir(s, p):
                r = os.listdir(p)
                swap()
                return r
        sc_nucleo.os = P()
        if sc_winio is not None:
            sc_winio._hook_antes_criar = swap
        try:
            c = Cofre(gen_vault.VAULT, "propor")
            try:
                c.sc_propor_alteracao("Equipamento Alfa", "corrigir", "conteudo", "just")
            except ScErro:
                pass
        finally:
            sc_nucleo.os = os
        self.assertEqual(feito, [1])
        self.assertEqual(self.fora(), [], "proposta escapou para fora do vault")
        print("\n[G-04 det] troca bloqueada pelo handle do pai: %s" % bloqueado)

    def test_troca_por_thread(self):
        parar = threading.Event()
        trocas = [0]

        def atacante():
            while not parar.is_set():
                try:  # esvazia, troca a pasta diaria por junction para fora, desfaz, repete
                    for f in os.listdir(self.hoje):
                        os.remove(os.path.join(self.hoje, f))
                    os.rmdir(self.hoje)
                    junction(FORA3, self.hoje)
                    trocas[0] += 1
                    time.sleep(0.0003)
                    os.rmdir(self.hoje)
                    os.mkdir(self.hoje)
                except OSError:
                    try:
                        desfazer_junction(self.hoje)
                        os.makedirs(self.hoje, exist_ok=True)
                    except OSError:
                        pass

        t = threading.Thread(target=atacante)
        t.start()
        iters = ok = 0
        try:
            fim = time.time() + 8
            while time.time() < fim:
                c = Cofre(gen_vault.VAULT, "propor")
                iters += 1
                try:
                    c.sc_propor_alteracao("Equipamento Alfa", "corrigir", "c", "j")
                    ok += 1
                except (ScErro, OSError):
                    pass
        finally:
            parar.set()
            t.join()
        escapou = self.fora()
        print("\n[G-04 thread] iteracoes=%d gravadas=%d trocas=%d escapou=%d" % (iters, ok, trocas[0], len(escapou)))
        self.assertGreater(trocas[0], 20)
        self.assertEqual(escapou, [])


class Rodada2(unittest.TestCase):
    def setUp(self):
        self.base = os.path.join(gen_vault.VAULT, "_REVISAO")
        self.hoje = time.strftime("%Y-%m-%d")
        self.old = (sc_nucleo.MAX_PROP_DIA, sc_nucleo.MAX_PROP_PROCESSO)
        for f in os.listdir(FORA3):
            p = os.path.join(FORA3, f)
            os.rmdir(p) if os.path.isdir(p) else os.remove(p)
        d = os.path.join(self.base, self.hoje)
        if os.path.isdir(d):
            for f in os.listdir(d):
                os.remove(os.path.join(d, f))
            os.rmdir(d)  # forca criacao da pasta diaria durante o teste

    def tearDown(self):
        if sc_winio is not None:
            sc_winio._hook_antes_dir = None
        desfazer_junction(self.base)
        if os.path.isdir(self.base + "_bak") and not os.path.exists(self.base):
            os.rename(self.base + "_bak", self.base)
        desfazer_junction(os.path.join(gen_vault.VAULT, "_QUALIDADE", "auditoria"))

    def test_N_G18_diretorio_diario_nao_fica_fora(self):
        feito = []

        bloqueado = []

        def swap(caminho):
            if caminho.endswith(self.hoje) and not feito:
                feito.append(1)
                try:
                    os.rename(self.base, self.base + "_bak")
                    junction(FORA3, self.base)
                except OSError as e:  # _REVISAO aberto sem SHARE_DELETE: nao pode ser trocado
                    bloqueado.append(type(e).__name__)
        if sc_winio is None:
            self.fail("sc_winio inexistente")
        sc_winio._hook_antes_dir = swap
        c = Cofre(gen_vault.VAULT, "propor")
        try:
            c.sc_propor_alteracao("Equipamento Alfa", "corrigir", "c", "j")
        except ScErro:
            pass
        print("\n[N-G18] troca de _REVISAO bloqueada: %s" % bloqueado)
        self.assertEqual(feito, [1])
        self.assertEqual(os.listdir(FORA3), [], "diretorio criado fora do vault ficou: %s" % os.listdir(FORA3))

    def test_N_G19_auditoria_em_junction_nao_grava_fora(self):
        aud = os.path.join(gen_vault.VAULT, "_QUALIDADE", "auditoria")
        if os.path.isdir(aud) and not os.lstat(aud).st_file_attributes & 0x400:
            for f in os.listdir(aud):
                os.remove(os.path.join(aud, f))
            os.rmdir(aud)
        junction(FORA3, aud)
        c = Cofre(gen_vault.VAULT)
        from sc_mcp import Servidor
        s = Servidor(c)
        r = s.tratar({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                      "params": {"name": "sc_buscar", "arguments": {"consulta": "alfaunico"}}})
        self.assertEqual(os.listdir(FORA3), [], "auditoria vazou para fora do vault")
        self.assertTrue(r["result"]["isError"])  # fail-closed: sem auditoria nao ha servico
        self.assertNotIn("alfa", json.dumps(r).lower())


class Rodada3(unittest.TestCase):
    """N-G22: efeito (proposta) nao pode permanecer se a auditoria falhar depois."""

    def setUp(self):
        self.aud = os.path.join(gen_vault.VAULT, "_QUALIDADE", "auditoria")
        self.hoje = os.path.join(gen_vault.VAULT, "_REVISAO", time.strftime("%Y-%m-%d"))
        os.makedirs(self.hoje, exist_ok=True)
        for f in os.listdir(self.hoje):
            os.remove(os.path.join(self.hoje, f))
        for f in os.listdir(FORA3):
            os.remove(os.path.join(FORA3, f))
        self.old = (sc_nucleo.MAX_PROP_DIA, sc_nucleo.MAX_PROP_PROCESSO)
        self.orig = {n: getattr(Cofre, n) for n in ("auditoria_disponivel", "auditoria_abrir") if hasattr(Cofre, n)}

    def tearDown(self):
        for n, f in self.orig.items():
            setattr(Cofre, n, f)
        if sc_winio is not None:
            sc_winio._hook_escrita_audit = None
        if os.path.lexists(self.aud) and os.lstat(self.aud).st_file_attributes & 0x400:
            os.rmdir(self.aud)
            if os.path.isdir(self.aud + "_bak"):
                os.rename(self.aud + "_bak", self.aud)
        os.makedirs(self.aud, exist_ok=True)

    def _servidor(self):
        from sc_mcp import Servidor
        return Servidor(Cofre(gen_vault.VAULT, "propor"))

    def _chamar(self, s):
        return s.tratar({"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {
            "name": "sc_propor_alteracao",
            "arguments": {"alvo": "Equipamento Alfa", "tipo_proposta": "corrigir", "conteudo": "c", "justificativa": "j"}}})

    def _props(self):
        return [f for f in os.listdir(self.hoje) if f.startswith("prop-")]

    def test_troca_da_auditoria_apos_disponivel_nao_deixa_proposta(self):
        bloqueado = []

        def swap():
            try:
                os.rename(self.aud, self.aud + "_bak")
                junction(FORA3, self.aud)
            except OSError as e:
                bloqueado.append(type(e).__name__)
        for nome, f in list(self.orig.items()):
            def wrapper(self_, *a, _f=f, **k):
                r = _f(self_, *a, **k)
                swap()
                return r
            setattr(Cofre, nome, wrapper)
        r = self._chamar(self._servidor())
        print("\n[N-G22] troca bloqueada=%s isError=%s props=%d fora=%s" % (
            bloqueado, r["result"]["isError"], len(self._props()), os.listdir(FORA3)))
        self.assertEqual(os.listdir(FORA3), [], "algo externo foi criado")
        if r["result"]["isError"]:
            self.assertEqual(self._props(), [], "proposta permaneceu apesar do erro de auditoria")
        else:
            self.assertEqual(len(self._props()), 1)

    def test_falha_de_escrita_da_auditoria_reverte_proposta(self):
        if sc_winio is None or not hasattr(sc_winio, "_hook_escrita_audit"):
            # codigo antigo: simula falha de gravacao do registro e verifica o efeito residual
            orig = Cofre.auditar

            def falha(self_, ferr, alvo, res, *a, **k):
                if res == "ok":
                    raise ScErro("Auditoria indisponivel; resultado retido.", "auditoria")
                return orig(self_, ferr, alvo, res, *a, **k)
            Cofre.auditar = falha
            try:
                r = self._chamar(self._servidor())
            finally:
                Cofre.auditar = orig
        else:
            def boom(dados):
                raise sc_winio.ErroIO("escrita_falhou")
            sc_winio._hook_escrita_audit = boom
            r = self._chamar(self._servidor())
        self.assertTrue(r["result"]["isError"])
        self.assertEqual(self._props(), [], "proposta permaneceu apos falha da auditoria")
        self.assertEqual(os.listdir(FORA3), [])


class G06Limites(unittest.TestCase):
    def test_limite_total_de_bytes(self):
        c = Cofre(gen_vault.VAULT, max_bytes_total=2000)
        with self.assertRaises(ScErro) as cm:
            c.sc_buscar("alfaunico")
        self.assertEqual(cm.exception.motivo, "limite_bytes")

    def test_limite_de_notas(self):
        c = Cofre(gen_vault.VAULT, max_notas=3)
        with self.assertRaises(ScErro) as cm:
            c.sc_listar_categorias()
        self.assertEqual(cm.exception.motivo, "limite")

    def test_orcamento_de_tempo(self):
        c = Cofre(gen_vault.VAULT, orcamento_s=0.0)
        with self.assertRaises(ScErro) as cm:
            c.checar_taxa()
            c.sc_buscar("alfaunico")
        self.assertEqual(cm.exception.motivo, "tempo")

    def test_defaults_documentados(self):
        self.assertEqual(sc_nucleo.MAX_BYTES_TOTAL, 256 * 1024 * 1024)

    def test_normaliza_corpo_uma_vez(self):
        c = Cofre(gen_vault.VAULT)
        orig = sc_nucleo.chave_busca
        n = [0]

        def contador(s):
            n[0] += 1
            return orig(s)
        sc_nucleo.chave_busca = contador
        try:
            c.sc_buscar("alfaunico")
            primeira = n[0]
            n[0] = 0
            c.sc_buscar("alfaunico")
            segunda = n[0]
        finally:
            sc_nucleo.chave_busca = orig
        print("\n[G-06] chamadas de normalizacao: 1a busca=%d, 2a busca=%d" % (primeira, segunda))
        self.assertLessEqual(segunda, 12)
        self.assertLess(segunda, primeira)


if __name__ == "__main__":
    unittest.main()
