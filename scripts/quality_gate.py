"""Gate de qualidade local, sem execução de ferramentas externas.
Registra evidências/resultado do auditor, marca verificações obsoletas por mudanças.
"""
import argparse
import hashlib
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path
from quality_audit import audit, inventory, fingerprint
from design_audit import audit as audit_design

def encode(value): return json.dumps(value,ensure_ascii=False,indent=2)+"\n"
def load(path): return json.loads(path.read_text(encoding="utf-8"))

def project(root):
    root=root.resolve()
    base=root/".factory"
    if not (base/"BRIEFING.md").is_file() or base.resolve().parent!=root:
        raise ValueError("Use a raiz de um projeto gerado; o kit não é um projeto de produto.")
    local=base/"local"
    if local.is_symlink(): raise ValueError("Diretório local não pode ser link simbólico.")
    catalog=load(base/"config/quality-profiles.json")["profiles"]
    return root,local,catalog

def atomic(path,data):
    if path.is_symlink(): raise ValueError("Arquivo de controle não pode ser link simbólico.")
    path.parent.mkdir(exist_ok=True)
    tmp=None
    try:
        with tempfile.NamedTemporaryFile(mode="w",encoding="utf-8",dir=path.parent,delete=False) as f:
            tmp=Path(f.name);f.write(encode(data))
        os.replace(tmp,path)
    finally:
        if tmp and tmp.exists(): tmp.unlink()

def checks(catalog,profiles):
    if not profiles: raise ValueError("Selecione pelo menos um perfil.")
    if any(p not in catalog or p=="common" for p in profiles):
        raise ValueError("Perfil desconhecido: "+", ".join(profiles))
    if "typescript" in profiles and "web-js" not in profiles:
        raise ValueError("typescript complementa web-js; selecione ambos.")
    if "ihm-ui" in profiles and "industrial-offline" not in profiles:
        raise ValueError("ihm-ui complementa industrial-offline; selecione ambos.")
    out={}
    for name in ["common",*profiles]:
        for c in catalog[name]:
            if c["id"] in out:
                # Mesmos checks compartilhados; não reduza obrigatoriedade.
                previous=out[c["id"]]
                previous["required"] |= c["required"]
                previous["tools"]=list(dict.fromkeys(previous["tools"]+c["tools"]))
                previous["commands"]=list(dict.fromkeys(previous["commands"]+c["commands"]))
            else: out[c["id"]]={**c}
    return out

def locate(root,tool):
    local=root/"node_modules"/".bin"
    return bool(shutil.which(tool) or (local/tool).is_file() or (local/(tool+".cmd")).is_file())

def evidence(root,raw):
    p=Path(raw)
    if p.is_absolute() or ".." in p.parts: raise ValueError("Evidência deve ser caminho interno relativo.")
    resolved=(root/p).resolve()
    if root not in resolved.parents or not resolved.is_file() or resolved.stat().st_size==0:
        raise ValueError("Evidência deve ser arquivo interno não vazio.")
    h=hashlib.sha256()
    with resolved.open("rb") as stream:
        for chunk in iter(lambda:stream.read(65536),b""):h.update(chunk)
    return resolved.relative_to(root).as_posix(),h.hexdigest()

def current(root):
    files,skips=inventory(root)
    return fingerprint(files),skips

def design_tokens(root):
    rel,sha=evidence(root,".factory/DESIGN-TOKENS.json")
    try: report=audit_design(load(root/rel))
    except (KeyError, TypeError) as exc: raise ValueError("Tokens de design inválidos.") from exc
    return sha,report

def calculate(root,state,definitions):
    fp,skips=current(root); rows=[]
    for cid,c in definitions.items():
        r=state["results"].get(cid)
        status="NOT_RUN" if not r else r["status"]
        if r:
            try:
                _,sha=evidence(root,r["evidence"])
                if sha!=r["evidenceSha256"] or fp!=r["fingerprint"]: status="STALE"
                if cid=="design-review" and r["status"]=="PASS":
                    token_sha,report=design_tokens(root)
                    if token_sha!=r.get("tokensSha256") or report["state"]!="PASS_DECLARED_PAIRS": status="STALE"
            except (OSError,ValueError): status="STALE"
        if cid=="local-audit" and skips and status=="PASS": status="BLOCKED"
        rows.append({"id":cid,"required":c["required"],"state":status,"result":r})
    if any(r["state"]=="FAIL" for r in rows): overall="FAIL"
    elif any(r["required"] and r["state"]!="PASS" for r in rows): overall="BLOCKED"
    else: overall="READY_FOR_REVIEW"
    return {"state":overall,"fingerprint":fp,"skippedInventory":skips,"checks":rows,
            "limitations":"Atestação local; não executa os checks externos nem garante correção lógica, revisão humana ou segurança. Fingerprint cobre inventário textual selecionado, não binários, assets ou todos os arquivos. Em OT confira revisão/hash do projeto real."}

