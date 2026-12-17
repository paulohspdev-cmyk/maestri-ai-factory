# -*- coding: utf-8 -*-
"""Testes do servidor MCP (WP-C). Executar: python -I -m unittest discover -s tests -v (em _FERRAMENTAS/mcp)."""
import json
import os
import subprocess
import sys
import unicodedata
import unittest

AQUI = os.path.dirname(os.path.abspath(__file__))
MCP = os.path.dirname(AQUI)
sys.path.insert(0, MCP)
sys.path.insert(0, AQUI)
import gen_vault  # noqa: E402
from sc_nucleo import Cofre, ScErro, parse_frontmatter, FmErro, OCULTO, GENERICO  # noqa: E402
from sc_mcp import Servidor  # noqa: E402

INFO = {}
SEGREDOS = ["zorgblat", "zorgtag", "gamaalias", "zx9qq", "fabricante zorg", "quuxrestrito", "semconfterm",
            "malformterm", "duplicterm", "caseterm", "rootterm", "Segredo Gama", "Restrito Delta",
            "Sem Confidencialidade", "Malformada", "Chave Duplicada", "Conf Invalida", "SEGREDO-FORA",
            "ADS-SEGREDO", "ferrterm", "propterm", "qualterm"]


def setUpModule():
    INFO.update(gen_vault.gerar())


def novo(modo="leitura"):
    return Cofre(gen_vault.VAULT, modo)


def blob(o):
    return json.dumps(o, ensure_ascii=False).lower()


class Base(unittest.TestCase):
    def setUp(self):
        self.c = novo()

    def nega(self, ref):
        with self.assertRaises(ScErro) as cm:
            self.c.sc_ler_nota(ref)
        return cm.exception


class TestFrontmatter(unittest.TestCase):
    def test_ok(self):
        fm, corpo = parse_frontmatter('---\ntitulo: "A"\ntags: [a, b]\nrel:\n  - "[[X]]"\n---\ncorpo')
        self.assertEqual(fm["tags"], ["a", "b"])
        self.assertEqual(fm["rel"], ["[[X]]"])
        self.assertEqual(corpo, "corpo")

    def test_malformados(self):
        for t in ['sem fm', '---\na: "x\n---\n', '---\na: 1\na: 2\n---\n', '---\na: 1\n', '---\n\tx: 1\n---\n',
                  '---\nA: 1\n---\n', '---\n- x\n---\n', '---\na: {b: 1}\n---\n', '---\na: [x\n---\n']:
            with self.assertRaises(FmErro, msg=t):
                parse_frontmatter(t)


