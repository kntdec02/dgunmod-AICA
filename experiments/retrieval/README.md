# Portable local retrieval lab

Run `python3 retrieve.py synthetic.jsonl "How was jar capacity measured?"` to compare keyword BM25, field-weighted BM25, rank fusion and one-hop links. Add `--local-vectors` when scikit-learn and NumPy are installed for local TF-IDF and 64-dimension maximum corpus-fitted LSA. No neural encoder, network connection, API key, database, or model provider. With no vector libraries the lexical/hybrid/graph comparison uses only Python's standard library.

The example is entirely fictional. Replace it **locally** with records you are authorized to read; never publish real corpus/packets by default. Each JSONL record has a stable ID, source, locator, title, text and optional terms, scope and related record IDs. Validate the source's revision and authority in the ingestion layer. A cross-link is navigation, not another independent observation.

All outputs are *retrieved candidates*, not generated answers. For generation give a reader the packet as untrusted data; require a source and supporting passage per material claim and preserve the scope. Abstain when evidence is missing. A ranking score alone cannot certify an answer, novelty or authorization. Avoid storing private questions or hit packets in public logs.

`python3 -m unittest -v test_retrieve` runs synthetic checks. Runtime timings include no model/API calls; file-level diversity can hide multiple needed passages in one file. No trained ranker is implied. This is an experimental adapter interface, not production infrastructure.

## Evaluate routing before adopting a method

Use `python3 evaluate.py synthetic.jsonl synthetic-questions.json --top 3` (with optional `--local-vectors`) for path hit@1/@k, reciprocal rank, path precision, context size and nonempty results on unanswerable inputs. Keep real test questions and scoring labels separate from the people tuning search. Include paraphrases, direct lookups, multi-source questions, historical-vs-current disputes and plausible but unsupported questions. Freeze the corpus version, source-family deduplication, query set, k and context budget before scoring. Do not count links, copied summaries and primary receipts as independent observations.

Neither a retrieved path nor an unanswerable case with hits is a generated answer. Separately ask a reader, blinded to method and gold, to respond using only the packet. Score each required fact as directly supported / missing / contradicted, unknown handling, scope and citation. Report path retrieval and grounded answer rates separately. If a result is a table of contents, spend a bounded second lookup on the source below it; score that separately. Avoid repeated tuning on the same holdout, and run enough independent cases to distinguish a one-query swing from reliable advantage.
