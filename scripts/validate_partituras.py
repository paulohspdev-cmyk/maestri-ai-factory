"""Validação local estrutural, integridade, comandos e reprodutibilidade."""
import json
import math
import uuid
from pathlib import Path
from generate_partituras import OUT, CATALOG, ALLOWED, generated_files, load_roles

TOP = set("appVersion color createdAt description formatVersion icon id name payload roles workspaceId".split())
PAYLOAD = set("connections drawings nodes noteConnections noteTexts noteToNoteConnections portalConnections portalToPortalConnections sourceWorkingDirectory sourceWorkspaceId".split())
NODE = set("content createdAt frame id isLocked lastModifiedAt zIndex".split())
ROLE = set("color icon id name prompt schemaVersion".split())
TERMINAL = set("agentType autoScrollLocked color command icon id isManager isUnloaded lastActiveAt monitorWithOmbro name scrollbackFile scrollbackLineCount shellPath shortcutMode status workingDirectory assignedRoleId".split())
NOTE = set("color fileName fontSize hasCustomName isContentLocked isPreviewing storageMode".split())

def validate(doc):
    assert set(doc) == TOP and doc["formatVersion"] == 1
    uuid.UUID(doc["id"])
    uuid.UUID(doc["workspaceId"])
    p = doc["payload"]
    assert set(p) == PAYLOAD and p["sourceWorkingDirectory"] == ""
    assert p["sourceWorkspaceId"] == doc["workspaceId"]
    assert not any(p[k] for k in ("drawings","portalConnections","portalToPortalConnections","noteToNoteConnections"))
    rids = set()
    actual_roles = load_roles()
    expected_roles = {r["id"]:r for r in actual_roles.values()}
    for r in doc["roles"]:
        assert set(r) == ROLE and r["schemaVersion"] == 1
        uuid.UUID(r["id"])
        assert r["id"] not in rids and r == expected_roles[r["id"]]
        rids.add(r["id"])
    nodes, terminals, notes, managers, frames = set(), set(), set(), set(), []
    for n in p["nodes"]:
        assert set(n) == NODE and n["id"] not in nodes
        uuid.UUID(n["id"])
        nodes.add(n["id"])
        (x,y),(w,h) = n["frame"]
        assert all(math.isfinite(v) for v in (x,y,w,h)) and w > 0 and h > 0
        for ox,oy,ow,oh in frames:
            assert x+w <= ox or ox+ow <= x or y+h <= oy or oy+oh <= y, "Nós sobrepostos"
        frames.append((x,y,w,h))
        assert len(n["content"]) == 1
        kind, inner = next(iter(n["content"].items()))
        assert set(inner) == {"_0"}
        d = inner["_0"]
        if kind == "terminal":
            assert set(d) == TERMINAL and d["id"] not in terminals
            uuid.UUID(d["id"])
            assert d["command"] in ALLOWED, "Comando não permitido"
            assert d["agentType"] == ALLOWED[d["command"]]
            assert d["assignedRoleId"] in rids
            assert not any(d[k] for k in ("workingDirectory","shellPath","scrollbackFile","scrollbackLineCount"))
            terminals.add(d["id"])
            if d["isManager"]:
                managers.add(d["id"])
                assert d["assignedRoleId"] == actual_roles["maestro"]["id"]
        elif kind == "stickyNote":
            assert set(d) == NOTE
            assert d["storageMode"] == {"managed":{}}
            notes.add(n["id"])
        else:
            raise AssertionError("Tipo de nó inesperado: "+kind)
    assert not nodes.intersection(terminals)
    assert len(managers) == 1 and 1 <= len(terminals) <= 2
    assert notes == set(p["noteTexts"]) and len(notes) == 5
    assert all(isinstance(v,str) and v.strip() for v in p["noteTexts"].values())
    assert any("COMUNICAÇÃO MÍNIMA" in v for v in p["noteTexts"].values())
    links = set()
    for key, a, b in (("connections","terminalIdA","terminalIdB"),("noteConnections","terminalId","noteNodeId")):
        for c in p[key]:
            assert set(c) == {"createdAt","id","ropePoints",a,b}
            assert c["id"] not in links
            uuid.UUID(c["id"])
            links.add(c["id"])
            assert c[a] in terminals and c[b] in (terminals if key=="connections" else notes)
            assert c[a] != c[b]
            assert len(c["ropePoints"]) == 21
            assert all(len(point)==2 and all(math.isfinite(v) for v in point) for point in c["ropePoints"])
    manager = next(iter(managers))
    reached = {c["terminalIdB"] if c["terminalIdA"]==manager else c["terminalIdA"] for c in p["connections"] if manager in (c["terminalIdA"],c["terminalIdB"])}
    assert reached == terminals-{manager}
    assert {c["noteNodeId"] for c in p["noteConnections"] if c["terminalId"]==manager} == notes

def main():
    expected = generated_files()
    docs = []
    for slug in CATALOG:
        path = OUT / (slug + ".maestripartitura")
        raw = path.read_text(encoding="utf-8")
        assert raw == expected[path.name], f"Geração divergente: {path.name}"
        doc = json.loads(raw)
        validate(doc)
        docs.append(doc)
    assert len({d["id"] for d in docs}) == len(docs)
    package = OUT / "Maestri-AI-Factory.maestripartituras"
    raw = package.read_text(encoding="utf-8")
    assert raw == expected[package.name]
    assert json.loads(raw) == {"formatVersion":1,"partituras":docs}
    # Teste negativo: a validação precisa rejeitar comandos diferentes da allowlist.
    tampered = json.loads(json.dumps(docs[0]))
    tampered["payload"]["nodes"][0]["content"]["terminal"]["_0"]["command"] = "outro-comando"
    try:
        validate(tampered)
    except AssertionError:
        pass
    else:
        raise AssertionError("Comando inválido aceito")
    print(f"PASS: {len(docs)} partituras + pacote, formato v1, IDs, cabos, roles, comandos e geração determinística.")
    print("Importação no aplicativo ainda exige teste real no Windows.")

if __name__ == "__main__":
    main()
