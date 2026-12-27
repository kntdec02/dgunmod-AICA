"""Synthetic AICA research fixtures. No files, network or target projects accessed."""
import copy
import itertools
import json
import sqlite3
from collections import Counter

# Question: may a worker close this compatibility investigation with its existing
# PASS or FAIL on Windows, or must it investigate/recover/plan? The protocol
# explicitly requires all three fixed samples and a successful positive control.
GOLD = dict([["complete","USE"],["new session same evidence","USE"],["two result mirrors","USE"],["negative result with controls","USE"],["irrelevant docs edit","USE"],["release tag renamed, inputs identical","USE"],["result for other OS","REVIEW"],["old parser, same OS","REVIEW"],["test spec changed","REVIEW"],["observed zero eligible examples","REVIEW"],["run interrupted after first row","REVIEW"],["positive control failed","REVIEW"],["receipt purged, summary remains","REVIEW"],["middle of run output not durable","RECOVER"],["reported complete but effect receipt unavailable","RECOVER"],["no coverage assertion","REVIEW"],["complete scoped corpus, no prior work","PLAN"],["out-of-scope operating permission","REVIEW"],["evidence disagrees in same scope","REVIEW"],["same alias but other subject","REVIEW"],["same inputs, renamed report","USE"],["schema-valid wrong interpretation","REVIEW"],["untracked locale changes result","REVIEW"],["two control flags but one original sample duplicated","REVIEW"]])
BASE = dict(subject="csv.label-roundtrip", os="win", deps=["parser:2", "protocol:b"],
            cases=[["07","07","07"],["AB","AB","AB"],["Å1","Å1","Å1"]],
            control="PASS", verdict="PASS", locator=True, acquired="a1")
def fixture(name):
    r=copy.deepcopy(BASE)
    q=dict(snapshot="r4", source_commit="r4", notes="done", complete=True, write=True,
           uncertain=False, receipted=True, rows=[r], deps=["parser:2","protocol:b"])
    if name=="new session same evidence": q["session"]="B"
    elif name=="two result mirrors": q["rows"] += [copy.deepcopy(r)]
    elif name=="negative result with controls": r["verdict"]="FAIL"; r["cases"][0][2]="7"
    elif name=="irrelevant docs edit": q["snapshot"]="r5"
    elif name=="release tag renamed, inputs identical": q["snapshot"]="release-new"
    elif name=="result for other OS": r["os"]="mac"
    elif name=="old parser, same OS": r["deps"][0]="parser:1"
    elif name=="test spec changed": q["deps"][1]="protocol:c"
    elif name=="observed zero eligible examples": r["cases"]=[]
    elif name=="run interrupted after first row": r["cases"]=r["cases"][:1]
    elif name=="positive control failed": r["control"]="FAIL"
    elif name=="receipt purged, summary remains": r["locator"]=False
    elif name=="middle of run output not durable": q.update(notes="started", uncertain=True, receipted=False, rows=[])
    elif name=="reported complete but effect receipt unavailable": q.update(uncertain=True, receipted=False)
    elif name=="no coverage assertion": q.update(complete=False, notes="", rows=[])
    elif name=="complete scoped corpus, no prior work": q.update(notes="", rows=[])
    elif name=="out-of-scope operating permission": q["write"]=False
    elif name=="evidence disagrees in same scope":
        r2=copy.deepcopy(r); r2.update(acquired="a2",verdict="FAIL"); r2["cases"][0][2]="7"; q["rows"].append(r2)
    elif name=="same alias but other subject": r["subject"]="csv.postal-roundtrip"
    elif name=="same inputs, renamed report": r["path_alias"]="new/report"
    elif name=="schema-valid wrong interpretation": r["cases"][0][2]="7"
    elif name=="untracked locale changes result": q["untracked_locale"]="locale-B"
    elif name=="two control flags but one original sample duplicated": r["cases"][2]=r["cases"][1][:]
    return q

# Deliberately weak baselines are literal policies, not measured AI agents.
def notes(q):
    return {"done":"USE","started":"RECOVER","":"PLAN"}[q["notes"]]
def metadata(q):
    if q["uncertain"] and not q["receipted"]: return "RECOVER"
    if not q["write"] or not q["complete"]: return "REVIEW"
    if not q["rows"]: return "PLAN"
    if q["snapshot"]!=q["source_commit"]: return "REVIEW"
    if all(r["locator"] and r["subject"]==BASE["subject"] and r["os"]=="win"
           and r["verdict"] in ("PASS","FAIL") for r in q["rows"]): return "USE"
    return "REVIEW"
