"""Embedding search: expand the question with the glossary, embed it, score every chunk."""
import re

import numpy as np

from src.retrieval.index_store import Index


def _contains(text: str, term: str) -> bool:
    return re.search(rf"(?<!\w){re.escape(term.lower())}(?!\w)", text) is not None


def expand_query(question: str, glossary: dict) -> str:
    """Append the document term for every synonym group the question mentions.

    "key cabinet stuck" -> "key cabinet stuck Schlüsselkasten", so the English or colloquial
    wording finds the German document that uses the official term.
    """
    q = question.lower()
    extra = [term for term, synonyms in glossary.items()
             if not _contains(q, term) and any(_contains(q, s) for s in synonyms or [])]
    return question if not extra else f"{question} {' '.join(extra)}"


def search(question: str, index: Index, embedder, glossary: dict, k: int = 4) -> list[dict]:
    """Top-k chunks with their cosine similarity, best first."""
    query = expand_query(question, glossary)
    q_vec = embedder.embed([query])[0]
    scores = index.vectors @ q_vec                 # unit vectors: dot product = cosine
    top = np.argsort(scores)[::-1][:k]
    return [{**index.chunks[i], "score": float(scores[i])} for i in top]
