"""Independent second-wave regressions on fictional data."""
from copy import deepcopy
from pathlib import Path
import unittest
from unittest.mock import patch
import aica
from experiments import knowledge_storage as ks
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/"examples"/"logbook"
def ids(result):
    return [p["id"] for p in result["packets"]]
class CorpusBoundaryTests(unittest.TestCase):
    def setUp(self):
        self.c=aica.Corpus(DATA)
    def altered(self,rows):
        original=aica.load_json
        with patch("aica.load_json",side_effect=lambda p:deepcopy(rows) if p.name=="records.json" else original(p)):
            return aica.Corpus(DATA)
    def test_actual_receipt_and_limitation_terms_are_searchable(self):
        for query,need in (("positive control",{"EV-08"}),("filesystem",{"EV-05"}),("ISO",{"EV-01"})):
            with self.subTest(query=query):
                self.assertTrue(need <= set(ids(self.c.search(query,top=5))))
    def test_exact_family_source_and_locator(self):
        for query,need in (("fmt-9",{"EV-08","EV-09"}),("disk-7",{"EV-05","EV-12"}),
                           ("sources/trials.md#L9-L9",{"EV-08"}),
                           ("sources/trials.md",{"EV-01","EV-05","EV-08","EV-09"})):
            for method in aica.METHODS:
                with self.subTest(query=query,method=method):
                    self.assertTrue(need <= set(ids(self.c.search(query,method,top=10,budget=9000))))
    def test_multiple_relevant_spans_in_source(self):
        q=self.c.search("epoch milliseconds reversed order interruption",top=5)
        self.assertTrue({"EV-01","EV-05","EV-08"} <= set(ids(q)))
        spans=[p["source"] for p in q["packets"] if p["source"].startswith("sources/trials.md")]
        self.assertEqual(len(set(spans)),3)
    def test_required_edge_priority_and_key_order_invariants(self):
        rows=aica.load_json(DATA/"records.json")[:3]
        for i,r in enumerate(rows):
            r.update(id=("SEED","LIMIT","DETAIL")[i],title=("clearmat","caveat","added")[i],
                     statement=("clearmat","caveat","added")[i],terms=[],relations={})
        rows[0]["relations"]={"related":["DETAIL"],"requires":["LIMIT"]}
        a=self.altered(rows)
        rows[0]["relations"]={"requires":["LIMIT"],"related":["DETAIL"]}
        b=self.altered(rows)
        self.assertEqual(a.version,b.version)
        for method in aica.METHODS:
            self.assertEqual(a.search("clearmat",method,top=2),b.search("clearmat",method,top=2))
        for method in ("closure","graph"):
            q=a.search("clearmat",method,top=2)
            self.assertTrue({"SEED","LIMIT"}<=set(ids(q)))
            self.assertEqual(q["missing_declared_context"],[])
    def test_budget_reports_missing_exact_seeds_even_if_guard_fits(self):
        rows=aica.load_json(DATA/"records.json")
        rows[0]["scope"]="scope "*200
        q=self.altered(rows).search("EV-01",budget=600)
        self.assertEqual(ids(q),["EV-02"])
        self.assertEqual(q["budget_skipped"],["EV-01"])
        self.assertEqual(q["missing_exact_seeds"],["EV-01"])
        self.assertEqual(q["result"],"partial")
    def test_family_cap_reports_missing_exact_members(self):
        q=self.c.search("fmt-9",top=1)
        self.assertEqual(q["missing_exact_seeds"],["EV-09"])
        self.assertEqual(q["result"],"partial")
    def test_library_default_uses_closure(self):
        self.assertEqual(self.c.search("EV-06"),self.c.search("EV-06",method="closure"))
        self.assertEqual(set(ids(self.c.search("EV-06"))),{"EV-06","EV-07"})
    def test_unknown_boundary_not_counted_as_answerable(self):
        cases=[{"id":"Q","query":"decimal comma","answerable":False,"need":["EV-09"]}]
        r=aica.bench(self.c,aica.freeze_qrels(self.c,cases),3,3600)["methods"]["closure"]
        self.assertEqual(r["all_needed"],[0,0])
        self.assertEqual(r["complete_unknown_boundary"],[1,1])
        self.assertEqual(r["empty_on_no_support"],[0,0])
        self.assertEqual(r["missing_unknown_boundary_items"],0)
    def test_unanswered_with_no_boundaries_separate(self):
        cases=[{"id":"Q","query":"unicorn piccolo","answerable":False,"need":[]}]
        suite=aica.freeze_qrels(self.c,cases)
        report=aica.bench(self.c,suite,3,3600)
        self.assertEqual(report["methods"]["closure"]["empty_on_no_support"],[1,1])
        self.assertEqual(report["qrels_sha256"],suite["cases_sha256"])
    def test_qrels_require_dataset_and_case_identity(self):
        cases=[{"id":"Q","query":"decimal comma","answerable":False,"need":["EV-09"]}]
        suite=aica.freeze_qrels(self.c,cases)
        with self.assertRaisesRegex(aica.Invalid,"bound"):
            aica.bench(self.c,cases,3,3600)
        changed=deepcopy(suite)
        changed["cases"][0]["query"]="different question"
        with self.assertRaisesRegex(aica.Invalid,"case fingerprint"):
            aica.bench(self.c,changed,3,3600)
        rows=aica.load_json(DATA/"records.json")
        rows[0]["title"]="Revision change"
        with self.assertRaisesRegex(aica.Invalid,"corpus fingerprint"):
            aica.bench(self.altered(rows),suite,3,3600)
    def test_qrels_explicit_answerability_and_positive_controls(self):
        for answerable,need in (("false",["EV-09"]),(None,["EV-09"]),(True,[])):
            with self.subTest(answerable=answerable,need=need), self.assertRaises(aica.Invalid):
                aica.bench(self.c,aica.freeze_qrels(self.c,[{"id":"Q","query":"decimal comma",
                            "answerable":answerable,"need":need}]),3,3600)
    def test_strict_observation_field_types_across_candidate_stores(self):
        for value,complete,control,num,expected in (
            (True,True,True,1,"OBSERVED"),(False,True,True,1,"TESTED_NEGATIVE"),
            (False,False,True,1,"UNKNOWN"),(False,True,False,1,"UNKNOWN"),
            (False,"false",True,1,"UNKNOWN"),(False,True,"FAIL",1,"UNKNOWN"),
            (0,False,True,1,"UNKNOWN"),(True,True,True,True,"UNKNOWN"),
            (True,True,True,"1","UNKNOWN")):
            rec={"receipt":ks.receipt("run","check","host",value,complete=complete,control=control,chances=num)}
            evt=ks.claim("record","check","host",value,"receipt",rec)
            for typ in (ks.Text,ks.IndexedText,ks.Relational,ks.QualGraph):
                with self.subTest(value=value,complete=complete,control=control,num=num,store=typ.__name__):
                    r=ks.assess(typ([evt]),rec,"check","host")
                    self.assertEqual(r.verdict,expected)
                    if type(value) is not bool or type(complete) is not bool or type(control) is not bool or type(num) is not int:
                        self.assertIn("invalid-evidence-type",r.gaps)
if __name__=="__main__":
    unittest.main()
