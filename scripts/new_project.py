"""Scaffold local da Factory; somente diretório novo ou vazio, sem rede."""
import argparse
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KINDS = {"saas": "SAAS", "site": "SITE", "android": "ANDROID", "ihm": "IHM", "plc": "PLC"}

def create_project(destination: Path, kind: str) -> Path:
    target = destination.expanduser().resolve()
    if target == ROOT or ROOT in target.parents or target in ROOT.parents:
        raise ValueError("Escolha um diretório independente do kit Factory.")
    if target.exists() and (not target.is_dir() or any(target.iterdir())):
        raise ValueError("Destino deve ser um diretório novo ou vazio.")
    target.mkdir(parents=True, exist_ok=True)
    factory = target / ".factory"
    factory.mkdir()
    shutil.copyfile(ROOT / "BOOTSTRAP.md", factory / "BOOTSTRAP.md")
    shutil.copyfile(ROOT / "PRIMEIRO-PROMPT.md", factory / "PRIMEIRO-PROMPT.md")
    for name in ("AGENTS.md", "CLAUDE.md", ".gitignore"):
        shutil.copyfile(ROOT / name, target / name)
    shutil.copyfile(ROOT / "MAESTRO.md", target / "FACTORY-MAESTRO.md")
    for template in (ROOT / "templates").iterdir():
        if not template.is_file() or template.suffix not in {".md",".json"}: continue
        shutil.copyfile(template, factory / template.name)
    briefing = factory / "BRIEFING.md"
    briefing.write_text(briefing.read_text(encoding="utf-8").replace(
        "- Trilha: (saas/site/android/ihm/plc)", f"- Trilha: {kind}"
    ), encoding="utf-8")
    shutil.copyfile(ROOT / "playbooks" / f"{KINDS[kind]}.md", factory / "PLAYBOOK.md")
    shutil.copytree(ROOT / "docs", factory / "docs")
    shutil.copytree(ROOT / "config", factory / "config")
    (factory / "scripts").mkdir()
    for script in ("factoryctl.py", "quality_audit.py", "quality_gate.py", "route_task.py", "tooling_plan.py", "design_audit.py", "Test-WindowsAutomation.ps1", "Test-FactoryEnvironment.ps1"):
        shutil.copyfile(ROOT / "scripts" / script, factory / "scripts" / script)
    shutil.copytree(ROOT / "routines", factory / "routines")
    shutil.copytree(ROOT / "pilots", factory / "pilots")
    for agent_dir in (".agents", ".claude"):
        shutil.copytree(ROOT / agent_dir / "skills", target / agent_dir / "skills")
    scores = factory / "partituras"
    scores.mkdir()
    for slug in ("00-smoke", "01-fabrica-dinamica", "07-qualidade", "08-bootstrap", {"saas":"02-saas","site":"03-site","android":"04-android","ihm":"05-ihm","plc":"06-plc"}[kind]):
        name = slug + ".maestripartitura"
        shutil.copyfile(ROOT / "partituras" / name, scores / name)
    shutil.copytree(ROOT / ".maestri" / "roles", target / ".maestri" / "roles")
    (target / "README.md").write_text(
        "# Projeto da Maestri AI Factory\n\n"
        "Preencha .factory/BRIEFING.md. Crie um workspace Maestri apontando "
        "para esta pasta. Atribua AF-Maestro ao terminal líder e solicite a "
        "leitura de AGENTS.md, FACTORY-MAESTRO.md e .factory/PLAYBOOK.md.\n"
        "Antes de implementar, confirme o escopo, o ambiente e a comunicação.\n",
        encoding="utf-8",
    )
    return target

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--kind", choices=KINDS, required=True)
    args = parser.parse_args()
    try:
        target = create_project(args.destination, args.kind)
    except (OSError, ValueError) as exc:
        print(f"ERRO: {exc}", file=sys.stderr)
        return 1
    print(f"Projeto inicializado: {target}")
    print("Edite .factory/BRIEFING.md; nenhum Git, stack ou conexão iniciada.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
