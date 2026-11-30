"""answer() in retrieval-only mode: no API key needed."""
import pytest

from src.generation.prompt import INPUT_HINT, REFUSAL
from src.retrieval.index_store import index_exists
from src.utils.helpers import load_config, resolve

CFG = load_config()
pytestmark = pytest.mark.skipif(not index_exists(resolve(CFG["paths"]["index_dir"])),
                                reason="run python pipelines/build_index.py first")


def ask(q):
    from src.generation.answerer import answer
    return answer(q, mode="retrieval_only")


def test_key_box_question_is_answered_with_a_source():
    r = ask("Was mache ich, wenn sich der Schlüsselkasten nicht öffnen lässt?")
    assert not r["refused"]
    assert r["sources"][0]["doc_id"] == "FA-09"
    assert "Source:" in r["answer"]
    assert set(r) >= {"answer", "sources", "mode", "best_score", "refused"}


def test_out_of_scope_question_is_refused():
    r = ask("Wie ist das Wetter morgen in Hamburg?")
    assert r["refused"] and r["answer"] == REFUSAL and r["sources"] == []


@pytest.mark.parametrize("q", ["", "   ", "x" * 501])
def test_empty_or_too_long_input_gives_a_message(q):
    r = ask(q)
    assert r["refused"] and r["answer"] == INPUT_HINT


def test_llm_mode_without_key_falls_back(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    from src.generation.answerer import answer
    r = answer("Wie buche ich ein Poolfahrzeug?", mode="llm")
    assert r["mode"] == "retrieval_only" and r["notice"]
    assert not r["refused"]


def test_how_to_question_leads_with_the_steps_section():
    r = ask("How do I book a pool car?")
    assert r["sources"][0]["doc_id"] == "FA-03"
    assert r["sources"][0]["section"].startswith("Ablauf")
    assert "Neue Buchung" in r["answer"]
