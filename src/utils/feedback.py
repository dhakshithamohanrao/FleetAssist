"""Append thumbs-up / thumbs-down ratings to data/feedback.csv (git-ignored)."""
import csv
from datetime import datetime
from pathlib import Path

FIELDS = ["time", "question", "answer", "source", "mode", "rating"]


def log_feedback(path: Path, question: str, answer: str, source: str, mode: str,
                 rating: str) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    new = not path.exists()
    with open(path, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        if new:
            writer.writeheader()
        writer.writerow({"time": datetime.now().isoformat(timespec="seconds"),
                         "question": question, "answer": answer, "source": source,
                         "mode": mode, "rating": rating})
