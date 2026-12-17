"""Controle operacional local da Factory: WPs, quotas observadas e memória.
Python 3.10+, SQLite integrado, sem serviços externos. Não opera o Maestri.
"""
import argparse
import json
import re
import sqlite3
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path, PurePosixPath

UTC = timezone.utc
TERMINAL_STATES = {"DONE"}
SCHEMA = """
CREATE TABLE IF NOT EXISTS quota (
 account TEXT NOT NULL, window TEXT NOT NULL, used REAL NOT NULL,
 observed TEXT NOT NULL, reset TEXT, PRIMARY KEY(account,window)
);
CREATE TABLE IF NOT EXISTS wp (
 id TEXT PRIMARY KEY, objective TEXT NOT NULL, paths TEXT NOT NULL,
 deps TEXT NOT NULL, state TEXT NOT NULL, attempts INTEGER NOT NULL DEFAULT 0,
 agent TEXT, account TEXT, evidence TEXT, reviewer TEXT, review_account TEXT,
 review_evidence TEXT, updated TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS event (
 id INTEGER PRIMARY KEY AUTOINCREMENT, at TEXT NOT NULL, kind TEXT NOT NULL,
 actor TEXT NOT NULL, wp TEXT, message TEXT NOT NULL
);
"""

class FactoryError(ValueError):
    pass

def now():
    return datetime.now(UTC)

def iso(value=None):
    return (value or now()).isoformat()

def parse_time(raw):
    try:
        at = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError:
        raise FactoryError("Use timestamp ISO 8601 com fuso horário.") from None
    if at.tzinfo is None:
        raise FactoryError("Timestamp precisa de fuso horário.")
    return at.astimezone(UTC)

def identifier(value):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}", value):
        raise FactoryError("Identificador inválido: use letras, números, ponto, hífen ou underscore.")
    return value

def safe_relative(raw):
    text = raw.replace("\\", "/")
    p = PurePosixPath(text)
    if not text or p.is_absolute() or ":" in text or any(x in {"..","."} for x in text.split("/")):
        raise FactoryError("Use caminho relativo e específico, sem '..'.")
    if p.parts[0].lower() == ".git" or str(p).lower().startswith(".factory/local"):
        raise FactoryError("Caminho reservado.")
    return str(p)

def path_overlap(a,b):
    # Conservador para o Windows e para escopos de diretório.
    a,b = a.casefold(),b.casefold()
    return a==b or a.startswith(b+"/") or b.startswith(a+"/")

def evidence_path(root, raw):
    p = safe_relative(raw)
    absolute = (root / p).resolve()
    if root not in absolute.parents or not absolute.is_file():
        raise FactoryError("Evidência deve ser arquivo existente dentro do projeto.")
    return p

def event(conn, kind, actor, message, wp=None):
    conn.execute("INSERT INTO event(at,kind,actor,wp,message) VALUES(?,?,?,?,?)",
                 (iso(),kind,actor,wp,message))

def rows(conn, sql, args=()):
    return [dict(x) for x in conn.execute(sql,args)]

def project(root):
    root = root.expanduser().resolve()
    base = root / ".factory"
    if base.resolve().parent != root or not (base/"BRIEFING.md").is_file():
        raise FactoryError("Execute na raiz de um projeto gerado pela Factory.")
    policy = json.loads((base/"config/runtime-policy.json").read_text(encoding="utf-8"))
    routing = json.loads((base/"config/agent-routing.json").read_text(encoding="utf-8"))
    accounts = {x["alias"] for x in routing["accounts"] if x.get("enabled", True)}
    local = base/"local"
    if local.is_symlink() or (local/"state.sqlite3").is_symlink():
        raise FactoryError("Não use links simbólicos para a base operacional.")
    return root, local/"state.sqlite3", policy, accounts

def quota_state(conn, account, policy):
    measurements = rows(conn,"SELECT * FROM quota WHERE account=? ORDER BY window",(account,))
    if not measurements:
        return {"account":account,"state":"UNKNOWN","windows":[]}
    flags = []
    for m in measurements:
        observed = parse_time(m["observed"])
        expired = now()-observed > timedelta(minutes=policy["quotaMaxAgeMinutes"])
        expired |= bool(m["reset"] and now() >= parse_time(m["reset"]))
        if expired:
            flag = "STALE"
        elif m["used"] >= policy["quotaHoldPercent"]:
            flag = "HOLD"
        elif m["used"] >= policy["quotaWarningPercent"]:
            flag = "WARN"
        else:
            flag = "OK"
        m["state"] = flag
        flags.append(flag)
    rank = ["OK","WARN","STALE","HOLD"]
    return {"account":account,"state":max(flags,key=rank.index),"windows":measurements}

def item(conn, wid):
    found = rows(conn,"SELECT * FROM wp WHERE id=?",(identifier(wid),))
    if not found:
        raise FactoryError("WP desconhecida: "+wid)
    return found[0]

def account_check(account, accounts):
    if account not in accounts:
        raise FactoryError("Conta lógica desconhecida: "+account)

