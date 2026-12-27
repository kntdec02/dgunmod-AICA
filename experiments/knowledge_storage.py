"""Offline storage comparison on a synthetic text-export utility. No target-project inputs.
Run from the root: python3 experiments/knowledge_storage.py. Results are structural checks, not semantic truth or AI scores."""
from __future__ import annotations
import hashlib, json, sqlite3, time
from collections import defaultdict
from dataclasses import dataclass, field

def canonical(v):
    return json.dumps(v, ensure_ascii=False, sort_keys=True, separators=(",", ":"))

def blob(v):
    return hashlib.sha256(canonical(v).encode()).hexdigest()

# Input bytes stand in for immutable, local evidence. External/private inputs are never read.
def receipt(activity, facet, env, value, chances=1, complete=True, control=True, tier="integration", start=1, end=3):
    return {"activity":activity, "rows":{facet:{"environment":env, "value":value, "valid_from":start, "valid_until":end,
        "opportunities":chances, "complete":complete, "control_pass":control, "tier":tier}}}
def claim(key, facet, env, value, ref, receipts, tx=1, start=1, end=3, kind="observation"):
    return dict(id=key, facet=facet, env=env, value=value, tx=tx, start=start, end=end, kind=kind,
       source=ref, digest=blob(receipts[ref]), locator=facet)
def correction(key, target, tx, start=1, end=3):
    return dict(id=key, target=target, tx=tx, start=start, end=end, kind="withdrawal")

class Text:
    """File-per-event JSON model, testing serialized round-trip; no real Git commands or FS perf."""
    def __init__(self,events):
        self.entries={}; self.live={}
        for e in events:
            if e["id"] in self.entries: raise ValueError("duplicate event id")
            self.entries[e["id"]]=canonical(e)
        self.live={k:json.loads(s) for k,s in self.entries.items()}
    def rows(self,facet,env,build,known):
        return [e for e in self.live.values() if e["tx"]<=known and e["start"]<=build<e["end"]
                and (e["kind"] in ("withdrawal","invalidate-acquisition") or (e["facet"],e["env"])==(facet,env))]

class IndexedText(Text):
    """Same JSON authority and serializer; only an exact facet/target posting map is added."""
    def __init__(self,events):
        super().__init__(events); self.by=defaultdict(list); self.x=[]
        for e in self.live.values():
            if e["kind"] in ("withdrawal","invalidate-acquisition"): self.x.append(e)
            else:self.by[(e["facet"],e["env"])].append(e)
    def rows(self,facet,env,build,known):
        return [e for e in self.by[(facet,env)]+self.x if e["tx"]<=known and e["start"]<=build<e["end"]]

class Relational:
    """Indexed file-free SQLite store; serialized event payload retained with projected query columns."""
    def __init__(self,events):
        self.db=sqlite3.connect(":memory:")
        self.db.execute("CREATE TABLE ev (id TEXT PRIMARY KEY, f TEXT, e TEXT, k TEXT NOT NULL, t INTEGER, b INTEGER, x INTEGER, p TEXT NOT NULL)")
        self.db.execute("CREATE INDEX e1 ON ev(f,e,t,b,x)")
        self.db.execute("CREATE INDEX e2 ON ev(k,t,b,x)")
        with self.db:
            self.db.executemany("INSERT INTO ev VALUES(?,?,?,?,?,?,?,?)",[
                (e["id"],e.get("facet"),e.get("env"),e["kind"],e["tx"],e["start"],e["end"],canonical(e)) for e in events])
    def rows(self,facet,env,build,known):
        return [json.loads(x[0]) for x in self.db.execute(
            "SELECT p FROM ev WHERE ((f=? AND e=?) OR k IN ('withdrawal','invalidate-acquisition')) AND t<=? AND b<=? AND ?<x",
             (facet,env,known,build,build))]

class QualGraph:
    """Local property graph over qualified event nodes. Not an RDF/SHACL server benchmark."""
    def __init__(self,events):
        self.nodes={}; self.edges=defaultdict(set)
        for e in events:
            k=e["id"]
            if k in self.nodes: raise ValueError("duplicate event id")
            self.nodes[k]=dict(e)
            if e["kind"]=="withdrawal": self.edges[("withdraws",e["target"])].add(k)
            elif e["kind"]=="invalidate-acquisition":self.edges[("invalid-acq",)].add(k)
            else: self.edges[("about",e["facet"],e["env"])].add(k)
    def rows(self,facet,env,build,known):
        candidates=self.edges[("about",facet,env)]
        keys=set(candidates) | self.edges.get(("invalid-acq",),set())
        for k in candidates: keys.update(self.edges.get(("withdraws",k),()))
        return [self.nodes[k] for k in sorted(keys) if self.nodes[k]["tx"]<=known and self.nodes[k]["start"]<=build<self.nodes[k]["end"]]

