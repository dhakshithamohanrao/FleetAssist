import csv

from src.utils.feedback import FIELDS, log_feedback


def test_each_rating_adds_one_row(tmp_path):
    path = tmp_path / "feedback.csv"
    log_feedback(path, "Frage?", "Antwort", "FA-09 Ablauf", "retrieval_only", "up")
    log_feedback(path, "Q2", "A2", "-", "llm", "down")
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    assert len(rows) == 2 and list(rows[0]) == FIELDS
    assert rows[0]["rating"] == "up" and rows[1]["rating"] == "down"
