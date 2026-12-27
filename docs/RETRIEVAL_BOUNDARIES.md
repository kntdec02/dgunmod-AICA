# Second-wave boundary corrections

Baseline `1f7eb6d`, tree `93aaedf75808ec11a84775793c1dc6afbfbb8c70`. Independent full baseline verification passed before modification. All new checks concern the existing public fictional Logbook, not the unseen reader project or a private target.

## Defects and corrections

- Original passages, limits, scope and family IDs were absent from the main field-aware index. One-result-per-file hid distinct relevant evidence spans. Exact ID/family/path/locator routes now bypass fuzzy ranking, field-aware postings include cited material, and span-diverse seeds can coexist.
- Two relation-object key orderings with a single identical fingerprint gave different graph packets; one omitted a required guard. Canonical ordering promotes required links before optional hints. A cap can still omit a declared guard.
- The shared storage assessor accepted string-valued `"FAIL"`, `"false"`, integer-valued false and Boolean-valued count. Strict scalar-type validation rejects these malformed observations as UNKNOWN across all four store adapters.
- A budget too small for an explicitly requested seed could return only its prerequisite, with no missing-context signal. Missing exact seeds are now reported and nonempty incomplete packets labeled partial.
- Old bare evaluation arrays accepted stale qrels and conflated the need for a source explaining an unknown with answerability. Explicit labels, dataset and canonical case digests now bind the run; independent reviewers must preserve their frozen digest and source/method revisions separately.

## Five targeted retrieval diagnostics

Closure, top five, maximum 3,600 compact-packet bytes; same 12 fictional records. These queries target the previously found defects rather than measure generalization.

| Query | Needed IDs | Before | After |
|---|---|---:|---:|
| positive control | EV-08 | 0/1 | 1/1 |
| fmt-9 | EV-08, EV-09 | 0/2 | 2/2 |
| filesystem | EV-05 | 0/1 | 1/1 |
| disk-7 | EV-05, EV-12 | 1/2 | 2/2 |
| epoch milliseconds reversed order interruption | EV-01, EV-05, EV-08 | 1/3 | 3/3 |

Complete needed packets 0/5 → 5/5. Returning a packet does not certify its propositions.

## Public calibration comparability

The [original qrels](../eval/public-cases.json) and [original report](../eval/calibration-reference.json) remain unchanged. With [the historical labels bound to the same corpus](../eval/public-cases-historic-labels-v2.json) and the same three-item/3,600-byte budget, [the current-code replay](../eval/historic-labels-replay-v2.json) gives:

| Method | Old all-needed / 10 | Current all-needed / 10 | Labeled precision old → current | Mean bytes old → current |
|---|---:|---:|---:|---:|
| Literal | 3 | 4 | 5/6 → 6/7 | 240.7 → 283.9 |
| BM25 | 7 | 7 | 10/16 → 10/16 | 742.4 → 742.4 |
| Field-aware | 8 | 8 | 11/18 → 11/20 | 820.6 → 898.7 |
| Hybrid | 8 | 8 | 11/18 → 11/20 | 820.6 → 901.4 |
| Graph | 9 | 9 | 12/20 → 12/21 | 899.0 → 942.2 |
| Closure | 10 | 10 | 13/20 → 13/22 | 905.0 → 983.1 |

The [new bound qrels](../eval/public-cases-v2.json) mark T08 as unknown with a scope-boundary receipt, rather than as answerable. The [new report](../eval/calibration-reference-v2.json) has nine answerable, one unknown-with-boundary, two no-support questions: closure returns all needed records on 9/9 answerable questions and 1/1 boundary question. One of two no-support queries still retrieves plausible material. These are public calibration scores, not independent agent task accuracy.

Run `python3 -B verify.py`; the focused [boundary regressions](../tests/test_corpus_boundaries.py) cover the defects above. The 30 original storage policy checks per candidate remain unchanged. Added type assertions compare the same policy in different stores, not independent findings.

## Limits

Additional evidence fields can add distractors. The fixes do not prove assigned acquisition families are accurate, graph links are complete, spans entail claims, unobserved events did not occur, or that an agent can work independently. Scope and permission are not established by a match. No final backend decision or migration is warranted by these narrow probes.