def summary(conn, policy, accounts):
    tasks = rows(conn,"SELECT * FROM wp ORDER BY id")
    for t in tasks:
        t["paths"] = json.loads(t["paths"])
        t["deps"] = json.loads(t["deps"])
        t["stalled"] = t["state"]=="RUNNING" and now()-parse_time(t["updated"])>timedelta(minutes=policy["stalledAfterMinutes"])
    return {"quota":[quota_state(conn,a,policy) for a in sorted(accounts)],
            "running":sum(t["state"]=="RUNNING" for t in tasks),
            "limit":policy["maxConcurrentWorkPackages"],
            "tasks":tasks}

def run(args):
    root, db, policy, accounts = project(args.project)
    if args.command=="init":
        db.parent.mkdir(exist_ok=True)
        with sqlite3.connect(db,timeout=10) as conn:
            conn.executescript(SCHEMA)
        return {"state":"INITIALIZED","database":".factory/local/state.sqlite3"}
    if not db.is_file():
        raise FactoryError("Controle não inicializado. Execute factoryctl.py init.")
    conn = sqlite3.connect(db,timeout=10)
    conn.row_factory = sqlite3.Row
    try:
        with conn:
            # Mutadores serializados: duas reivindicações concorrentes não passam juntas.
            if args.command not in {"status","resume","quota-report"}:
                conn.execute("BEGIN IMMEDIATE")
            cmd = args.command
            if cmd=="quota-set":
                account_check(args.account,accounts)
                identifier(args.window)
                if not 0 <= args.used <= 100:
                    raise FactoryError("Porcentagem usada deve estar entre 0 e 100.")
                observed = parse_time(args.observed_at) if args.observed_at else now()
                if observed > now()+timedelta(minutes=2):
                    raise FactoryError("Observação não pode estar no futuro.")
                reset = parse_time(args.reset_at) if args.reset_at else None
                if reset and reset <= observed:
                    raise FactoryError("Reset deve ser posterior à observação.")
                old = rows(conn,"SELECT observed FROM quota WHERE account=? AND window=?",(args.account,args.window))
                if old and observed < parse_time(old[0]["observed"]):
                    raise FactoryError("Observação antiga não pode substituir a mais recente.")
                conn.execute("INSERT OR REPLACE INTO quota VALUES(?,?,?,?,?)",
                             (args.account,args.window,args.used,iso(observed),iso(reset) if reset else None))
                event(conn,"quota","Maestro",f"{args.account}/{args.window}: {args.used}% usado (observado)")
                return quota_state(conn,args.account,policy)
            if cmd=="quota-report":
                return [quota_state(conn,a,policy) for a in sorted(accounts)]
            if cmd=="task-add":
                wid=identifier(args.id)
                if not args.objective.strip():
                    raise FactoryError("Objetivo obrigatório.")
                paths = sorted(set(safe_relative(x) for x in args.path))
                if bool(paths)==bool(args.read_only):
                    raise FactoryError("Informe --path (escrita) ou --read-only, não ambos.")
                deps = sorted(set(args.depends))
                for dep in deps:
                    item(conn,dep)
                conn.execute("INSERT INTO wp(id,objective,paths,deps,state,updated) VALUES(?,?,?,?,?,?)",
                             (wid,args.objective,json.dumps(paths),json.dumps(deps),"TODO",iso()))
                event(conn,"task-add","Maestro",args.objective,wid)
                return item(conn,wid)
            if cmd=="claim":
                t=item(conn,args.id); identifier(args.agent); account_check(args.account,accounts)
                if t["state"] not in {"TODO","FAIL","BLOCKED"}:
                    raise FactoryError("WP não disponível para nova execução.")
                if t["state"]=="BLOCKED" and not args.resume_approved:
                    raise FactoryError("WP bloqueada exige reavaliação humana (--resume-approved).")
                if t["attempts"]>=1+policy["maxCorrectionRounds"]:
                    raise FactoryError("Limite de tentativas; escale ao humano.")
                for dep in json.loads(t["deps"]):
                    if item(conn,dep)["state"]!="DONE":
                        raise FactoryError("Dependência ainda não aprovada: "+dep)
                quota = quota_state(conn,args.account,policy)
                if quota["state"] not in {"OK","WARN"}:
                    raise FactoryError("Cota "+quota["state"]+": registre medidores atuais antes de reivindicar.")
                running=rows(conn,"SELECT * FROM wp WHERE state='RUNNING'")
                if len(running)>=policy["maxConcurrentWorkPackages"]:
                    raise FactoryError("Limite de WPs concorrentes; preserve vaga para Maestro.")
                limit=policy.get("accountWorkerLimits",{}).get(args.account,policy.get("maxWorkerPerAccount",1))
                if quota["state"]=="WARN": limit=1
                if sum(r["account"]==args.account for r in running)>=limit:
                    raise FactoryError("Conta atingiu limite de WPs ativas.")
                if any(r["agent"].casefold()==args.agent.casefold() for r in running):
                    raise FactoryError("Agente já tem uma WP ativa.")
                for r in running:
                    if any(path_overlap(a,b) for a in json.loads(t["paths"]) for b in json.loads(r["paths"])):
                        raise FactoryError("Conflito de caminhos com "+r["id"])
                conn.execute("UPDATE wp SET state='RUNNING',attempts=attempts+1,agent=?,account=?,evidence=NULL,reviewer=NULL,review_account=NULL,review_evidence=NULL,updated=? WHERE id=?",
                             (args.agent,args.account,iso(),args.id))
                event(conn,"claim",args.agent,"Conta "+args.account+"; cota "+quota["state"],args.id)
                return item(conn,args.id)
            if cmd=="submit":
                t=item(conn,args.id)
                if t["state"]!="RUNNING" or t["agent"]!=args.agent:
                    raise FactoryError("Somente o dono ativo pode enviar a WP.")
                evidence=evidence_path(root,args.evidence)
                conn.execute("UPDATE wp SET state='REVIEW',evidence=?,updated=? WHERE id=?",(evidence,iso(),args.id))
                event(conn,"submit",args.agent,evidence,args.id)
                return item(conn,args.id)
            if cmd=="review":
                t=item(conn,args.id); identifier(args.reviewer); account_check(args.account,accounts)
                if t["state"]!="REVIEW":
                    raise FactoryError("WP precisa estar em REVIEW.")
                if t["agent"].casefold()==args.reviewer.casefold() or t["account"]==args.account:
                    raise FactoryError("Revisor deve ser outro agente e outra conta lógica.")
                evidence=evidence_path(root,args.evidence)
                if evidence.casefold()==t["evidence"].casefold():
                    raise FactoryError("Registre evidência independente em arquivo distinto.")
                state="DONE" if args.result=="pass" else "FAIL"
                conn.execute("UPDATE wp SET state=?,reviewer=?,review_account=?,review_evidence=?,updated=? WHERE id=?",
                             (state,args.reviewer,args.account,evidence,iso(),args.id))
                event(conn,"review",args.reviewer,state+" "+evidence,args.id)
                return item(conn,args.id)
            if cmd=="block":
                t=item(conn,args.id); identifier(args.by)
                if t["state"]=="DONE":
                    raise FactoryError("Não bloqueie WP encerrada; crie nova WP.")
                if not args.reason.strip():
                    raise FactoryError("Informe bloqueio concreto.")
                conn.execute("UPDATE wp SET state='BLOCKED',updated=? WHERE id=?",(iso(),args.id))
                event(conn,"block",args.by,args.reason,args.id)
                return item(conn,args.id)
            if cmd=="note":
                identifier(args.by)
                if args.wp: item(conn,args.wp)
                if not args.text.strip(): raise FactoryError("Nota vazia.")
                event(conn,args.kind,args.by,args.text,args.wp)
                return {"state":"RECORDED"}
            if cmd=="status":
                return summary(conn,policy,accounts)
            if cmd=="resume":
                return {**summary(conn,policy,accounts),"events":rows(conn,"SELECT * FROM event ORDER BY id DESC LIMIT 15")}
            raise FactoryError("Comando desconhecido.")
    finally:
        conn.close()

