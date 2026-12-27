# Research protocol • phase 0

## Objective and non-goals

A replacement agent should identify relevant prior knowledge, constraints, missing evidence and the safe next action, complete a bounded assignment and leave reproducible state for another agent. Compare this directly to a plain repository with a README and text search. Improving top-k path hits alone does not meet the objective. We are not implementing a simulated human mind, a chat archive, an autonomous permissions system or a general world model.

Working context is the bounded packet for **this** task. Semantic memory is scoped project assertions. Episodic memory is original trials, failures and dated decisions. Procedural memory is repeatable work instructions and checks. Task state is who owns which question, what was actually completed, and what must happen next. These are responsibilities, not a demand for five databases or duplicate copies of the same observation.

## Candidates before commitment

| Candidate | Why try it? | Break it with | Operational tradeoff |
| --- | --- | --- | --- |
| Plain Markdown and exact/full-text lookup | Browser/runbook fallback, zero service | Nonliteral query; correct file but wrong paragraph; no-hit interpreted as novelty | Lowest author effort; evidence joins and history mostly manual |
| Target-owned versioned atomic records and cited spans, generated views | Explicit scope/history, easy review and portable rebuilding | Changed observation in same filename; old acquisition repeated by mirror; undocumented limit | Authoring and field-review cost, not a completeness guarantee |
| Relational or event-log canonical store with snapshots | Transactions, indexed relations and as-of projection | Interrupted write/replay, simultaneous reviewers, fork merge, cross-file input change | Strong local invariants; extra operational or portability cost; external effects not in its transaction |
| Typed graph projection with bounded neighborhood | Navigate prerequisites, dissent and original vs secondary sources | Missing edge, weak edge flooding budget, graph cycle or changing scope | Useful as derived view; curator cost; path existence is not proof |
| Optional dense/latent retrieval, fusion or reranking over the same evidence | Paraphrases and cross-terminology | Exact identifiers, near-duplicates, stale chunks, summary selection, offline/degraded input | Must beat cheap baselines for sufficient evidence per byte; additional index/model cost and data-handling requirements |

These choices are not mutually exclusive. An index need not be the source of truth. Competing backends must export the same project-owned material without losing scoped findings, dissent, failed attempts, timeline or receipt families. A prototype default is not an adoption decision.

## Research discipline

1. Pin repository/corpus snapshot, method versions, provenance of the question and whether the answer was previously known. Search for earlier attempts and record their scope before doing work. Reproduce only when a changed input, uncovered condition or independent replication justifies the cost.
2. Declare task set, roles, realistic baselines, packet/lookup/time budgets, stopping rules, evidence rubric and disqualifiers. Freeze them before opening held-out queries, gold, or ranked outputs. Keep candidate-specific summaries and public benchmark labels out of fresh-agent inputs. Store private tests and receipts only in the authorized target or evaluation environment.
3. Use the same eligible sources and budgets for all candidates; normalize independent acquisitions, not just filenames. For an experiment involving source privacy, never send content to a model or external service without suitable authorization. Separate model-free tests from model-in-the-loop trials.
4. Run a positive control, negative control with an actual opportunity, deliberate unknown/insufficient coverage, and at least one mutated or contradictory fixture. Compare alternatives, list failure traces, fix or reject and rerun the unchanged controls. Record denominators and pass/fail examples, not just aggregate rank.
5. Publish a scoped decision: adopted for prototype, rejected in a stated scope, or still undecided. Include result, source/run and limitations; track who can rerun and the next experiment. Never reinterpret untouched target records as new discoveries.

## Stage gates

- **G0 • Method and candidate laboratory.** An offline checkout must reproduce synthetic results. Readable browser routes, evidence pointers, supersession, conflicting accounts, failed experiments and an unknown are exercised. Drift, dangling or changed references and omitted declared context are observable. This gate is not evidence that an unfamiliar model can use the system.
- **G1 • Meaningful retrieval and maintenance.** Pre-register and run held-out tasks. Compare a simple index, lexical ranking, field-aware and linked retrieval and, if locally feasible, a semantic candidate. Grade quoted **passages** plus scope/limits on multi-fact and no-answer cases; independently verify labels. Explicitly distinguish lower-bound “not in this corpus” from a proven negative. Measure update/rebuild/debug effort and compare concurrent writer/recovery designs. Do not select a backend unless it improves an agreed outcome without additional critical unsafe conclusions.
- **G2 • Session-independent work.** Separate coordinator, question writer and reader. Give matched readers a clean repository and identical restrictions; no project chat, memory, hidden summaries, gold or prior outputs. Include at least two model families or document missing access. Use independently authored assignments, fresh workspaces, static-files-only and small-context arms, matched controls, repeat trials and blind scoring. Record exact task completion, evidence use, duplicate starts, retrieval steps, time, context and handoff quality. Small samples require uncertainty and failure traces, not generalization.
- **G3 • Target audit, then migration.** No full import precedes G1 and G2. First inventory target revisions/types and permissions. Extract narrow claims and failed/unknown cases. Track normalization, duplicates, conflict, supersession, privacy, missing or skipped evidence and rejected mappings. Preserve originals. Reconcile inventory coverage; compare before/after task outcomes in a non-writing pilot, audit by a second reviewer, dry-run an idempotent reversible import and rollback. A project owner separately approves destination and write scope. No functional target edits.

**Stop** for scope/authorization ambiguity, inaccessible evidence, unacceptable provenance loss, high-risk changes or material unexplained test regressions. A clear stop is a useful result; it is not permission to lower the threshold.
