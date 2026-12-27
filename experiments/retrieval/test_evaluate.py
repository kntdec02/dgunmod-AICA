import unittest
from evaluate import score
from retrieve import Index
from test_retrieve import ROWS
class EvaluationTest(unittest.TestCase):
    def test_routes_and_unknowns_counted_separately(self):
        q=[{"id":"p","query":"irrigation","acceptable_sources":["demo/garden.md"]},
           {"id":"u","query":"Friday rainfall total","answerable":False,"acceptable_sources":[]}]
        result=score(Index(ROWS),q,3)
        self.assertEqual(result["bm25"]["hit1"],1)
        self.assertEqual(result["bm25"]["unanswerable_with_candidates"],1)
    def test_unanswerable_only_keeps_quality_undefined(self):
        r=score(Index(ROWS),[{"id":"u","query":"quasar","answerable":False,"acceptable_sources":[]}],3)
        self.assertIsNone(r["fields"]["MRR_at_k"])
        self.assertNotIn("rr",r["fields"])
    def test_invalid_ground_truth(self):
        with self.assertRaises(ValueError):score(Index(ROWS),[{"id":"p","query":"jar","acceptable_sources":[]}])
