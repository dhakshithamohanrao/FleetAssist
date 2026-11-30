"""Stages 9-10: run every test question through each variant and write the results.

Variants
- keyword_baseline:          TF-IDF search, best passage quoted, no refusal guard
- embedding_retrieval_only:  answer(mode="retrieval_only") - what the app shows without a key
- embedding_llm:             answer(mode="llm") - only when the provider's key is in .env

Each run writes data/eval/results/run_<name>_<YYYYMMDD_HHMM>.csv (config values in the first
'#' lines) and summary_<name>.csv. Labels start from metrics.auto_label and are then reviewed
by hand in the CSV; `--summarize <csv>` recomputes the summary from the reviewed labels.
"""
import io
from datetime import datetime
from pathlib import Path

import pandas as pd

from src.evaluation.metrics import auto_label, keyword_share, keywords, summarize, top3_hit_rate
from src.generation.answerer import answer, load_resources, quote_best
import time

from src.generation.llm_client import has_api_key, model_name, provider
from src.retrieval.keyword_baseline import KeywordIndex
from src.retrieval.retriever import search
from src.utils.helpers import resolve


def load_questions(cfg: dict, split: str = "main") -> list[dict]:
    df = pd.read_csv(resolve(cfg["paths"]["eval_questions"]), dtype=str, keep_default_na=False)
    if split != "all":
        df = df[df["split"] == split]
    return df.to_dict("records")


def _row(variant, q, top3, best, refused, cited, text, mode):
    label, failure = auto_label(q, refused, [c["doc_id"] for c in cited], text)
    return {
        "variant": variant, "id": q["id"], "question": q["question"], "language": q["language"],
        "type": q["type"], "difficulty": q["difficulty"], "tags": q["tags"], "split": q["split"],
        "expected_doc": q["expected_doc"], "expected_keywords": q["expected_keywords"],
        "top3_docs": ";".join(top3), "best_score": round(best, 3), "refused": refused,
        "cited_doc": cited[0]["doc_id"] if cited else "",
        "cited_section": cited[0]["section"] if cited else "", "mode": mode,
        "keyword_share": round(keyword_share(text, keywords(q["expected_keywords"])), 2),
        "answer": text, "auto_label": label, "label": label, "failure_type": failure,
        "review_note": "",
    }


def run_variants(questions: list[dict], log=print) -> tuple[pd.DataFrame, dict]:
    res = load_resources()
    top_k = res.cfg["retrieval"]["top_k"]
    kw = KeywordIndex(res.index.chunks)
    rows, hit_rates = [], {}

    kw_hits = [kw.search(q["question"], res.glossary, top_k) for q in questions]
    hit_rates["keyword_baseline"] = top3_hit_rate(questions, kw_hits)
    for q, hits in zip(questions, kw_hits):
        rows.append(_row("keyword_baseline", q, [h["doc_id"] for h in hits[:3]],
                         hits[0]["score"], False, hits[:1], quote_best(hits, 1), "retrieval_only"))
    log(f"keyword_baseline done, top-3 hit rate {hit_rates['keyword_baseline']:.2f}")

    emb_hits = [search(q["question"], res.index, res.embedder, res.glossary, top_k)
                for q in questions]
    hit_rates["embedding_retrieval_only"] = top3_hit_rate(questions, emb_hits)
    variants = ["embedding_retrieval_only"] + (["embedding_llm"] if has_api_key(res.cfg["generation"]) else [])
    for variant in variants:
        hit_rates[variant] = hit_rates["embedding_retrieval_only"]
        mode = "llm" if variant == "embedding_llm" else "retrieval_only"
        for q, hits in zip(questions, emb_hits):
            r = answer(q["question"], mode=mode, res=res)
            if mode == "llm":
                time.sleep(res.cfg["generation"].get("min_interval_s", 0))
            rows.append(_row(variant, q, [h["doc_id"] for h in hits[:3]], r["best_score"],
                             r["refused"], r["sources"], r["answer"], r["mode"]))
        log(f"{variant} done")
    if not has_api_key(res.cfg["generation"]):
        log(f"embedding_llm skipped: no API key for {provider(res.cfg['generation'])} in .env")
    return pd.DataFrame(rows), hit_rates


def write_run(df: pd.DataFrame, hit_rates: dict, cfg: dict, name: str) -> tuple[Path, Path]:
    out = resolve(cfg["paths"]["eval_results"])
    out.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M")
    path = out / f"run_{name}_{stamp}.csv"
    header = [f"# run: {name}", f"# time: {stamp}",
              f"# embedding_model: {cfg['retrieval']['embedding_model']}",
              f"# top_k: {cfg['retrieval']['top_k']}",
              f"# min_similarity: {cfg['retrieval']['min_similarity']}",
              f"# max_words: {cfg['chunking']['max_words']}",
              f"# llm_model: {provider(cfg['generation'])}/{model_name(cfg['generation'])}",
              "# hit_rates: " + ", ".join(f"{k}={v:.3f}" for k, v in hit_rates.items())]
    path.write_text("\n".join(header) + "\n" + df.to_csv(index=False), encoding="utf-8")
    return path, write_summary(path)


def read_run(path: Path) -> tuple[pd.DataFrame, dict]:
    lines = Path(path).read_text(encoding="utf-8").splitlines(keepends=True)
    meta = {}
    while lines and lines[0].startswith("#"):
        key, _, value = lines.pop(0)[2:].strip().partition(": ")
        meta[key] = value
    df = pd.read_csv(io.StringIO("".join(lines)), dtype={"tags": str, "review_note": str})
    df["refused"] = df["refused"].astype(str).str.lower() == "true"
    return df, meta


def write_summary(path: Path) -> Path:
    df, meta = read_run(path)
    rates = dict(p.split("=") for p in meta.get("hit_rates", "").split(", ") if "=" in p)
    rows = [summarize(df[df["variant"] == v], v, float(rates.get(v, 0)))
            for v in df["variant"].unique()]
    summary = pd.DataFrame(rows)
    summary.insert(0, "run", meta.get("run", ""))
    out = Path(path).parent / f"summary_{meta.get('run', 'run')}.csv"
    summary.to_csv(out, index=False)
    return out
