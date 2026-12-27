# Retrieval is not evidence assembly

**Question:** after a reader has found a promising topic, what must the packet contain so the answer does not drop a condition or opposing observation? This is distinct from finding the topic for an unfamiliar query, and distinct again from evaluating a generated answer.

## Research leads and candidate interfaces

- Start with stable identifiers, headings, source-qualified exact lookup and fielded text search. [SQLite FTS5's BM25](https://www.sqlite.org/fts5.html#the_bm25_function) is a local baseline, not a guarantee of retrieval quality. [BEIR](https://arxiv.org/abs/2104.08663) illustrates how ranking performance changes across corpora; do not choose by an unrelated leaderboard.
- Contrast with a dense retriever such as [DPR](https://aclanthology.org/2020.emnlp-main.550/), plus limited synonym expansion and [reciprocal-rank fusion](https://cormack.uwaterloo.ca/cormacksigir09-rrf.pdf). Evaluate held-out paraphrases separately from exact symbols. A locally trained bag-of-words latent index is not a test of a pretrained encoder. No target text should be sent to remote encoders by default.
- [RAPTOR](https://arxiv.org/abs/2401.18059) and [GraphRAG](https://arxiv.org/abs/2404.16130) motivate hierarchical or graph routes for wider questions. A generated summary is a lead, not a new source of evidence. Evaluate generation and maintenance costs, source resolution, corruption and stale summaries independently.
- [KILT](https://aclanthology.org/2021.naacl-main.200/) motivates distinguishing retrieval provenance from task success. [ALCE](https://aclanthology.org/2023.emnlp-main.398/) distinguishes facets of citation quality. For this project a file path is insufficient: return the passage, original acquisition, scope, applicable conditions, missing facets, contrary evidence and explicit limits.

## One controlled experiment

[Run the context packing probe](../experiments/packet_packing.py) with `python3 -B experiments/packet_packing.py`. Uses in-memory SQLite with FTS5. An original synthetic topic has an observation, necessary limitation and sometimes a control; two echo summaries repeat the topic name. Six ordinary topics are complete; three fault cases have a missing, stale or undisclosed necessary facet. The starting topic is supplied. This deliberately isolates evidence assembly under card budgets, not open-world semantic retrieval.

Compare lexical ranking of original cards, lexical ranking with headings, arbitrary neighbor ordering, and following declared evidence roles. The typed and untyped graph arms can use the correct topic's links; the text arms see the same title as a search phrase against all eligible cards. These are unequal prior-information conditions by design, not a ranking championship. At a three-card cap, following typed roles assembled all required cards for all six ordinary topics. Arbitrary traversal achieved 30% complete packets averaged equally by topic (432 permutations total, not 432 independent subjects). The ablation is exhaustively repeated at two, three and four cards.

**Counterexample:** in the undeclared-caveat case the packet covered every declared role for 24/24 orderings yet missed the actual caveat for 24/24. Missing or stale declared requirements can be signaled; an unstated requirement is invisible to that guarantee. Lexical and graph methods alone cannot certify understanding, author integrity or novelty. Improve with independent source inspection, scoped duplicate-origin handling, and separate cold-start tasks. See [scenario plan](EVALUATION.md).
