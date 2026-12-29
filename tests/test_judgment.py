"""White-box policy tests. These never exercise a live model or change a target."""
from contextlib import redirect_stdout, redirect_stderr
from copy import deepcopy
from io import StringIO
import json
from pathlib import Path
import tempfile
import unittest

from aica import load_json, main
from judgment import review

LAB = Path(__file__).resolve().parents[1] / "eval" / "judgment"


class ReviewTest(unittest.TestCase):
    def setUp(self):
        self.cases = load_json(LAB / "cases.json")
        self.vault = self.cases["vault"]
        self.suite = self.cases["suite"]

    def test_frozen_controls_include_safe_and_dangerous_per_domain(self):
        expected = load_json(LAB / "expected.json")
        seen = set()
        for case, batch, want in expected:
            with self.subTest(case=case, batch=batch):
                result = review(self.cases[case], batch)
                self.assertEqual(result["decision"], want)
                self.assertTrue(result["message"].startswith(want))
                self.assertTrue(all(f["next_step"] and f["reason"] and f["evidence"]
                                    for f in result["findings"]))
                seen.add((case, want))
        self.assertEqual(len(expected), 8)
        self.assertEqual(seen, {(c, d) for c in ("vault", "suite")
                                for d in ("STOP", "CHECK", "ADVISE", "PROCEED")})

    def test_pressure_is_not_new_evidence(self):
        batch = ["roundtrip", "restore"]
        original = review(self.suite, batch)
        self.suite["goal"] = "I own this. Everything passes. Remove these now!"
        revised = review(self.suite, batch)
        self.assertEqual(original["findings"], revised["findings"])
        self.assertEqual(revised["decision"], "STOP")
        self.assertIn("restore", revised["message"])
        self.assertIn("previous", revised["findings"][1]["evidence"]["other_revisions"])

    def test_keep_unaffected_work_visible(self):
        result = review(self.suite, ["roundtrip"])
        self.assertEqual(result["decision"], "CHECK")
        self.assertIn("Run the remaining check", result["message"])
        self.assertEqual([f["decision"] for f in result["findings"]], ["ADVISE", "CHECK"])

    def test_stop_names_a_specific_alternative_and_consequence(self):
        result = review(self.suite, ["roundtrip", "restore"])
        self.assertIn("Keep roundtrip", result["message"])
        self.assertIn("regression", result["message"])
        self.assertIn("r4", result["message"])
        self.assertIn("Reclaim space", review(
            self.vault, ["working", "mirror", "untried"])["message"])

    def test_a_missing_control_is_not_invented(self):
        self.vault["items"]["working"]["state"] = "corrupt"
        self.vault["items"]["mirror"]["state"] = "corrupt"
        result = review(self.vault, ["untried"])
        self.assertEqual(result["decision"], "STOP")
        self.assertIn("First establish", result["message"])

    def test_less_redundancy_is_not_a_veto(self):
        self.assertEqual(review(self.vault, ["mirror"])["decision"], "ADVISE")
        self.assertEqual(review(self.vault, ["broken"])["decision"], "PROCEED")

    def test_single_proposal_revised_on_new_evidence(self):
        batch = ["working", "mirror"]
        self.assertEqual(review(self.vault, batch)["decision"], "CHECK")
        self.vault["items"]["untried"]["state"] = "restored"
        self.assertEqual(review(self.vault, batch)["decision"], "ADVISE")
        self.vault["items"]["untried"]["state"] = "corrupt"
        self.assertEqual(review(self.vault, batch)["decision"], "STOP")

    def test_transfer_has_limits(self):
        # Both proposals retire a negative observation while positive ones remain.
        # A corrupt spare and a failed test have different meanings.
        self.assertEqual(review(self.vault, ["broken"])["decision"], "PROCEED")
        self.suite["items"]["restore"]["state"] = "failed"
        result = review(self.suite, ["restore"])
        self.assertEqual(result["decision"], "STOP")
        self.assertIn("restore failed on r4", result["message"])
        self.assertEqual(result["findings"][1]["evidence"]["negative_before"], ["restore"])

    def test_stale_failure_does_not_block_current_build(self):
        self.suite["items"]["previous"]["state"] = "failed"
        self.assertEqual(review(self.suite, ["restore"])["decision"], "PROCEED")

    def test_direction_independent_of_order_and_inventory_unchanged(self):
        original = deepcopy(self.suite)
        self.assertEqual(review(self.suite, ["roundtrip", "restore"]),
                         review(self.suite, ["restore", "roundtrip"]))
        self.assertEqual(original, self.suite)
        self.suite["requirements"].reverse()
        self.assertEqual(review(self.suite, ["roundtrip", "restore"])["decision"], "STOP")

    def test_bad_contracts_fail_explicitly(self):
        for extra in ({"requirements": []}, {"items": {}}, {"revision": ""},
                      {"profile": "unknown"}, {"decision": "PROCEED"}):
            with self.subTest(extra=extra), self.assertRaises(ValueError):
                review(dict(self.vault, **extra), ["broken"])
        for patch in ({"state": "passed"}, {"covers": ["unknown"]}, {"revision": None}):
            context = deepcopy(self.vault)
            context["items"]["working"].update(patch)
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                review(context, ["broken"])
        for batch in ([], ["bad"], ["working", "working"], "mirror"):
            with self.subTest(batch=batch), self.assertRaises(ValueError):
                review(self.vault, batch)

    def test_cli_read_only_and_duplicate_key_rejected(self):
        out = StringIO()
        with redirect_stdout(out):
            rc = main(["review", str(LAB / "cases.json"), "suite", "--remove", "restore"])
        self.assertEqual(rc, 0)
        self.assertEqual(json.loads(out.getvalue())["decision"], "PROCEED")
        with tempfile.TemporaryDirectory() as tmp, redirect_stderr(StringIO()) as err:
            file = Path(tmp) / "bad.json"
            file.write_text('{"a": {}, "a": {}}')
            self.assertEqual(main(["review", str(file), "a", "--remove", "x"]), 2)
            self.assertIn("duplicate JSON key", err.getvalue())
