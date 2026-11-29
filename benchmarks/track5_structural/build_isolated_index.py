"""Construct and tear down an isolated, named Qdrant/BM25 control snapshot."""
from contextlib import contextmanager
import hashlib
import json
from pathlib import Path
import shutil
import tempfile
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DENSE = ROOT / "data/phase2/index/dense_index_v1/qdrant"
SPARSE = ROOT / "data/phase2/index/sparse_index_v1"
BASE = ROOT / "benchmarks/baseline_v1"
ORIGINAL = "rag_finance_phase2_dense_v1"
LEXICAL = ("sparse_configuration_v1.json","sparse_documents_v1.jsonl","sparse_postings_v1.jsonl")
SPARSE_ANCHOR = b'    sparse_dir = root / "data/phase2/index/sparse_index_v1"'


def file_hash(path):
    if path.is_symlink() or path.stat().st_mode&511 == 384:
        raise ValueError(f"Refusing protected or indirect input {path}")
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def fingerprint():
    result = {}
    for root in (DENSE, SPARSE, BASE):
        if root.resolve()!=root or root.is_symlink():
            raise ValueError(f"Protected root resolves elsewhere: {root}")
        for path in sorted(root.rglob("*")):
            if path.is_symlink():
                raise ValueError(f"Symlink in protected root {path}")
            if path.is_file():
                result[str(path.relative_to(ROOT))]=file_hash(path)
    return result


def identity(files):
    relevant={k:v for k,v in files.items() if k.startswith((
        str(DENSE.relative_to(ROOT))+"/",str(SPARSE.relative_to(ROOT))+"/")) and not k.endswith("/.lock")}
    raw=json.dumps({"schema":"track5-control-clone-v1","sources":relevant},
                   sort_keys=True,separators=(",",":")).encode()
    return hashlib.sha256(raw).hexdigest()


def assert_isolated(path,root):
    if path.resolve()!=path or root.resolve()!=root or not path.is_relative_to(root):
        raise ValueError(f"Unexpected isolated path {path}")
    if not root.is_relative_to(HERE) or any(path.is_relative_to(x) for x in (DENSE,SPARSE,BASE)):
        raise ValueError("Output overlaps a protected root")


@contextmanager
def build(files, *, namespace="track5_04b_control", structure=None):
    """Disk clone preserves point/vector ordering, with a new local collection name."""
    from qdrant_client import QdrantClient

    digest=identity(files)
    if namespace not in {"track5_04b_control","track5_04c_control","track5_04c_structure","track5_04d_lexical"}:
        raise ValueError("Unapproved collection namespace")
    if (namespace in {"track5_04c_structure","track5_04d_lexical"})!=(structure is not None):
        raise ValueError("Structural namespace requires its bound layout")
    layout = None
    if structure is not None:
        layout=json.dumps(structure,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()
        digest=hashlib.sha256((digest+"|"+hashlib.sha256(layout).hexdigest()).encode()).hexdigest()
    tag=digest[:12]
    collection=f"{namespace}_{tag}"
    with tempfile.TemporaryDirectory(prefix=f"index_{tag}_",dir=HERE) as directory:
        root=Path(directory).resolve()
        dense=root/f"qdrant_{tag}"
        lexical=root/f"bm25_{tag}"
        assert_isolated(dense,root)
        assert_isolated(lexical,root)
        shutil.copytree(DENSE,dense,ignore=shutil.ignore_patterns(".lock"))
        metadata_path=dense/"meta.json"
        metadata=json.loads(metadata_path.read_bytes())
        if set(metadata["collections"])!={ORIGINAL} or metadata.get("aliases"):
            raise ValueError("Unexpected frozen collection inventory")
        (dense/"collection"/ORIGINAL).rename(dense/"collection"/collection)
        metadata["collections"][collection]=metadata["collections"].pop(ORIGINAL)
        metadata_path.write_text(json.dumps(metadata),encoding="utf-8")
        lexical.mkdir()
        for name in LEXICAL:
            source=SPARSE/name
            dest=lexical/name
            shutil.copyfile(source,dest)
            if file_hash(dest)!=files[str(source.relative_to(ROOT))]:
                raise ValueError(f"Lexical copy differs for {name}")
        if layout is not None:
            (lexical/f"structure_{tag}.json").write_bytes(layout)
        client=QdrantClient(path=str(dense))
        try:
            found=[entry.name for entry in client.get_collections().collections]
            if found!=[collection] or client.count(collection,exact=True).count!=3488:
                raise ValueError("Isolated collection did not reload")
        finally:
            client.close()
        receipt=dict(digest=digest,tag=tag,collection=collection,storage_relative=str(dense.relative_to(HERE)),
                     lexical_relative=str(lexical.relative_to(HERE)),points=3488,
                     method="SQLite snapshot clone with local metadata rename and frozen BM25 copy")
        if layout is not None:
            receipt["structure_sha256"]=hashlib.sha256(layout).hexdigest()
        try:
            yield dense,lexical,collection,receipt
        finally:
            client=QdrantClient(path=str(dense))
            try:
                client.delete_collection(collection)
                receipt["collection_absent_after_deactivate"]=not client.collection_exists(collection)
            finally:
                client.close()
    receipt["isolated_storage_removed"]=not root.exists()


@contextmanager
def redirect(exp, dense, lexical, collection):
    """Bind the unchanged V4 worker to this clone only, with no baseline client."""
    import qdrant_client

    pinned=exp.baseline.pinned
    constructor=qdrant_client.QdrantClient
    copytree=shutil.copytree

    def source(path,digest):
        raw=pinned(path,digest)
        if path==exp.baseline.ENGINE:
            if raw.count(SPARSE_ANCHOR)!=1:
                raise ValueError("Sparse anchor mismatch")
            raw=raw.replace(SPARSE_ANCHOR,f"    sparse_dir = Path({str(lexical)!r})".encode(),1)
        return raw

    def copy(src,dst,*args,**kwargs):
        if Path(src)==DENSE:
            destination=Path(dst)
            # The existing adapter creates a private worker copy. Both data paths
            # stay inside the owned Track 5 scratch directory.
            assert_isolated(destination,dense.parent)
            src=dense
        return copytree(src,dst,*args,**kwargs)

    class BoundClient:
        def __init__(self, *, path):
            assert_isolated(Path(path),dense.parent)
            self.client=constructor(path=path)

        @staticmethod
        def name(value):
            if value!=ORIGINAL:
                raise ValueError("Unexpected logical collection requested")
            return collection

        def count(self, collection_name, *args, **kwargs):
            return self.client.count(self.name(collection_name),*args,**kwargs)

        def retrieve(self, collection_name, *args, **kwargs):
            return self.client.retrieve(self.name(collection_name),*args,**kwargs)

        def query_points(self, collection_name, *args, **kwargs):
            return self.client.query_points(self.name(collection_name),*args,**kwargs)

        def close(self):
            self.client.close()

    # Using a closed-over factory prevents a write to any baseline Qdrant storage.
    factory=tempfile.TemporaryDirectory
    def worker_directory(*args, **kwargs):
        kwargs["dir"]=dense.parent
        return factory(*args,**kwargs)

    with patch.object(exp.baseline,"pinned",source), patch.object(qdrant_client,"QdrantClient",BoundClient), \
         patch.object(shutil,"copytree",copy), patch.object(tempfile,"TemporaryDirectory",worker_directory):
        yield