@dataclass(frozen=True)
class Report:
    verdict:str
    families:tuple=()
    gaps:tuple=()
    proof_ids:tuple=()
def typed_observation(event, source, row):
    # bool subclasses int in Python; require exact JSON scalar types.
    return (isinstance(row,dict) and type(event.get("value")) is bool
        and all(type(row.get(k)) is bool for k in ("value","complete","control_pass"))
        and all(type(row.get(k)) is int for k in ("opportunities","valid_from","valid_until"))
        and row["valid_from"] < row["valid_until"]
        and isinstance(source.get("activity"),str) and bool(source["activity"].strip())
        and isinstance(row.get("environment"),str) and bool(row["environment"].strip()))


def assess(store, receipts, facet,env, build=1, known=99,strict=True):
    rows=store.rows(facet,env,build,known)
    withdrawn={e["target"] for e in rows if e["kind"]=="withdrawal"}
    invalid={e["target"] for e in rows if e["kind"]=="invalidate-acquisition"}
    values=set(); families=set(); gaps=set(); proof=set()
    for e in rows:
        if e["id"] in withdrawn or e["kind"] in ("withdrawal","invalidate-acquisition"):continue
        if e["kind"]!="observation":gaps.add("non-evidence"); continue
        r=receipts.get(e["source"])
        if not r: gaps.add("missing-source"); continue
        if blob(r)!=e["digest"]: gaps.add("source-drift"); continue
        row=r["rows"].get(e["locator"])
        if row is None: gaps.add("missing-row"); continue
        if not typed_observation(e,r,row): gaps.add("invalid-evidence-type"); continue
        if (e["facet"],env,e["value"])!=(e["locator"],row["environment"],row["value"]):
            gaps.add("mismatched-interpretation"); continue
        if strict and not row["valid_from"]<=build<row["valid_until"]:gaps.add("out-of-evidence-validity"); continue
        if strict and r["activity"] in invalid: gaps.add("invalidated-acquisition"); continue
        if row["tier"]!="integration": gaps.add("wrong-evidence-tier"); continue
        if row["opportunities"]<=0: gaps.add("no-opportunity"); continue
        if not row["control_pass"]: gaps.add("failed-control"); continue
        if row["value"] is False and not row["complete"]: gaps.add("censored-negative"); continue
        values.add(e["value"]); families.add(r["activity"]); proof.add(e["id"])
    verdict=("CONFLICT" if len(values)>1 else "OBSERVED" if values=={True} else
             "TESTED_NEGATIVE" if values=={False} else "UNKNOWN")
    return Report(verdict,tuple(sorted(families)),tuple(sorted(gaps)),tuple(sorted(proof)))
def check(name,actual,expected,results):
    if actual!=expected: raise AssertionError((name,actual,expected))
    results.append(name)
