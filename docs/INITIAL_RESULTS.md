# Initial model-free results

**Historical report, pinned to `1f7eb6d`.** Commands below refer to the original revision; the [second-wave boundary corrections](RETRIEVAL_BOUNDARIES.md) preserve the original qrels and report, replay the original label cohort on the new code, and correct the classification of the unknown-boundary case.

Everything in this repository's calibration suite uses fictional inputs. No user session logs, game data, target path inventories, private embeddings or keys are included. These are reproducible design probes, not claims about an AI model's task success.

## Retrieval at equal packet budget

Run `python3 aica.py bench` from the root. Data fingerprint `551e082d962c835105c31c9588d84178b094895c43f5821c3af99e467ba9830b`; 12 fictional records, six pinned source files, ten answerable and two no-support questions. All methods get at most three items and 3,600 compact-packet bytes. The 13 labeled required items across ten answerable tasks include historical-counterevidence and prerequisites. **These public labels are calibration, not unseen validation.**

| Candidate | Any needed / 10 | All needed / 10 | Missing item occurrences / 13 | Labeled precision | Empty on no-support / 2 | Mean bytes per question |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Literal substring or ID | 5 | 3 | 8 | 5/6 | 2 | 240.7 |
| BM25 | 10 | 7 | 3 | 10/16 | 1 | 742.4 |
| Field-aware BM25 | 10 | 8 | 2 | 11/18 | 1 | 820.6 |
| Lexical + field fusion | 10 | 8 | 2 | 11/18 | 1 | 820.6 |
| One-hop link fusion | 10 | 9 | 1 | 12/20 | 1 | 899.0 |
| Declared required-context expansion | 10 | 10 | 0 | 13/20 | 1 | 905.0 |

**What broke:** a literal hit on the old durability hypothesis is not enough to answer it; the later interruption trial matters. The field-aware seed can fetch a disputed account without its counteraccount. Keeping scope and a resolvable original in the packet makes these omissions inspectable. **What still breaks:** even the highest-scoring candidate finds plausible display records for an unsupported ink question. An unrelated claim pointing to a structurally valid receipt also passes validation. Neither score measures generated answers or abstention. Never use a hit as an assertion of truth.

## Independent design comparisons

- [Storage study](STORAGE_COMPARISON.md), [code](../experiments/knowledge_storage.py). Four representations (serialized text scan, text with rebuildable index, in-memory SQLite, qualified graph projection) passed the **same 30** policy/representation controls including corrected evidence, withdrawn acquisitions through mirrors and build scope. This is not 120 independent discoveries. On an integration rerun with 12,000 observations and 750 warm, exact lookups per method, p95 was 5.31 ms for scans and 0.009–0.032 ms for indexed methods. Not a server, disk or semantic-retrieval benchmark; timings depend on hardware. A database alone did not repair bad evidence policy.
- [Governance and workflow](../experiments/governance/README.md). Against 24 same-author synthetic cases, a completion note routed 9/24, coarse metadata 13/24 and a scoped guard 23/24 correctly. A new 10-case challenge broke the scoped guard (5/10); a refined variant reached 8/10 and still missed an unregistered input and a faulty instrument. Both executable reports reproduced their checked-in JSON byte-for-byte. In 69 two-worker schedules/restart prefixes, atomically recording one simulated SQLite effect and its receipt recovered 69/69 correct final states, yet computation began twice on 40 schedules. No exactly-once guarantee for external actions.
- [Evidence-packing study](RETRIEVAL_RESEARCH.md). Necessary but undeclared caveat was missing in 24/24 orderings despite a locally complete packet.
- [Portable retrieval lab](../experiments/retrieval/README.md). Separate ranker produces citations for four fictional evidence cards. The optional TF-IDF and corpus-fitted LSA are **not** a pretrained embedding model. Runs entirely on the local checkout.

## Reproduce

```sh
python3 -B verify.py   # one-command verification, including saved result comparisons
python3 -B aica.py validate
python3 -B aica.py browse --check
python3 -B aica.py bench
python3 -B -m unittest discover -s tests -v
python3 -B -m unittest discover -s experiments/retrieval -v
python3 -B experiments/knowledge_storage.py
python3 -B experiments/governance/workflow_governance.py
python3 -B experiments/governance/workflow_challenge.py
```

Test environment: Linux, CPython 3.12.16. The public root harness's commands require only the standard library; optional local vector tests are skipped where their libraries are unavailable. Structural hashes establish content identity, not meaning. The studies use different synthetic datasets, questions and denominators; do not pool them into a single success rate. See [evaluation register](EVALUATION.md) for the missing real-agent and migration gates.
