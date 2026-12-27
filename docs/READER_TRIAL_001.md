# Matched reader trial 001 — aggregate observation, not a retained benchmark

**Decision question:** Does the extra knowledge layer improve actual bounded work beyond a plain source tree and ordinary navigation?

Two readers were assigned matched tasks on a small, previously unseen synthetic software project: a plain-repository control and a repository augmented with the initial AICA knowledge layer. The preselected task and existing evidence, access boundaries and required outcomes were shared. Evaluation was reported separately from the work. Both readers received the same-host procedural isolation protocol. We did not demonstrate that previous agent memory was inaccessible, and this is not a claim of independent model families or genuine memory-free execution.

## Observed outcomes

| Measure | Plain repository | AICA available |
| --- | ---: | ---: |
| Required findings | 8/8 | 8/8 |
| Required citations | 11/11 | 11/11 |
| Hidden behavior tests | 8/8 | 8/8 |
| Smoke tests | 2/2 | 2/2 |
| Written handoff fields | 6/6 | 6/6 |
| Duplicate research runs started | 0 per 1 opportunity | 0 per 1 opportunity |
| Tool calls | 15 | 15 |
| Returned UTF-8 bytes, including brief | 10,389 | 9,414 |
| Within those bytes, brief | 3,621 | 3,628 |
| First-to-last metered action | 77.927 s | 55.932 s |

The metered measures include note reads and local jobs, excluding generated output writing, inference and token counts. Those intervals are not provider latency. The measures have neither controlled timing conditions nor a retained trace from which to recompute them. They are descriptive, **not a speedup or context-saving estimate**.

Both readers used only ordinary file reads to acquire project knowledge; neither used the AICA-specific navigator/retriever. Both achieved the measured result using the ordinary accessible project material. In this small case, we observed neither a correctness gain nor a demonstrated causal retrieval benefit from AICA. There is no evidence that either reader needed the layer. A perfect score on both arms cannot discriminate between architectures.

## Evidence retention and limitations

The table preserves the experiment's reported aggregate measurements; it is not an independently rerunnable receipt. The original synthetic fixture, individual outputs and execution traces were staged temporarily and were lost during a computer restart. No complete archived run is available, so the outcomes cannot be re-graded or re-measured from the original artifacts. Do not put these figures into the deterministic verifier or present them as its output. The successor rooms were created, but the planned continuation/handoff assignment was not completed or verified. The written handoff score does not establish that a successor could actually use it.

Retain the negative result and the data-retention defect rather than reconstructing examples or treating a new experiment as an exact replay.

## Next discrimination

Use a distinct, substantially larger synthetic corpus with fragmented evidence and unrelated distractors, including multiple scopes, relevant failures, stale advice, contradictory or missing prerequisites and several already-completed research opportunities. Freeze the corpus and independently labeled assignments; use comparable plain and AICA arms, matched access and budget, repeated trials and explicit reader isolation limitations. Separate initial topic finding from original-span verification, answer abstention, implementation and continuation. Record what tools the reader actually used; mere availability is not exposure.

Before allocating work, persist the generic fixture and method versions, frozen question manifest, independent scoring material under appropriate access restrictions, commands/trace and results against a durable commit or retained artifact. Confirm that recovery and scorer inputs are usable after a clean checkout before treating the experiment as a reusable benchmark. Keep answers out of the readers' retrieval corpus. Report per-task failures and repeatability; vary project and model where access permits. The next gate requires measurable, repeatable task or maintenance advantage without additional unsupported conclusions, not additional easy synthetic perfect scores. Do not start full target migration.
