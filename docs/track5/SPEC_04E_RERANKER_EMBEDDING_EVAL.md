# SPEC-04E — Reranker-first and isolated embedding evaluation

**HOLD_BASELINE.** Offline preflight passed Frozen V4 integrity and control parity. Model evaluation stopped before Stage 1 because the local inventory contained no alternate ONNX reranker ready for evaluation and no alternate multilingual embedding suitable for Stage 2. The verdict keeps the control in service pending candidate evaluation.

## Frozen control

The SPEC-03D rank trace matches its registered SHA-256. All 100 rows matched the clean SPEC-04B control for ordered Hybrid100, final result and Context hash. The pinned gold byte and logical qrels digests passed. The 04C and 04D experimental arms and historical C056 were excluded.

| N=100 metric | Frozen V4 | Stage 1 | Stage 2 standalone | Stage 2 paired |
|---|---:|---|---|---|
| Hybrid100 | 0.845000 | Unmeasured | Unmeasured | Unmeasured |
| Final Recall@1 | 0.328333 | Unmeasured | Unmeasured | Unmeasured |
| Final Recall@3 | 0.533333 | Unmeasured | Unmeasured | Unmeasured |
| Final Recall@5 | 0.645333 | Unmeasured | Unmeasured | Unmeasured |
| Final Recall@10 | 0.729000 | Unmeasured | Unmeasured | Unmeasured |
| MRR@10 | 0.632984 | Unmeasured | Unmeasured | Unmeasured |
| Healthy-query drops | 0/59 | Unmeasured | Unmeasured | Unmeasured |
| Total mean (ms) | 23507.050 | Unmeasured | Unmeasured | Unmeasured |
| Total p50 (ms) | 23089.573 | Unmeasured | Unmeasured | Unmeasured |
| Total p95 (ms) | 30005.874 | Unmeasured | Unmeasured | Unmeasured |
| Peak RSS (MB) | 2015.887 | Unmeasured | Unmeasured | Unmeasured |

Control time and RSS come from the archived live SPEC-04B retrieval-through-Context run, with warmup excluded. SPEC-04E performed no live timing run.

The 40 audited pairs were inside Hybrid100 and outside its initial Top-10. Frozen V4's final Top-10 recovered 13 of those 40. Separately, 28 covered pairs were outside Frozen V4's final Top-10. The JSON preserves both pair sets. Candidate recovery is unmeasured.

## Model preflight and stage status

| Model | Cached revision | License | Local evidence and disposition |
|---|---|---|---|
| BAAI/bge-reranker-v2-m3 | `953dc6f6f85a1b2dbfca4c34a2796e7dde08d41e` | Apache-2.0 | Safetensors and tokenizer in cache. No cached ONNX export. Stage 1 did not run. |
| cross-encoder/mmarco-mMiniLMv2-L12-H384-v1 | `1427fd652930e4ba29e8149678df786c240d8825` | Apache-2.0 | Q8 AVX2 ONNX artifact is the Frozen V4 incumbent. |
| intfloat/multilingual-e5-small | `614241f622f53c4eeff9890bdc4f31cfecc418b3`, `c007d7ef6fd86656326059b28395a7a03a7c5846` | MIT | The former is the Frozen V4 revision. The latter is another revision of the same model. |
| sentence-transformers/all-MiniLM-L6-v2 | `c9745ed1d9f207416be6d2e6f8de32d1f16199bf` | Apache-2.0 | Publisher identifies the model as English. |

License and language sources. [BAAI model](https://huggingface.co/BAAI/bge-reranker-v2-m3/tree/953dc6f6f85a1b2dbfca4c34a2796e7dde08d41e) · [mMARCO model](https://huggingface.co/cross-encoder/mmarco-mMiniLMv2-L12-H384-v1/tree/1427fd652930e4ba29e8149678df786c240d8825) · [E5 model](https://huggingface.co/intfloat/multilingual-e5-small/tree/614241f622f53c4eeff9890bdc4f31cfecc418b3) · [English MiniLM](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/tree/c9745ed1d9f207416be6d2e6f8de32d1f16199bf)

Local packages were ONNX Runtime 1.16.3, PyTorch 2.2.2, Transformers 4.53.2 and qdrant-client 1.18.0. The Python onnx and optimum packages were absent. Preflight used the local-artifact scope and performed no model downloads or conversion.

Stage 2 standalone and paired evaluations did not run. No isolated Qdrant collection or lexical scratch was created. No candidate had measured N=100 results against Hybrid100 ≥0.920, Final Recall@10 ≥0.850 or the 0/59 health gate. N=299 and N=399 were not triggered. The N=399 Final Recall@10 ≥0.750 and 0/212 health gates remain untested.

## Integrity and reproduction

All 17/17 protected reference SHA-256 hashes matched the registered SPEC-04B values and matched before and after preflight. The JSON includes both hash maps and records that there was no experimental scratch or collection to remove. Production, frozen inputs and prior experimental artifacts received no edits. The two pre-existing notebooks/phase2 files remained untouched and untracked.

Run `python3 -B benchmarks/track5_structural/run_spec04e_preflight.py` to recompute the control and inventory. [Machine-readable preflight receipt](../../benchmarks/track5_structural/spec04e_results.json)
