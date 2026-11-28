# Track 2 Speed Benchmark Summary (`RAG_finance` / NB23 V4)

- **Branch:** `bench/baseline-latency-recall` (branched from `rag-phase2` @ `1e43edcab922f143e2314f171f641f6235330e6a`)
- **Final Interleaved Verification Commit:** `9d0c4471ed8dbcf15624d1402d9d601c01cb5b6d`
- **Status:** `ACHIEVED`
- **Production Rollout Note:** Zero edits were made to `src/**`, `app.py`, `rag-phase2`, or `RAG_finance_app`. Rollout of Qdrant snapshot reuse into `RAG_finance_app/infra/nb23-v4/` is queued for Codex-1 after `SPEC-P3-11` via Control Room.

## Summary of Verified Experiments

| Stage / Spec | Scope | Key Measured Result | Decision / Verdict |
| :--- | :--- | :--- | :--- |
| **SPEC-01 / SPEC-01B** | `N=100` (fast-gate) & `N=399` (snapshot) | `N=100` baseline: `mean=20,131.495 ms`, `p50=18,836.515 ms`, `p95=28,584.870 ms`; `Recall@10` pre/post/final: `0.660333 / 0.689000 / 0.729000`; `MRR@10`: `0.568437 / 0.631071 / 0.632984`. Bottlenecks: ONNX Rerank (~64%) and Dense (~26%). | Locked Track 2 baseline (`Recall_new >= Recall_baseline`). |
| **SPEC-02A** | `intra_op_num_threads` sweep (`2`, `4`, `8`) | Exact parity (`5/5` Top-10 & Context hash, `0.0` Recall delta), no speed gain over `4` threads. | Lock `intra_op_num_threads=4`. |
| **SPEC-02B & SPEC-02C** | Worker-owned Qdrant snapshot reuse (`N=100` + `N=15` paired interleaved AB/BA) | In `N=15` AB/BA: `15/15` wins for B; `t_total_ms` mean/p50 improved from `35,752.989 / 32,323.987 ms` to `27,091.608 / 27,944.314 ms` (`24.395%` mean / `26.962%` median speedup); Dense mean fell by `9,517.603 ms` (`99.989%`); `15/15` Top-10 & Context hash match; `0.0` Recall delta; peak RSS `1,454.739 -> 1,539.043 MB` (`+84.304 MB`). | `ADOPT_FOR_PRODUCTION_TRACK` |
| **SPEC-02D** | ONNX reranker `batch_size` `4 -> 2` (`N=5` AB/BA) | Median rerank speedup `-1.006%`, median total speedup `-0.345%` (`2/5` wins); post-rerank Top-10 & Context hash parity `0/5`. | `HOLD_RERANK_CURRENT_CONFIG` (`batch_size=4`). |
| **SPEC-02E & SPEC-02F** | ONNX rerank sub-stage & CPU operator profile (`N=5`, `batch=4`, `4` threads) | ONNX inference took `98.316%` of rerank (`tokenizer+pad` `1.456%`); `DynamicQuantizeMatMul` + `MatMulIntegerToFloat` took `72.046%` of ORT inference (`profiled rerank mean/p50: 17,954.073 / 17,226.129 ms`); `5/5` parity. | Keep current ONNX reranker config; move to Track 4 (Recall & Danesh-Bonyan). |
