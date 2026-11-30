"""The one entry point: answer(question).

Stages 5-8: check the input, retrieve, apply the refusal threshold, then generate with the
language model or fall back to quoting the best passage (retrieval-only), and cite sources.
The app and the evaluation both call this function, so the scores describe what users get.
"""
from dataclasses import dataclass
from functools import lru_cache

from src.generation.llm_client import LLMUnavailable, generate, has_api_key
from src.generation.prompt import INPUT_HINT, REFUSAL, SYSTEM_PROMPT, build_user_message
from src.retrieval.embedder import Embedder
from src.retrieval.index_store import Index, load_index
from src.retrieval.retriever import query_vector, rank, steps_first
from src.utils.helpers import load_config, load_glossary, resolve


@dataclass
class Resources:
    cfg: dict
    index: Index
    embedder: Embedder
    glossary: dict


@lru_cache(maxsize=1)
def load_resources() -> Resources:
    cfg = load_config()
    index = load_index(resolve(cfg["paths"]["index_dir"]))
    model = cfg["retrieval"]["embedding_model"]
    if index.model and index.model != model:
        raise RuntimeError(f"Index was built with {index.model}, config says {model}. "
                           "Run: python pipelines/build_index.py")
    return Resources(cfg, index, Embedder(model), load_glossary(cfg))


def _source(hit: dict) -> dict:
    return {k: hit[k] for k in ("doc_id", "title", "section", "version")} | \
        {"score": round(hit["score"], 3)}


def _result(text, mode, hits=(), refused=False, best=0.0, notice="") -> dict:
    return {"answer": text, "sources": [_source(h) for h in hits], "mode": mode,
            "best_score": round(best, 3), "refused": refused, "notice": notice,
            "hits": list(hits)}


def best_document_passages(hits: list[dict], n: int = 1) -> list[dict]:
    """The best hit plus up to n-1 further hits from the same document, best first."""
    doc = hits[0]["doc_id"]
    return [h for h in hits if h["doc_id"] == doc][:max(1, n)]


def quote_best(hits: list[dict], n: int = 1) -> str:
    """Retrieval-only answer: the best passage(s) of the best document, with their source."""
    parts = []
    for h in best_document_passages(hits, n):
        body = h["text"].split("\n", 1)[1] if "\n" in h["text"] else h["text"]
        parts.append(f"**{h['section']}**\n\n{body.strip()}" if n > 1 else body.strip())
    first = hits[0]
    sections = ", ".join(h["section"] for h in best_document_passages(hits, n))
    return "\n\n".join(parts) + f"\n\nSource: {first['title']}, {sections}."


def answer(question: str, mode: str | None = None, res: Resources | None = None) -> dict:
    """Returns answer, sources (title, section, version), mode, best_score and refused."""
    res = res or load_resources()
    cfg = res.cfg
    mode = mode or cfg["generation"]["mode"]
    q = (question or "").strip()
    if not q or len(q) > cfg["input"]["max_chars"]:
        return _result(INPUT_HINT, mode, refused=True)

    q_vec = query_vector(q, res.embedder, res.glossary)
    hits = rank(q_vec, res.index, cfg["retrieval"]["top_k"])
    best = hits[0]["score"]
    if best < cfg["retrieval"]["min_similarity"]:
        return _result(REFUSAL, mode, refused=True, best=best)

    relevant = [h for h in hits if h["score"] >= cfg["retrieval"]["min_similarity"]]
    if cfg["retrieval"].get("steps_first", False):
        relevant = steps_first(q, relevant, q_vec, res.index)
    notice = ""
    if mode == "llm":
        if not has_api_key(cfg["generation"]):
            mode, notice = "retrieval_only", "No API key found, so this is the best matching passage."
        else:
            try:
                text = generate(SYSTEM_PROMPT, build_user_message(q, relevant), cfg["generation"])
                refused = text.strip().strip('"') == REFUSAL
                return _result(text, "llm", [] if refused else relevant, refused, best)
            except LLMUnavailable as e:
                mode, notice = "retrieval_only", f"{e} Showing the best matching passage."
    n = cfg["generation"].get("retrieval_only_passages", 1)
    return _result(quote_best(relevant, n), "retrieval_only",
                   best_document_passages(relevant, n), False, best, notice)
