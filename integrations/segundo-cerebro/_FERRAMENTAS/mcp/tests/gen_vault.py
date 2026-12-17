# -*- coding: utf-8 -*-
"""Gera vault SINTETICO em D:\\SC-Sandbox-mcp\\vault (so dados ficticios). Recria do zero."""
import os
import shutil
import subprocess
import sys
import unicodedata

BASE = r"D:\SC-Sandbox-mcp"
VAULT = os.path.join(BASE, "vault")
FORA = os.path.join(BASE, "outside")


def fm(titulo, conf="interno", tipo="equipamento", extra=None, cat="02", aliases=None, tags=None, omit_conf=False):
    linhas = ["---", 'id: SC-EQP-%08d' % (sum(map(ord, titulo)) % 99999999),
              'titulo: "%s"' % titulo, "aliases: [%s]" % ", ".join('"%s"' % a for a in (aliases or [])),
              "tipo: " + tipo, "categoria: " + cat, "subcategoria: 01",
              "tags: [%s]" % ", ".join(tags or ["sintetico"]), "relacionados: []", "fontes: []",
              "criado: 2026-01-01", "validacao: rascunho"]
    if not omit_conf:
        linhas.append("confidencialidade: " + conf)
    for k, v in (extra or {}).items():
        if k == "relacionados":
            linhas = [x for x in linhas if not x.startswith("relacionados:")]
        linhas.append("%s: %s" % (k, v))
    linhas.append("---")
    return "\n".join(linhas) + "\n"


def w(rel, texto, base=None):
    p = os.path.join(base or VAULT, *rel.split("/"))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(texto)
    return p


def limpar():
    for extra in (FORA + "2", FORA + "3"):
        if os.path.isdir(extra):
            shutil.rmtree(extra)
    if os.path.isdir(VAULT):
        for raiz, dirs, _ in os.walk(VAULT):  # remove junction sem seguir
            for d in list(dirs):
                p = os.path.join(raiz, d)
                if os.path.isdir(p) and (os.lstat(p).st_file_attributes & 0x400):
                    os.rmdir(p)
                    dirs.remove(d)
        for raiz, dirs, files in os.walk(VAULT):
            for f in files:
                p = os.path.join(raiz, f)
                if os.path.islink(p):
                    os.unlink(p)
        shutil.rmtree(VAULT)
    if os.path.isdir(FORA):
        shutil.rmtree(FORA)


