import json, unittest
from pathlib import Path
from retrieve import Index, validate
ROWS=[json.loads(s) for s in Path(__file__).with_name("synthetic.jsonl").read_text().splitlines()]
class RetrievalTest(unittest.TestCase):
    def test_plain_and_structured(self):
        d=Index(ROWS).compare("irrigation gauge")
        for m in ("bm25","fields","hybrid","graph"):
            self.assertEqual(d[m][0]["id"],"water")
    def test_preserve_scope(self):
        d=Index(ROWS).compare("container weigh-in receipt")
        c=next(x for x in d["bm25"] if x["id"]=="weigh")
        self.assertIn("nothing about outdoor",c["scope"]);self.assertEqual(c["locator"],"/trials/jar-1")
    def test_one_source_per_panel(self):
        d=Index(ROWS).compare("container jar archived")
        for panel in d.values():self.assertEqual(len(panel),len({x["source"] for x in panel}))
    def test_no_term_no_fact(self):
        d=Index(ROWS).compare("xylophonic quasar")
        self.assertTrue(all(r==[] for r in d.values()))
    def test_dangling_edge_fails(self):
        bad=[dict(ROWS[0],links=["absent"])]
        with self.assertRaises(ValueError):validate(bad)
    def test_duplicate_ids_fail(self):
        with self.assertRaises(ValueError):validate([ROWS[0],ROWS[0]])
    def test_invalid_scope(self):
        with self.assertRaises(ValueError):validate([dict(ROWS[0],scope=1)])
    def test_reordered_corpus_determinism(self):
        self.assertEqual(Index(ROWS).compare("jar"), Index(ROWS[::-1]).compare("jar"))
    def test_vector_optional(self):
        try:import sklearn,numpy
        except ImportError:self.skipTest("optional vector libraries missing")
        r=Index(ROWS,latent=True).compare("irrigation gauge")
        self.assertIn("lsa",r);self.assertIn("tfidf",r)
        self.assertTrue(all(not p for p in Index(ROWS,latent=True).compare("xylophonic quasar").values()))
if __name__=="__main__":unittest.main()
