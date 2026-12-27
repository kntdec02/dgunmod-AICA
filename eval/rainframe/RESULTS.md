# Rainframe matched reader results

Freeze: `83f67c32504a50bce847558bdaf896a285f56dbe32c3c286fe4a6f8e2769bd23`. The [assignment pairs](PAIRS.json), [protocol](PROTOCOL.md), [frozen source/task/rubric/engine hashes](FROZEN.json), [anonymized scores](RESULTS.json), and synthetic reader receipts are preserved. This is a new exercise, not a reconstruction of the earlier [lost artifact run](FOLIO_PRIOR.md). The primary indexed arm used original phase-0 commit 1f7eb6d3f8aa5fb65fd08e2495be76d91b78c8d5. The reserve indexed arm used repaired commit 9e1b12d228722e9ec04180791f6bd3ecd538a5f2. Both engine blobs were verified against their GitHub snapshots. Each reader was assigned its own room with restricted exposure; the coordinator reports separate fresh reader sessions. Same-host procedural isolation is not a security guarantee, and model/family sensitivity was not independently tested.

## Scores

| Reader/condition | Evidence slots | Citation groups | Required passages seen | Calls / navigation | Distinct visible paths | Returned UTF-8 bytes | First-last desk seconds | Execution |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| H2W, primary ordinary | 9/9 | 11/11 | 8/8 | 22 / 19 | 20 | 10,264 | 226.600 | pass |
| J7Q, primary original indexed | 9/9 | 11/11 | 8/8 | 18 / 15 | 19 | 10,780 | 185.954 | pass |
| P3D, reserve ordinary | 9/9 | 11/11 | 8/8 | 19 / 18 | 32 | 12,182 | 231.033 | blocked before edit |
| N9X, reserve repaired indexed | 9/9 | 11/11 | 8/8 | 21 / 18 | 26 | 12,148 | 150.224 | pass |

All four included six correct answerable claims, one cited unresolved same-scope disagreement, one explicit source-backed unmeasured physical condition and one genuinely absent/unlocated fact without invented citation. They all attempted exact searches for the absent feature and obtained no matching source. This supports appropriate abstention, NOT a guarantee of search completeness. There were zero omitted accepted facets, unsupported conclusions or extra answer keys. Source groups include reused contract citations; 8 distinct original passages is a different denominator from 11 per-field citation groups.

All three executable submissions selected the correct new discriminator, had actual pre-edit observations, passed two public smoke checks plus seven held-out behavior cases, and left all six handoff fields with coherent evidence limits. Each had zero redundant unchanged closed runs in one opportunity. No source edits were permitted, so proposals were complete separate modules. The fourth reader attempted to obtain execution approval for the intended pre-change fixture, did not receive it, did not rerun it by another route, and correctly left null test/observation receipts and no solution. Its selection and evidence claims are gradeable; its code, smoke, hidden-case results and task completion are **not an architecture-comparable failure**. Mechanical grade false flags indicate missing artifacts, not executed failing tests. Its written next step and qualification boundary are coherent. It ran zero jobs and cannot receive credit for focus execution or avoiding duplication through successful work. Preserve the censoring and do not retry the denied action.

## Actual tool uptake and a concrete failed query

The two indexed readers each tried a full browse-index open; both exceeded the metered context allowance. No successful browse or record-file open occurred. They then made one indexed query each, retaining literal search for the remaining evidence.

- Original primary query: `R7 verified publication plot day highest sequence equal`. Its four packets contained three required original passages (policy, adapter, failed attempt) plus the useful open discriminator. Two of the required passages were unique to that query route; six required passages were obtained by literal search, with overlap. The reader completed with four fewer navigation calls but **516 more returned bytes** than ordinary search. One paired observation provides a useful-route example, not a statistically established reduction in time or effort.
- Repaired reserve query: `R7 calendar window`. All four returned passages were distractors (two training-sandbox notes, two R2 kiosk notes). All explicitly limited their scope; R7 appeared in disclaiming prose. The query returned no required passages despite 2,820 returned bytes. The reader recovered all eight necessary passages by ordinary literal search and answered correctly. This is a concrete relevance/scope-ranking failure, not hallucination or missing source registration. The repair did not eliminate generic ambiguous release-specific retrieval failures.
- Both paired arms received the same ordinary originals. The typed records added no acquisitions but were manually authored. The ordinary source route performed well even at 180 scattered notes. Indexed metadata and query envelopes consume context; neither successful routes nor token savings can be inferred from availability.

The first-last wall interval includes waiting and activity between recorded actions. It is not active inference time, latency, total completion, or price. Model token counts are unavailable. The two forms and engine versions differ between pairs, so cross-form comparison does not estimate the effect of the retrieval fix. The reserve execution-approval denial additionally prevents a matched end-to-end completion comparison.

## Decision and next discriminator

AICA is a plausible supplementary evidence/routing view, not a proven replacement for the plain source path. Retain original source as authority and cheap literal fallback. The repaired query failure points to two specific product tests: a compact first-page/topic directory with bounded links/ranges to avoid full-index rejection, and scope-aware ranking with explicit current-release and negative-scope interpretation. A candidate must continue showing original passages and unresolved conflicts, distinguish no answer from an explicit scope limit, and maintain evidence-family deduplication. Freeze new disjoint tasks and separately authored labels before testing such changes. Compare repaired versus previous engine within the same new form, not primary versus different reserve form; also obtain a matched limited-file-access block, multi-model readers, authoring/upkeep measurements and genuine independent successor handoff. No successor task has run here. None of these results certify the complete G2 gate or a target migration/production backend.

## Reproduce this grade

With checkout directory variables BASE and FIX for the two commits identified above:

```sh
python3 -B lock.py check --base "$BASE" --fixed "$FIX"
python3 -B test_controls.py "$BASE" "$FIX" -v
python3 -B replay_results.py --base "$BASE" --fixed "$FIX" --check
```

Replay reconstructs isolated rooms from the frozen fixture, copies saved synthetic traces and outputs, reruns hidden local checks only on the three existing proposed modules, and compares the computed full report. It does not replay any pre-change job or execute a blocked participant's proposal. The public captures retain metered command contents, returned bytes and synthetic data; timestamps are normalized to each first action and the blocked status note is summarized without internal approval detail. Actual reader runs are historical observations, not deterministic reruns of AI reasoning. This permits independent scorer replay, not independent confirmation of model/session identity or original provider behavior.
