#!/usr/bin/env python3
"""Private-by-default, in-process retrieval laboratory. No network or model endpoint.

Records: JSONL {id,source,locator,title,text,terms?,scope?,links?}; links are record
IDs, not file paths. Emits untrusted, citation-ready candidates, never proof.
Synthetic example only; no project-specific connectors or evidence in this kit.
"""
import argparse, collections, hashlib, json, math, re, statistics, time
from pathlib import Path
TOKEN=re.compile(r"[a-z0-9]+")
STOP=set("a an the and is are was were be being been with how what why or which can at that has have had it this these those their they from did when would could to in on of for do we my into".split())
def terms(s):
    return [t for t in TOKEN.findall(s.lower()) if t not in STOP]
def clean(s):
    return " ".join(s.split())
def validate(rows):
    ids=set()
    for r in rows:
        for k in ("id","source","locator","title","text"):
            if not isinstance(r.get(k),str) or not r[k].strip():
                raise ValueError("missing required text field: "+k)
        if r["id"] in ids: raise ValueError("duplicate record ID: "+r["id"])
        ids.add(r["id"])
        for k in ("terms","links"):
            if not isinstance(r.get(k,[]),list) or not all(isinstance(x,str) for x in r.get(k,[])):
                raise ValueError("expected list of strings: "+k)
        for k in ("scope","passage","family","limit"):
            if not isinstance(r.get(k,""),str):raise ValueError(k+" must be text")
        if not isinstance(r.get("required_links",[]),list) or not all(isinstance(x,str) for x in r.get("required_links",[])):
            raise ValueError("required_links must be a list of IDs")
    missing={target for r in rows for target in r.get("links",[])+r.get("required_links",[]) if target not in ids}
    if missing:raise ValueError("unknown link targets: "+", ".join(sorted(missing)))
    if not rows:raise ValueError("empty corpus")
def fusion(streams,offset=60):
    sums=collections.Counter()
    for stream in streams:
        for pos,(key,score) in enumerate(stream,1):
            if score>0:sums[key]+=1.0/(offset+pos)
    return sorted(sums.items(),key=lambda z:(-z[1],z[0]))
class Index:
    def __init__(self,records,latent=False,distinct="source"):
        if distinct not in ("source","span"):raise ValueError("invalid diversity key")
        self.distinct=distinct
        validate(records)
        self.r={r["id"]:r for r in sorted(records,key=lambda row:row["id"])}
        self.ids=list(self.r);self.indices={};self.latent=latent
        plain=[];fields=[]
        for r in self.r.values():
            plain.append(r["title"]+" "+r["text"])
            fields.append((r["title"]+" "+r["source"]+" ")*3+" ".join(r.get("terms",[]))+" "+r["text"]+" "+" ".join(r.get(k,"") for k in ("family","scope","limit","passage")))
        for name,seq in (("bm25",plain),("fields",fields)):
            idx=collections.defaultdict(list);lengths={}
            for rid,txt in zip(self.ids,seq):
                freq=collections.Counter(terms(txt));lengths[rid]=sum(freq.values())
                for word,n in freq.items():idx[word].append((rid,n))
            self.indices[name]=(idx,lengths,max(1,statistics.mean(lengths.values())))
        if latent:
            try:
                import numpy as np
                from sklearn.feature_extraction.text import TfidfVectorizer
                from sklearn.decomposition import TruncatedSVD
                from sklearn.preprocessing import normalize
            except ImportError as e:raise RuntimeError("Optional local vector comparison requires NumPy + scikit-learn") from e
            self.norm=normalize;self.np=np
            self.v=TfidfVectorizer(analyzer=terms,sublinear_tf=True)
            self.X=self.v.fit_transform(plain)
            dim=min(64,self.X.shape[0]-1,self.X.shape[1]-1)
            if dim<1:raise ValueError("Need at least two records and two vocabulary terms for LSA")
            self.s=TruncatedSVD(n_components=dim,random_state=42,n_iter=5)
            self.Z=normalize(self.s.fit_transform(self.X))
    def bm(self,q,method):
        idx,lens,mean=self.indices[method];N=len(lens);out=collections.Counter()
        for t in sorted(set(terms(q))):
            postings=idx.get(t,());df=len(postings)
            idf=math.log1p((N-df+.5)/(df+.5))
            for rid,tf in postings:
                out[rid]+=idf*tf*2.2/(tf+1.2*(.25+.75*lens[rid]/mean))
        return sorted(out.items(),key=lambda z:(-z[1],z[0]))
    def panel(self,ranked,k):
        seen=set();out=[]
        for rid,score in ranked:
            r=self.r[rid]
            path=r["source"] if self.distinct=="source" else (r["source"],r["locator"])
            if score>0 and path not in seen:
                out.append((rid,score));seen.add(path)
            if len(out)==k:break
        return out
    def compare(self,q,k=5,budget=950):
        if not 1<=k<=50 or not 80<=budget<=12000:raise ValueError("invalid panel limit or excerpt budget")
        ranks={m:self.bm(q,m) for m in ("bm25","fields")}
        components=[ranks["bm25"],ranks["fields"]]
        if self.latent:
            v=self.v.transform([q]);z=self.norm(self.s.transform(v))
            for m,a in (("tfidf",(self.X@v.T).toarray().ravel()),("lsa",(self.Z@z.T).ravel())):
                ranks[m]=sorted([(rid,float(s)) for rid,s in zip(self.ids,a) if s>1e-12],key=lambda p:(-p[1],p[0]))
            components.append(ranks["lsa"])
        ranks["hybrid"]=fusion(components)
        hops=[];seen=set()
        for rid,_ in self.panel(ranks["hybrid"],k):
            r=self.r[rid]; required=set(r.get("required_links",[]))
            for target in sorted(required)+sorted(set(r.get("links",[]))-required):
                if target not in seen:seen.add(target);hops.append((target,1))
        ranks["graph"]=fusion([ranks["hybrid"],hops])
        def pack(ordered):
            out=[]
            for rid,score in self.panel(ordered,k):
                r=self.r[rid];scope=clean(r.get("scope",""))
                # Structural scope is never silently chopped; the excerpt alone is budget-limited.
                out.append(dict(id=rid,source=r["source"],locator=r["locator"],
                    scope=scope,title=r["title"],excerpt=clean(r["text"])[:budget],score=round(score,8),
                    evidence_label="candidate; verify original and scope before answering"))
            return out
        return {m:pack(a) for m,a in ranks.items()}
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("records",type=Path);ap.add_argument("query")
    ap.add_argument("--local-vectors",action="store_true");ap.add_argument("--top",type=int,default=5)
    a=ap.parse_args();raw=a.records.read_bytes();rows=[json.loads(x) for x in raw.splitlines() if x.strip()]
    start=time.perf_counter();ix=Index(rows,a.local_vectors);index_ms=(time.perf_counter()-start)*1000;start=time.perf_counter()
    hits=ix.compare(a.query,a.top);query_ms=(time.perf_counter()-start)*1000
    print(json.dumps(dict(schema_version=1,corpus_sha256=hashlib.sha256(raw).hexdigest(),records=len(rows),
        local_vectors=a.local_vectors,index_ms=round(index_ms,3),query_ms=round(query_ms,3),
        result_type="retrieval candidates only; no answer verification",rankings=hits),indent=2))
if __name__=="__main__":main()
