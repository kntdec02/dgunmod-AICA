import contextlib
from copy import deepcopy
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

import aica

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "examples" / "logbook"


class LabTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c = aica.Corpus(DATA)

    def mutate(self, edit):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        p = Path(d.name) / "data"
        shutil.copytree(DATA, p)
        rows = aica.load_json(p / "records.json")
        edit(rows)
        (p / "records.json").write_text(json.dumps(rows), encoding="utf-8")
        return p

    def test_direct_lookup_is_not_an_answer(self):
        q = self.c.search("EV-08","closure")
        self.assertEqual(q["result"],"candidates")
        self.assertIn("positive control",q["packets"][0]["passage"])
        self.assertIn("v",q["packets"][0]["scope"].lower())
        self.assertIn("not an answer",q["warning"])

    def test_dependency_is_cited_from_a_second_source(self):
        q = self.c.search("EV-01","closure")
        self.assertEqual({p["id"] for p in q["packets"]},{"EV-01","EV-02"})
        self.assertEqual(q["missing_declared_context"],[])

    def test_single_slot_exposes_missing_dependency(self):
        q = self.c.search("EV-01","closure",top=1)
        self.assertEqual(q["missing_declared_context"],["EV-02"])

    def test_tiny_budget_does_not_crop_a_receipt(self):
        q = self.c.search("EV-01","closure",budget=32)
        self.assertEqual(q["packets"],[])
        self.assertEqual(q["result"],"insufficient")
        self.assertEqual(q["packet_bytes"],0)
        self.assertIn("EV-01",q["budget_skipped"])

    def test_budget_includes_scope_and_citation(self):
        q = self.c.search("preview","closure")
        self.assertEqual(q["packet_bytes"],sum(len(json.dumps(p, ensure_ascii=False,
             separators=(",",":")).encode()) for p in q["packets"]))
        self.assertLessEqual(q["packet_bytes"],q["byte_budget"])

    def test_conflicting_reports_both_appear(self):
        q = self.c.search("EV-06","closure")
        self.assertEqual({p["id"] for p in q["packets"]},{"EV-06","EV-07"})
        self.assertEqual({p["status"] for p in q["packets"]},{"contested"})

    def test_historical_hypothesis_carries_superseding_trial(self):
        q = self.c.search("EV-04","closure")
        self.assertEqual([(p["id"],p["status"]) for p in q["packets"]],
                         [("EV-04","refuted"),("EV-05","supported")])

    def test_unobserved_is_not_negative(self):
        p = self.c.search("EV-09","closure")["packets"][0]
        self.assertEqual(p["status"],"open")
        self.assertIn("not mean rejected",p["limitation"])

    def test_no_match_bounded(self):
        for method in aica.METHODS:
            self.assertEqual(self.c.search("quuxalunga",method)["result"],"insufficient")

    def test_mirror_is_one_family(self):
        p = [self.c.packet(i) for i in ("EV-05","EV-12")]
        self.assertEqual(len(set(r["family"] for r in p)),1)
        self.assertEqual(len(set(r["source"] for r in p)),2)

    def test_no_eval_labels_in_corpus(self):
        self.assertFalse(any("need" in r or "query" in r for r in self.c.rows.values()))
        self.assertNotIn("T01",self.c.rows)

    def test_duplicate_ids(self):
        with self.assertRaisesRegex(aica.Invalid,"duplicate record"):
            aica.Corpus(self.mutate(lambda rows: rows.append(deepcopy(rows[0]))))

    def test_broken_locator_with_valid_path(self):
        with self.assertRaisesRegex(aica.Invalid,"span fingerprint"):
            aica.Corpus(self.mutate(lambda rs: rs[0]["evidence"].update(first=1,last=1)))

    def test_invalid_source_fingerprint(self):
        root=self.mutate(lambda rs: None)
        p=root/"sources"/"trials.md"
        p.write_text(p.read_text()+"Edited in place.\n")
        with self.assertRaisesRegex(aica.Invalid,"source fingerprint"):
            aica.Corpus(root)

    def test_retargeted_but_existent_wrong_assertion_is_not_detected(self):
        root=self.mutate(lambda rs: rs[0].update(statement="This sentence is unrelated to the cited trial."))
        # Explicit counterexample: validation is structural, not an entailment oracle.
        self.assertIn("unrelated",aica.Corpus(root).rows["EV-01"]["statement"])

    def test_dangling_edge(self):
        with self.assertRaisesRegex(aica.Invalid,"missing requires"):
            aica.Corpus(self.mutate(lambda rs: rs[0]["relations"].update(requires=["NO-SUCH"])))

    def test_required_cycle(self):
        with self.assertRaisesRegex(aica.Invalid,"requires cycle"):
            aica.Corpus(self.mutate(lambda rs: rs[1]["relations"].update(requires=["EV-01"])))

    def test_asymmetric_conflict(self):
        with self.assertRaisesRegex(aica.Invalid,"asymmetric conflict"):
            aica.Corpus(self.mutate(lambda rs: rs[6].update(relations={})))

    def test_does_not_consult_files_outside_fixture(self):
        with self.assertRaises(aica.Invalid): aica.inside(DATA.resolve(),"../escape.md")
        with self.assertRaises(aica.Invalid): aica.inside(DATA.resolve(),"/a/foreign/path")
        with tempfile.TemporaryDirectory() as d:
            r=Path(d)
            (r/"out").symlink_to(r.parent)
            with self.assertRaises(aica.Invalid):aica.inside(r.resolve(),"out/other")

    def test_stale_index_detected(self):
        root=self.mutate(lambda rs: rs[0].update(title="New title"))
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(aica.main(["--dataset",str(root),"browse","--check"]),2)

    def test_directory_stable_when_records_reordered(self):
        self.assertEqual(self.c.browse(),aica.Corpus(self.mutate(lambda rs: rs.reverse())).browse())

    def test_cli_real_entry_and_malformed_manifest(self):
        for args in (["validate"],["browse","--check"],["query","EV-04"],["bench"]):
            s=subprocess.run([sys.executable,str(ROOT/"aica.py"),*args],capture_output=True,text=True)
            self.assertEqual(s.returncode,0,s.stderr)
            self.assertIsInstance(json.loads(s.stdout),dict)
        root=self.mutate(lambda rs: None)
        (root/"manifest.json").write_text('{"format":"aica-lab/0","format":"other"}')
        bad=subprocess.run([sys.executable,str(ROOT/"aica.py"),"--dataset",str(root),"validate"],capture_output=True)
        self.assertEqual(bad.returncode,2)
        self.assertIn(b"duplicate JSON key",bad.stderr)


if __name__=="__main__":
    unittest.main()
