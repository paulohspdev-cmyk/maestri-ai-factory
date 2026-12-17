"""Fixtures sintéticas: erros conhecidos, clones, stale gate e Cursor ativo com quota."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from new_project import ROOT, create_project
from quality_audit import audit

class AuditTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
    def write(self,path,data):
        p=self.root/path
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_text(data,encoding="utf-8")
    def test_known_python_errors(self):
        self.write("src/bad.py","def broken(:\n    pass\n")
        self.write("src/logic.py","def f():\n    return 1\n    print(2)\n\nif False:\n    print('x')\n\ntry:\n    x=1\nexcept:\n    pass\n\nassert True\n")
        r=audit(self.root); codes={x["code"] for x in r["findings"]}
        self.assertEqual(r["state"],"FAIL")
        self.assertTrue({"PY-SYNTAX","PY-UNREACHABLE","PY-CONSTANT-CONDITION","PY-BARE-EXCEPT","PY-SWALLOWED-EXCEPTION","PY-EMPTY-ASSERT"}<=codes)
    def test_duplicates_and_no_execution(self):
        sample="def operation():\n    step_one = 10\n    step_two = 20\n    step_three = 30\n    step_four = 40\n    step_five = 50\n    step_six = 60\n    return step_six\n"
        self.write("src/one.py",sample)
        self.write("src/two.py",sample+"\nraise RuntimeError('must not execute')\n")
        self.write("node_modules/ignored.py","syntax invalid !")
        r=audit(self.root)
        self.assertEqual(r["state"],"PASS")
        self.assertEqual(r["sourceFiles"],2)
        self.assertTrue(any(i["code"]=="TEXT-CLONE" for i in r["findings"]))
        self.assertFalse(any("syntax invalid" in json.dumps(i) for i in r["findings"]))
    def test_merge_and_key_redaction(self):
        self.write("a.js","<<<<<<< branch\n"+("-----BEGIN "+"PRIVATE KEY-----")+"\nNO_REAL_SECRET_LONG_FIXTURE\n>>>>>>> branch\n")
        r=audit(self.root)
        self.assertEqual(r["state"],"FAIL")
        self.assertTrue({"MERGE-MARKER","PRIVATE-KEY-MARKER"} <= {x["code"] for x in r["findings"]})
        self.assertNotIn("NO_REAL_SECRET_LONG_FIXTURE",json.dumps(r))
    def test_large_and_empty_scope(self):
        self.assertEqual(audit(self.root)["state"],"BLOCKED")
        self.write("big.js","x"*1_000_001)
        self.assertEqual(audit(self.root)["state"],"BLOCKED")
    def test_complexity_and_stubs(self):
        self.write("x.py","def repeated():\n    pass\ndef repeated():\n    if True:\n        if True:\n            return 1\n")
        codes={x["code"] for x in audit(self.root,1)["findings"]}
        self.assertTrue({"PY-STUB","PY-REDEFINED","PY-COMPLEX"}<=codes)

class GateTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=create_project(Path(self.tmp.name)/"project","site")
        self.script=self.root/".factory/scripts/quality_gate.py"
        self.source=self.root/"index.html";self.source.write_text("<html>Example</html>",encoding="utf-8")
        self.tokens=self.root/".factory/DESIGN-TOKENS.json";self.tokens.write_text((ROOT/"templates/DESIGN-TOKENS.example.json").read_text(encoding="utf-8"),encoding="utf-8")
        self.evidence=self.root/".factory/qa-fixture.md";self.evidence.write_text("Synthetic fixture only.",encoding="utf-8")
    def call(self,*args,ok=True):
        r=subprocess.run([sys.executable,str(self.script),*args],cwd=self.root,text=True,encoding="utf-8",
                         capture_output=True,env={**os.environ,"PYTHONUTF8":"1"})
        self.assertEqual(r.returncode==0,ok,r.stdout+r.stderr)
        return json.loads(r.stdout) if r.stdout.strip() else r.stderr
    def initialize(self): self.call("init","--profile","static-site")
    def record(self,check,status="PASS",author=None,**kwargs):
        args=["record",check,"--status",status,"--by","QA","--evidence",".factory/qa-fixture.md","--note","Synthetic test fixture"]
        if author: args+=["--author",author]
        return self.call(*args,**kwargs)
    def test_block_then_complete_then_stale(self):
        self.initialize()
        self.assertEqual(self.call("evaluate",ok=False)["state"],"BLOCKED")
        self.assertEqual(self.call("audit")["state"],"PASS")
        profile=self.call("plan","--profile","static-site")
        for check in profile["checks"]:
            if check["required"] and check["id"]!="local-audit":
                self.record(check["id"],author="Builder" if check["id"] in ("independent-review","design-review") else None)
        self.assertEqual(self.call("evaluate")["state"],"READY_FOR_REVIEW")
        self.source.write_text("<html>Changed</html>",encoding="utf-8")
        self.assertEqual(self.call("evaluate",ok=False)["state"],"BLOCKED")
        self.assertIn("STALE",{r["state"] for r in self.call("evaluate",ok=False)["checks"]})
    def test_author_and_fail(self):
        self.initialize()
        self.record("independent-review",author="qa",ok=False)
        self.record("independent-review",ok=False)
        self.record("logic-review",status="FAIL")
        self.assertEqual(self.call("evaluate",ok=False)["state"],"FAIL")
    def test_evidence_missing_and_audit_reserved(self):
        self.initialize()
        self.record("local-audit",ok=False)
        self.evidence.unlink()
        self.record("logic-review",ok=False)
    def test_modified_evidence(self):
        self.initialize();self.record("logic-review")
        self.evidence.write_text("changed",encoding="utf-8")
        rows=self.call("evaluate",ok=False)["checks"]
        self.assertEqual(next(x["state"] for x in rows if x["id"]=="logic-review"),"STALE")
    def test_profile_combination(self):
        self.call("plan","--profile","typescript",ok=False)
        r=self.call("plan","--profile","web-js","--profile","typescript","--profile","python")
        checks={c["id"] for c in r["checks"]}
        self.assertTrue({"types-ts","lint-py","dead-js","dead-py","local-audit"}<=checks)
    def test_design_gate_distinct_author_and_token_stale(self):
        self.initialize()
        self.record("design-review",author="QA",ok=False)
        self.record("design-review",author="Designer")
        d=json.loads(self.tokens.read_text(encoding="utf-8"))
        d["colors"]["text"]="#AAAAAA"
        self.tokens.write_text(json.dumps(d),encoding="utf-8")
        rows=self.call("evaluate",ok=False)["checks"]
        self.assertEqual(next(r["state"] for r in rows if r["id"]=="design-review"),"STALE")
        self.record("design-review",author="Designer",ok=False)
    def test_ihm_ui_requires_offline_profile(self):
        self.call("plan","--profile","ihm-ui",ok=False)
        r=self.call("plan","--profile","industrial-offline","--profile","ihm-ui")
        self.assertIn("design-review",{c["id"] for c in r["checks"]})
    def test_cursor_enabled_with_explicit_disable(self):
        runtime=self.root/".factory/scripts/factoryctl.py"
        def call(*a):
            return subprocess.run([sys.executable,str(runtime),*a],cwd=self.root,capture_output=True,text=True,encoding="utf-8",env={**os.environ,"PYTHONUTF8":"1"})
        self.assertEqual(call("init").returncode,0)
        self.assertEqual(call("quota-set","--account","cursor","--window","session","--used","10").returncode,0)
        path=self.root/".factory/config/agent-routing.json"
        d=json.loads(path.read_text(encoding="utf-8"))
        for account in d["accounts"]:
            if account["alias"]=="cursor": account["enabled"]=False
        path.write_text(json.dumps(d),encoding="utf-8")
        self.assertNotEqual(call("quota-set","--account","cursor","--window","session","--used","10").returncode,0)

if __name__=="__main__":unittest.main(verbosity=2)