def run(args):
    root,local,catalog=project(args.project)
    path=local/"quality-state.json"
    if args.command in {"plan","init"}:
        defs=checks(catalog,args.profile)
        if args.command=="plan":
            return {"profiles":args.profile,"checks":[{**c,"detected":{t:locate(root,t) for t in c["tools"]}} for c in defs.values()],
                    "note":"Ferramentas detectadas no PATH/bin local; versão/compatibilidade não garantidas. Comandos são somente exemplos."},0
        if path.exists(): raise ValueError("Gate já inicializado; reexecute checks após alterações, não sobrescreva histórico.")
        atomic(path,{"schemaVersion":1,"profiles":args.profile,"results":{}})
        return {"state":"INITIALIZED","profiles":args.profile},0
    if not path.is_file() or path.is_symlink(): raise ValueError("Inicialize o gate primeiro.")
    state=load(path); defs=checks(catalog,state["profiles"])
    if args.command=="evaluate":
        out=calculate(root,state,defs)
        return out,0 if out["state"]=="READY_FOR_REVIEW" else 1
    if args.command=="audit":
        if "local-audit" not in defs: raise ValueError("Perfil sem auditoria textual.")
        report=audit(root); report_path=local/"quality-audit.json"
        atomic(report_path,report)
        rel,sha=evidence(root,report_path.relative_to(root).as_posix())
        state["results"]["local-audit"]={"status":report["state"],"evidence":rel,"evidenceSha256":sha,
             "fingerprint":report["fingerprint"],"by":"factory-audit","note":f"{report['blockers']} bloqueadores; {report['reviewFindings']} candidatos para revisão humana"}
        atomic(path,state)
        return {"state":report["state"],"evidence":rel,"blockers":report["blockers"],"reviewFindings":report["reviewFindings"]},0 if report["state"]=="PASS" else 1
    if args.check not in defs or args.check=="local-audit": raise ValueError("Check desconhecido ou reservado ao auditor automático.")
    if not args.by.strip() or not args.note.strip(): raise ValueError("Responsável e resumo de resultado são obrigatórios.")
    if args.check in ("independent-review","design-review") and (not args.author or args.by.strip().casefold()==args.author.strip().casefold()):
        raise ValueError("Revisão independente exige --author distinto de --by.")
    rel,sha=evidence(root,args.evidence); fp,_=current(root)
    state["results"][args.check]={"status":args.status,"by":args.by,"note":args.note,"author":args.author,"evidence":rel,"evidenceSha256":sha,"fingerprint":fp}
    if args.check=="design-review" and args.status=="PASS":
        token_sha,report=design_tokens(root)
        if report["state"]!="PASS_DECLARED_PAIRS": raise ValueError("Contraste dos tokens declarados não passou.")
        state["results"][args.check]["tokensSha256"]=token_sha
    atomic(path,state)
    return {"state":"RECORDED","check":args.check,"result":args.status},0

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--project",type=Path,default=Path.cwd())
    sub=p.add_subparsers(dest="command",required=True)
    for cmd in ("plan","init"):
        s=sub.add_parser(cmd);s.add_argument("--profile",action="append",required=True)
    for cmd in ("audit","evaluate"):sub.add_parser(cmd)
    s=sub.add_parser("record")
    s.add_argument("check");s.add_argument("--status",choices=("PASS","FAIL","BLOCKED"),required=True)
    s.add_argument("--by",required=True);s.add_argument("--evidence",required=True);s.add_argument("--note",required=True);s.add_argument("--author")
    try:
        result,code=run(p.parse_args());print(encode(result),end="");return code
    except (ValueError,OSError,KeyError) as exc:
        print("BLOCKED: "+str(exc),file=sys.stderr);return 1

if __name__=="__main__":raise SystemExit(main())
