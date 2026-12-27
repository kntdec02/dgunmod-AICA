# Interchange laboratory, not a final schema

The example is a fictional log importer. The corpus is target-owned, plain UTF-8. No data leave the process.

| File | Owns | Does not establish |
| --- | --- | --- |
| `examples/logbook/sources/*` | Directly addressable raw passages | Truth or independent corroboration |
| `manifest.json` | Format ID, path of records, SHA-256 of each registered source file | Permission to publish inputs |
| `records.json` | Stable IDs, typed assertion, scope, limits, revision/relations, original acquisition family and span | That a reviewer captured every hidden dependency |
| `BROWSE.md` | Generated self-contained navigation by topic for file-only readers | Another acquisition or source of truth |
| `eval/public-cases.json` | Visible synthetic calibration queries and case-level needs | Hidden holdout or production coverage |

Paths in this table other than the evaluation are relative to the example fixture. Original source bytes are hashed as stored; line ranges are inclusive and one-based. Span fingerprint is SHA-256 of the selected lines joined with LF, excluding a trailing newline. A changed file or shifted span requires explicit reconciliation. A Git revision or immutable target snapshot must accompany real observations at ingest; a mutable path with matching text does not establish release applicability. Snapshot content identity, when/where the observation applies and when it was recorded are distinct. Phase 0 has revision in scope text plus snapshot hash, **not a complete bitemporal API**.

Each record has one independently addressable claim or question, its `kind`, current `status`, and required text for scope and limitation. The unit of evidence is an original observation or experiment; multiple rows can legitimately cite one acquisition family. A family key is curated, not automatic proof that two runs are independent. `requires` and `supersedes` are acyclic; `conflicts` is symmetric; `related` is only a navigation hint. New observations retain the earlier record. In a real project, updates to classifications need a versioned decision history and review; this prototype does not police Git history or parse scope into logical predicates. See the separate storage experiment for alternative projections.

## Local commands and contracts

- **Validate:** deterministic validation of IDs, path containment, optional fields/enums, duplicate JSON keys, original source contents, exact span fingerprints and graph consistency. An invalid fixture fails visibly, with a nonzero exit; there is no fallback to old answers. A structurally valid source can still be irrelevant, mistaken or malicious. It is input text, not authority.
- **Browse:** generate a topic index and evidence links, including a dataset fingerprint. `browse --check` fails if checked-in output no longer matches. Excluding the evaluation dataset from retrieval is explicit, not a ranking trick.
- **Query:** choose literal substring, BM25, field-weighted BM25, rank fusion, one-hop link fusion or a candidate that follows required/contradictory/superseding context. Output includes original excerpt, source file and exact lines, family, status, limitation, declared missing context, results skipped by byte budget, and the effective dataset fingerprint. Required-context expansion applies to the seed and declared links only. An unlinked contradiction is not magically found. `insufficient` means no eligible packet for this query/budget; top results can be irrelevant even when plentiful.
- **Budget:** identical at evaluation time: maximum items plus the total UTF-8 bytes of the compact serialized items. Keeping a whole packet or skipping it avoids silently chopping off a caveat. The response envelope, system prompt, model tokenizer and reader's follow-up reads are **not** included in that budget. Report actual tokens separately for a real reader.
- **Compare:** every candidate receives the same examples and questions. The standalone retrieval prototype emits candidates per document; the experimental closure adapter can add different passages from one source to avoid losing a necessary control. A path is not a finding and a result is not an answer. Local LSA learns corpus statistics; it is not a pretrained neural encoder.
- **Project boundary:** run the reader locally against an explicitly supplied dataset. No automatic crawling, writing, checkout, network, model or live execution route exists. Public synthetic tests do not authorize transfer of a private corpus, request trace, document names or aggregate results if those disclose nonpublic information.
