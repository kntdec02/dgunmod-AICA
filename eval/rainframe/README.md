# Rainframe: frozen public synthetic reader evaluation

The **[readable result](RESULTS.md)** is the primary report. It preserves successful evidence retrieval on both arms, one useful query route, one failed scope ranking, and one execution approval confound. [Frozen protocol](PROTOCOL.md), [pairing](PAIRS.json), [content lock](FROZEN.json) and [machine-grade results](RESULTS.json) are available directly. The prior lost Folio run remains separately documented in [FOLIO_PRIOR.md](FOLIO_PRIOR.md).

The original synthetic package (227 files) and exactly the two engine files from each historical revision (4 files) are retained in a compressed text transport to avoid hundreds of repository updates. The [manifest](bundle-manifest.json) names every member and its digest, and binds the compressed bytes. The compressed bytes use ZIP's fixed member metadata and sorted names. The numbered Base64 parts concatenate without gaps; the replay tool decodes and checks every member and the readable mirror records before running.

From AICA root:

```sh
python3 -B eval/rainframe/replay.py
```

This checks both historical engine hashes against the frozen lock, runs five coordinator controls, reconstructs the declared participant rooms using the preserved receipts, and reproduces all four recorded scorer reports. It executes only the saved, reviewed, benign synthetic garden utility proposals and independent local harness controls. P3D's blocked original execution remains unmeasured. Do not reattempt denied participant jobs. No LLM/provider, network, target data, or original reader session is used.

To inspect the exact original fixture, engine copies, generator, submitted proposals and grading code without executing them, choose a new destination:

```sh
python3 -B eval/rainframe/replay.py --extract rainframe-recovered
```

The extracted `trial/README.md` contains the original coordinator commands. Its `sealed` tests and reserve labels are now **public** and must not be reused as independent held-out questions. The scorer replay reproduces finite judgments from frozen artifacts, not the original agents' reasoning or fresh-session isolation. Keep separate source snapshots for any later repair comparisons.