def gerar():
    """Retorna dict com info (symlink_ok, junction_ok)."""
    limpar()
    info = {}
    w("_GOVERNANCA/taxonomia.json", '{"categorias":[{"codigo":"02","titulo":"Categoria Dois"}]}')
    w("_GOVERNANCA/esquema.json", '{"tipos":{"equipamento":"EQP","fabricante":"FAB","moc":"MOC"}}')
    d = "02_CATEGORIA/01_Sub/"
    w(d + "Equipamento Alfa.md", fm("Equipamento Alfa", "publico", tags=["alfa", "sintetico"], aliases=["Alfinha"],
      extra={"relacionados": '["[[Fabricante Beta]]", "[[Segredo Gama]]"]', "fabricante": '"[[Fabricante Beta]]"'})
      + "Texto publico alfaunico. Veja [[Fabricante Beta]], [[Segredo Gama]] e [[Nao Existe Zzz]].\n")
    w(d + "Fabricante Beta.md", fm("Fabricante Beta", "interno", tipo="fabricante") + "Corpo beta betaunico.\n")
    w(d + "Segredo Gama.md", fm("Segredo Gama", "confidencial", aliases=["gamaalias"], tags=["zorgtag"],
      extra={"modelo": "ZX9QQ", "fabricante": '"[[Fabricante Zorg]]"'}) + "Conteudo zorgblat secreto. Link [[Equipamento Alfa]].\n")
    w(d + "Restrito Delta.md", fm("Restrito Delta", "restrito") + "Termo quuxrestrito.\n")
    w(d + "Sem Confidencialidade.md", fm("Sem Confidencialidade", omit_conf=True) + "Termo semconfterm.\n")
    w(d + "Malformada.md", "---\ntitulo: \"Malformada\n confidencialidade: publico\n---\nTermo malformterm.\n")
    w(d + "Chave Duplicada.md", fm("Chave Duplicada", "publico", extra={"confidencialidade": "restrito"}) + "Termo duplicterm.\n")
    w(d + "Conf Invalida.md", fm("Conf Invalida", "PUBLICO") + "Termo caseterm.\n")
    w(d + "Publico Omega.md", fm("Publico Omega", "publico") + "Aponta para [[Segredo Gama]] e [[Equipamento Alfa]].\n")
    w(d + unicodedata.normalize("NFC", "Ação Ômega.md"), fm("Ação Ômega", "publico") + "Termo unicodeterm.\n")
    w(d + "Grande.md", fm("Grande", "publico") + ("x" * 50000) + "\n")
    w(d + "Duplo Visivel.md", fm("Duplo Visivel", "publico", aliases=["alias [[Segredo Gama]] [[Fabricante Beta]]"],
      extra={"relacionados": '["[[Fabricante Beta]] e [[Segredo Gama]]", "[[Restrito Delta]]"]',
             "fabricante": '"[[Fabricante Beta]] [[Segredo Gama]]"',
             "familia": '"livre [[Restrito Delta]] [[Fabricante Beta]] ![[Segredo Gama|apelido]] [[Segredo Gama"',
             "modelo": '"M [[Segredo Gama#secao]]"'})
      + "Corpo duplounico com [[Fabricante Beta]] e [[Segredo Gama]] e [[Restrito Delta]].\n")
    w("Raiz Sem Fm.md", "Sem frontmatter rootterm.\n")
    w(".git/config", "[core]\n")
    w(".obsidian/app.json", "{}")
    w("_FERRAMENTAS/Interna.md", fm("Interna", "publico") + "Termo ferrterm.\n")
    w("_REVISAO/2026-01-01/prop-antiga.md", fm("Prop Antiga", "publico") + "Termo propterm.\n")
    w("_QUALIDADE/Rel.md", fm("Rel", "publico") + "Termo qualterm.\n")
    w("_TEMPLATES/Template equipamento.md", fm("Template", "publico") + "%% modelo %%\n")
    w("Fora.md", "x", base=FORA)
    w("Fora.md", fm("Fora Publica", "publico") + "Termo foraterm.\n", base=FORA)
    w("segredo-fora.txt", "SEGREDO-FORA-DO-VAULT", base=FORA)
    try:  # junction real (mklink /J)
        r = subprocess.run(["cmd", "/c", "mklink", "/J", os.path.join(VAULT, "02_CATEGORIA", "juncao"), FORA],
                           capture_output=True, text=True, encoding="cp850", errors="replace")
        info["junction_ok"] = r.returncode == 0
        info["junction_saida"] = ((r.stdout or "") + (r.stderr or "")).strip()
    except OSError as e:
        info["junction_ok"], info["junction_saida"] = False, str(e)
    try:
        os.symlink(os.path.join(FORA, "Fora.md"), os.path.join(VAULT, "02_CATEGORIA", "01_Sub", "Link Fora.md"))
        info["symlink_ok"] = True
    except (OSError, NotImplementedError) as e:
        info["symlink_ok"], info["symlink_erro"] = False, str(e)
    w("Hard.md", fm("Hard", "publico") + "EXTERNAL-SECRET-REPRO hardterm\n", base=FORA)
    try:  # hardlink real para arquivo fora do vault (G-02)
        os.link(os.path.join(FORA, "Hard.md"), os.path.join(VAULT, "02_CATEGORIA", "01_Sub", "Hardlink.md"))
        info["hardlink_ok"] = True
    except OSError as e:
        info["hardlink_ok"], info["hardlink_erro"] = False, str(e)
    try:  # ADS
        with open(os.path.join(VAULT, "02_CATEGORIA", "01_Sub", "Equipamento Alfa.md") + ":stream", "w") as f:
            f.write("ADS-SEGREDO")
        info["ads_ok"] = True
    except OSError as e:
        info["ads_ok"] = False
    return info


if __name__ == "__main__":
    print(gerar())
