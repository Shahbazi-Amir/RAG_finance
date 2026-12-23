"""Build and smoke-test a host-specific ORT-optimized V5 reranker graph offline."""
import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile
import time

from export_bge_reranker_onnx_int8 import INT8, artifact_files
from run_e42b_onnx_int8_parity import e42, local_scorer
from run_e32b_pilot import load, save
from run_spec03c import canonical, sha

CACHE = INT8.parent / 'ort_optimized'
GRAPH = 'model_int8.opt.onnx'


def host_features():
    if sys.platform == 'linux':
        lines = (line.partition(':') for line in Path('/proc/cpuinfo').read_text().splitlines())
        flags = [set(values.split()) for name, _, values in lines if name.strip().lower() in ('flags', 'features')]
        return sorted(set.intersection(*flags)) if flags else []
    if sys.platform == 'darwin':
        output = subprocess.run(['sysctl', '-a', 'machdep.cpu'], capture_output=True, text=True)
        return sorted({flag for line in output.stdout.splitlines()
                       if '.features:' in line.lower() for flag in line.split(':', 1)[1].split()})
    return []


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def model_hashes(path):
    return {str(f.relative_to(path.parent)): digest(f) for f in artifact_files(path)}


def source_hashes(source, cache):
    stamp = []
    for path in artifact_files(source):
        state = path.stat()
        stamp.append([str(path), state.st_dev, state.st_ino, state.st_size, state.st_mtime_ns, state.st_ctime_ns])
    receipt = cache / f'.source-{sha(canonical(stamp))}.json'
    if not receipt.exists():
        save(receipt, model_hashes(source))
    return load(receipt)


def cpu_session(path, threads, *, optimized=False, save_to=None):
    import onnxruntime as ort

    opts = ort.SessionOptions()
    opts.intra_op_num_threads = threads
    opts.inter_op_num_threads = 1
    opts.graph_optimization_level = (ort.GraphOptimizationLevel.ORT_DISABLE_ALL if optimized
                                     else ort.GraphOptimizationLevel.ORT_ENABLE_ALL)
    if save_to:
        opts.optimized_model_filepath = str(save_to)
    return ort.InferenceSession(str(path), sess_options=opts, providers=['CPUExecutionProvider'])


def cached_session(threads, source=INT8, cache=CACHE):
    import onnxruntime as ort

    identity = {'schema': 1, 'ort': ort.__version__, 'platform': sys.platform,
                'machine': platform.machine(), 'cpu_features': host_features()}
    # macOS workspace sandboxes can deny sysctl. In that case bind to this host.
    if not identity['cpu_features']:
        identity['local_host'] = platform.node()
        if not identity['local_host']:
            raise RuntimeError('Cannot identify the host required to pin the optimized graph')
    cache.parent.mkdir(parents=True, exist_ok=True)
    with (cache.parent / f'.{cache.name}.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        cache.mkdir(exist_ok=True)
        identity['source'] = source_hashes(source, cache)
        directory = cache / sha(canonical(identity))
        path = directory / GRAPH
        if directory.exists():
            if load(directory / 'binding.json') != identity or not path.is_file():
                raise ValueError(f'Invalid ORT optimized cache entry: {directory}')
        else:
            with tempfile.TemporaryDirectory(prefix='.build-', dir=cache) as tmp:
                staged = Path(tmp) / 'entry'
                staged.mkdir()
                # ORT 1.16 preserves external initializer locations in the serialized graph.
                for weights in artifact_files(source)[1:]:
                    link = staged / weights.relative_to(source.parent.resolve())
                    link.parent.mkdir(parents=True, exist_ok=True)
                    try:
                        os.link(weights, link)
                    except OSError:
                        shutil.copyfile(weights, link)
                # Release the optimizing session before loading the serialized graph.
                cpu_session(source, threads, save_to=staged / GRAPH)
                artifact_files(staged / GRAPH)
                save(staged / 'binding.json', identity)
                staged.rename(directory)
        return cpu_session(path, threads, optimized=True), path


def scorer(threads, batch_size):
    return local_scorer(threads, batch_size, lambda: cached_session(threads)[0])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--threads', type=int, default=3)
    parser.add_argument('--phase', choices=('baseline', 'optimized'), required=True)
    parser.add_argument('--reference', type=Path, help='Baseline smoke JSON to compare against')
    args = parser.parse_args()
    if args.threads < 1:
        parser.error('threads must be positive')
    jobs, chunks, _, _ = e42.prepare('n100')
    job = jobs[0]
    ids = job['bge_bm25_100'][:3]
    timing = {}

    def factory():
        started = time.perf_counter()
        if args.phase == 'baseline':
            runner, path = cpu_session(INT8, args.threads), INT8
        else:
            runner, path = cached_session(args.threads)
        timing.update(startup_s=time.perf_counter() - started, graph=str(path))
        return runner

    started = time.perf_counter()
    score = local_scorer(args.threads, 16, factory)
    scorer_startup = time.perf_counter() - started
    logits = score(job['question'], [chunks[cid]['content'] for cid in ids])
    report = {**timing, 'scorer_startup_s': scorer_startup,
              'total_mb': sum(p.stat().st_size for p in artifact_files(Path(timing['graph']))) / 1e6,
              'logits': logits}
    if args.reference:
        reference = load(args.reference)
        error = max(abs(a - b) for a, b in zip(logits, reference['logits'], strict=True))
        if not error < 1e-4:
            raise ValueError(f'Optimized graph logit parity failed: {error:g}')
        report['max_abs_diff'] = error
    print(json.dumps(report))


if __name__ == '__main__':
    main()
