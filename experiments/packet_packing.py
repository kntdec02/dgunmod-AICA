"""Toy packing ablation, with the correct topic already known. No target data."""
import itertools
import json
import re
import sqlite3

# topic, original observation, limitation, extra control/dependency, fault
CASES = [
 ("csv quote","quoted commas parse","RFC-style input only","",""),
 ("thumbnail orientation","portrait corrected","only JPEG was measured","PNG paths in the same file are not evaluated",""),
 ("calendar export","UTC conversion was stable","for timestamps with offsets","",""),
 ("render grid","right border was clipped","only fractional scaling","native-resolution control preserved the border",""),
 ("printer cancel","cancelled page not emitted","after the worker acknowledges","",""),
 ("report retry","counts replay correctly on version 4","under the tested journal mode","version 3 replay double-counted",""),
 ("row label","label order preserved","only after a reload","","missing"),
 ("locale swap","dialog switched language","only after the next open","","stale"),
 ("cache rebuild","previous snapshot can be reused","provided its schema revision is unchanged","renamed upstream inputs require a refresh","undeclared"),
]


def run():
    con = sqlite3.connect(":memory:")
    con.execute("CREATE VIRTUAL TABLE cards USING fts5(id UNINDEXED, plain)")
    con.execute("CREATE VIRTUAL TABLE labeled USING fts5(id UNINDEXED, plain)")
    cases = []
    eligible = set()
    for idx, (topic, obs, limit, extra, fault) in enumerate(CASES,1):
        pre = str(idx) + "-"
        src = {"a":obs,"b":limit,"m0":f"{topic} reference: {topic}. {obs}",
               "m1":f"{topic} update: {topic}. {obs}"}
        if extra: src["c"]=extra
        gold={pre+x for x in ("a","b","c") if x in src}
        declared=gold-{pre+"c"} if fault=="undeclared" else set(gold)
        for k,v in src.items():
            if k=="b" and fault=="missing": continue
            if k=="b" and fault=="stale": continue  # absent from the *eligible* candidates
            rid=pre+k
            con.execute("INSERT INTO cards VALUES (?,?)",(rid,v))
            con.execute("INSERT INTO labeled VALUES (?,?)",(rid,topic+" "+v))
            eligible.add(rid)
        orderable=sorted(declared|{pre+"m0",pre+"m1"})
        cases.append((topic,fault,gold,declared,orderable))
    out={}
    for budget in (2,3,4):
        ordinary=[]
        adverse=[]
        for topic,fault,gold,declared,orderable in cases:
            query=" OR ".join(re.findall(r"[a-z0-9]+",topic.lower()))
            hits={}
            for table in ("cards","labeled"):
                found=con.execute(f"SELECT id FROM {table} WHERE {table} MATCH ? ORDER BY bm25({table}),id LIMIT ?",
                                  (query,budget)).fetchall()
                hits[table]=int(gold<={r[0] for r in found})
            free,typed,claim_complete,n=0,0,0,0
            for perm in itertools.permutations(orderable):
                free+=gold<={i for i in [p for p in perm if p in eligible][:budget]}
                packet={i for i in sorted(declared) if i in eligible}
                packet=set(sorted(packet)[:budget])
                typed+=gold<=packet
                claim_complete+=declared<=packet
                n+=1
            score=dict(topic=topic,fts_original=hits["cards"],fts_headings=hits["labeled"],
                       arbitrary=[free,n],typed=[typed,n],declared_complete=[claim_complete,n])
            (adverse if fault else ordinary).append(score)
        out[str(budget)]=dict(complete_topics=len(ordinary),
            fts_original_complete=sum(x["fts_original"] for x in ordinary),
            fts_headings_complete=sum(x["fts_headings"] for x in ordinary),
            arbitrary_complete_topic_macro=round(sum(x["arbitrary"][0]/x["arbitrary"][1] for x in ordinary)/len(ordinary),4),
            typed_complete_topic_macro=round(sum(x["typed"][0]/x["typed"][1] for x in ordinary)/len(ordinary),4),
            permutations=sum(x["arbitrary"][1] for x in ordinary),adverse=adverse)
    con.close()
    assert out["3"]["typed_complete_topic_macro"] == 1 and out["3"]["arbitrary_complete_topic_macro"] == 0.3
    omitted=out["3"]["adverse"][-1]
    assert omitted["declared_complete"] == [24,24] and omitted["typed"] == [0,24]
    return out


if __name__=="__main__":
    print(json.dumps(run(),indent=2))
