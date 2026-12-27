# Bounded navigation and explicit applicability: candidate 3

**Status:** experimental repair after the [Rainframe reader trial](../eval/rainframe/RESULTS.md), with new generic structural diagnostics. Not a post-fix reader result or a final schema decision.

## Defects

Both indexed Rainframe readers attempted to open the full generated index and exceeded their context allowance. One original indexed query led to relevant evidence; the repaired engine's reserve query returned four irrelevant release/sandbox notes, even though the notes honestly expressed their limitations, and the reader recovered by literal search. Good provenance and retrieval scores are not synonymous.

## 1. Static, bounded navigation

The smaller [generated directory](../examples/logbook/BROWSE_PAGES/INDEX.md) is the new first stop, not the legacy monolithic index. It starts with topic names and counts. Topic pages list record IDs, statuses, short titles, and links to exact original line ranges. A large topic or large topic directory has next/previous links. Every record appears once; links and ID are never trimmed to satisfy the budget. Very long titles are explicitly shortened, and an impossible intact item/page budget fails rather than omitting it. These are byte budgets per rendered UTF-8 page (not tokens, all pages combined, UI overhead, or actual model context).

```sh
python3 -B aica.py browse-pages --check
python3 -B aica.py --dataset /path/to/owned/dataset browse-pages --write --bytes 2200
```

Write creates the named direct-child directory only if absent or empty; it will not overwrite existing files. Use `--directory <new-name>` to regenerate changed pages, review and replace the old generated set deliberately. Check with matching `--bytes` and directory. Explicit write is a local projection operation, not a task on the original evidence. Existing `browse`/monolith remains historical-compatible but is no longer the recommended first entry. Use local file links or CLI when supported. Content-derived navigation does not prove source meaning or task readiness.

Structural diagnostics traverse all links, 600 synthetic illustrative records / 73 topics under 800 bytes/page, verify exact source spans and ensure every topic and record reachable once, test reordering and stale/missing pages. Applying the new navigation projection (without altering the frozen records) to Rainframe yields 16 pages, a 369-byte first page and max 2,088 bytes/page instead of a 24,199-byte monolith. That measured reduction is page size, not demonstrated reader benefit.

## 2. Explicit declared applicability

Old free-text scopes remain intact and are never automatically promoted. Optional `scope_tags` on each record is a mapping from dimension name to one or both of the following:

```json
{
  "scope_tags": {
    "release": {"include": ["2.1"], "exclude": ["1.9"]},
    "environment": {"include": ["fixture"]}
  }
}
```

A nonempty include-list declares the enumerated applicable values on that dimension. An exclude-list explicitly marks inapplicability; a list of exclusions alone cannot certify other values. No declaration means unknown, even if a version is mentioned in scope/disclaiming prose. Bind several requested dimensions using repeated `--scope release=2.1 --scope environment=fixture`. Dimensions are exact keys and values compare case-insensitively; inconsistent/duplicate values fail. Values are discrete, not version ranges, parsed dates or logical predicates.

The scoped query experiment uses field-aware lexical ranking across **all positive hits**, then prioritizes explicit matches over unknown and out-of-scope before the top cap. The same bound evidence capsule and required-context relations apply, even if a declared guard has different scope. Exact ID, acquisition family, or source/span bypass seed reordering; their scope is still labeled. `--scope-review unknown` or `--scope-review out_of_scope` prioritizes review of other candidates. Compare unscoped query and ordinary source search when coverage is incomplete. Unknown-scope records are not silently filtered out; corpus, candidate, returned and omitted counts are exposed by scope class. Out-of-scope does not mean experimental failure. When no declared match was returned, the response says so, even if it returned related material. A declared match is not confirmation, source entailment, a promotion of historical/open status, or authority to act. This experimental path does not use vector ranking or reinterpret legacy prose. Curators need independently checked scope declarations; unregistered/misdeclared scope is still a failure mode.

```sh
# Existing example has no typed declarations and will report unknown.
python3 -B aica.py query "column order" --scope release=3 --top 2
python3 -B aica.py query "column order" --scope release=3 --scope-review unknown
```

The generic diagnostics deliberately use 75 lexically attractive competitors, typed exclusion, missing metadata, combined dimensions, exact historical targets, guard scope and tiny budgets. The one declared match is promoted before the top cap, without changing its open status. Both unknown and excluded candidates remain inspectable; a lexical query with no positive hits returns insufficient even when some records declare the requested scope. The frozen Rainframe corpus and labels were not edited to add typed tags. No new independent task has scored this candidate, and no benefit from automated metadata annotation is claimed.

## Next independent test

Freeze a disjoint corpus with reviewed declarations and withheld labels. Compare plain, prior AICA and new AICA under identical shell and files-only conditions. Measure source discovery, exact support, abstention, duplicate work avoidance, actual tool uptake and authoring burden; deliberately include unknown and inconsistent declarations. A correct query route is only an intermediate outcome. A successor must actually resume work from a prior handoff and independently verify the outcome. Keep original sources, the prior frozen benchmark and its scoring revisions immutable.
