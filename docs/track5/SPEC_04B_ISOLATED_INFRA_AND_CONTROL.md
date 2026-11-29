# SPEC-04B — Isolated infrastructure and frozen V4 control

**PASS** · One excluded warmup and 100 live locked Development queries.

The builder cloned the frozen SQLite snapshot into a new Track 5 scratch root, renamed its local collection metadata and directory, and copied the three pinned BM25 inputs byte for byte. The worker used a private copy of that isolated collection, verified the frozen logical point/vector/payload digest at startup, and reused its handle. Retrieval, Qdrant scores, sparse scoring, the 100 ONNX pairs and Context assembly were unchanged. No structural chunking, same-Locator retrieval, or later experiment ran.

| Gate | Expected | Observed | Result |
|---|---|---|---|
| Hybrid100 macro Recall | 0.845000 | 0.845000 | PASS |
| Final Recall@10 and MRR@10 | 0.729000 / 0.632984 | 0.729000 / 0.632984 | PASS |
| Individual healthy N=100 | no loss across 59 | 0/59 losses | PASS |
| Healthy N=399 roster | 212 frozen IDs | 212 verified IDs | PASS — roster only |
| Ordered Top-10 and Context | 100/100 each | 100/100 and 100/100 | PASS |
| Full stage rankings | exact SPEC-03D parity | Exact | PASS |
| Live total mean / p50 / p95 ms | capture required | 23507.050 / 23089.573 / 30005.874 | PASS — recorded |
| Peak RSS MB | capture required | 2015.887 | PASS — recorded |
| Storage and rollback | no source changes | 17 source files hash matched; isolated collection and scratch removed | PASS |

Final Recall@1 / @3 / @5 was 0.328333 / 0.533333 / 0.645333. Startup took 30569.431 ms and the excluded warmup took 22336.542 ms. Peak RSS is the worker-process high-water mark. The timings characterize the control on this host. A matched candidate latency budget comparison remains future work.

The physical collection was `track5_04b_control_f0485a313a92`. Its temporary data was under `benchmarks/track5_structural/index_f0485a313a92_0wajyhx_/qdrant_f0485a313a92`; lexical artifacts were under `index_f0485a313a92_0wajyhx_/bm25_f0485a313a92` in that directory's sibling path within the same scratch root. After the worker closed, the drill deleted the isolated collection and verified its absence, then removed the isolated Qdrant and lexical storage. The verifier checked baseline hashes before and after teardown and confirmed the frozen reference remains available. The frozen SHA-256 qrels identity is `42216f67665cfc50697789dffe4eb550839ee22bcbfc0489accc407519dad4d1`. Historical C056 Test was outside the run.

Verify the committed observations, summary, and report with `python3 -B benchmarks/track5_structural/verify_gates.py --check`. Candidate verification accepts `--mode candidate --rows <jsonl> --expected <jsonl> --rollback <receipt>` and prints machine-readable results. Expected parity defaults to frozen V4. Candidate mode reports N=299 separately when present and a query-weighted N=399 rollup when all rows are provided. Latency and RSS are measured gates here. Adoption requires a separate matched budget check.

**Supervisor handoff** · Approve SPEC-04C explicitly before structural experiments.
