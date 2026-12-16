"""Auditoria local de código: somente leitura, sem executar/importar código auditado.

Heurísticas multilíngues e análise AST de Python. Não substitui compiladores,
linters, análise de dependências, testes ou revisão humana de lógica.
"""
import argparse
import ast
import hashlib
import io
import json
import os
import re
import sys
import tokenize
from pathlib import Path

IGNORED = {".git",".factory",".agents",".claude",".maestri",".venv","venv","node_modules",
           "dist","build","vendor","coverage","__pycache__",".gradle",".idea",".next",
           ".tox",".mypy_cache",".ruff_cache","target","bin","obj","generated","reports"}
SOURCE = {".py",".js",".jsx",".ts",".tsx",".mjs",".cjs",".kt",".kts",".java",".cs",".go",
          ".rs",".c",".cpp",".h",".hpp",".html",".css",".scss",".vue",".svelte",".st",".scl",".ps1"}
FINGERPRINT = SOURCE | {".json",".yaml",".yml",".toml",".xml",".gradle",".properties",".sql",".lock",".ini"}
MAX_BYTES = 1_000_000
MAX_FILES = 10000
DUP_LINES = 6
MAX_DUPLICATES = 60

def output_finding(items,code,severity,path,line,message,related=None):
    d={"code":code,"severity":severity,"file":path,"line":line,"message":message}
    if related: d["related"]=related
    items.append(d)

def inventory(root):
    """Sources and config only; skip generated/cache/vendor dirs and symlinks."""
    files=[]; skipped=[]
    def onerror(error):
        skipped.append({"file":"<directory>","reason":"directory-unreadable"})
    for base,dirs,names in os.walk(root,topdown=True,followlinks=False,onerror=onerror):
        dirs[:]=sorted(d for d in dirs if d.casefold() not in IGNORED and not (Path(base)/d).is_symlink())
        for name in sorted(names):
            p=Path(base)/name
            if name.startswith(".env") or p.is_symlink() or p.suffix.lower() not in FINGERPRINT:
                continue
            if ".generated." in name.lower() or name.lower().endswith(".min.js"):
                continue
            rel=p.relative_to(root).as_posix()
            if len(files)>=MAX_FILES:
                skipped.append({"file":"<inventory>","reason":"file-limit"})
                return files,skipped
            try:
                if p.stat().st_size>MAX_BYTES:
                    skipped.append({"file":rel,"reason":"size-limit"})
                else:
                    raw=p.read_bytes()
                    if len(raw)>MAX_BYTES:
                        skipped.append({"file":rel,"reason":"size-limit"})
                    else:
                        files.append((rel,p.suffix.lower(),raw))
            except OSError:
                skipped.append({"file":rel,"reason":"unreadable"})
    return files,skipped

def fingerprint(files):
    h=hashlib.sha256()
    for rel,_,raw in sorted(files):
        h.update(rel.encode("utf-8",errors="surrogatepass")); h.update(b"\0")
        h.update(hashlib.sha256(raw).digest())
    return h.hexdigest()

def text_of(raw,suffix):
    if suffix==".py":
        encoding,_=tokenize.detect_encoding(io.BytesIO(raw).readline)
        return raw.decode(encoding)
    return raw.decode("utf-8-sig")

def complexity(node):
    # Aproximação da complexidade ciclomática; exclui funções/classes internas.
    count=1
    def visit(n,first=False):
        nonlocal count
        if not first and isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.Lambda,ast.ClassDef)):
            return
        if isinstance(n,(ast.If,ast.IfExp,ast.For,ast.AsyncFor,ast.While,ast.ExceptHandler,ast.comprehension)):
            count+=1
        if isinstance(n,ast.BoolOp): count+=len(n.values)-1
        if isinstance(n,ast.Match): count+=max(0,len(n.cases)-1)
        for child in ast.iter_child_nodes(n): visit(child)
    visit(node,True)
    return count

