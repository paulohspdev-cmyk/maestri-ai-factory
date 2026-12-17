"""Gera modelos originais da Factory no formato JSON v1 de Partitura.
Referências de interoperabilidade: docs e exemplos públicos em docs/PARTITURAS.md.
Sem dependências externas, sem chamadas de rede, sem executar o conteúdo gerado.
"""
import argparse
import json
import math
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "partituras"
DATE = "2026-12-17T15:00:00Z"
# Formato de referência estudado (não é uma exportação real desta máquina).
APP_VERSION = "0.45.6"
NAMESPACE = uuid.UUID("d405f512-4050-4f80-8d20-456a97000001")
ALLOWED = {"claude": "claude_code", "codex": "codex"}
START = (
    "No terminal Maestro, leia AGENTS.md e FACTORY-MAESTRO.md "
    "(MAESTRO.md se estiver no kit), .factory/BRIEFING.md, SPEC e PLAYBOOK. "
    "Faça inventário e smoke de comunicação. Apresente equipe e orçamento; "
    "aguarde aprovação humana antes de implementar. Não use o repo público do kit "
    "para projetos de cliente."
)
ROUTING = (
    "Claude Sonnet: Maestro + programador; Haiku: operador. Cursor: segundo programador e QA. "
    "Antigravity: design/pesquisa/testes. Codex CLI: reserva justificada; segunda conta só comprovada. "
    "Os comandos portáteis não fixam a conta. Selecione a conta real "
    "no terminal/preset antes do trabalho. Limite inicial: 5 ativos; 2 workers Claude e Maestro na mesma conta."
)
GATES = (
    "1. Preflight e comunicação real; 2. SPEC aprovada; 3. WP com dono único por caminho; "
    "4. Construção em etapas e testes; 5. QA independente; 6. Integração e DELIVERY. "
    "Se teste não ocorreu, NÃO VERIFICADO. Sem publicação ou gastos automáticos."
)
OT = (
    "Somente cópia offline e simulador isolado. Sem conexão a PLC/rede industrial, "
    "transferência, alteração online, atuação física ou funções de segurança. "
    "Confirme fabricante, versão, licença e isolamento antes de usar editor. "
    "Um operador GUI por vez. Consulte .factory/docs/SEGURANCA-OT.md."
)
# slug: (nome, role inicial de execução/revisão, roles adicionais para recrutamento, missão)
CATALOG = {
    "00-smoke": ("Smoke de comunicação", "revisor", [], "Não implementar. Maestro envia pergunta ao colega real pelo Maestri, recebe resposta e anota PASS/FAIL. Confirme os presets e as contas; nenhum teste individual prova o time inteiro."),
    "01-fabrica-dinamica": ("Fábrica dinâmica", None, ["*"], "Escolha a trilha e recrute só depois de definir escopo. Use este modelo para instalar o catálogo completo de responsabilidades originais."),
    "02-saas": ("SaaS do zero", "backend", ["produto","arquiteto","frontend","designer","qa","revisor","seguranca","integrador","release"], "Construa uma jornada vertical com dados locais, UI, API e persistência. Teste autenticação e isolamento quando aplicáveis. Entregue build, testes e execução."),
    "03-site": ("Site responsivo", "frontend", ["produto","designer","qa","revisor","release"], "Entregue site original com navegação, interações reais, responsividade, acessibilidade e screenshots em navegador; teste erros e build."),
    "04-android": ("Aplicativo Android", "android", ["produto","arquiteto","designer","backend","qa","revisor","release"], "Descubra SDK/JDK/Gradle; entregue fonte, APK debug se compilado e evidência do emulador. Sem publicação ou assinatura release."),
    "05-ihm": ("IHM offline", "ihm", ["produto","arquiteto","operador-windows","qa","revisor","seguranca","release"], "Defina mapa de tags sintéticas e telas. Entregue projeto offline ou protótipo claramente rotulado, screenshots e testes no simulador."),
    "06-plc": ("PLC/CLP offline", "plc", ["produto","arquiteto","operador-windows","qa","revisor","seguranca","release"], "Defina requisitos autorizados não perigosos, interfaces fictícias, projeto offline, compilação e testes simulados. Não inclua funções de proteção nem procedimentos de campo."),
    "07-qualidade": ("Auditoria e qualidade", "auditor-codigo", ["test-engineer","qa","revisor","seguranca","integrador"], "Audite código existente sem alterar como auditor: rode quality_gate, análise de clones/código morto, lint, tipos, revisão lógica e testes reais. Registre severidade e evidência, delegue correções ao builder e revalide. Cursor é auditor preferencial após teste do preset; Codex reserva."),
    "09-segundo-cerebro": ("Segundo Cérebro (consulta e curadoria)", "curador-conhecimento", ["auditor-conhecimento","pesquisador","revisor","seguranca"], "Só em projeto com .factory/segundo-cerebro.json habilitado=true. Consulta via MCP sc-mcp ou sc.py (leitura), pesquisa, proposta de notas em _REVISAO, revisão e publicação pelo curador; auditor independente. Nunca carregar o vault inteiro; confidencial/restrito nunca sai; sem alimentar conhecimento técnico sem fonte; sem envio a modelos gratuitos."),
    "08-bootstrap": ("Bootstrap e configuração", None, ["instalador","operador-windows","pesquisador","qa"], "Leia BOOTSTRAP.md no kit (ou .factory/BOOTSTRAP.md no projeto). Faça inventário, confirme contas, presets, comunicação, permissões e métodos Windows. Não marque pronto sem testar. Só Maestro consulta o usuário; instalações e alterações sensíveis exigem autorização.")
}

