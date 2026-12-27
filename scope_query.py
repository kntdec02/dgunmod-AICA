"""Explicit scoped candidate selection. No authority from inferred prose."""
import json,re

DIM=re.compile(r"[a-z][a-z0-9_-]{0,63}\Z")
STATES=("match","unknown","out_of_scope")


def declared(tags):
    if not isinstance(tags,dict):
        raise ValueError("scope_tags must be an object")
    for key,tag in tags.items():
        if not isinstance(key,str) or not DIM.fullmatch(key) or not isinstance(tag,dict) or not tag or set(tag)-{"include","exclude"}:
            raise ValueError("invalid declared scope dimension")
        for values in tag.values():
            if (not isinstance(values,list) or not values or
                not all(isinstance(v,str) and v and v==v.strip() for v in values) or
                len({v.casefold() for v in values})!=len(values)):
                raise ValueError("scope values must be distinct nonblank strings")
        if {v.casefold() for v in tag.get("include",[])} & {v.casefold() for v in tag.get("exclude",[])}:
            raise ValueError("contradictory include/exclude scope")
    return tags


def bindings(args):
    result={}
    for raw in args:
        key,sep,val=raw.partition("=")
        if not sep or not DIM.fullmatch(key) or not val or val!=val.strip() or key in result:
            raise ValueError("scope expects distinct dimension=value bindings")
        result[key]=val
    if not result:
        raise ValueError("explicit scope required")
    return result


def classify(row, wanted):
    tags=row.get("scope_tags",{})
    details={}
    for key,requested in sorted(wanted.items()):
        tag=tags.get(key,{})
        matching={v.casefold() for v in tag.get("include",[])}
        excluding={v.casefold() for v in tag.get("exclude",[])}
        val=requested.casefold()
        if val in excluding:
            mode="explicit_exclusion"
        elif matching and val not in matching:
            mode="different_declared_scope"
        elif val in matching:
            mode="match"
        else:
            mode="unknown"
        details[key]=mode
    vals=set(details.values())
    state="out_of_scope" if vals&{"explicit_exclusion","different_declared_scope"} else "unknown" if "unknown" in vals else "match"
    return state,details


def tally(ids,states):
    c={s:0 for s in STATES}
    for i in ids:c[states[i][0]]+=1
    return c


def scoped(c,query,wanted,top=3,budget=3600,review="match"):
    if not isinstance(query,str) or not query.strip():raise ValueError("query must not be empty")
    if type(top) is not int or not 1<=top<=50 or type(budget) is not int or not 32<=budget<=200000:raise ValueError("invalid packet bounds")
    wanted=bindings([f"{k}={v}" for k,v in wanted.items()])
    if review not in STATES:raise ValueError("invalid scope view")
    classified={i:classify(row,wanted) for i,row in c.rows.items()}
    q=query.strip(); direct=[q.upper()] if q.upper() in c.rows else sorted(c.exact_routes.get(q.casefold(),()))
    raw=direct or [i for i,_ in c.index.bm(q,"fields")]
    priorities=[review]+[s for s in STATES if s!=review]
    # All positive lexical hits are ranked before the top cap. Scope values alone
    # do not manufacture relevance where the text rank has no candidate.
    seeds=direct or sorted(raw,key=lambda i:priorities.index(classified[i][0]))
    order=[];seen=set();guard_ids=set()
    groups=[list(direct)] if direct else [[seed] for seed in seeds]
    for frontier in groups:
        pos=0
        while pos<len(frontier):
            i=frontier[pos];pos+=1
            if i in seen:continue
            seen.add(i);order.append(i)
            guards=c.required(i);guard_ids.update(guards)
            frontier.extend(t for t in guards if t not in seen)
        if len(order)>=top:break
    packets=[];deferred=[];used=0
    for i in order:
        if len(packets)>=top:break
        state,dimensions=classified[i]
        item=c.packet(i)
        item.update(scope_state=state,scope_dimensions=dimensions,
                    scope_tags=c.rows[i].get("scope_tags",{}),
                    scope_use="review only; not evidence for requested scope" if state!="match" else "declared match; prove original scope and support",
                    context_role="guard" if i in guard_ids else "seed")
        cost=len(json.dumps(item,ensure_ascii=False,separators=(",",":")).encode())
        if used+cost>budget:deferred.append(i);continue
        used+=cost;packets.append(item)
    ids={p["id"] for p in packets}
    missing=sorted({t for i in ids for t in c.required(i)}-ids)
    missing_seeds=sorted(set(direct)-ids)
    return dict(dataset=c.version,method="field-aware with explicit scope + declared closure",
                result="insufficient" if not packets else "partial" if missing or missing_seeds else "candidates",
                requested_scope=wanted,review_first=review,
                corpus_scope=tally(c.rows,classified),candidate_scope=tally(raw,classified),
                returned_scope=tally(ids,classified),
                candidate_scope_not_returned=tally(set(raw)-ids,classified),
                scope_result="declared_match_returned" if any(p["scope_state"]=="match" for p in packets) else "no_declared_match_returned",
                missing_exact_seeds=missing_seeds,missing_declared_context=missing,budget_skipped=deferred,
                packet_bytes=used,byte_budget=budget,packets=packets,
                fallback="Run this same query with --scope-review unknown or out_of_scope to inspect those candidates first; use unscoped query, exact ID/family or original-source search to inspect remaining evidence.",
                warning="Explicit scope is a curator declaration, not inferred from prose. Unknown scope is not excluded; out-of-scope is not a negative observation. Review each original passage. No retrieval result certifies a claim, corpus completeness, or permission.")
