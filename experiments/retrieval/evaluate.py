#!/usr/bin/env python3
"""Source-routing evaluation only. Exact answer/citation grading remains a reader task."""
import argparse,json,statistics,time
from pathlib import Path
from retrieve import Index

def score(index, questions, k=5):
    out={}
    for q in questions:
        relevant=set(q["acceptable_sources"]); marked=q.get("answerable",True)
        if marked and not relevant:raise ValueError("answerable question lacks source labels: "+q["id"])
        if not marked and relevant:raise ValueError("unanswerable case cannot name verified support")
        for m,items in index.compare(q["query"],k).items():
            a=out.setdefault(m,dict(answerable=0,hit1=0,hitk=0,rr=0.,precision=0.,unanswerable=0,unanswerable_with_candidates=0,excerpt_chars=[]))
            a["excerpt_chars"].append(sum(len(x["excerpt"]) for x in items))
            if marked:
                a["answerable"]+=1;ranks=[j for j,x in enumerate(items,1) if x["source"] in relevant]
                a["hit1"]+=int(1 in ranks);a["hitk"]+=int(bool(ranks));a["rr"]+=1/min(ranks) if ranks else 0;a["precision"]+=len(ranks)/k
            else:
                a["unanswerable"]+=1;a["unanswerable_with_candidates"]+=int(bool(items))
    for a in out.values():
        n=a["answerable"]
        rr=a.pop("rr");precision=a.pop("precision")
        a["MRR_at_k"]=round(rr/n,4) if n else None
        a["macro_precision_at_k"]=round(precision/n,4) if n else None
        a["median_excerpt_characters"]=statistics.median(a.pop("excerpt_chars"))
    return out
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("records",type=Path);ap.add_argument("qrels",type=Path)
    ap.add_argument("--local-vectors",action="store_true");ap.add_argument("--top",type=int,default=5)
    a=ap.parse_args();records=[json.loads(ln) for ln in a.records.read_text().splitlines() if ln.strip()]
    qs=json.loads(a.qrels.read_text()); print(json.dumps(dict(questions=len(qs),k=a.top,metric_unit="source routes, not answer correctness",
                    methods=score(Index(records,latent=a.local_vectors),qs,a.top)),indent=2))
if __name__=="__main__":main()