def guid(*parts):
    return str(uuid.uuid5(NAMESPACE, "/".join(parts))).upper()

def load_roles():
    return {p.parent.name: json.loads(p.read_text(encoding="utf-8"))
            for p in sorted((ROOT / ".maestri/roles").glob("*/role.json"))}

def serialize(value):
    return json.dumps(value, ensure_ascii=False, indent=2) + "\n"

def generate(slug, roles):
    name, worker, extras, mission = CATALOG[slug]
    used = ["maestro"] + ([worker] if worker else [])
    included = list(roles) if extras == ["*"] else list(dict.fromkeys(used + extras))
    workspace = guid("workspace", "portable")
    p = {"connections": [], "drawings": [], "nodes": [], "noteConnections": [],
         "noteTexts": {}, "noteToNoteConnections": [], "portalConnections": [],
         "portalToPortalConnections": [], "sourceWorkingDirectory": "",
         "sourceWorkspaceId": workspace}
    bounds = {}

    def node(key, kind, data, x, y, w, h):
        nid = guid(slug, "node", key)
        frame = [[x, y], [w, h]]
        p["nodes"].append({"content": {kind: {"_0": data}}, "createdAt": DATE,
                           "frame": frame, "id": nid, "isLocked": False,
                           "lastModifiedAt": DATE, "zIndex": 50 + len(p["nodes"])})
        bounds[nid] = frame
        return nid

    def terminal(key, label, role, command, x, y, manager=False):
        rid = roles[role]["id"]
        tid = guid(slug, "terminal", key)
        data = {"agentType": ALLOWED[command], "autoScrollLocked": False,
                "color": roles[role]["color"], "command": command, "icon": "terminal",
                "id": tid, "isManager": manager, "isUnloaded": False,
                "lastActiveAt": "1970-01-01T00:00:00Z", "monitorWithOmbro": True,
                "name": label, "scrollbackFile": "", "scrollbackLineCount": 0,
                "shellPath": "", "shortcutMode": {"kind": "automatic"}, "status": "restored",
                "workingDirectory": "", "assignedRoleId": rid}
        nid = node(key, "terminal", data, x, y, 850, 580)
        bounds[tid] = bounds[nid]
        return tid

    def note(key, title, text, x, y, color="blue"):
        data = {"color": color, "fileName": title + ".md", "fontSize": 16,
                "hasCustomName": True, "isContentLocked": False, "isPreviewing": True,
                "storageMode": {"managed": {}}}
        nid = node(key, "stickyNote", data, x, y, 570, 305)
        p["noteTexts"][nid] = "# " + title + "\n\n" + text + "\n"
        return nid

    def connection_points(a, b):
        def center(frame):
            (x,y),(w,h) = frame
            return (x+w/2,y+h/2)
        def start(src,dst):
            (x,y),(w,h) = src
            cx,cy = center(src)
            dx,dy = center(dst)
            vx,vy = dx-cx,dy-cy
            if abs(vx)*h > abs(vy)*w:
                return (x+w if vx>0 else x,cy)
            return (cx,y+h if vy>0 else y)
        a0,a1 = start(bounds[a],bounds[b]),start(bounds[b],bounds[a])
        return [[round(a0[0]+(a1[0]-a0[0])*i/20,4),
                 round(a0[1]+(a1[1]-a0[1])*i/20+16*math.sin(math.pi*i/20),4)]
                for i in range(21)]

    def link(a,b,kind):
        item = {"createdAt": DATE, "id": guid(slug,"connection",kind,a,b),
                "ropePoints": connection_points(a,b)}
        if kind == "connections":
            item.update(terminalIdA=a, terminalIdB=b)
        else:
            item.update(terminalId=a, noteNodeId=b)
        p[kind].append(item)

    # O layout tem a equipe no centro e os documentos à direita; nenhum portal
    # externo, histórico de conversa, script automático ou conta específica.
    maestro = terminal("maestro", "Maestro", "maestro", "claude", 9000, 8000, True)
    colleague = terminal("worker", roles[worker]["name"], worker, "claude", 9000, 8700) if worker else None
    if colleague:
        link(maestro, colleague, "connections")
    notes = [
        note("start", "COMEÇAR", START, 10030, 8000, "yellow"),
        note("mission", "MISSÃO", mission + (" " + OT if slug in {"05-ihm","06-plc"} else ""), 10030, 8370, "blue"),
        note("routing", "CONTAS E TIME", ROUTING, 10030, 8740, "purple"),
        note("gates", "PORTÕES DE QUALIDADE", GATES + " O disco (.factory/) é a fonte da verdade.", 10030, 9110, "green"),
        note("comms", "COMUNICAÇÃO MÍNIMA", "Só Maestro coordena. ACK uma vez; RESULT/BLOCKED/DECISION_REQUEST curtos com caminho da evidência. Sem bate-papo lateral ou polling. Leia COMUNICACAO.md. Não omita risco crítico.", 10030, 9480, "blue"),
    ]
    for n in notes:
        link(maestro,n,"noteConnections")
    if colleague:
        link(colleague,notes[1],"noteConnections")
        link(colleague,notes[3],"noteConnections")
        link(colleague,notes[4],"noteConnections")
    desc = mission + " Modelo v1 original: revise os comandos antes de adicionar ao canvas, confirme contas e roles."
    return {"appVersion": APP_VERSION, "color": "#7C3AED", "createdAt": DATE,
            "description": desc, "formatVersion": 1, "icon": "sparkles",
            "id": guid("partitura",slug), "name": "AF · " + name, "payload": p,
            "roles": [roles[k] for k in included], "workspaceId": workspace}

def generated_files():
    roles = load_roles()
    docs = {slug + ".maestripartitura": generate(slug, roles) for slug in CATALOG}
    bundle = {"formatVersion": 1, "partituras": list(docs.values())}
    return {**{name:serialize(doc) for name,doc in docs.items()},
            "Maestri-AI-Factory.maestripartituras":serialize(bundle)}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verifica sem gravar")
    args = parser.parse_args()
    files = generated_files()
    if args.check:
        for name, expected in files.items():
            if not (OUT/name).is_file() or (OUT/name).read_text(encoding="utf-8") != expected:
                raise SystemExit("Divergência: " + name)
        print(f"PASS: {len(CATALOG)} partituras e pacote, geração determinística")
    else:
        OUT.mkdir(exist_ok=True)
        for name, contents in files.items():
            (OUT/name).write_text(contents,encoding="utf-8")
        print(f"Geradas {len(CATALOG)} partituras e pacote em {OUT}")

if __name__ == "__main__":
    main()
