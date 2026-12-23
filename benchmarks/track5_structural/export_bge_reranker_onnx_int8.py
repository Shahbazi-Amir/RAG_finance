"""Offline BGE reranker export. Separate subprocess stages release large models between steps."""
import argparse
import fcntl
import json
from pathlib import Path
import subprocess
import sys
import tempfile

import run_e42_local_bge_reranker as e42
from build_isolated_index import file_hash
from run_e32b_pilot import load

MODELS = e42.ROOT / 'tmp/models'
FP32 = MODELS / 'bge_reranker_v2_m3_fp32/model.onnx'
INT8 = MODELS / 'bge_reranker_v2_m3_int8/model_int8.onnx'
IO_NAMES = ('input_ids', 'attention_mask')


def local_model(threads):
    torch, _ = e42.runtime('cpu', threads)
    from transformers import AutoModelForSequenceClassification, AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(e42.SNAPSHOT, local_files_only=True, trust_remote_code=False)
    model = AutoModelForSequenceClassification.from_pretrained(
        e42.SNAPSHOT, local_files_only=True, use_safetensors=True, trust_remote_code=False,
        torch_dtype=torch.float32, attn_implementation='eager').eval()
    return torch, tokenizer, model


def model_assets():
    observed = {name: file_hash((e42.SNAPSHOT / name).resolve(strict=True)) for name in e42.MODEL_FILES}
    pinned = load(e42.HERE / 'spec04e1b_results.json')['part_b']['checkpoint_identity']['model_sha256']
    if observed != pinned:
        raise ValueError('Cached FP32 model bytes differ from the pinned checkpoint')
    return observed


def artifact_files(path):
    """Read only graph metadata, without loading the external weights into protobuf."""
    import onnx

    model = onnx.load_model(str(path), load_external_data=False)
    locations = {entry.value for tensor in model.graph.initializer
                 for entry in tensor.external_data if entry.key == 'location'}
    files = [path]
    for location in sorted(locations):
        weight = (path.parent / location).resolve(strict=True)
        if not weight.is_relative_to(path.parent.resolve()) or not weight.is_file():
            raise ValueError(f'Invalid ONNX external-data reference: {location}')
        files.append(weight)
    return files


def describe(path):
    files = artifact_files(path)
    return {'graph_mb': path.stat().st_size / 1e6,
            'total_mb': sum(p.stat().st_size for p in files) / 1e6, 'external_files': len(files) - 1}


def publish(path, build):
    if path.exists():
        print(json.dumps({'reused': str(path), **describe(path)}), flush=True)
        return
    if path.parent.exists():
        raise FileExistsError(f'Incomplete model directory: {path.parent}')
    with tempfile.TemporaryDirectory(prefix='.e42b-', dir=MODELS) as tmp:
        staged = Path(tmp) / path.parent.name
        staged.mkdir()
        target = staged / path.name
        build(target)
        print(json.dumps({'model': str(path), **describe(target)}), flush=True)
        staged.rename(path.parent)


def export_fp32(path, threads):
    import onnx

    model_assets()
    torch, tokenizer, model = local_model(threads)

    class Logits(torch.nn.Module):
        def __init__(self):
            super().__init__()
            self.model = model

        def forward(self, input_ids, attention_mask):
            return self.model(input_ids=input_ids, attention_mask=attention_mask, return_dict=True).logits

    wrapper = Logits().eval()
    inputs = tokenizer(['What is a budget?', 'What is saving?'],
                       ['A plan for expenses.', 'Setting money aside for a future goal.'],
                       padding=True, return_tensors='pt')
    axes = {name: {0: 'batch', 1: 'sequence'} for name in IO_NAMES}
    axes['logits'] = {0: 'batch'}
    with torch.no_grad():
        # PyTorch legacy export emits sidecars for >2 GiB when given a real file path.
        torch.onnx.export(wrapper, tuple(inputs[n] for n in IO_NAMES), str(path),
                          input_names=list(IO_NAMES), output_names=['logits'],
                          opset_version=17, dynamic_axes=axes, do_constant_folding=True)
    onnx.checker.check_model(str(path))
    if len(artifact_files(path)) < 2:
        raise ValueError('Expected external data for the >2 GiB FP32 checkpoint')


def quantize(path):
    import onnx
    from onnxruntime.quantization import QuantType, quantize_dynamic

    quantize_dynamic(str(FP32), str(path), weight_type=QuantType.QUInt8,
                     op_types_to_quantize=['MatMul'], use_external_data_format=True)
    onnx.checker.check_model(str(path))
    graph = onnx.load_model(str(path), load_external_data=False).graph
    quantized = sum(node.op_type == 'MatMulInteger' for node in graph.node)
    layers = load(e42.SNAPSHOT / 'config.json')['num_hidden_layers']
    if quantized < 6 * layers:
        raise ValueError(f'Only {quantized} MatMuls quantized; the encoder projections must be constant weights')
    print(json.dumps({'quantized_matmuls': quantized}), flush=True)


def session(path, threads):
    import onnxruntime as ort

    options = ort.SessionOptions()
    options.intra_op_num_threads = threads
    options.inter_op_num_threads = 1
    options.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
    return ort.InferenceSession(str(path), sess_options=options, providers=['CPUExecutionProvider'])


def smoke(threads):
    import numpy as np

    jobs, chunks, _, _ = e42.prepare('n100')
    job = e42.stratified_20(jobs)[0]
    questions = [job['question']] * 3
    excerpts = [chunks[cid]['content'] for cid in job['bge_bm25_100'][:3]]
    torch, tokenizer, model = local_model(threads)
    tokens = tokenizer(questions, excerpts, padding=True, truncation=True, max_length=512, return_tensors='pt')
    with torch.no_grad():
        fp32 = model(**{name: tokens[name] for name in IO_NAMES}).logits.reshape(-1).cpu().numpy()
    del model
    runner = session(INT8, threads)
    values = runner.run(['logits'], {name: tokens[name].numpy() for name in IO_NAMES})[0].reshape(-1)
    if fp32.shape != (3,) or values.shape != (3,) or not np.isfinite(fp32).all() or not np.isfinite(values).all():
        raise ValueError('The smoke test requires three finite logits from each model')
    delta = np.abs(fp32 - values)
    print(json.dumps({'smoke_pairs': 3, 'fp32': fp32.tolist(), 'int8': values.tolist(),
                      'max_abs_diff': float(delta.max()), 'mean_abs_diff': float(delta.mean()),
                      'rank_order_equal': bool(np.array_equal(np.argsort(-fp32), np.argsort(-values))),
                      'fp32_model': describe(FP32), 'int8_model': describe(INT8)}, indent=2), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--threads', type=int, default=3)
    parser.add_argument('--stage', choices=('all', 'fp32', 'int8', 'smoke'), default='all')
    args = parser.parse_args()
    if args.threads < 1:
        parser.error('--threads must be positive')
    if args.stage == 'all':
        for stage in ('fp32', 'int8', 'smoke'):
            subprocess.run([sys.executable, '-B', str(Path(__file__).resolve()),
                            '--stage', stage, '--threads', str(args.threads)], check=True)
        return
    MODELS.mkdir(parents=True, exist_ok=True)
    with (MODELS / '.bge_reranker_e42b.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        e42.verify_frozen()
        if args.stage == 'fp32':
            publish(FP32, lambda path: export_fp32(path, args.threads))
        elif args.stage == 'int8':
            publish(INT8, quantize)
        else:
            smoke(args.threads)
        e42.verify_frozen()


if __name__ == '__main__':
    main()
