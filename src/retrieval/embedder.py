"""Multilingual sentence embeddings (German and English), loaded once per process."""
from functools import lru_cache

import numpy as np


@lru_cache(maxsize=2)
def _model(name: str):
    from sentence_transformers import SentenceTransformer   # heavy import, only when needed
    return SentenceTransformer(name, device="cpu")


class Embedder:
    def __init__(self, model_name: str):
        self.model_name = model_name

    def embed(self, texts: list[str], batch_size: int = 32) -> np.ndarray:
        """Unit-length float32 vectors, so a dot product equals cosine similarity."""
        vecs = _model(self.model_name).encode(
            list(texts), batch_size=batch_size, normalize_embeddings=True,
            convert_to_numpy=True, show_progress_bar=False)
        return vecs.astype(np.float32)
