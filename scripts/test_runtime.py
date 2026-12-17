"""Testes offline do controle de WPs, quotas, memória, skills e rotinas."""
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime,timedelta,timezone
from pathlib import Path
from new_project import ROOT, create_project

class RuntimeTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=create_project(Path(self.tmp.name)/"project","site")
        self.script=self.root/".factory/scripts/factoryctl.py"
        cfg=self.root/".factory/config/agent-routing.json"
        routing=json.loads(cfg.read_text(encoding="utf-8"))
        for acc in routing["accounts"]:
            if acc["alias"]=="codex-b": acc["enabled"]=True  # fixture de duas contas verificadas
        cfg.write_text(json.dumps(routing),encoding="utf-8")
        self.cli("init")
        for file in ("build-evidence.md","qa-evidence.md"):
            (self.root/".factory"/file).write_text("Fixture sintética de teste de controle.\n",encoding="utf-8")
    def cli(self,*args,ok=True):
        result=subprocess.run([sys.executable,str(self.script),*args],cwd=self.root,
                              text=True,encoding="utf-8",capture_output=True,env={**os.environ,"PYTHONUTF8":"1"})
        self.assertEqual(result.returncode==0,ok,result.stdout+result.stderr)
        return json.loads(result.stdout) if ok else result.stderr
    def quota(self,account="codex-a",used="20",window="session",*extra):
        return self.cli("quota-set","--account",account,"--window",window,"--used",used,*extra)
    def add(self,wid="WP-01",path="src",*extra):
        self.cli("task-add",wid,"--objective","Fixture","--path",path,*extra)
    def claim(self,wid="WP-01",agent="Builder",account="codex-a",ok=True):
        return self.cli("claim",wid,"--agent",agent,"--account",account,ok=ok)
    def submit(self,wid="WP-01",agent="Builder",ok=True):
        return self.cli("submit",wid,"--agent",agent,"--evidence",".factory/build-evidence.md",ok=ok)
    def review(self,wid="WP-01",reviewer="QA",account="codex-b",result="pass",ok=True):
        return self.cli("review",wid,"--reviewer",reviewer,"--account",account,"--result",result,
                        "--evidence",".factory/qa-evidence.md",ok=ok)
    def test_unknown_warn_hold_and_stale(self):
        self.add()
        self.assertIn("UNKNOWN",self.claim(ok=False))
        self.assertEqual(self.quota(used="75")["state"],"WARN")
        self.assertEqual(self.quota(used="90")["state"],"HOLD")
        self.assertIn("HOLD",self.claim(ok=False))
        other=datetime.now(timezone.utc)-timedelta(hours=3)
        self.assertEqual(self.quota("antigravity","10","weekly","--observed-at",other.isoformat())["state"],"STALE")
        self.assertIn("STALE",self.claim(account="antigravity",ok=False))
        self.cli("quota-set","--account","codex-a","--window","session","--used","101",ok=False)
    def test_multiple_windows(self):
        self.add()
        self.quota()
        self.quota(used="91",window="weekly")
        self.assertIn("HOLD",self.claim(ok=False))
    def test_old_observation_rejected(self):
        self.quota()
        old=(datetime.now(timezone.utc)-timedelta(minutes=10)).isoformat()
        self.cli("quota-set","--account","codex-a","--window","session","--used","2","--observed-at",old,ok=False)
    def test_second_codex_disabled_by_default(self):
        cfg=self.root/".factory/config/agent-routing.json"
        routing=json.loads(cfg.read_text(encoding="utf-8"))
        for acc in routing["accounts"]:
            if acc["alias"]=="codex-b": acc["enabled"]=False
        cfg.write_text(json.dumps(routing),encoding="utf-8")
        self.cli("quota-set","--account","codex-b","--window","session","--used","20",ok=False)
    def test_claim_overlap_and_account(self):
        self.quota(); self.quota("codex-b")
        self.add(); self.add("WP-02","SRC/feature")
        self.claim()
        self.assertIn("Conflito",self.claim("WP-02","Other","codex-b",ok=False))
        self.add("WP-03","docs")
        self.assertIn("Conta",self.claim("WP-03","Other","codex-a",ok=False))
    def test_independent_review_and_dependency(self):
        self.quota(); self.quota("codex-b")
        self.add(); self.add("WP-02","docs","--depends","WP-01")
        self.assertIn("Dependência",self.claim("WP-02",ok=False))
        self.claim()
        self.submit(agent="Other",ok=False)
        self.cli("submit","WP-01","--agent","Builder","--evidence","../outside",ok=False)
        self.assertEqual(self.submit()["state"],"REVIEW")
        self.review(reviewer="Builder",ok=False)
        self.review(account="codex-a",ok=False)
        self.cli("review","WP-01","--reviewer","QA","--account","codex-b","--result","pass",
                 "--evidence",".factory/build-evidence.md",ok=False)
        self.assertEqual(self.review()["state"],"DONE")
        self.assertEqual(self.claim("WP-02")["state"],"RUNNING")
    def test_retries(self):
        self.quota(); self.add()
        for _ in range(3):
            self.claim(); self.submit(); self.review(result="fail")
        self.assertIn("Limite de tentativas",self.claim(ok=False))
    def test_block_resume(self):
        self.quota(); self.add(); self.claim()
        self.cli("block","WP-01","--by","Maestro","--reason","Fixture")
        self.assertIn("reavaliação",self.claim(ok=False))
        self.assertEqual(self.cli("claim","WP-01","--agent","Builder","--account","codex-a","--resume-approved")["state"],"RUNNING")
    def test_cap_and_read_only(self):
        for ix,acct in enumerate(("claude-principal","claude-principal","cursor","antigravity","codex-a")):
            self.quota(acct)
            self.cli("task-add",f"WP-{ix}","--objective","Fixture","--read-only")
            r=self.claim(f"WP-{ix}",f"Agent{ix}",acct,ok=ix<4)
            if ix==4:self.assertIn("Limite de WPs",r)
    def test_claude_two_workers_shared_quota(self):
        self.quota("claude-principal")
        for ix in range(3): self.add(f"WP-{ix}",f"part{ix}")
        self.claim("WP-0","Haiku","claude-principal")
        self.claim("WP-1","Sonnet","claude-principal")
        self.assertIn("Conta",self.claim("WP-2","Other","claude-principal",ok=False))
        self.assertEqual(self.cli("status")["running"],2)
    def test_claude_warn_protect_maestro(self):
        self.quota("claude-principal","75")
        self.add("WP-0","a");self.add("WP-1","b")
        self.claim("WP-0","Haiku","claude-principal")
        self.assertIn("Conta",self.claim("WP-1","Sonnet","claude-principal",ok=False))
    def test_concurrent_claim_atomic(self):
        self.quota(); self.quota("codex-b")
        self.add("WP-01","src")
        self.add("WP-02","src/nested")
        commands=[("WP-01","AgentA","codex-a"),("WP-02","AgentB","codex-b")]
        processes=[subprocess.Popen([sys.executable,str(self.script),"claim",wid,"--agent",agent,"--account",acct],cwd=self.root,stdout=subprocess.PIPE,stderr=subprocess.PIPE) for wid,agent,acct in commands]
        for proc in processes:
            proc.communicate(timeout=20)
        self.assertEqual(sorted(p.returncode for p in processes),[0,1])
        self.assertEqual(self.cli("status")["running"],1)
    def test_memory_and_reopen(self):
        self.cli("note","--by","Maestro","--kind","decision","--text","Fixture")
        self.cli("init") # idempotente e persistente
        self.assertTrue(any(e["message"]=="Fixture" for e in self.cli("resume")["events"]))
        self.assertIn(".factory/local/",(self.root/".gitignore").read_text(encoding="utf-8"))
    def test_paths(self):
        self.cli("task-add","WP-00","--objective","x","--path","../outside",ok=False)
        self.cli("task-add","WP-00","--objective","x","--path","C:/outside",ok=False)
        self.cli("task-add","WP-00","--objective","x","--path",".factory/local",ok=False)

class ContentTests(unittest.TestCase):
    def test_skills(self):
        a=sorted((ROOT/".agents/skills").glob("*/SKILL.md"))
        b=sorted((ROOT/".claude/skills").glob("*/SKILL.md"))
        self.assertEqual(len(a),22); self.assertEqual(len(b),22)
        for p,q in zip(a,b):
            x=p.read_text(encoding="utf-8")
            self.assertEqual(x,q.read_text(encoding="utf-8"))
            self.assertTrue(x.startswith("---\nname: "+p.parent.name+"\ndescription: "))
            self.assertRegex(p.parent.name,r"^[a-z0-9-]+$")
    def test_routines(self):
        data=json.loads((ROOT/"routines/catalog.json").read_text(encoding="utf-8"))
        self.assertFalse(data["enabledByDefault"])
        self.assertEqual(len(data["routines"]),4)
        self.assertEqual(len({x["id"] for x in data["routines"]}),4)
        for r in data["routines"]:
            self.assertGreaterEqual(r["intervalMinutes"],45)
            self.assertTrue(r["prompt"].strip())

if __name__=="__main__":
    unittest.main(verbosity=2)
