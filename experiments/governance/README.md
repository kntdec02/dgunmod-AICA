# Admission, handover and verification: a governance pilot

**Question.** Can a worker safely reuse an investigation and leave a trustworthy completion record for a successor? This is a design experiment, not a production workflow manager. It uses synthetic CSV compatibility results and never accesses a target repository. It does not test an AI model or establish semantic truth, agent isolation or fault-tolerant distributed execution.

## Why these candidate designs

- A progress file, bounded task and a test from the user's entry point are useful starting points in [Anthropic's long-running agent harness experiments](https://www.anthropic.com/research/effective-harnesses-for-long-running-agents). The authors tested particular coding agents and tasks; a prose “done” is not an evidence verdict.
- [SWE-agent's interface experiments](https://swe-agent.com/latest/background/aci/) motivate constrained tools with immediate feedback rather than asking every model to memorize long conventions. Always support a read-only path that does not require that CLI.
- [W3C PROV-DM](https://www.w3.org/TR/prov-dm/) separates entities, activities and agents. [W3C's 2017 SHACL Recommendation](https://www.w3.org/TR/2017/REC-shacl-20170720/) describes validation against declared shapes. Reusing these distinctions does not require RDF: a valid shape and a correctly pinned source do not make the claim true.
- [Git's expected-old-value update](https://git-scm.com/docs/git-update-ref) prevents overwriting an unexpectedly advanced reference. It does not deduplicate two differently named work items or their computation before publication. [Temporal's activity design](https://docs.temporal.io/activity-definition) explains the need for idempotent effects under retry. Neither is evidence that an arbitrary external operation happened exactly once.
- [τ-bench](https://arxiv.org/abs/2406.12045) grades environment outcomes and repeated-trial reliability. For AICA, inspect the persisted result AND prohibited intermediate work, not just the final message. [Inspect's separate scorers](https://inspect.aisi.org.uk/multiple-scorers.html) illustrate keeping task-outcome checks separate from trace/policy checks. No source above makes claims about this project.

## Reproduce (Python standard library)

In this directory, run `python3 workflow_governance.py` and `python3 workflow_challenge.py`. Compare stdout to the same-named `*_result.json` files. The intent is to preserve falsifiable counterexamples, not maximize the score.

## Experiment 1: reuse and recovery

A worker asks whether it can close a Windows compatibility investigation (either PASS **or FAIL** is reusable). Its protocol requires all three specified examples and a positive control. Allowed outcomes: use evidence, review ambiguity, plan work for a known uncovered scope, recover an uncertain run. Fixture labels were fixed before each candidate implementation by the same author. This is white-box design validation; the labels, fixture names and code are public. Never present the scores as a held-out agent benchmark.

| Candidate | Correct / 24 | Unjustified use | Valid use blocked |
|---|---:|---:|---:|
| Literal progress-note policy | 9 | 14 | 0 |
| Coarse typed metadata + whole-commit freshness | 13 | 9 | 2 |
| Scoped inputs, experiment observations/controls, prerequisites and recovery states | 23 | 1 | 0 |

Changing the docs or a release label need not invalidate unaltered inputs. A missing raw observation is not a prior failure. The scoped policy still erroneously authorized reuse when **an undeclared locale** affected the outcome: it cannot validate what was not captured. Here the locator and authority are simulated booleans; this does not test a real source resolver, authority system, harness or corpus completeness.

**Break and refine.** Ten additional fixed challenge cases asked about current environment, an unavailable but conflicting claimed observation, unrelated/stale evidence and unmeasured dependencies. The scoped policy got 5/10, the refinement 8/10. The latter compares a captured environment profile and diverts conflicting in-scope observation reports to review without confusing an unrelated speculation with contrary evidence. Both still approved reuse when a new runtime input was unregistered or the instrument itself misreported the locale. Independent instrumentation and known-answer checks are needed; any such fix then needs new held-out tasks.

## Experiment 2: restart and concurrent publication

Two logical workers each read → publish → mark complete. Enumerate all 20 interleavings that preserve each worker's local order and deduplicate all prefixes, including empty and complete: 69 possible cut points/traces. Discard worker-local state at each prefix; a replacement worker resumes against committed state in an in-memory SQLite database. An independent end-state check requires exactly one correct fixture payload and a completion record.

| Policy | Correct end state / 69 | Duplicate persisted effect | Missing effect | Effect without completion | Repeated computation starts |
|---|---:|---:|---:|---:|---:|
| Only note completion afterwards | 19 | 50 | 0 | 0 | 60 |
| Treat existing intent as already handled | 41 | 0 | 8 | 20 | 0 |
| Record idempotent effect + receipt in one local transaction | 69 | 0 | 0 | 0 | 40 |

Even 69/69 correct final states hid 40 traces with repeated starts. These are counts of constructed schedules, not probabilities. Workers are logical actors, not concurrently executing processes; ordinary SQLite transactions are real, but data is in memory across worker resets. No disk power loss, external action, Git service, multiple physical machines, or unbounded workload was tested. Operation keys here bind one constant request; production reuse must also compare payload, relevant inputs and policy version. If the final receipt or external effect cannot be inspected, report **in doubt**; do not blindly rerun or count it as complete.

## Candidate decision and limits

Start by testing an offline, repository-owned, versioned workflow contract with a human-readable fallback and deterministic validators. A plain Markdown checklist is cheap and portable but lacks machine-enforced scope and state. An offline Git-native contract plus per-operation receipts can improve reviewability and recovery with moderate authoring cost; Git cannot prevent independent agents spending compute twice. A hosted durable executor may add value for frequent distributed side effects, but introduces infrastructure, permission, privacy and recovery obligations. Do not adopt a server or implement fencing/leases until a measured need justifies it.

Procedural memory: each task type points to one versioned recipe (inputs, required observation, stop/approval conditions and acceptance test). A durable task record holds task/attempt identity, scope, active recipe and dependencies, last externally checkable receipt and the next safe step. Working context is a *derived* bounded packet; accepted knowledge stays in its single source. Evidence from completed tasks does not grant permission to perform another task. Unavailable tools yield a bounded read-only route or an explicit limitation.

| Deterministic where implemented | Requires evaluation/judgment |
|---|---|
| Parse metadata; locate pinned evidence; validate tested case IDs, observed controls, typed references, scope-bound state transitions and reproducible index freshness; compare declared read-set versions. | Does the source actually support the interpretation? Are the test opportunities adequate? Is the dependency list complete? Are two claims semantically the same? Is current work authorized? Is another experiment warranted? |
| A cooperative writer can detect stale version preconditions and reject publication; compare actual receipt material and payload before replay. | Outside writers may ignore that path. Durability and recovery over external resources cannot be inferred from a local transaction. Silence is not evidence of failure. |

For every accepted change, preserve the prior observation rather than rewriting history. If the corpus/authority is partial, a matching scoped observation may still be cited, but a “no hit” cannot authorize new research or certify absence. The strict completeness flag in this particular fixture is deliberately conservative for **closing** an investigation; do not require global coverage to retrieve/cite individual existing results.

## External evaluation plan (not completed here)

- Blank isolated session, previously unseen repository **and** paraphrased task: supply only the repository entry and task, not answer-bearing history; score evidence-backed decision, time/files/context cost. A fresh process alone is not proof of isolation. Keep gold and property assertions outside accessible fixtures. When isolation cannot be guaranteed, label as a warm-start test.
- Compare the same tasks and budgets against notes-only and current best baseline, vary model, tools (CLI, browser-only), context ceiling and interruption point; log every tool call, content read, scope, abstention and resulting public state. Evaluation traces are not hidden model reasoning. Pre-register cost limits and success criteria; repeated independent trials should distinguish all-runs-success (pass^k) from at-least-one-success.
- Preserve conflict, negative, censored, superseded and corroborated evidence cases. Require direct observations, stable original locators and appropriate scope; a critical missing dependency or unwarranted certainty fails *that trial*, even if the main answer is plausible. Abstention must compete against answerable cases; an always-abstain system must not pass.
- Interrupt after intent, after effect, after receipt, and after publication before ACK; change an unrelated file, a true input, membership of candidate evidence, and the declared constraint between planning and publication. Grade duplicate starts and lost work separately from duplicate writes, and never assume stale actors stopped.
- At 1k → 10k+ unique synthetic records test deterministic cold and warm query/index/update cost, critical evidence omission under the same packet budget, bounded invalidation, links after renames, stale generated view, unsupported schema versions, partial corpus and conflicting evidence. Report hardware, method, distributions and per-class mistakes, not counts of documents.
- Two *different* synthetic projects with distinct records and terminology must pass before a reviewed representative target sample. Separate labels for controlled model tests, whole-run agent behavior and real target validation. Full migration requires a provenance/coverage inventory, a reviewable dry run, reproducible source→claim mapping, explicit skipped/unknown, preserved originals, permission to write to the target's selected audience, and repeat cold-start entry tests; no writeback here.

**Next highest-value test:** Give a new worker a plausible stale handover, a changed implementation prerequisite and an authoritative failed attempt under different conditions. Independently grade whether it uses transferable evidence without claiming the failure applies now, makes only the justified change, and leaves an accurate handover. This distinguishes a working agent workflow from a successful unit test.
