"""Scores for one evaluation run.

Labels (blueprint section 9): correct, partly, wrong, refused_ok.
failure_type for partly/wrong: retrieval, document, generation, threshold.
"""
import pandas as pd

SUCCESS = {"correct", "refused_ok"}


def expected_docs(value) -> set[str]:
    return {d for d in str(value or "").split("|") if d and d != "nan"}


def keywords(value) -> list[str]:
    return [k.strip() for k in str(value or "").split(";") if k.strip() and k != "nan"]


def keyword_share(answer: str, kw: list[str]) -> float:
    if not kw:
        return 0.0
    text = (answer or "").lower()
    return sum(k.lower() in text for k in kw) / len(kw)


def top3_hit_rate(questions: list[dict], results: list[list[dict]]) -> float:
    hits = [bool(expected_docs(q["expected_doc"]) & {c["doc_id"] for c in r[:3]})
            for q, r in zip(questions, results) if q["type"] == "in_scope"]
    return sum(hits) / len(hits) if hits else 0.0


def auto_label(q: dict, refused: bool, cited: list[str], answer: str) -> tuple[str, str]:
    """A strict first label from fixed rules; every row is then reviewed by hand."""
    if q["type"] == "out_of_scope":
        return ("refused_ok", "") if refused else ("wrong", "threshold")
    if refused:
        return "wrong", "threshold"
    if not (expected_docs(q["expected_doc"]) & set(cited[:1])):
        return "wrong", "retrieval"
    share = keyword_share(answer, keywords(q["expected_keywords"]))
    if share >= 0.66:
        return "correct", ""
    if share > 0:
        return "partly", "retrieval"
    return "wrong", "retrieval"     # right document, but a section without the needed facts


def summarize(df: pd.DataFrame, variant: str, hit_rate: float) -> dict:
    ins = df[df["type"] == "in_scope"]
    oos = df[df["type"] == "out_of_scope"]
    answered = ins[~ins["refused"].astype(bool)]
    src_ok = [bool(expected_docs(e) & {c}) for e, c in zip(answered["expected_doc"],
                                                           answered["cited_doc"].fillna(""))]
    return {
        "variant": variant,
        "questions": len(df),
        "top3_hit_rate": round(hit_rate, 3),
        "share_correct": round((ins["label"] == "correct").mean(), 3),
        "share_correct_or_partly": round(ins["label"].isin(["correct", "partly"]).mean(), 3),
        "source_accuracy": round(sum(src_ok) / len(src_ok), 3) if src_ok else 0.0,
        "refusals_right": f"{int(oos['refused'].astype(bool).sum())}/{len(oos)}",
        "wrong_refusals": f"{int(ins['refused'].astype(bool).sum())}/{len(ins)}",
        "keyword_match": round(ins["keyword_share"].mean(), 3),
    }
