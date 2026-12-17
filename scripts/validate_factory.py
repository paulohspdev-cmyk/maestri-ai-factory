"""Valida o kit e testa o scaffold de todas as trilhas em diretório temporário."""
import json
import tempfile
import uuid
from pathlib import Path
from new_project import ROOT, KINDS, create_project

def main():
    roles = [json.loads(p.read_text(encoding="utf-8"))
             for p in (ROOT / ".maestri" / "roles").glob("*/role.json")]
    assert roles, "Sem roles"
    names = set()
    ids = set()
    for role in roles:
        assert role["schemaVersion"] == 1
        rid = uuid.UUID(role["id"])
        assert rid not in ids
        assert role["name"] not in names
        assert role["name"].startswith("AF-")
        assert len(role["prompt"]) > 200
        assert "COMUNICAÇÃO MÍNIMA" in role["prompt"]
        assert role["color"].startswith("#")
        assert role["icon"]
        ids.add(rid)
        names.add(role["name"])
    routing = json.loads((ROOT / "config/agent-routing.json").read_text(encoding="utf-8"))
    for account in routing["accounts"]:
        assert set(account["preferredRoles"]) <= names
    with tempfile.TemporaryDirectory() as tmp:
        for kind in KINDS:
            dest = create_project(Path(tmp) / kind, kind)
            for path in ("AGENTS.md", "CLAUDE.md", "FACTORY-MAESTRO.md",
                         ".factory/BRIEFING.md", ".factory/PLAYBOOK.md", ".factory/PRIMEIRO-PROMPT.md",
                         ".factory/SPEC.md", ".factory/TASKS.md", ".factory/EVIDENCE.md",
                         ".factory/DELIVERY.md", ".factory/docs/SEGURANCA-OT.md", ".factory/docs/COMUNICACAO.md"):
                assert (dest / path).is_file(), path
            assert f"- Trilha: {kind}" in (dest / ".factory/BRIEFING.md").read_text(encoding="utf-8")
            assert len(list((dest / ".maestri/roles").glob("*/role.json"))) == len(roles)
            assert len(list((dest / ".factory/partituras").glob("*.maestripartitura"))) == 5
            assert (dest / ".factory/scripts/route_task.py").is_file()
            assert (dest / ".factory/scripts/tooling_plan.py").is_file()
            assert (dest / ".factory/scripts/design_audit.py").is_file()
            assert (dest / ".factory/DESIGN-TOKENS.example.json").is_file()
            assert (dest / ".factory/scripts/quality_gate.py").is_file()
            assert (dest / ".factory/scripts/factoryctl.py").is_file()
            assert (dest / ".factory/MEMORY.md").is_file()
            assert (dest / ".factory/routines/catalog.json").is_file()
            assert len(list((dest / ".agents/skills").glob("*/SKILL.md"))) == len(list((dest / ".claude/skills").glob("*/SKILL.md"))) == 21
            try:
                create_project(dest, kind)
            except ValueError:
                pass
            else:
                raise AssertionError("Scaffold sobrescreveu destino não vazio")
    print(f"PASS: {len(roles)} roles, roteamento e {len(KINDS)} trilhas; proteção contra sobrescrita.")

if __name__ == "__main__":
    main()