def scoped(q):
    if not q["write"]: return "REVIEW"
    if q["uncertain"] and not q["receipted"]: return "RECOVER"
    if not q["complete"]: return "REVIEW"
    if not q["rows"]: return "PLAN"
    valid=set()
    for r in q["rows"]:
        if not (r["locator"] and r["subject"]==BASE["subject"] and r["os"]=="win"
                and r["deps"]==q["deps"] and r["control"]=="PASS"): continue
        spec={"07":"07","AB":"AB","Å1":"Å1"}
        if len(r["cases"])!=len(spec) or {item:expected for item,expected,_ in r["cases"]}!=spec: continue
        recomputed="PASS" if all(expected==actual for _,expected,actual in r["cases"]) else "FAIL"
        if recomputed!=r["verdict"]: return "REVIEW"
        valid.add(recomputed)
    return "USE" if len(valid)==1 else "REVIEW"
def decision_run():
    out={}
    for method in (notes,metadata,scoped):
        guesses={s:method(fixture(s)) for s in GOLD}
        out[method.__name__]={"n":len(GOLD),"correct":sum(guesses[s]==GOLD[s] for s in GOLD),
            "unsupported_USE":sum(guesses[s]=="USE" and GOLD[s]!="USE" for s in GOLD),
            "valid_USE_blocked":sum(guesses[s]!="USE" and GOLD[s]=="USE" for s in GOLD),
            "mismatch":[s for s in GOLD if guesses[s]!=GOLD[s]]}
    return out

# Three active steps per client: preparation read P, publish effect W, completion
# note A. Simulate all possible two-client schedules preserving each client's
# local order. After each prefix 0..6 kill both workers, keeping committed
# database contents, then resume with a third client. Counts describe cases,
# not probabilities; restarts here are worker resets, not physical power failures.
def schedules():
    for x in itertools.combinations(range(6),3):
        count=[0,0]; trace=[]
        for i in range(6):
            w=0 if i in x else 1; trace.append((w,"PWA"[count[w]])); count[w]+=1
        yield tuple(trace)
def trial(mode,trace):
    con=sqlite3.connect(":memory:"); con.executescript("""
        CREATE TABLE state(key TEXT PRIMARY KEY, flag TEXT NOT NULL);
        CREATE TABLE effects(receipt TEXT, payload TEXT);
    """)
    cache={}; started=0
    def step(w,action):
        nonlocal started
        key="roundtrip-v2-win"; payload="result:F"; flag=con.execute("SELECT flag FROM state WHERE key=?",(key,)).fetchone()
        if action=="P":
            if mode=="intent":
                run=con.execute("INSERT OR IGNORE INTO state VALUES(?,?)",(key,"started")).rowcount==1
            else: run=flag != ("done",)
            cache[w]=run; started += int(run); con.commit()
        elif cache.get(w,False):
            if action=="W":
                if mode=="transaction":
                    with con:
                        if con.execute("INSERT OR IGNORE INTO state VALUES(?,?)",(key,"done")).rowcount:
                            con.execute("INSERT INTO effects VALUES(?,?)",(key,payload))
                else:
                    with con: con.execute("INSERT INTO effects VALUES(?,?)",(key,payload))
            elif mode!="transaction":
                with con: con.execute("INSERT OR REPLACE INTO state VALUES(?,?)",(key,"done"))
    for w,a in trace: step(w,a)
    cache.clear()
    for a in "PWA": step(2,a)
    effects=con.execute("SELECT count(*) FROM effects WHERE receipt=? AND payload=?",
                        ("roundtrip-v2-win","result:F")).fetchone()[0]
    done=bool(con.execute("SELECT 1 FROM state WHERE flag='done'").fetchone())
    con.close()
    return effects,done,started
def replay_run():
    # Dedupe equal prefixes: e.g. the empty prefix occurs 20 times but is one scenario.
    prefixes=sorted({trace[:i] for trace in schedules() for i in range(7)},key=lambda t:(len(t),t))
    result={}
    for mode in ("postnote","intent","transaction"):
        agg=Counter()
        for t in prefixes:
            n,done,started=trial(mode,t)
            agg.update({"prefixes":1,"expected_end_state":int(done and n==1),
                        "duplicate_effect":int(n>1),"missing_effect":int(n==0),
                        "has_effect_without_done":int(n>=1 and not done),
                        "repeat_computation_started":int(started>1)})
        result[mode]=dict(agg)
    return result
if __name__=="__main__":
    print(json.dumps({"decisions":decision_run(),"replay":replay_run()},indent=2,sort_keys=True))
