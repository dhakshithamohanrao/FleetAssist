import re

from src.ingestion.chunker import chunk_document, chunk_documents, split_long
from src.ingestion.load_documents import load_documents, parse_document
from src.utils.helpers import load_config, resolve

CFG = load_config()
DOCS = load_documents(resolve(CFG["paths"]["knowledge_base"]))
MAX = CFG["chunking"]["max_words"]


def test_all_documents_load_with_headers():
    ids = [d["doc_id"] for d in DOCS]
    assert {f"FA-0{i}" for i in range(1, 10)} <= set(ids)
    assert {"CL-01", "CL-02", "AA-01"} <= set(ids)
    assert all(d["title"] and d["version"] for d in DOCS)


def test_every_chunk_has_id_and_text_and_is_not_too_long():
    chunks = chunk_documents(DOCS, MAX)
    assert len({c["chunk_id"] for c in chunks}) == len(chunks)
    for c in chunks:
        assert c["doc_id"] and c["text"].strip()
        assert c["text"].startswith(c["title"])
        assert len(c["text"].split()) <= MAX + 40      # title + heading prefix


def test_every_document_has_an_ablauf_section():
    for d in DOCS:
        sections = {c["section"] for c in chunk_document(d, MAX)}
        assert any(s.startswith("Ablauf") for s in sections), d["doc_id"]


def test_long_section_is_split_between_steps_never_inside_one():
    steps = "\n".join(f"{i}. " + " ".join(["wort"] * 30) for i in range(1, 11))   # 310 words
    pieces = split_long(steps, 100)
    assert len(pieces) > 1
    for p in pieces:
        assert all(re.match(r"^\d+\. ", line) for line in p.splitlines())
    joined = "\n".join(pieces)
    assert joined.count("wort") == 300


def test_template_header_is_parsed():
    doc = parse_document("---\ndoc_id: FA-99\ntitle: Test\nversion: 1.0\n---\n## Zweck\nText\n")
    assert doc["doc_id"] == "FA-99" and doc["version"] == "1.0"
    assert chunk_document(doc)[0]["chunk_id"] == "FA-99-00-0"
