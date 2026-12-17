"""Roteamento local e econômico: recomenda, não inicia agentes nem altera contas."""
import argparse
import json
import sys
from pathlib import Path

def read(path):
    return json.loads(path.read_text(encoding="utf-8"))

def decide(catalog,readiness,status,task,difficulty="normal",attempt=0,author=None,
           allow_premium=False,gui_busy=False,active_workers=0,allow_reserve=False,active_profiles=()):
    if task not in catalog["routeOrder"]: raise ValueError("Tipo de tarefa desconhecido.")
    if task in {"review","critical-review"} and not author: raise ValueError("Revisão exige conta lógica do autor.")
    if task!="maestro" and max(active_workers,int(status.get("running",0))) >= catalog["maxActiveTerminals"]-catalog["reservedMaestroSlots"]:
        return {"state":"WAIT","reason":"Limite de workers; preservar vaga Maestro."}
    gui=task.startswith("gui-")
    if gui and gui_busy: return {"state":"WAIT","reason":"GUI já está em uso."}
    method=None
    if gui:
        method=next((m for m in catalog["windowsMethods"] if m!="manual-blocker" and readiness.get("windowsMethods",{}).get(m) is True),None)
        if not method: return {"state":"BLOCKED","reason":"Nenhum método Windows comprovado."}
    if attempt>=2 and not allow_premium:
        return {"state":"ESCALATE","reason":"Duas tentativas sem progresso; Maestro reavalia contrato, método e custo antes de nova tentativa."}
    actual={p["id"]:p for p in readiness.get("profiles",[])}
    quota={q["account"]:q["state"] for q in status.get("quota",[])}
    from collections import Counter
    busy=Counter(t.get("account") for t in status.get("tasks",[]) if t.get("state")=="RUNNING")
    entries={p["id"]:p for p in catalog["profiles"]}
    occupied=Counter(entries[pid]["account"] for pid in set(active_profiles) if pid in entries and pid!="claude-maestro")
    skipped=[]; candidates=[]
    order= catalog["routeOrder"][task]
    if task=="implementation" and difficulty=="simple": order=catalog["simpleImplementationOrder"]
    for pid in order:
        p=entries[pid]; r=actual.get(pid,{})
        if not r.get("verified") or not r.get("presetName") or task not in r.get("capabilities",[]):
            skipped.append((pid,"preset/capacidade não verificados"));continue
        condition=catalog.get("conditionalAccounts",{}).get(p["account"])
        if condition and readiness.get(condition) is not True:
            skipped.append((pid,"conta adicional não comprovada como independente"));continue
        if p["account"]==author:
            skipped.append((pid,"conta do autor"));continue
        if p["account"] in catalog.get("reserveAccounts",[]) and not allow_reserve:
            skipped.append((pid,"Codex reserva: Maestro precisa justificar"));continue
        if pid in active_profiles:
            skipped.append((pid,"preset já ativo"));continue
        limit=catalog.get("accountWorkerLimits",{}).get(p["account"],catalog.get("maxWorkerPerAccount",1))
        if quota.get(p["account"])=="WARN": limit=1
        if task!="maestro" and max(busy[p["account"]],occupied[p["account"]])>=limit:
            skipped.append((pid,"limite de WPs por conta"));continue
        if quota.get(p["account"]) not in {"OK","WARN"}:
            skipped.append((pid,"quota indisponível"));continue
        if p["tier"]=="premium" and not allow_premium:
            skipped.append((pid,"escalada premium não autorizada"));continue
        if (difficulty=="complex" or attempt>=1) and p["tier"]=="economy":
            skipped.append((pid,"tarefa requer nível padrão ou superior"));continue
        # Para uma GUI desconhecida, nunca recomendar Haiku por padrão.
        if task=="gui-unfamiliar" and p["tier"]=="economy": continue
        candidates.append(p)
    if not candidates:
        reason="Nenhum preset apto com quota atual e capacidade verificada."
        if task=="gui-script" and (difficulty=="complex" or attempt>=1):
            reason="Roteiro GUI não é mais tarefa simples; reclassifique gui-unfamiliar."
        return {"state":"BLOCKED","reason":reason,"skipped":skipped}
    # Priorize núcleo comprovado e quota OK; Codex só entra por reserva explícita.
    core=[p for p in candidates if p["account"] not in catalog.get("reserveAccounts",[])]
    preferred=core or candidates
    first=preferred[0]
    primary=next((p for p in preferred if quota[p["account"]]=="OK"),first)
    r=actual[primary["id"]]
    return {"state":"RECOMMENDED","profile":primary["id"],"account":primary["account"],
            "presetName":r["presetName"],"tier":primary["tier"],"quota":quota[primary["account"]],
            "method":method,"alternatives":[p["id"] for p in candidates if p!=primary],
            "warning":"Revalide estado e claim no factoryctl; decisão é recomendação, não execução.",
            "skipped":skipped}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--project",type=Path,default=Path.cwd())
    p.add_argument("--readiness",type=Path,required=True)
    p.add_argument("--status",type=Path,required=True)
    p.add_argument("--task",required=True)
    p.add_argument("--difficulty",choices=("simple","normal","complex"),default="normal")
    p.add_argument("--attempt",type=int,default=0)
    p.add_argument("--author-account")
    p.add_argument("--allow-premium",action="store_true",help="somente depois de decisão Maestro/orçamento aprovado")
    p.add_argument("--allow-reserve",action="store_true",help="somente após Maestro registrar motivo de uso Codex")
    p.add_argument("--active-profile",action="append",default=[],help="perfil efetivamente ocupado; repetir para cada terminal")
    p.add_argument("--gui-busy",action="store_true")
    p.add_argument("--active-workers",type=int,default=0,help="trabalhadores reais no canvas, sem Maestro")
    a=p.parse_args()
    try:
        if a.attempt<0 or a.active_workers<0: raise ValueError("Contagens não podem ser negativas.")
        base=a.project/".factory/config/preset-catalog.json"
        if not base.is_file(): base=a.project/"config/preset-catalog.json"
        result=decide(read(base),read(a.readiness),read(a.status),a.task,a.difficulty,a.attempt,
                      a.author_account,a.allow_premium,a.gui_busy,a.active_workers,a.allow_reserve,a.active_profile)
        print(json.dumps(result,ensure_ascii=False,indent=2))
        return 0 if result["state"]=="RECOMMENDED" else 1
    except (ValueError,KeyError,OSError) as exc:
        print("BLOCKED: "+str(exc),file=sys.stderr);return 1

if __name__=="__main__":raise SystemExit(main())
