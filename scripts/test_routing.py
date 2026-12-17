"""Testes offline de decisão; não inicializam agentes."""
import json
import unittest
from pathlib import Path
from route_task import decide
ROOT=Path(__file__).resolve().parent.parent
class RoutingTests(unittest.TestCase):
    def setUp(self):
        self.catalog=json.loads((ROOT/"config/preset-catalog.json").read_text(encoding="utf-8"))
        self.ready={"profiles":[{"id":p["id"],"verified":True,"presetName":"test-"+p["id"],"capabilities":p["capabilities"]} for p in self.catalog["profiles"]],
                    "windowsMethods":{"native-cli-api":True,"windows-mcp":True}}
        self.status={"quota":[{"account":a,"state":"OK"} for a in sorted({p["account"] for p in self.catalog["profiles"]})],"tasks":[]}
    def route(self,task,**kw):
        return decide(self.catalog,self.ready,self.status,task,**kw)
    def disable(self,profile):
        next(p for p in self.ready["profiles"] if p["id"]==profile)["verified"]=False
    def test_routine(self):
        self.assertEqual(self.route("routine")["profile"],"claude-haiku")
    def test_simple_implementation(self):
        self.assertEqual(self.route("implementation",difficulty="simple")["profile"],"codex1-terra")
        self.assertEqual(self.route("implementation",difficulty="complex")["profile"],"codex1-sol")
    def test_gui_script(self):
        r=self.route("gui-script")
        self.assertEqual((r["profile"],r["method"]),("claude-haiku","native-cli-api"))
    def test_gui_unfamiliar(self):
        self.assertEqual(self.route("gui-unfamiliar")["profile"],"claude-sonnet")
    def test_gui_exclusive(self):
        self.assertEqual(self.route("gui-script",gui_busy=True)["state"],"WAIT")
    def test_gui_unknown(self):
        self.ready["windowsMethods"]={}
        self.assertEqual(self.route("gui-script")["state"],"BLOCKED")
    def test_quota_unknown(self):
        next(q for q in self.status["quota"] if q["account"]=="claude-principal")["state"]="UNKNOWN"
        self.assertEqual(self.route("routine")["profile"],"codex2-terra")
    def test_qa_independent(self):
        self.assertNotEqual(self.route("review",author="codex-b")["account"],"codex-b")
        self.disable("cursor-standard")
        self.assertEqual(self.route("review",author="codex-b")["profile"],"agy-standard")
    def test_capacity(self):
        self.assertEqual(self.route("test",active_workers=3)["state"],"WAIT")
    def test_premium(self):
        for p in self.ready["profiles"]:
            p["verified"]=p["id"]=="claude-opus"
        self.assertEqual(self.route("architecture")["state"],"BLOCKED")
        self.assertEqual(self.route("architecture",allow_premium=True)["profile"],"claude-opus")
    def test_retry(self):
        self.assertEqual(self.route("routine",attempt=2)["state"],"ESCALATE")
        self.assertEqual(self.route("gui-script",attempt=1)["state"],"BLOCKED")
    def test_readiness_default(self):
        self.ready=json.loads((ROOT/"config/readiness.example.json").read_text(encoding="utf-8"))
        self.assertEqual(self.route("maestro")["state"],"BLOCKED")
    def test_warn(self):
        next(q for q in self.status["quota"] if q["account"]=="claude-principal")["state"]="WARN"
        self.assertEqual(self.route("routine")["profile"],"codex2-terra")
    def test_busy(self):
        self.status["tasks"]=[{"state":"RUNNING","account":"codex-a"}]
        self.assertNotEqual(self.route("implementation")["account"],"codex-a")
    def test_catalog_integrity(self):
        profiles={p["id"]:p for p in self.catalog["profiles"]}
        for task,order in self.catalog["routeOrder"].items():
            for pid in order:
                self.assertIn(task,profiles[pid]["capabilities"])
        self.assertEqual(profiles["claude-haiku"]["account"],profiles["claude-sonnet"]["account"])
        self.assertNotEqual(profiles["codex1-sol"]["account"],profiles["codex2-sol"]["account"])
        for p in profiles.values():
            self.assertNotIn("--dangerously-skip-permissions",p["command"])
            self.assertNotIn("danger-full-access",p["command"])
if __name__=="__main__": unittest.main(verbosity=2)