def suite(cls):
    rs={}; ev=[]; results=[]
    def add(ident,act,facet="preserves_notes",env="desktop",value=True,tx=1,start=1,end=3,kind="observation",**opts):
        rs[ident]=receipt(act,facet,env,value,start=start,end=end,**opts)
        e=claim(ident,facet,env,value,ident,rs,tx,start,end,kind);ev.append(e)
        return e
    add("positive","A"); add("mirror","A");
    add("mobile","B",env="phone",value=False)
    add("negative","C",value=False,tx=3)
    ev.append(correction("retract-bad-interpretation","positive",4))
    ev.append(correction("retract-mirror","mirror",4))
    add("later","D",start=3,end=4,tx=5,value=True)
    add("cens","E","censored",value=False,complete=False)
    add("noopp","F","untested_no_opportunity",value=False,chances=0)
    add("failedctrl","G","invalid_control",value=False,control=False)
    add("skipped","H","design_guess",kind="hypothesis")
    add("notdevice","I","wrong_test_tier",tier="unit")
    e=add("wrongread","J","bad_read"); e["value"]=False
    e=add("mismatch","K","bad_digest"); e["digest"]="0"*64
    e=add("point","L","bad_pointer"); e["locator"]="row-does-not-exist"
    e=add("badsrc","M","missing_artifact"); e["source"]="not-in-evidence"
    # Same build timeline retroactively revisited, no overwriting older as-known answers.
    add("scopedold","N","partial_withdrawal",start=1,end=5)
    ev.append(correction("specific-build-only","scopedold",4,start=2,end=3))
    add("early","R-retired","syncs_settings")
    add("mirrored","R-retired","syncs_settings")
    d=correction("withdraw-origin","R-retired",15); d["kind"]="invalidate-acquisition";ev.append(d)
    e=add("extrapolate","R-scope","retains_locale",start=1,end=2);e["end"]=3
    s=cls(ev); q=lambda f="preserves_notes",env="desktop",b=1,t=99:assess(s,rs,f,env,b,t)
    def ck(n,a,b):check(n,a,b,results)
    ck("as known before contrary",q(t=2).verdict,"OBSERVED")
    ck("mirror no independent replication",q(t=2).families,("A",))
    ck("same scope contradictory",q(t=3).verdict,"CONFLICT")
    ck("all opposing citations retained",q(t=3).proof_ids,("mirror","negative","positive"))
    ck("retroactive correction",q(t=4).verdict,"TESTED_NEGATIVE")
    ck("new build result",q(b=3,t=5).verdict,"OBSERVED")
    ck("late knowledge not backdated",q(b=3,t=4).verdict,"UNKNOWN")
    ck("unknown next build",q(b=4).verdict,"UNKNOWN")
    ck("phone scoped unlike desktop",q(env="phone",t=2).verdict,"TESTED_NEGATIVE")
    ck("no platform wildcard",q(env="unknownOS").verdict,"UNKNOWN")
    ck("unknown facet",q(f="missing").verdict,"UNKNOWN")
    for f,gap in [("censored","censored-negative"),("untested_no_opportunity","no-opportunity"),("invalid_control","failed-control"),("design_guess","non-evidence"),("wrong_test_tier","wrong-evidence-tier"),("bad_read","mismatched-interpretation"),("bad_digest","source-drift"),("bad_pointer","missing-row"),("missing_artifact","missing-source")]:
        ck("reject "+f,(q(f).verdict,q(f).gaps),("UNKNOWN",(gap,)))
    ck("withdrawal active slice",q("partial_withdrawal",b=2,t=4).verdict,"UNKNOWN")
    ck("withdrawal left remainder retained",q("partial_withdrawal",b=1,t=4).verdict,"OBSERVED")
    ck("withdrawal right remainder retained",q("partial_withdrawal",b=3,t=4).verdict,"OBSERVED")
    ck("past view of withdrawn slice",q("partial_withdrawal",b=2,t=3).verdict,"OBSERVED")
    ck("mirrors preserved as historical evidence",q("syncs_settings",t=14).verdict,"OBSERVED")
    ck("invalid acquisition cascades to every mirror",q("syncs_settings",t=15).gaps,("invalidated-acquisition",))
    ck("cannot inherit positive from withdrawn run",q("syncs_settings",t=15).verdict,"UNKNOWN")
    ck("record cannot extrapolate source validity",q("retains_locale",b=2).verdict,"UNKNOWN")
    ck("narrow observation still usable",q("retains_locale",b=1).verdict,"OBSERVED")
    try:cls([ev[0],ev[0]])
    except (ValueError,sqlite3.IntegrityError): rejected=True
    else:rejected=False
    ck("duplicate event id rejected",rejected,True)
    # Flat proposition dictionary and source-path count: intentionally weak controls.
    bare={(e["facet"],e["env"]):e["value"] for e in ev if e.get("facet")=="preserves_notes"}
    bad={"flat_latest_value_ignores_as_known_or_build": bare[("preserves_notes","desktop")] is True and q(t=4).verdict!="OBSERVED",
       "source_paths_overstate_independence":len(q(t=2).proof_ids)>len(q(t=2).families),
       "v1_promoted_untested_subject_build":assess(s,rs,"retains_locale","desktop",2,99,False).verdict=="OBSERVED",
       "v1_promoted_invalidated_run_through_mirrors":assess(s,rs,"syncs_settings","desktop",1,15,False).verdict=="OBSERVED"}
    assert all(bad.values())
    return len(results),list(bad)
def perf():
    rs={}; events=[] 
    for i in range(12000):
        facet=f"property-{i:05}"; key=f"run-{i:05}";rs[key]=receipt(key,facet,"desktop",True)
        events.append(claim(key,facet,"desktop",True,key,rs))
    res=[]
    for cls in (Text,IndexedText,Relational,QualGraph):
        start=time.perf_counter(); s=cls(events); build=time.perf_counter()-start; times=[]
        for index in list(range(250))*3:
            t=time.perf_counter(); found=assess(s,rs,f"property-{(index*787)%12000:05}","desktop")
            times.append((time.perf_counter()-t)*1000)
            assert found.verdict=="OBSERVED"
        times.sort();res.append({"candidate":cls.__name__,"build_ms":round(build*1000,2),"p50_query_ms":round(times[len(times)//2],4),"p95_query_ms":round(times[int(len(times)*.95)],4)})
    return res
if __name__=="__main__":
    print(canonical({"cases_per_candidate":{cls.__name__:suite(cls)[0] for cls in (Text,IndexedText,Relational,QualGraph)},
        "weak_baselines_exposed":suite(Text)[1],"scale":{"observations":12000,"warm_queries_per_candidate":750,"results":perf()}}))