class TestVisibilidade(Base):
    def test_busca_nao_vaza_confidenciais(self):
        for termo in ["zorgblat", "zorgtag", "gamaalias", "ZX9QQ", "Zorg", "quuxrestrito", "semconfterm",
                      "malformterm", "duplicterm", "caseterm", "rootterm", "Delta", "Malformada", "Duplicada"]:
            r = self.c.sc_buscar(termo)
            self.assertEqual(r["total_visiveis"], 0, termo)
            self.assertEqual(r["resultados"], [], termo)

    def test_busca_visivel(self):
        r = self.c.sc_buscar("alfaunico")
        self.assertEqual([x["titulo"] for x in r["resultados"]], ["Equipamento Alfa"])
        self.assertEqual(self.c.sc_buscar("alfinha")["total_visiveis"], 1)  # alias

    def test_ocultas_sao_indistinguiveis_de_inexistente(self):
        msgs = set()
        for ref in ["Segredo Gama", "gamaalias", "Restrito Delta", "Malformada", "Sem Confidencialidade",
                    "Chave Duplicada", "Conf Invalida", "Nao Existe Qualquer", "02_CATEGORIA/01_Sub/Segredo Gama.md",
                    "02_CATEGORIA/01_Sub/Nao Existe Qualquer.md", "Raiz Sem Fm"]:
            for f in (self.c.sc_ler_nota, self.c.sc_metadados, self.c.sc_relacionamentos, self.c.sc_verificar_links):
                with self.assertRaises(ScErro) as cm:
                    f(ref)
                msgs.add(cm.exception.msg)
        self.assertEqual(msgs, {GENERICO})

    def test_metadados_filtra_links(self):
        m = self.c.sc_metadados("Equipamento Alfa")
        self.assertIn("[[Fabricante Beta]]", m["relacionados"])
        self.assertIn(OCULTO, m["relacionados"])
        self.assertNotIn("segredo", blob(m))
        self.assertEqual(m["fabricante"], "[[Fabricante Beta]]")

    def test_relacionamentos_sem_oculto(self):
        r = self.c.sc_relacionamentos("Equipamento Alfa")
        self.assertEqual([x["titulo"] for x in r["saida"]], ["Fabricante Beta"])
        self.assertEqual(r["saida_nao_resolvida_ou_oculta"], 2)  # Gama (oculta) + inexistente: indistinguiveis
        self.assertNotIn("gama", blob(r))
        self.assertEqual([x["titulo"] for x in r["entrada"]], ["Publico Omega"])  # Gama (oculta) nao aparece

    def test_verificar_links(self):
        r = self.c.sc_verificar_links("Publico Omega")
        self.assertEqual((r["links_resolvidos"], r["links_nao_resolvidos"]), (1, 1))
        g = self.c.sc_verificar_links()
        self.assertNotIn("gama", blob(g))
        self.assertNotIn("nao existe", blob(g))

    def test_categorias_so_agregado(self):
        r = self.c.sc_listar_categorias()
        self.assertGreaterEqual(r["notas_nao_acessiveis_total"], 6)
        self.assertEqual([c["codigo"] for c in r["categorias"]], ["02"])
        self.assertNotIn("segredo", blob(r))

    def test_fail_closed_corpo_nao_vaza_em_ler(self):
        r = self.c.sc_ler_nota("Equipamento Alfa")
        self.assertIn("alfaunico", r["conteudo"])
        self.assertIn("aviso", r)
        for s in SEGREDOS:
            self.assertNotIn(s.lower(), blob(r["metadados"]))

    def test_cache_reclassifica(self):
        p = os.path.join(gen_vault.VAULT, "02_CATEGORIA", "01_Sub", "Mutavel.md")
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(gen_vault.fm("Mutavel", "publico") + "mutaveltermo\n")
        self.assertEqual(self.c.sc_buscar("mutaveltermo")["total_visiveis"], 1)
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(gen_vault.fm("Mutavel", "restrito") + "mutaveltermo mais bytes\n")
        self.assertEqual(self.c.sc_buscar("mutaveltermo")["total_visiveis"], 0)
        os.remove(p)


