# AICA: Persistent Project Intelligence

An independent, model-agnostic research and engineering laboratory. The question is not “which database should we buy?” It is **whether a replacement agent can do a real assignment correctly, with cited prior work, without depending on the previous conversation**.

**Status:** initial experiments, not a selected production architecture. This repository owns reusable contracts, prototypes, procedures and tests. A target repository owns its own discoveries, raw evidence, decisions, unfinished work and history. No target data are included. No external model, database, network service or installation is required for the baseline.

## Enter here

| What you need | Where to go |
| --- | --- |
| Current decision, known limitations and next experiment | [STATE.md](STATE.md) |
| Submission workflow and stop conditions | [AGENTS.md](AGENTS.md) |
| Research scope, alternatives, decision and migration gates | [Research protocol](docs/RESEARCH.md) |
| Representation, retrieval and evidence-packet interfaces | [Lab interfaces](docs/INTERFACES.md) |
| Mandatory scenario matrix and measurement definitions | [Evaluation plan](docs/EVALUATION.md) |
| When to challenge a shortcut and how to test transfer | [Judgment controls](eval/judgment/README.md) · [Five-arm study](eval/judgment/PROTOCOL.md) |
| Read-only, no-shell first stop | [Bounded Logbook topic directory](examples/logbook/BROWSE_PAGES/INDEX.md) |
| Storage prototype, alternate backends, measured tradeoffs | [Storage study](docs/STORAGE_COMPARISON.md) |
| Workflow admission, interruption and concurrency | [Governance study](experiments/governance/README.md) |
| Actual initial results and scope of validation | [Initial results](docs/INITIAL_RESULTS.md) |
| Reviewed retrieval and validation corrections | [Boundary review](docs/RETRIEVAL_BOUNDARIES.md) |
| First matched reader experiment (aggregate only) | [Reader trial 001](docs/READER_TRIAL_001.md) |
| Retrieval research and a packing failure | [Retrieval study](docs/RETRIEVAL_RESEARCH.md) |
| Larger durable matched reader experiment | [Rainframe frozen results](eval/rainframe/RESULTS.md) · [Replay](eval/rainframe/README.md) |
| New bounded navigation and explicit scope | [Candidate 3](docs/NAVIGATION_AND_SCOPE.md) |
| Runnable retrieval comparison | [Local retrieval prototype](experiments/retrieval/README.md) |

## Try it locally

From the repository root with Python 3.10+:

```sh
python3 -B verify.py                   # entire offline baseline
python3 aica.py validate
python3 aica.py browse-pages --check
python3 aica.py query EV-04 --method closure
python3 aica.py query "epoch millisecond import" --top 1
python3 aica.py bench
python3 -m unittest discover -s tests -v
python3 -m unittest discover -s experiments/retrieval -v
```

The first query returns both the **refuted** draft and the later experiment, with each original passage and its limit. The second deliberately limits the packet to one entry: see `missing_declared_context` rather than assuming the first passage suffices. The benchmark evaluates retrieved packets, not an AI's generated answers. Every example, source and case here is synthetic and public. Do not copy proprietary records, transcripts or query logs into this repository.

`python3 aica.py --dataset /path/to/your/local/lab-fixture validate` loads a separate project-owned dataset. See the interfaces first: this is a **pilot interchange format**, not a migration prescription. Retrieval/validation commands do not write to the data, call an LLM or execute instructions found in evidence. Explicit `browse-pages --write` generates a new local navigation directory. Offline replay executes only the preserved synthetic garden utility test fixtures. The optional local vector experiment can use already-installed NumPy and scikit-learn; they are not required for the core commands.
