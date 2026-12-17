"""Fixtures offline: catálogo por stack, inventário somente leitura e contraste."""
import json
import unittest
from pathlib import Path
from tooling_plan import plan
from design_audit import audit, luminance
ROOT=Path(__file__).resolve().parent.parent

class ToolingTests(unittest.TestCase):
    def setUp(self):
        self.catalog=json.loads((ROOT/"config/tooling-catalog.json").read_text(encoding="utf-8"))
    def ids(self,profiles,system="windows",optional=False):
        return {x["id"]:x for x in plan(self.catalog,profiles,lambda x:False,system,optional)["tools"]}
    def test_catalog(self):
        self.assertEqual(len(self.catalog["tools"]),len({t["id"] for t in self.catalog["tools"]}))
        for t in self.catalog["tools"]:
            self.assertTrue(set(t["profiles"])<=set(self.catalog["profiles"]))
            self.assertTrue(t["source"].startswith("https://"));self.assertTrue(t["smoke"])
    def test_profile_isolation(self):
        a=self.ids(["android"])
        self.assertIn("android-sdk",a);self.assertNotIn("playwright",a)
        self.assertNotIn("windows-mcp",self.ids(["bootstrap"],"linux",True))
        self.assertIn("windows-mcp",self.ids(["bootstrap"],"windows",True))
    def test_optional_and_unverified(self):
        self.assertNotIn("playwright-mcp",self.ids(["web-js"]))
        self.assertEqual(self.ids(["web-js"],optional=True)["playwright-mcp"]["state"],"VERIFY_CAPABILITY")
        p=plan(self.catalog,["web-js"],lambda x:True,"windows")
        self.assertEqual(next(x["state"] for x in p["tools"] if x["id"]=="eslint"),"DETECTED_UNVERIFIED")
        self.assertEqual(next(x["state"] for x in p["tools"] if x["id"]=="axe"),"VERIFY_CAPABILITY")
    def test_unknown_profile(self):
        with self.assertRaises(ValueError): self.ids(["unknown"])
class DesignTests(unittest.TestCase):
    def setUp(self):
        self.tokens=json.loads((ROOT/"templates/DESIGN-TOKENS.example.json").read_text(encoding="utf-8"))
    def test_known_luminance(self):
        self.assertAlmostEqual(luminance("#FFFFFF"),1.0);self.assertEqual(luminance("#000000"),0.0)
    def test_good_and_bad(self):
        self.assertEqual(audit(self.tokens)["state"],"PASS_DECLARED_PAIRS")
        self.tokens["colors"]["text"]="#DDDDDD"
        self.assertEqual(audit(self.tokens)["state"],"FAIL")
    def test_invalid_tokens_and_font(self):
        with self.assertRaises(ValueError): luminance("#abc")
        self.tokens["fonts"][0]["license"]=""
        with self.assertRaises(ValueError): audit(self.tokens)
    def test_empty_pairs(self):
        self.tokens["contrastPairs"]=[]
        with self.assertRaises(ValueError): audit(self.tokens)
if __name__=="__main__": unittest.main(verbosity=2)
