"""Synthetic challenge follow-up. Run with workflow_governance.py in this directory."""
import json
from copy import deepcopy
from workflow_governance import fixture, scoped
GOLD=dict([["undeclared locale with independently observed setting","REVIEW"],["unobserved environment profile","REVIEW"],["different declared platform, equivalent local source code","REVIEW"],["old and new receipts in one set, earlier version disagrees","USE"],["valid direct result and in-scope opposite report with unavailable raw result","REVIEW"],["in-scope doubt vs plainly speculative rumor","USE"],["negative result only and rumor in unrelated scope","USE"],["unrelated input changed in result tree","USE"],["new template is unregistered relevant runtime dependency","REVIEW"],["capture tool silently misreports actual locale","REVIEW"]])
def setup(name):
    q=fixture("complete")
    q.update(environment={"locale":"en-US","runtime":"stdlib-v4"})
    r=q["rows"][0]; r.update(environment=q["environment"].copy(), kind="observed")
    if name=="undeclared locale with independently observed setting":
        q["environment"]["locale"]="pl-PL"
    elif name=="unobserved environment profile": q.pop("environment")
    elif name=="different declared platform, equivalent local source code": r["os"]="mac"
    elif name=="old and new receipts in one set, earlier version disagrees":
        r2=deepcopy(r); r2.update(deps=["parser:1","protocol:b"],verdict="FAIL",acquired="a2"); r2["cases"][0][2]="7"; q["rows"].append(r2)
    elif name=="valid direct result and in-scope opposite report with unavailable raw result":
        r2=deepcopy(r); r2.update(locator=False,verdict="FAIL",acquired="a2"); q["rows"].append(r2)
    elif name=="in-scope doubt vs plainly speculative rumor":
        r2=deepcopy(r); r2.update(locator=False,verdict="FAIL",acquired=None,kind="hypothesis"); q["rows"].append(r2)
    elif name=="negative result only and rumor in unrelated scope":
        r["verdict"]="FAIL"; r["cases"][0][2]="7"
        r2=deepcopy(r); r2.update(locator=False,verdict="PASS",acquired=None,kind="hypothesis",os="mac"); q["rows"].append(r2)
    elif name=="unrelated input changed in result tree": q["snapshot"]="r5"
    elif name=="new template is unregistered relevant runtime dependency": q["unregistered_runtime_template"]="alternative"
    elif name=="capture tool silently misreports actual locale": q["actual_locale_for_test_oracle"]="pl-PL"
    return q
def guarded(q):
    if not q.get("environment"): return "REVIEW"
    domain=[r for r in q["rows"] if r["subject"]=="csv.label-roundtrip" and r["os"]=="win" and r["deps"]==q["deps"]
            and r["kind"]=="observed" and r["environment"]==q["environment"]]
    if not domain: return "REVIEW"
    if len({r["verdict"] for r in domain if r.get("acquired")})>1: return "REVIEW"
    return scoped(dict(q,rows=domain))
def run():
    out={}
    for f in (scoped,guarded):
        errs={k:[f(setup(k)),v] for k,v in GOLD.items() if f(setup(k))!=v}
        out[f.__name__]={"correct":len(GOLD)-len(errs),"n":len(GOLD),"mismatches":errs}
    return out
if __name__=="__main__": print(json.dumps(run(),indent=2,sort_keys=True))
