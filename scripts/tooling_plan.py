"""Plano somente leitura de ferramentas por stack, sem downloads, execução ou alterações."""
import argparse
import json
import platform
import shutil
from pathlib import Path

def locate(root, cmd):
    candidates=[root/"node_modules"/".bin"/cmd, root/"node_modules"/".bin"/(cmd+".cmd"),
                root/".venv"/"bin"/cmd, root/".venv"/"Scripts"/(cmd+".exe")]
    return any(p.is_file() for p in candidates) or bool(shutil.which(cmd))

def plan(catalog,profiles,detector,system,include_optional=False):
    if not profiles or not set(profiles)<=set(catalog["profiles"]):
        raise ValueError("Perfil de ferramentas desconhecido.")
    result=[]
    for t in catalog["tools"]:
        if not set(profiles).intersection(t["profiles"]): continue
        if t["priority"]=="optional" and not include_optional: continue
        if t["platform"] not in ("any",system): continue
        probes={x:bool(detector(x)) for x in t["probe"]}
        if t["kind"] in ("mcp","library","manual","builtin"):
            status="VERIFY_CAPABILITY"
        else:
            status="DETECTED_UNVERIFIED" if any(probes.values()) else "MISSING_CANDIDATE"
        result.append({**t,"detected":probes,"state":status})
    return {"profiles":profiles,"system":system,"tools":result,
            "note":"Não executa comandos, não instala, não autentica nem confirma versões. Maestro seleciona alternativas, resolve versões e aprova plano único antes da instalação; smoke obrigatório antes de READY."}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",type=Path,default=Path.cwd())
    p.add_argument("--profile",action="append",required=True)
    p.add_argument("--include-optional",action="store_true")
    a=p.parse_args();root=a.root.resolve()
    try:
        path=root/".factory/config/tooling-catalog.json"
        if not path.is_file(): path=root/"config/tooling-catalog.json"
        catalog=json.loads(path.read_text(encoding="utf-8"))
        print(json.dumps(plan(catalog,a.profile,lambda x:locate(root,x),platform.system().lower(),a.include_optional),ensure_ascii=False,indent=2))
        return 0
    except (ValueError,OSError,KeyError) as exc:
        p.error(str(exc))
if __name__=="__main__": raise SystemExit(main())
