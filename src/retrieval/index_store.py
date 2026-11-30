"""Save and load the search index: data/index/chunks.json + embeddings.npy."""
import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np

CHUNKS = "chunks.json"
VECTORS = "embeddings.npy"


@dataclass
class Index:
    chunks: list[dict]
    vectors: np.ndarray
    model: str = ""


def save_index(index_dir: Path, chunks: list[dict], vectors: np.ndarray, model: str) -> None:
    index_dir = Path(index_dir)
    index_dir.mkdir(parents=True, exist_ok=True)
    if len(chunks) != len(vectors):
        raise ValueError("chunks and vectors differ in length")
    payload = {"embedding_model": model, "chunks": chunks}
    (index_dir / CHUNKS).write_text(json.dumps(payload, ensure_ascii=False, indent=2),
                                    encoding="utf-8")
    np.save(index_dir / VECTORS, vectors.astype(np.float32))


def index_exists(index_dir: Path) -> bool:
    return (Path(index_dir) / CHUNKS).exists() and (Path(index_dir) / VECTORS).exists()


def load_index(index_dir: Path) -> Index:
    index_dir = Path(index_dir)
    if not index_exists(index_dir):
        raise FileNotFoundError(
            f"No index in {index_dir}. Run: python pipelines/build_index.py")
    payload = json.loads((index_dir / CHUNKS).read_text(encoding="utf-8"))
    vectors = np.load(index_dir / VECTORS)
    return Index(payload["chunks"], vectors, payload.get("embedding_model", ""))