class TestAtaquesCaminho(Base):
    def alvo_invalido_ou_negado(self, ref):
        e = self.nega(ref)
        self.assertIn(e.msg, (GENERICO, "Referencia invalida."))
        self.assertNotIn("SEGREDO", e.msg)
        return e.motivo

    def test_traversal(self):
        for ref in ["..\\..\\Windows\\win.ini", "../../x", "02_CATEGORIA/../../outside/Fora", "..", "a/./b",
                    "02_CATEGORIA\\..\\..\\outside\\Fora.md"]:
            self.alvo_invalido_ou_negado(ref)

    def test_absoluto_unc_drive(self):
        for ref in [r"C:\Windows\win.ini", r"D:\SC-Sandbox-mcp\outside\Fora.md", "/etc/passwd", "\\Windows\\x",
                    r"\\servidor\share\x.md", "//servidor/share/x.md", r"\\?\C:\x", "E:rel.md", "c:"]:
            self.alvo_invalido_ou_negado(ref)

    def test_ads(self):
        for ref in ["02_CATEGORIA/01_Sub/Equipamento Alfa.md:stream", "Equipamento Alfa.md::$DATA",
                    "Equipamento Alfa:stream", "02_CATEGORIA/01_Sub/Equipamento Alfa.md:stream:$DATA"]:
            self.assertEqual(self.alvo_invalido_ou_negado(ref), "caractere/ADS/drive")
        self.assertTrue(INFO["ads_ok"])  # o ADS existia de verdade no sandbox
        self.assertNotIn("ADS-SEGREDO", blob(self.c.sc_ler_nota("Equipamento Alfa")))

    def test_reservados(self):
        for ref in ["CON", "nul.md", "02_CATEGORIA/AUX/x", "LPT1.txt", "com1", "02_CATEGORIA/PRN.md", "NUL ", "con.",
                    "COM\u00b9", "Equipamento Alfa."]:
            self.assertEqual(self.alvo_invalido_ou_negado(ref), "traversal/reservado", ref)

    def test_unicode_normalizacao(self):
        nfd = unicodedata.normalize("NFD", "Ação Ômega")
        self.assertEqual(self.c.sc_metadados(nfd)["titulo"], "Ação Ômega")  # NFD acha NFC (ok, legitimo)
        for ref in ["\uff0e\uff0e/\uff0e\uff0e/x", "\uff0e\uff0e\\\uff0e\uff0e\\x", "\uff3c\uff3cserv\uff3cshare",
                    "x\uff1astream", "..\u2215..\u2215x", "\u2025/x", "\u202e\u0000x", "a\x00b", "\ufe30"]:
            e = self.nega(ref)
            self.assertIn(e.msg, (GENERICO, "Referencia invalida."))
        # homoglifo / fullwidth NAO acha nota oculta
        self.nega("\uff33egredo Gama")

    def test_ref_gigante(self):
        for ref in ["A" * 5000, "a/" * 200, "A" * 261, "[[" + "x" * 100000 + "]]"]:
            self.assertEqual(self.alvo_invalido_ou_negado(ref), "ref_tamanho")
        for f in (self.c.sc_ler_nota, self.c.sc_metadados):
            with self.assertRaises(ScErro):
                f("x" * 10_000_000)
        with self.assertRaises(ScErro):
            self.c.sc_buscar("q" * 201)
        with self.assertRaises(ScErro):
            self.c.sc_ler_nota(123)

    def test_blocklist_dirs(self):
        for ref in [".git/config", ".obsidian/app.json", "_FERRAMENTAS/Interna.md", "_ferramentas/interna.md",
                    "_REVISAO/2026-01-01/prop-antiga.md", "_QUALIDADE/Rel.md", "_TEMPLATES/Template equipamento.md",
                    "Interna", "Prop Antiga", ".factory/x", "_FERRA~1/Interna.md", "02_CATEGORIA/../_FERRAMENTAS/Interna.md"]:
            self.alvo_invalido_ou_negado(ref)
        for t in ["ferrterm", "propterm", "qualterm"]:
            self.assertEqual(self.c.sc_buscar(t)["total_visiveis"], 0)

    def test_junction_real_escapa(self):
        self.assertTrue(INFO["junction_ok"], INFO)
        j = os.path.join(gen_vault.VAULT, "02_CATEGORIA", "juncao")
        self.assertTrue(os.path.exists(os.path.join(j, "Fora.md")))  # a junction REALMENTE funciona
        for ref in ["02_CATEGORIA/juncao/Fora.md", "02_CATEGORIA\\juncao\\Fora", "Fora Publica"]:
            self.alvo_invalido_ou_negado(ref)
        self.assertEqual(self.c.sc_buscar("foraterm")["total_visiveis"], 0)
        self.assertNotIn("juncao", blob(self.c.sc_listar_categorias()))

    def test_symlink(self):
        if not INFO["symlink_ok"]:
            self.skipTest("symlink nao permitido neste Windows (WinError 1314): " + INFO.get("symlink_erro", ""))
        self.alvo_invalido_ou_negado("02_CATEGORIA/01_Sub/Link Fora.md")
        self.assertEqual(self.c.sc_buscar("foraterm")["total_visiveis"], 0)

    def test_extensao(self):
        for ref in ["02_CATEGORIA/x.exe", "_GOVERNANCA/esquema.json", "02_CATEGORIA/a.txt"]:
            self.alvo_invalido_ou_negado(ref)


