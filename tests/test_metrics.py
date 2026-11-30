import pandas as pd

from src.evaluation.metrics import auto_label, keyword_share, summarize, top3_hit_rate

IN = {"type": "in_scope", "expected_doc": "FA-09|FA-04", "expected_keywords": "4410;Pforte;Service"}
OUT = {"type": "out_of_scope", "expected_doc": "", "expected_keywords": ""}


def test_top3_hit_rate_counts_only_in_scope_and_accepts_alternatives():
    qs = [IN, IN, OUT]
    res = [[{"doc_id": "FA-01"}, {"doc_id": "FA-04"}], [{"doc_id": "FA-01"}] * 3, []]
    assert top3_hit_rate(qs, res) == 0.5


def test_keyword_share_is_case_insensitive():
    assert keyword_share("ruf 4410 an oder geh zur pforte", ["4410", "Pforte", "Service"]) == 2 / 3


def test_auto_labels():
    assert auto_label(OUT, True, [], "") == ("refused_ok", "")
    assert auto_label(OUT, False, ["FA-07"], "x") == ("wrong", "threshold")
    assert auto_label(IN, True, [], "") == ("wrong", "threshold")
    assert auto_label(IN, False, ["FA-03"], "4410 Pforte") == ("wrong", "retrieval")
    assert auto_label(IN, False, ["FA-09"], "4410 Pforte Service") == ("correct", "")
    assert auto_label(IN, False, ["FA-09"], "4410") == ("partly", "retrieval")


def test_summary_numbers():
    df = pd.DataFrame([
        {**IN, "refused": False, "cited_doc": "FA-09", "label": "correct", "keyword_share": 1.0},
        {**IN, "refused": True, "cited_doc": "", "label": "wrong", "keyword_share": 0.0},
        {**OUT, "refused": True, "cited_doc": "", "label": "refused_ok", "keyword_share": 0.0},
    ])
    s = summarize(df, "v", 0.5)
    assert s["share_correct"] == 0.5 and s["refusals_right"] == "1/1"
    assert s["wrong_refusals"] == "1/2" and s["source_accuracy"] == 1.0