def python_findings(source,path,items,complexity_limit):
    try:
        tree=ast.parse(source,filename=path)
    except (SyntaxError,ValueError,RecursionError) as exc:
        output_finding(items,"PY-SYNTAX","BLOCKER",path,getattr(exc,"lineno",None) or 1,"Python não conseguiu analisar o arquivo.")
        return
    def add(code,line,msg):
        output_finding(items,code,"REVIEW",path,line,msg)
    for n in ast.walk(tree):
        if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)):
            non_doc=[s for s in n.body if not (isinstance(s,ast.Expr) and isinstance(s.value,ast.Constant) and isinstance(s.value.value,str))]
            if non_doc and all(isinstance(s,ast.Pass) for s in non_doc):
                add("PY-STUB",n.lineno,"Função sem implementação; confirmar contrato ou interface intencional.")
            c=complexity(n)
            if c>complexity_limit:
                add("PY-COMPLEX",n.lineno,f"Complexidade aproximada {c} acima de {complexity_limit}; revisar decisões e testes.")
            if getattr(n,"end_lineno",n.lineno)-n.lineno+1>80:
                add("PY-LONG",n.lineno,"Função com mais de 80 linhas; revisar coesão antes de extrair.")
        if isinstance(n,(ast.If,ast.While)) and isinstance(n.test,ast.Constant) and isinstance(n.test.value,(bool,int,type(None))):
            add("PY-CONSTANT-CONDITION",n.lineno,"Condição literal constante; confirmar intenção e ramo inalcançável.")
        if isinstance(n,ast.ExceptHandler):
            if n.type is None: add("PY-BARE-EXCEPT",n.lineno,"Except genérico; verificar erros ocultados.")
            if n.body and all(isinstance(s,ast.Pass) for s in n.body):
                add("PY-SWALLOWED-EXCEPTION",n.lineno,"Exceção ignorada; verificar recuperação e observabilidade.")
        if isinstance(n,ast.Assert) and isinstance(n.test,ast.Constant) and n.test.value is True:
            add("PY-EMPTY-ASSERT",n.lineno,"Assert sempre verdadeiro; não valida comportamento.")
        # Cada lista de statements é um bloco independente.
        for _,value in ast.iter_fields(n):
            if not isinstance(value,list) or not value or not all(isinstance(x,ast.stmt) for x in value):
                continue
            terminated=False; defined={}
            for statement in value:
                if terminated:
                    add("PY-UNREACHABLE",statement.lineno,"Statement após saída incondicional no mesmo bloco.")
                    break
                if isinstance(statement,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)):
                    if statement.name in defined:
                        add("PY-REDEFINED",statement.lineno,"Definição de mesmo nome no mesmo bloco; confirmar overload/registro.")
                    defined[statement.name]=statement.lineno
                if isinstance(statement,(ast.Return,ast.Raise,ast.Break,ast.Continue)):
                    terminated=True

def audit(root,complexity_limit=12):
    root=root.resolve()
    if not root.is_dir(): raise ValueError("Raiz precisa ser um diretório.")
    files,skipped=inventory(root); findings=[]; seen={}; duplicates=0; source_count=0
    last_clone={}
    for path,suffix,raw in files:
        if suffix not in SOURCE: continue
        source_count+=1
        try: text=text_of(raw,suffix)
        except (UnicodeError,SyntaxError):
            skipped.append({"file":path,"reason":"unsupported-encoding"}); continue
        if suffix==".py":
            python_findings(text,path,findings,complexity_limit)
        substantive=[]
        for i,line in enumerate(text.splitlines(),1):
            if re.match(r"^(<<<<<<< |=======\s*$|>>>>>>> )",line):
                output_finding(findings,"MERGE-MARKER","BLOCKER",path,i,"Possível conflito de merge não resolvido.")
            if re.search(r"-----BEGIN (?:[A-Z ]+ )?PRIVATE KEY-----",line):
                output_finding(findings,"PRIVATE-KEY-MARKER","BLOCKER",path,i,"Possível chave privada; conteúdo omitido. Revise e remova com autorização.")
            if re.match(r"^\s*(?:#|//|/\*|\*|<!--)\s*(?:TODO|FIXME|HACK)\b",line,re.I):
                output_finding(findings,"PENDING-MARKER","REVIEW",path,i,"Marcador de trabalho pendente; confirme se pertence ao escopo.")
            trimmed=line.strip()
            if len(trimmed)>=8 and not trimmed.startswith(("#","//","/*","*","<!--")):
                # Apenas igualdade textual após remoção de indentação/bordas.
                substantive.append((i,trimmed))
        for j in range(max(0,len(substantive)-DUP_LINES+1)):
            group=substantive[j:j+DUP_LINES]
            if group[-1][0]-group[0][0]>DUP_LINES*2: continue
            key=hashlib.sha256("\n".join(s for _,s in group).encode()).digest()
            loc=(path,group[0][0],group[-1][0])
            first=seen.setdefault(key,loc)
            if first==loc or (first[0]==path and loc[1]<=first[2]): continue
            pair=(first[0],path)
            previous=last_clone.get(pair)
            if previous and loc[1]<=previous+DUP_LINES: continue
            if duplicates<MAX_DUPLICATES:
                output_finding(findings,"TEXT-CLONE","REVIEW",path,loc[1],
                               f"Blocos com {DUP_LINES} linhas substantivas iguais; confirmar se podem compartilhar abstração.",
                               {"file":first[0],"line":first[1]})
                last_clone[pair]=loc[1]; duplicates+=1
    blockers=sum(f["severity"]=="BLOCKER" for f in findings)
    return {"schemaVersion":1,"state":"FAIL" if blockers else ("BLOCKED" if skipped or source_count==0 else "PASS"),
            "fingerprint":fingerprint(files),"sourceFiles":source_count,"fingerprintedFiles":len(files),
            "blockers":blockers,"reviewFindings":len(findings)-blockers,"skipped":skipped,
            "duplicateReportLimit":MAX_DUPLICATES,"findings":findings,
            "limitations":"Somente inventário textual selecionado; AST Python; clones textuais e heurísticas. PASS não prova ausência de bugs nem substitui teste."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",type=Path,default=Path.cwd());p.add_argument("--complexity-limit",type=int,default=12)
    args=p.parse_args()
    if args.complexity_limit<1: p.error("complexity-limit precisa ser positivo.")
    try: result=audit(args.root,args.complexity_limit)
    except (OSError,ValueError) as exc: print(str(exc),file=sys.stderr);return 2
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return 0 if result["state"]=="PASS" else 1

if __name__=="__main__":
    raise SystemExit(main())