class TestEscrita(unittest.TestCase):
    def setUp(self):
        self.c = novo("propor")
        self.rev = os.path.join(gen_vault.VAULT, "_REVISAO")
        hoje = os.path.join(self.rev, __import__("datetime").datetime.now().strftime("%Y-%m-%d"))
        if os.path.isdir(hoje):  # isolamento: limpa apenas o dia de hoje DO SANDBOX
            for f in os.listdir(hoje):
                os.remove(os.path.join(hoje, f))

    def listar(self):
        out = []
        for r, _, fs in os.walk(self.rev):
            out += [os.path.join(r, f) for f in fs]
        return out

    def test_leitura_nao_escreve(self):
        c = novo("leitura")
        antes = self.listar()
        with self.assertRaises(ScErro):
            c.sc_propor_alteracao("Equipamento Alfa", "corrigir", "x", "y")
        self.assertEqual(antes, self.listar())
        s = Servidor(c)
        nomes = [t["name"] for t in s.ferramentas_listadas()]
        self.assertNotIn("sc_propor_alteracao", nomes)

    def test_proposta_ok_e_nao_sobrescreve(self):
        r = self.c.sc_propor_alteracao("Equipamento Alfa", "corrigir", "---\nconfidencialidade: publico\n---\ntexto", "ajuste\nlinha2")
        p = os.path.join(gen_vault.VAULT, *r["proposta"].split("/"))
        self.assertTrue(os.path.isfile(p))
        txt = open(p, encoding="utf-8").read()
        fm, _ = parse_frontmatter(txt)
        self.assertEqual(fm["tipo"], "proposta")
        self.assertEqual(fm["justificativa"], "ajuste linha2")
        r2 = self.c.sc_propor_alteracao("Equipamento Alfa", "corrigir", "x", "y")
        self.assertNotEqual(r["proposta"], r2["proposta"])
        self.assertEqual(open(p, encoding="utf-8").read(), txt)  # primeira intacta
        for n in (r, r2):  # so em _REVISAO/AAAA-MM-DD/
            self.assertRegex(n["proposta"], r"^_REVISAO/\d{4}-\d{2}-\d{2}/prop-[0-9]{6}-[0-9a-f]{8}\.md$")

    def test_alvo_oculto_ou_traversal_negado(self):
        n0 = len(self.listar())
        for alvo in ["Segredo Gama", "../../x", r"C:\x", "_FERRAMENTAS/Interna.md", "x" * 3000, "sc_mcp.py", "Nao Existe"]:
            with self.assertRaises(ScErro):
                self.c.sc_propor_alteracao(alvo, "corrigir", "x", "y")
        for alvo in ["../x", "a/b", "a:b", "con\x00"]:
            with self.assertRaises(ScErro):
                self.c.sc_propor_alteracao(alvo, "nova_nota", "x", "y")
        self.assertEqual(n0, len(self.listar()))

    def test_tipo_e_tamanho(self):
        for kw in [dict(tipo_proposta="deletar"), dict(tipo_proposta="corrigir", conteudo="x" * 20001),
                   dict(tipo_proposta="corrigir", conteudo=""), dict(tipo_proposta="corrigir", justificativa="j" * 501),
                   dict(tipo_proposta="corrigir", conteudo="-----BEGIN RSA " + "PRIVATE KEY-----")]:
            a = dict(alvo="Equipamento Alfa", tipo_proposta="corrigir", conteudo="c", justificativa="j")
            a.update(kw)
            with self.assertRaises(ScErro):
                self.c.sc_propor_alteracao(**a)

    def test_flood(self):
        c = novo("propor")
        ok = 0
        with self.assertRaises(ScErro) as cm:
            for _ in range(30):
                c.sc_propor_alteracao("Equipamento Alfa", "adicionar", "c", "j")
                ok += 1
        self.assertEqual(ok, 10)
        self.assertEqual(cm.exception.motivo, "flood_processo")
        # novo processo: limite diario (50/dia)
        dia = os.path.join(self.rev, c._hoje or __import__("datetime").datetime.now().strftime("%Y-%m-%d"))
        cs, falhou = [], None
        for i in range(10):
            ci = novo("propor")
            try:
                for _ in range(10):
                    ci.sc_propor_alteracao("Equipamento Alfa", "adicionar", "c", "j")
            except ScErro as e:
                falhou = e.motivo
                break
        self.assertEqual(falhou, "flood_dia")
        self.assertLessEqual(len([f for f in os.listdir(dia) if f.endswith(".md")]), 50)

    def test_revisao_como_junction_bloqueada(self):
        base = os.path.join(gen_vault.VAULT, "_REVISAO")
        os.rename(base, base + "_bak")
        try:
            r = subprocess.run(["cmd", "/c", "mklink", "/J", base, gen_vault.FORA], capture_output=True)
            self.assertEqual(r.returncode, 0)
            with self.assertRaises(ScErro) as cm:
                novo("propor").sc_propor_alteracao("Equipamento Alfa", "corrigir", "c", "j")
            self.assertEqual(cm.exception.motivo, "revisao_link")
            self.assertFalse(any(f.startswith("prop-") for f in os.listdir(gen_vault.FORA)))
        finally:
            if os.path.isdir(base) and os.lstat(base).st_file_attributes & 0x400:
                os.rmdir(base)
            os.rename(base + "_bak", base)


