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
from src.retrieval.retriever import search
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


def quote_best(hits: list[dict]) -> str:
    """Retrieval-only answer: the best passage itself, followed by its source."""
    best = hits[0]
    body = best["text"].split("\n", 1)[1] if "\n" in best["text"] else best["text"]
    return f"{body.strip()}\n\nSource: {best['title']}, {best['section']}."


def answer(question: str, mode: str | None = None, res: Resources | None = None) -> dict:
    """Returns answer, sources (title, section, version), mode, best_score and refused."""
    res = res or load_resources()
    cfg = res.cfg
    mode = mode or cfg["generation"]["mode"]
    q = (question or "").strip()
    if not q or len(q) > cfg["input"]["max_chars"]:
        return _result(INPUT_HINT, mode, refused=True)

    hits = search(q, res.index, res.embedder, res.glossary, cfg["retrieval"]["top_k"])
    best = hits[0]["score"]
    if best < cfg["retrieval"]["min_similarity"]:
        return _result(REFUSAL, mode, refused=True, best=best)

    relevant = [h for h in hits if h["score"] >= cfg["retrieval"]["min_similarity"]]
    notice = ""
    if mode == "llm":
        if not has_api_key():
            mode, notice = "retrieval_only", "No API key found, so this is the best matching passage."
        else:
            try:
                text = generate(SYSTEM_PROMPT, build_user_message(q, relevant), cfg["generation"])
                refused = text.strip().strip('"') == REFUSAL
                return _result(text, "llm", [] if refused else relevant, refused, best)
            except LLMUnavailable as e:
                mode, notice = "retrieval_only", f"{e} Showing the best matching passage."
    return _result(quote_best(relevant), "retrieval_only", relevant[:1], False, best, notice)
