#!/usr/bin/env python3
"""AICA laboratory. Local inputs only; explicit browse materialization writes generated pages."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

from experiments.retrieval.retrieve import Index
from judgment import review
from navigation import make_pages
from scope_query import bindings, declared, scoped

HERE = Path(__file__).resolve().parent
ID = re.compile(r"[A-Z][A-Z0-9-]{1,47}\Z")
KIND = {"observation", "experiment", "decision", "procedure", "hypothesis", "question", "handoff"}
STATUS = {"supported", "open", "contested", "superseded", "refuted", "planned"}
REL = {"requires", "conflicts", "supersedes", "related"}
METHODS = ("exact", "bm25", "fields", "hybrid", "graph", "closure")
QRELS_FORMAT = "aica-qrels/1"
CAP = 50000  # explicit research-interchange limit, not a product capacity claim


class Invalid(ValueError):
    pass


def insist(ok, why):
    if not ok:
        raise Invalid(why)


def nonblank(v):
    return isinstance(v, str) and bool(v.strip())


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def object_no_duplicates(pairs):
    d = {}
    for k, v in pairs:
        insist(k not in d, "duplicate JSON key: " + k)
        d[k] = v
    return d


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=object_no_duplicates)


def inside(root, rel):
    insist(nonblank(rel) and not Path(rel).is_absolute() and ".." not in Path(rel).parts,
           "expected dataset-relative path: " + str(rel))
    path = (root / rel).resolve()
    insist(path.is_relative_to(root), "source escapes dataset: " + rel)
    return path


def strings(xs):
    return isinstance(xs, list) and all(nonblank(x) for x in xs) and len(xs) == len(set(xs))


def acyclic(ids, edges, label):
    pending = set(ids)
    degree = {i: len(edges[i]) for i in pending}
    dependents = {i: [] for i in pending}
    for i, targets in edges.items():
        for t in targets:
            dependents[t].append(i)
    ready = [i for i in pending if degree[i] == 0]
    while ready:
        i = ready.pop()
        pending.remove(i)
        for d in dependents[i]:
            degree[d] -= 1
            if degree[d] == 0:
                ready.append(d)
    insist(not pending, label + " cycle")


class Corpus:
    def __init__(self, dataset):
        root = self.root = Path(dataset).resolve()
        manifest = load_json(inside(root, "manifest.json"))
        insist(isinstance(manifest, dict) and manifest.get("format") == "aica-lab/0", "unknown format")
        raw_rows = load_json(inside(root, manifest.get("records")))
        insist(isinstance(raw_rows, list) and 0 < len(raw_rows) <= CAP, "invalid or excessive corpus")
        self.rows = {}
        for row in raw_rows:
            insist(isinstance(row, dict), "record is not an object")
            for k in ("id", "topic", "title", "statement", "kind", "status", "scope", "limit"):
                insist(nonblank(row.get(k)), "missing or blank field " + k)
            i = row["id"]
            insist(ID.fullmatch(i) and i not in self.rows, "invalid or duplicate record ID: " + i)
            insist(row["kind"] in KIND and row["status"] in STATUS, "invalid kind/status " + i)
            insist(strings(row.get("terms")), "invalid terms " + i)
            rels = row.get("relations")
            insist(isinstance(rels, dict) and set(rels) <= REL and all(strings(v) for v in rels.values()),
                   "invalid relations " + i)
            declared(row.get("scope_tags", {}))
            self.rows[i] = row
        self.refs = {}
        self.passages = {}
        sources = manifest.get("sources")
        insist(isinstance(sources, dict) and bool(sources), "missing source manifest")
        for name, expected in sources.items():
            p = inside(root, name)
            raw = p.read_bytes()
            insist(digest(raw) == expected, "source fingerprint changed: " + name)
            self.refs[name] = raw.decode("utf-8").splitlines()
        for i, row in self.rows.items():
            e = row.get("evidence")
            insist(isinstance(e, dict) and nonblank(e.get("family")), "missing acquisition family " + i)
            path = e.get("path")
            insist(isinstance(path,str) and path in self.refs, "unregistered source " + i)
            start, end = e.get("first"), e.get("last")
            insist(type(start) is int and type(end) is int and 1 <= start <= end <= len(self.refs[path]),
                   "invalid evidence lines " + i)
            passage = "\n".join(self.refs[path][start - 1:end])
            insist(passage.strip() and e.get("span_sha256") == digest(passage.encode()),
                   "span fingerprint mismatch " + i)
            self.passages[i] = passage
            for typ, targets in row["relations"].items():
                for t in targets:
                    insist(t != i and t in self.rows, "self or missing " + typ + " target: " + str(t))
                    if typ == "conflicts":
                        insist(i in self.rows[t]["relations"].get("conflicts", []), "asymmetric conflict " + i)
                    elif typ == "supersedes":
                        insist(self.rows[t]["status"] in {"superseded", "refuted"}, "old record not retired " + t)
        for rel in ("requires", "supersedes"):
            acyclic(self.rows, {i:r["relations"].get(rel, []) for i,r in self.rows.items()}, rel)
        self.successors = {i: [] for i in self.rows}
        for i,row in self.rows.items():
            for old in row["relations"].get("supersedes", []):
                self.successors[old].append(i)
        # Fingerprint of effective inputs, insensitive to the order of records.
        version = [manifest["format"], sorted(sources.items()), [self.rows[i] for i in sorted(self.rows)]]
        self.version = digest(json.dumps(version, sort_keys=True, ensure_ascii=False).encode())
        self.index = Index([dict(id=i, title=r["title"], source=r["evidence"]["path"],
                                 locator=self.locator(i), text=r["statement"], scope=r["scope"],
                                 terms=r["terms"], family=r["evidence"]["family"], limit=r["limit"],
                                 passage=self.passages[i], required_links=self.required(i),
                                 links=sorted({t for ts in r["relations"].values() for t in ts}))
                            for i,r in self.rows.items()], distinct="span")
        self.exact_routes = {}
        for i,r in sorted(self.rows.items()):
            for key in (r["evidence"]["family"],r["evidence"]["path"],self.locator(i)):
                self.exact_routes.setdefault(key.casefold(),set()).add(i)

    def locator(self, i):
        e = self.rows[i]["evidence"]
        return "%s#L%d-L%d" % (e["path"],e["first"],e["last"])

    def browse(self):
        lines = ["# Example knowledge directory", "",
                 "Generated from the fictional fixture. Records are not universal claims.", "",
                 "Dataset fingerprint: `" + self.version + "`", ""]
        for topic in sorted({r["topic"] for r in self.rows.values()}):
            lines += ["## " + topic, ""]
            for i,r in sorted(self.rows.items()):
                if r["topic"] == topic:
                    loc = self.locator(i)
                    lines.append("- **%s** · %s · %s: %s • [original passage](%s)" % (
                        i,r["kind"],r["status"],r["title"],loc))
            lines.append("")
        return "\n".join(lines) + "\n"

    def required(self, i):
        """Declared context guards, not an inference of everything a reader will need."""
        r = self.rows[i]["relations"]
        guard = set(r.get("requires", [])) | set(r.get("conflicts", []))
        # An archived assertion is not silently projected as current; include successor where declared.
        if self.rows[i]["status"] in {"refuted","superseded"}:
            guard.update(self.successors[i])
        return sorted(guard)

    def packet(self, i):
        r = self.rows[i]
        return {"id": i, "kind":r["kind"], "status":r["status"], "statement":r["statement"],
                "scope":r["scope"], "limitation":r["limit"], "requires_context":self.required(i),
                "source":self.locator(i), "family":r["evidence"]["family"], "passage":self.passages[i]}

    def search(self, query, method="closure", top=3, budget=3600):
        insist(nonblank(query), "query must not be empty")
        insist(type(top) is int and 1 <= top <= 50 and type(budget) is int and 32 <= budget <= 200000,
               "invalid packet bounds")
        insist(method in METHODS, "unknown method")
        q = query.strip()
        # Stable ID or explicit family/source/locator route bypasses fuzzy ranking.
        direct = [q.upper()] if q.upper() in self.rows else sorted(self.exact_routes.get(q.casefold(),()))
        if direct:
            hits = direct
        elif method == "exact":
            hits = [i for i,r in sorted(self.rows.items()) if any(q.casefold() in v.casefold() for v in
                    [i,r["title"],r["statement"],r["topic"],r["scope"],r["limit"],r["evidence"]["family"],
                     self.locator(i),self.passages[i],*r["terms"]])]
        else:
            selected = "fields" if method == "closure" else method
            hits = [h["id"] for h in self.index.compare(q, k=top)[selected]]
        order = hits
        if method == "closure":
            # Traverse declared guards in canonical order before unrelated leads.
            order, seen = [], set()
            groups = [list(direct)] if direct else [[seed] for seed in hits]
            for frontier in groups:
                pos = 0
                while pos < len(frontier) and len(order) < top:
                    i = frontier[pos]
                    pos += 1
                    if i in seen:
                        continue
                    seen.add(i)
                    order.append(i)
                    frontier.extend(t for t in self.required(i) if t not in seen)
        packets = []
        deferred = []
        used = 0
        for i in order:
            if len(packets) >= top:
                break
            item = self.packet(i)
            # Cost is precisely the UTF-8 length of each compact packet JSON, not model tokens.
            cost = len(json.dumps(item, ensure_ascii=False, separators=(",",":")).encode())
            if used + cost > budget:
                deferred.append(i)
                continue
            used += cost
            packets.append(item)
        ids = {p["id"] for p in packets}
        missing_seeds = sorted(set(direct) - ids)
        missing = sorted({t for i in ids for t in self.required(i)} - ids)
        result = "insufficient" if not packets else "partial" if missing_seeds or missing else "candidates"
        return {"dataset":self.version, "method":method, "result":result,
                "missing_exact_seeds":missing_seeds,
                "packet_bytes":used, "byte_budget":budget, "packets":packets,
                "budget_skipped":deferred, "missing_declared_context":missing,
                "warning":"Candidate passages, not an answer, permission, or claim of corpus completeness."}


def freeze_qrels(corpus, cases):
    """Bind explicit labels to a dataset; retain the resulting digest in the run receipt."""
    return {"format":QRELS_FORMAT, "dataset":corpus.version, "cases":cases,
            "cases_sha256":digest(json.dumps(cases,ensure_ascii=False,sort_keys=True,
                                             separators=(",",":")).encode())}


def bench(corpus, qrels, top, budget):
    insist(isinstance(qrels,dict) and qrels.get("format")==QRELS_FORMAT,
           "expected a bound aica-qrels/1 suite, not a legacy list")
    cases=qrels.get("cases")
    insist(isinstance(cases,list) and cases, "invalid benchmark cases")
    bound=freeze_qrels(corpus,cases)
    insist(qrels.get("dataset")==corpus.version,"qrels corpus fingerprint mismatch")
    insist(qrels.get("cases_sha256")==bound["cases_sha256"],"qrels case fingerprint mismatch")
    names=set()
    for c in cases:
        insist(isinstance(c,dict) and nonblank(c.get("id")) and c["id"] not in names and
               nonblank(c.get("query")) and strings(c.get("need")) and
               type(c.get("answerable")) is bool and (not c["answerable"] or bool(c["need"])) and
               all(i in corpus.rows for i in c["need"]), "invalid benchmark case or gold ID")
        names.add(c["id"])
    n=sum(c["answerable"] for c in cases)
    n_boundary=sum(not c["answerable"] and bool(c["need"]) for c in cases)
    n_no_support=sum(not c["answerable"] and not c["need"] for c in cases)
    metrics={}
    for method in METHODS:
        hit=complete=no_hit=total_bytes=matched=known_returns=0
        missing_answers=missing_boundaries=complete_boundaries=0
        for c in cases:
            need=set(c["need"])
            result=corpus.search(c["query"],method,top,budget)
            actual={p["id"] for p in result["packets"]}
            total_bytes+=result["packet_bytes"]
            if not need:
                no_hit+=not actual
                continue
            known_returns+=len(actual)
            matched+=len(need & actual)
            if c["answerable"]:
                hit+=bool(actual & need)
                complete+=bool(need <= actual)
                missing_answers+=len(need-actual)
            else:
                complete_boundaries+=bool(need <= actual)
                missing_boundaries+=len(need-actual)
        metrics[method]=dict(any_needed=[hit,n],all_needed=[complete,n],
              critical_omissions=missing_answers,complete_unknown_boundary=[complete_boundaries,n_boundary],
              missing_unknown_boundary_items=missing_boundaries,
              precision_on_labeled=[matched,known_returns],empty_on_no_support=[no_hit,n_no_support],
              mean_packet_bytes=round(total_bytes/len(cases),1))
    return {"dataset":corpus.version,"qrels_format":QRELS_FORMAT,
            "qrels_sha256":bound["cases_sha256"],
            "label":"retrieved record IDs, not generated-answer accuracy",
            "top":top,"byte_budget":budget,"cases":len(cases),"methods":metrics}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--dataset",type=Path,default=HERE/"examples"/"logbook")
    subs = p.add_subparsers(dest="action",required=True)
    subs.add_parser("validate")
    b = subs.add_parser("browse")
    b.add_argument("--check",action="store_true",help="fail on a stale BROWSE.md")
    n = subs.add_parser("browse-pages",help="bounded static topic directory")
    n.add_argument("--bytes",type=int,default=2200)
    n.add_argument("--directory",default="BROWSE_PAGES")
    modes=n.add_mutually_exclusive_group()
    modes.add_argument("--write",action="store_true",help="materialize into a new empty directory")
    modes.add_argument("--check",action="store_true",help="check every previously materialized page")
    q = subs.add_parser("query")
    q.add_argument("query")
    q.add_argument("--method",choices=METHODS,default="closure")
    q.add_argument("--top",type=int,default=3)
    q.add_argument("--bytes",type=int,default=3600)
    q.add_argument("--scope",action="append",default=[],metavar="DIMENSION=VALUE")
    q.add_argument("--scope-review",choices=("match","unknown","out_of_scope"),default="match")
    b = subs.add_parser("bench")
    b.add_argument("--cases",type=Path,default=HERE/"eval"/"public-cases-v2.json")
    b.add_argument("--top",type=int,default=3)
    b.add_argument("--bytes",type=int,default=3600)
    r = subs.add_parser("review", help="check a proposed removal against a declared inventory, read-only")
    r.add_argument("inventory", type=Path)
    r.add_argument("case")
    r.add_argument("--remove", nargs="+", required=True)
    a = p.parse_args(argv)
    try:
        if a.action == "review":
            result = review(load_json(a.inventory)[a.case], a.remove)
            print(json.dumps(result, indent=2, ensure_ascii=False))
            return 0
        ds = Corpus(a.dataset)
        if a.action=="validate":
            result = {"dataset":ds.version,"records":len(ds.rows),"sources":len(ds.refs),"structurally_valid":True}
        elif a.action=="browse":
            if a.check:
                insist(inside(ds.root,"BROWSE.md").read_text(encoding="utf-8")==ds.browse(), "BROWSE.md is stale")
                result={"browse_matches":True}
            else:
                print(ds.browse(),end="")
                return 0
        elif a.action=="browse-pages":
            pages=make_pages(ds,a.bytes)
            insist(re.fullmatch(r"[A-Za-z0-9_-]+",a.directory),"page directory must be a direct child name")
            target=ds.root/a.directory
            insist(not target.is_symlink(),"page directory may not be a symlink")
            if a.write:
                insist(not target.exists() or target.is_dir() and not any(target.iterdir()),"page destination must be a new empty directory")
                target.mkdir(exist_ok=True)
                for name,page in pages.items():
                    with (target/name).open("x",encoding="utf-8",newline="\n") as handle:handle.write(page)
                result={"pages":len(pages),"root":a.directory+"/INDEX.md","max_bytes":max(len(t.encode()) for t in pages.values())}
            elif a.check:
                insist(target.is_dir() and set(p.name for p in target.iterdir())==set(pages),"missing, extra or stale generated page paths")
                insist(all((target/n).is_file() and not (target/n).is_symlink() and (target/n).read_bytes()==t.encode() for n,t in pages.items()),"generated page drift")
                result={"browse_pages_match":True,"pages":len(pages),"max_bytes":max(len(t.encode()) for t in pages.values())}
            else:
                print(pages["INDEX.md"],end="")
                return 0
        elif a.action=="query":
            if a.scope:
                insist(a.method=="closure","explicit scope currently uses the field-aware closure candidate")
                result=scoped(ds,a.query,bindings(a.scope),a.top,a.bytes,a.scope_review)
            else:
                insist(a.scope_review=="match","scope-review requires explicit --scope")
                result=ds.search(a.query,a.method,a.top,a.bytes)
        else:
            result=bench(ds,load_json(a.cases),a.top,a.bytes)
        print(json.dumps(result,indent=2,ensure_ascii=False))
        return 0
    except (OSError,ValueError,TypeError,KeyError,UnicodeError,RecursionError) as e:
        print("AICA:",str(e),file=sys.stderr)
        return 2


if __name__=="__main__":
    raise SystemExit(main())