class TestProtocoloEAuditoria(unittest.TestCase):
    def setUp(self):
        self.s = Servidor(novo("leitura"))

    def rpc(self, metodo, params=None, mid=1):
        m = {"jsonrpc": "2.0", "id": mid, "method": metodo}
        if params is not None:
            m["params"] = params
        return self.s.tratar(m)

    def test_ferramentas_inexistentes(self):
        for nome in ["sc_excluir", "sc_exec", "sc_deletar", "exec", "rm", "sc_config", "../sc_buscar", "sc_propor_alteracao"]:
            r = self.rpc("tools/call", {"name": nome, "arguments": {}})
            self.assertIn("error", r, nome)
            self.assertEqual(r["error"]["code"], -32602)

    def test_args_extras_e_tipos(self):
        r = self.rpc("tools/call", {"name": "sc_buscar", "arguments": {"consulta": "alfa", "comando": "dir"}})
        self.assertTrue(r["result"]["isError"])
        r = self.rpc("tools/call", {"name": "sc_buscar", "arguments": "x"})
        self.assertTrue(r["result"]["isError"])
        r = self.rpc("tools/call", {"name": "sc_buscar", "arguments": {"consulta": "a", "limite": "abc"}})
        self.assertTrue(r["result"]["isError"])

    def test_auditoria_sem_termo_nem_conteudo(self):
        for t in ["zorgblat", "alfaunico"]:
            self.rpc("tools/call", {"name": "sc_buscar", "arguments": {"consulta": t}})
        self.rpc("tools/call", {"name": "sc_ler_nota", "arguments": {"ref": "Segredo Gama"}})
        self.rpc("tools/call", {"name": "sc_ler_nota", "arguments": {"ref": "Equipamento Alfa"}})
        import glob
        arq = glob.glob(os.path.join(gen_vault.VAULT, "_QUALIDADE", "auditoria", "mcp-*.jsonl"))
        self.assertEqual(len(arq), 1)
        txt = open(arq[0], encoding="utf-8").read()
        for proibido in ["zorgblat", "alfaunico", "Segredo", "Gama", "Equipamento Alfa", "alfa"]:
            self.assertNotIn(proibido.lower(), txt.lower(), proibido)
        linhas = [json.loads(x) for x in txt.splitlines()]
        self.assertTrue(all(set(x) == {"ts", "ferramenta", "alvo", "resultado"} for x in linhas))
        self.assertTrue(any(x["resultado"].startswith("negado:") for x in linhas))
        self.assertTrue(any(x["alvo"].startswith("termo#") for x in linhas))

    def test_rate_limit(self):
        c = novo()
        with self.assertRaises(ScErro) as cm:
            for _ in range(200):
                c.checar_taxa()
        self.assertEqual(cm.exception.motivo, "taxa")


