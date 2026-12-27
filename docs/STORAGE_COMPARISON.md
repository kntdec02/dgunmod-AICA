# Knowledge representation and storage: comparison 001

**Status:** exploratory; no production store selected. **Dataset:** entirely synthetic facts about a text-export utility. No target repository data, copied records, provider account or embeddings. **Decision affected:** whether retrieval, correction, and deduplication warrant a special database.

## Established ideas, and what we deliberately do not inherit

- [Sumers et al., CoALA](https://arxiv.org/abs/2309.02427) distinguish memory modules, actions and decisions. [Soar's architecture manual](https://soar.eecs.umich.edu/soar_manual/02_TheSoarArchitecture/) gives a concrete separation of working, procedural and longer-lived memory. In AICA these are *roles*, not a requirement for four stores. The agent reasons over a task packet; AICA need not implement a cognitive simulator.
- [W3C PROV-DM](https://www.w3.org/TR/prov-dm/) distinguishes an entity, the activity that produced it and the responsible agent. [Nanopublication Guidelines, working draft](https://nanopub.net/guidelines/working_draft/) separate an assertion's provenance from attribution of the publication about it. Store who/what observed something separately from who later interpreted and entered it. This is a conceptual mapping, not a PROV/RDF-conformance claim.
- [XTDB's explanation of bitemporality](https://docs.xtdb.com/about/time-in-xtdb) separates where a fact applies from when it was known. For AICA, name the observed build/configuration *and* the later knowledge revision; neither alone can answer both historical and current questions. A Git commit history is a DAG; don't sort hashes or assume an arbitrary branch lineage is a version interval.
- [Doyle, A Truth Maintenance System](https://dspace.mit.edu/entities/publication/5377b306-4ecc-4687-b1f5-78cbb4a0543a) records reasons for a belief so a changed assumption can affect its dependents. In AICA, invalidating an original acquisition flags consumers of that acquisition, not unrelated facts about the component. A historical result does not disappear from past views.
- [RDF 1.1](https://www.w3.org/TR/rdf11-concepts/) and [SHACL](https://www.w3.org/TR/shacl/) offer standardized graph representation and validation. Optional later adapters can expose qualified assertions and enforce cardinalities. Structural validity or a path through the graph does not establish that an observation is true.

## Minimum contract for the candidate

| Object | Necessary content | Never infer |
|---|---|---|
| Facet or question | Stable ID, aliases and a *specific* property being tested; owner subsystem | Same words mean same assertion |
| Assertion | ID, project, facet, predicate/value, scope (e.g. build + environment + conditions), role (observation, hypothesis, decision, unknown), producing receipt(s) or an explicit gap, recording revision | Code review, host model and device observation prove the same thing |
| Receipt and acquisition | Source authority/project, immutable source revision/bytes, typed locator and method; anchor to original acquisition and origin/component; opportunity and controls where necessary; explicit nonclaims or censor point | Two paths or summaries are two independent experiments; a hash proves meaning |
| Revision | A move with the target ID, type, reason, relevant scope and recording revision; retain the earlier assertion/receipt | A correction, a withdrawn run, an experimental failure, and a new build are the same event |
| Edge | From/to identity and relation meaning: supports, contradicts, depends-on, was-derived-from, supersedes; scope if not inherited | A link alone proves either endpoint or gives permission to act |
| Return packet | Answer state, exact eligible evidence, contrary/partial evidence and limits, receipt pointers, retrieval coverage, applicable scope and next verification when needed | No hits means novel; broad search = exhaustive; curator labels are independent observations |

One record should change when one independently testable proposition changes. Several measurements can cite the *same* receipt at different row locators or phases; one observation family may contribute multiple facets without contributing multiple independent replications. Do not atomize caveats away from their observation. Unknown vs true-negative is a property of what was observed under a test with a real opportunity and competent controls, not a Boolean field available by default. Failure of an experiment remains a useful episode, not necessarily a refutation of the hypothesis.

Keep an original, complete, access-controlled artifact in its project. The central architecture ships schemas, fixtures, adapters and procedures, not copies of target evidence. Working packets, search indexes and projections are rebuildable; treat a missing or stale projection as a coverage warning, not proof of absence. Store explicit failed attempts, decisions/justifications, rejected hypotheses and unfinished tasks, but don't store private chain-of-thought or entire conversations as evidence.

## Competing options

| Candidate | Useful properties | Principal cost / known failure mode |
|---|---|---|
| Git-reviewable JSON assertions + generated catalog/postings | Human-readable diffs, browser fallback and source-owned evidence, no service; disposable indexes only | Concurrent updates need optimistic base checks and semantic reconciliation. A family of large JSON files or a global single JSONL file can become an edit hotspot. |
| Transactional relational/event store | Scope/time constraints, joins and atomic changes; predictable indexed queries; SQLite useful for local projections | Binary source of truth is hard for a Git-only reader and merge tool. Dual-writing DB + JSON creates a two-authority problem; schema/serialization changes need replay guarantees. |
| Qualified assertion graph | Provenance/dependency/contradiction traversal is direct; neighboring claims can reveal omissions | Bare triples lose when/where/who, correction semantics and unknowns. Cross-links grow without necessarily improving answers. Derived adjacency in text/SQLite can supply the graph without a hosted service. |
| Latest summary / one current Boolean (negative control) | Cheap to make and read | Silently overwrites history, hides disagreements, and counts duplicated write-ups; reject as sole authority. |

**Candidate interface, not a final service:** `ingest(batch, expected_revision)` (atomic validation/no partial writes); `lookup(facet, subject_scope, known_at, budget)`; `explain(assertion_or_receipt, edges, limits)`; `revise(target, reason, scope, revision)`; `validate(snapshot)`; `rebuild(snapshot, schema_version, release)`. Machine output should be deterministic JSON and sufficient to make the equivalent Git-only browser path discoverable. An assistant may return an abstention rather than proposing a repeat experiment.

## Executed prototype

Run `python3 -B experiments/knowledge_storage.py` if installed at that location. Pure Python standard library with JSON and in-memory SQLite; no network. Candidate decisions use *the same* verifier. It is deliberately not an AICA runtime or complete schema implementation.

The example `preserves_notes` property had two synthetic write-ups from acquisition A; they count as one family. The desktop observation and phone failure do not contradict each other. At recording checkpoint 3 the two eligible but opposing desktop results are reported as a conflict with both sets of evidence. A correction at 4 changes the view at 4; querying the earlier checkpoint still reproduces the disagreement. One test retracts an interpretation only over one build slice, not all earlier/later builds.

Two new cases broke the first policy despite structurally valid events:
1. A current-looking assertion applied a receipt from an older, untested build. Re-check applicability on the original observation, never just on the assertion.
2. Invalidating an underlying acquisition did not automatically stop its mirrored write-ups from supporting a conclusion. Distinguish invalidation of an acquisition from withdrawal of one interpretation. Both operations preserve history.

After these changes, **30 distinct checks passed under each of four adapters** (not 120 different scenarios): decoded JSON documents using a scan, the same JSON plus an exact postings index, indexed in-memory SQLite, and a qualified in-memory property graph. Other checks exercised withdrawn history, unknown facets/platforms, incomplete negative windows, no opportunities, failed controls, tier mismatches, bad locators, missing/drifting sources, misread Boolean values and duplicate IDs. The script emits four detected weak-control failures separately.

An illustrative direct run: 12,000 fabricated single-facet observations; 750 warm exact-scope queries per adapter. p95 milliseconds: **scan 5.0024; indexed text 0.0092; SQLite 0.0222; adjacency 0.0095**. Timing varies; a second run gave 4.4944 / 0.0119 / 0.0244 / 0.0182. This is a small single-process microbenchmark of different in-memory algorithms, not disk/Git performance, commercial databases, semantic search, or fresh-agent task success. The main signal is that indexing the *same* text records removes most of the scan penalty in this workload, not that one engine is universally fastest.

## Limits and next falsifiers

Before committing to production: test concurrent merges on actual Git; multiple sources/derived evidence and partial scopes; inaccessibility/coverage warnings, scoped branches, clock and history repair; protected or externally stored receipts; large counts of withdrawals; candidate searches with incomplete terminology; independent agent calibration and realistic memory/authoring costs. The prototype's Boolean oracle reads a synthetic typed row; it cannot certify a human's interpretation of real prose, an origin ID's actual independence, honest authorship, integrity of the capture method, or authorization. The timeline uses small integer fixture builds, not arbitrary real Git revision intervals. Multiple findings from one family do not prove simultaneity without shared time/phase evidence.

**Decision recommendation:** pursue canonical text + a rebuildable index and qualified evidence links as the *provisional* first target. Add an external graph/vector service only if a fair held-out evaluation identifies failures that a simpler local projection cannot fix. Retest after realistic concurrency, storage cost, target-specific evidence validators and true cold-start tasks. Do not migrate a target project yet.
