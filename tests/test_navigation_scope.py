"""Generic diagnostics, authored separately from frozen Rainframe labels."""
import io
import contextlib
import json
from pathlib import Path
import re
import shutil
import tempfile
import unittest
from urllib.parse import unquote
from copy import deepcopy

from aica import Corpus, main
from navigation import make_pages
from scope_query import bindings, classify, declared, scoped

DATA=Path(__file__).resolve().parents[1]/"examples/logbook"


class Tests(unittest.TestCase):
    def data(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup)
        root=Path(tmp.name)/"data";shutil.copytree(DATA,root)
        return root

    def edit(self,root,transform):
        p=root/"records.json";rows=json.loads(p.read_text())
        p.write_text(json.dumps(transform(rows)))

    def test_paginate_every_id_and_topic_reachable(self):
        p=self.data()
        def change(rows):
            out=[]
            for n in range(600):
                r=deepcopy(rows[n%len(rows)])
                r["id"]=f"GEN-{n:04d}";r["topic"]=f"Category {n%73:03d}"
                r["title"]="Important " + str(n) + " – information "*5
                r["relations"]={}
                out.append(r)
            return out
        self.edit(p,change);c=Corpus(p)
        pages=make_pages(c,800);queue=["INDEX.md"];seen=set(); ids=[];topics=set()
        for n,page in pages.items():self.assertLessEqual(len(page.encode()),800,n)
        while queue:
            n=queue.pop()
            if n in seen:continue
            seen.add(n);page=pages[n]
            ids+=re.findall(r"^- \*\*([A-Z0-9-]+)\*\*",page,re.M)
            if n.startswith("topic-"):topics.add(n.split("-")[1].split(".")[0])
            for link in re.findall(r"\[[^\]\n]*\]\(([^)\n]+)\)",page):
                if link.startswith("../"):
                    path,fragment=link[3:].split("#")
                    source=p/unquote(path); self.assertTrue(source.is_file())
                    m=re.fullmatch(r"L(\d+)-L(\d+)",fragment)
                    self.assertTrue(1<=int(m[1])<=int(m[2])<=len(source.read_text().splitlines()))
                else:
                    self.assertIn(link,pages);queue.append(link)
        self.assertEqual(seen,set(pages));self.assertEqual(len(topics),73)
        self.assertEqual(len(ids),len(c.rows));self.assertEqual(set(ids),set(c.rows))
        # No truncation or reorder of rows changes scope or source links.
        self.edit(p,lambda rows: rows[::-1])
        self.assertEqual(pages,make_pages(Corpus(p),800))

    def test_generated_pages_check_detects_missing_and_drift(self):
        p=self.data()
        def run(*args):
            with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
                return main(["--dataset",str(p),"browse-pages",*args])
        self.assertEqual(run("--check"),0)
        self.assertNotEqual(run("--write"),0) # explicit no overwrite
        target=p/"BROWSE_PAGES/INDEX.md";target.write_text("wrong")
        self.assertNotEqual(run("--check"),0)
        self.assertEqual(run("--directory","fresh","--write","--bytes","800"),0)
        self.assertEqual(run("--directory","fresh","--check","--bytes","800"),0)
        (p/"fresh/INDEX.md").unlink()
        self.assertNotEqual(run("--directory","fresh","--check","--bytes","800"),0)

    def test_source_path_with_spaces_escaped(self):
        p=self.data();f=p/"sources/trials.md";n=p/"sources/with # notes.md";f.rename(n)
        m=p/"manifest.json";data=json.loads(m.read_text());data["sources"]["sources/with # notes.md"]=data["sources"].pop("sources/trials.md");m.write_text(json.dumps(data))
        def transform(rows):
            for r in rows:
                if r["evidence"]["path"]=="sources/trials.md":r["evidence"]["path"]="sources/with # notes.md"
            return rows
        self.edit(p,transform);pages=make_pages(Corpus(p))
        self.assertIn("../sources/with%20%23%20notes.md#L", "\n".join(pages.values()))

    def test_scope_negative_and_multi_dimension_unknown(self):
        row={"scope_tags":{"release":{"include":["B"],"exclude":["A"]},"mode":{"exclude":["physical"]}}}
        self.assertEqual(classify(row,{"release":"A"})[1],{"release":"explicit_exclusion"})
        self.assertEqual(classify(row,{"release":"C"})[1],{"release":"different_declared_scope"})
        self.assertEqual(classify(row,{"release":"b"})[0],"match")
        self.assertEqual(classify(row,{"release":"B","mode":"local"})[0],"unknown")
        self.assertEqual(classify(row,{"release":"B","mode":"physical"})[0],"out_of_scope")
        self.assertEqual(classify({"scope":"Only A and does not apply to B"},{"release":"B"})[0],"unknown")

    def qualified(self):
        p=self.data()
        def change(rows):
            # Generic labels distinct from the historical benchmark. One matching record
            # buried after many higher-scoring records; declarations, not prose, qualify it.
            r=deepcopy(rows[7]);out=[r]
            r["id"]="QUAL-999";r["relations"]={};r["scope_tags"]={"release":{"include":["B"]}}
            r["title"]="Date field ordering";r["statement"]="Ordering of dates was tested.";r["status"]="open"
            for i in range(75):
                d=deepcopy(r);d["id"]=f"QUAL-{i:03d}";d["title"]="Date field ordering date field ordering";d["scope_tags"]={"release":{"include":["A"],"exclude":["B"]}}
                d["scope"]="Does not apply to B"
                if i==0:d["scope_tags"]={}
                out.append(d)
            return out
        self.edit(p,change);return Corpus(p)

    def test_scope_filters_before_top_cap_and_retains_review(self):
        c=self.qualified()
        q=scoped(c,"date field ordering",{"release":"B"},top=1)
        self.assertEqual(q["packets"][0]["id"],"QUAL-999")
        self.assertEqual(q["packets"][0]["status"],"open") # match doesn't promote status
        self.assertEqual(q["corpus_scope"],{"match":1,"unknown":1,"out_of_scope":74})
        self.assertEqual(q["candidate_scope_not_returned"],{"match":0,"unknown":1,"out_of_scope":74})
        u=scoped(c,"date field ordering",{"release":"B"},top=1,review="unknown")
        self.assertEqual(u["packets"][0]["scope_state"],"unknown")
        self.assertEqual(u["scope_result"],"no_declared_match_returned")
        old=scoped(c,"QUAL-010",{"release":"B"},top=1)
        self.assertEqual(old["packets"][0]["scope_dimensions"],{"release":"explicit_exclusion"})
        self.assertIn("review only",old["packets"][0]["scope_use"])

    def test_no_support_not_inferred_from_scope(self):
        q=scoped(self.qualified(),"xylophonic zeppelin",{"release":"B"},top=4)
        self.assertEqual(q["result"],"insufficient")
        self.assertEqual(q["candidate_scope"],dict(match=0,unknown=0,out_of_scope=0))
        self.assertEqual(q["scope_result"],"no_declared_match_returned")
        self.assertIn("not a negative observation",q["warning"])

    def test_guard_scope_and_partial_budget(self):
        p=self.data()
        def edit(rows):
            rows[0]["scope_tags"]={"release":{"include":["new"]}}
            rows[1]["scope_tags"]={"release":{"exclude":["new"]}}
            return rows
        self.edit(p,edit);c=Corpus(p)
        q=scoped(c,"EV-01",{"release":"new"},top=2)
        self.assertEqual([(p["id"],p["scope_state"]) for p in q["packets"]],[("EV-01","match"),("EV-02","out_of_scope")])
        self.assertEqual(q["packets"][1]["context_role"],"guard")
        p1=scoped(c,"EV-01",{"release":"new"},top=1)
        self.assertEqual(p1["missing_declared_context"],["EV-02"])
        self.assertEqual(p1["result"],"partial")
        p2=scoped(c,"EV-01",{"release":"new"},top=2,budget=32)
        self.assertEqual(p2["missing_exact_seeds"],["EV-01"])
        self.assertEqual(p2["result"],"insufficient")

    def test_malformed_scope_is_rejected(self):
        for tags in (None,{"release":{"include":"A"}},{"Release":{"include":["A"]}},{"release":{"include":["A","a"]}},{"release":{"include":["A"],"exclude":["a"]}}):
            with self.subTest(tags=tags), self.assertRaises(ValueError):declared(tags)
        with self.assertRaises(ValueError):bindings(["release=A","release=B"])
        p=self.data()
        self.edit(p,lambda rows:[dict(rows[0],scope_tags={"release":{"include":["X"],"exclude":["x"]}}),*rows[1:]])
        with self.assertRaisesRegex(ValueError,"contradictory"):Corpus(p)


if __name__=="__main__":unittest.main()
