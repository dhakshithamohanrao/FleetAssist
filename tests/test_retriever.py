import pytest

from src.retrieval.index_store import index_exists
from src.retrieval.keyword_baseline import KeywordIndex
from src.retrieval.retriever import expand_query
from src.utils.helpers import load_config, load_glossary, resolve

CFG = load_config()
GLOSSARY = load_glossary(CFG)
needs_index = pytest.mark.skipif(not index_exists(resolve(CFG["paths"]["index_dir"])),
                                 reason="run python pipelines/build_index.py first")


def test_glossary_adds_the_document_term():
    assert "Schlüsselkasten" in expand_query("the key box is stuck", GLOSSARY)
    assert "Poolfahrzeug" in expand_query("Dienstwagen buchen", GLOSSARY)


def test_glossary_leaves_unrelated_questions_alone():
    assert expand_query("Wie ist das Wetter?", GLOSSARY) == "Wie ist das Wetter?"


def test_glossary_matches_whole_words_only():
    assert "Dokumentenablage" not in expand_query("my profile page", GLOSSARY)


@needs_index
@pytest.mark.parametrize("question, doc", [
    ("Was mache ich, wenn sich der Schlüsselkasten nicht öffnen lässt?", "FA-09"),
    ("how do i book a pool car for next week", "FA-03"),
    ("schluesselkasten klemmt", "FA-09"),
    ("Ich hatte einen Unfall, was muss ich tun?", "FA-06"),
])
def test_known_question_finds_its_document_in_top_3(question, doc):
    from src.generation.answerer import load_resources
    from src.retrieval.retriever import search
    res = load_resources()
    hits = search(question, res.index, res.embedder, res.glossary, k=3)
    assert doc in {h["doc_id"] for h in hits}


@needs_index
def test_keyword_baseline_has_the_same_interface():
    from src.generation.answerer import load_resources
    kw = KeywordIndex(load_resources().index.chunks)
    hits = kw.search("Schlüsselkasten öffnet nicht", GLOSSARY, k=3)
    assert len(hits) == 3 and hits[0]["score"] >= hits[1]["score"]
    assert hits[0]["doc_id"] == "FA-09"


@pytest.mark.parametrize("q", ["How do I book a pool car?", "Was mache ich, wenn das Fach klemmt?",
                               "Ich hatte einen Unfall, was muss ich tun?", "Wie buche ich ein Auto?",
                               "warning light on, what now"])
def test_how_to_questions_want_steps(q):
    from src.retrieval.retriever import wants_steps
    assert wants_steps(q)


@pytest.mark.parametrize("q", ["Wie oft muss ich den Führerschein zeigen?", "Was kostet ein Kilometer?",
                               "Wie lange werden Schadenakten aufbewahrt?", "Rückgabe"])
def test_fact_questions_do_not_want_steps(q):
    from src.retrieval.retriever import wants_steps
    assert not wants_steps(q)
