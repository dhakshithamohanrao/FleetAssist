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


def query_vector(question: str, embedder, glossary: dict) -> np.ndarray:
    return embedder.embed([expand_query(question, glossary)])[0]


def rank(q_vec: np.ndarray, index: Index, k: int = 4) -> list[dict]:
    """Top-k chunks with their cosine similarity, best first."""
    scores = index.vectors @ q_vec                 # unit vectors: dot product = cosine
    top = np.argsort(scores)[::-1][:k]
    return [{**index.chunks[i], "score": float(scores[i])} for i in top]


def search(question: str, index: Index, embedder, glossary: dict, k: int = 4) -> list[dict]:
    return rank(query_vector(question, embedder, glossary), index, k)


# "How do I ...?" questions want the procedure. In German and English, with typical short forms.
_HOW_TO = re.compile(
    r"\b(wie\s+(?!oft|lange|viel|hoch|weit|teuer)\w+\s+(ich|man)"   # wie buche ich / wie gebe man
    r"|was\s+(mache|muss|soll|tue)\s+ich|was\s+(tun|nun|jetzt)"
    r"|how\s+(do|can|should)\s+(i|we|you)|how\s+to|what\s+(do|should)\s+i\s+do|what\s+now"
    r"|schritte|steps?)\b", re.IGNORECASE)


def wants_steps(question: str) -> bool:
    return bool(_HOW_TO.search(question or ""))


def steps_first(question: str, hits: list[dict], q_vec: np.ndarray, index: Index) -> list[dict]:
    """For a how-to question, put the best 'Ablauf' (steps) section of the best document first.

    The search often finds the right document but ranks its scope or rules section above its
    steps (the "wrong section" failure). The original hits keep their order after it, so the
    passage the search liked best is still shown second.
    """
    if not hits or not wants_steps(question):
        return hits
    doc = hits[0]["doc_id"]
    steps = [i for i, c in enumerate(index.chunks)
             if c["doc_id"] == doc and c["section"].startswith("Ablauf")]
    if not steps:
        return hits
    best = max(steps, key=lambda i: float(index.vectors[i] @ q_vec))
    chosen = {**index.chunks[best], "score": float(index.vectors[best] @ q_vec)}
    return [chosen] + [h for h in hits if h["chunk_id"] != chosen["chunk_id"]]