def parser():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--project",type=Path,default=Path.cwd(),help="raiz do projeto criado")
    sub=p.add_subparsers(dest="command",required=True)
    for cmd in ("init","status","resume","quota-report"):
        sub.add_parser(cmd)
    q=sub.add_parser("quota-set")
    q.add_argument("--account",required=True); q.add_argument("--window",required=True)
    q.add_argument("--used",type=float,required=True); q.add_argument("--observed-at"); q.add_argument("--reset-at")
    t=sub.add_parser("task-add")
    t.add_argument("id"); t.add_argument("--objective",required=True)
    t.add_argument("--path",action="append",default=[]); t.add_argument("--read-only",action="store_true")
    t.add_argument("--depends",action="append",default=[])
    c=sub.add_parser("claim")
    c.add_argument("id"); c.add_argument("--agent",required=True); c.add_argument("--account",required=True)
    c.add_argument("--resume-approved",action="store_true")
    s=sub.add_parser("submit")
    s.add_argument("id"); s.add_argument("--agent",required=True); s.add_argument("--evidence",required=True)
    r=sub.add_parser("review")
    r.add_argument("id"); r.add_argument("--reviewer",required=True); r.add_argument("--account",required=True)
    r.add_argument("--result",choices=("pass","fail"),required=True); r.add_argument("--evidence",required=True)
    b=sub.add_parser("block")
    b.add_argument("id"); b.add_argument("--by",required=True); b.add_argument("--reason",required=True)
    n=sub.add_parser("note")
    n.add_argument("--by",required=True); n.add_argument("--kind",choices=("decision","handoff","observation","milestone"),required=True)
    n.add_argument("--text",required=True); n.add_argument("--wp")
    return p

def main():
    try:
        result=run(parser().parse_args())
        print(json.dumps(result,ensure_ascii=False,indent=2))
        return 0
    except (FactoryError, OSError, sqlite3.Error, KeyError, ValueError) as exc:
        print("BLOCKED: "+str(exc),file=sys.stderr)
        return 1

if __name__=="__main__":
    raise SystemExit(main())