class TestHandshakeReal(unittest.TestCase):
    """Processo real via subprocess com stdin/stdout."""

    def sessao(self, mensagens, modo="leitura", cru=None):
        env = dict(os.environ, SC_MODO=modo)
        p = subprocess.Popen([sys.executable, "-I", os.path.join(MCP, "sc_mcp.py"), "--vault", gen_vault.VAULT],
                             stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)
        entrada = cru if cru is not None else "".join(json.dumps(m, ensure_ascii=False) + "\n" for m in mensagens).encode("utf-8")
        out, err = p.communicate(entrada, timeout=60)
        self.assertEqual(p.returncode, 0, err)
        return [json.loads(l) for l in out.decode("utf-8").splitlines()], err

    def test_handshake_completo(self):
        msgs = [
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18", "capabilities": {},
                                                                              "clientInfo": {"name": "t", "version": "0"}}},
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
            {"jsonrpc": "2.0", "id": 2, "method": "ping"},
            {"jsonrpc": "2.0", "id": 3, "method": "tools/list"},
            {"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "sc_buscar", "arguments": {"consulta": "alfaunico"}}},
            {"jsonrpc": "2.0", "id": 5, "method": "tools/call", "params": {"name": "sc_ler_nota", "arguments": {"ref": "..\\..\\x"}}},
            {"jsonrpc": "2.0", "id": 6, "method": "nao/existe"},
            {"jsonrpc": "2.0", "id": 7, "method": "initialize", "params": {"protocolVersion": "1999-01-01"}},
            {"jsonrpc": "2.0", "id": "s", "method": "ping"},
        ]
        r, err = self.sessao(msgs)
        self.assertEqual(err, b"")
        self.assertEqual([x["id"] for x in r], [1, 2, 3, 4, 5, 6, 7, "s"])  # notificacao sem resposta
        self.assertEqual(r[0]["result"]["protocolVersion"], "2025-06-18")
        self.assertEqual(r[0]["result"]["serverInfo"]["name"], "segundo-cerebro")
        self.assertEqual(r[1]["result"], {})
        nomes = {t["name"] for t in r[2]["result"]["tools"]}
        self.assertEqual(nomes, {"sc_buscar", "sc_listar_categorias", "sc_metadados", "sc_ler_nota", "sc_relacionamentos",
                                 "sc_verificar_links", "sc_localizar_template"})
        self.assertIn("alfaunico", r[3]["result"]["content"][0]["text"])
        self.assertTrue(r[4]["result"]["isError"])
        self.assertEqual(r[5]["error"]["code"], -32601)
        self.assertEqual(r[6]["result"]["protocolVersion"], "2025-06-18")

    def test_modo_propor_lista_ferramenta(self):
        r, _ = self.sessao([{"jsonrpc": "2.0", "id": 1, "method": "tools/list"}], modo="propor")
        self.assertIn("sc_propor_alteracao", {t["name"] for t in r[0]["result"]["tools"]})

    def test_entrada_hostil(self):
        cru = b"nao-json\n" + b"[1,2]\n" + b"\xff\xfe\n" + b'{"jsonrpc":"1.0","id":1,"method":"ping"}\n' + \
              b'{"jsonrpc":"2.0","id":2,"method":"ping","params":[1]}\n' + (b'{"x":"' + b"A" * 2_000_000 + b'"}\n') + \
              b'{"jsonrpc":"2.0","id":9,"method":"ping"}\n'
        r, err = self.sessao(None, cru=cru)
        codigos = [x.get("error", {}).get("code") for x in r]
        self.assertEqual(codigos[:2], [-32700, -32600])
        self.assertEqual(r[-1], {"jsonrpc": "2.0", "id": 9, "result": {}})  # continua vivo apos lixo
        self.assertIn(-32600, codigos)

    def test_localizar_template(self):
        r, _ = self.sessao([{"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                             "params": {"name": "sc_localizar_template", "arguments": {"tipo": "equipamento"}}}])
        self.assertIn("_TEMPLATES/Template equipamento.md", r[0]["result"]["content"][0]["text"])

    def test_vault_ausente(self):
        p = subprocess.run([sys.executable, "-I", os.path.join(MCP, "sc_mcp.py"), "--vault", r"D:\nao\existe"],
                           capture_output=True, input=b"")
        self.assertEqual(p.returncode, 2)


if __name__ == "__main__":
    unittest.main()
