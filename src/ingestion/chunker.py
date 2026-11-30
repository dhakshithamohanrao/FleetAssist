"""Split documents into chunks: one chunk per '## ' section.

The document title and the section heading are put in front of the text, so every chunk
is understandable on its own. A section longer than max_words is split only between
list items or paragraphs, so a numbered step is never cut in half.
"""
import re

_BLOCK_START = re.compile(r"^(\d+\.|-)\s")   # a numbered step or a bullet starts a new block


def _blocks(text: str) -> list[str]:
    """Group lines into blocks: each list item (with its continuation lines) or paragraph."""
    blocks, current = [], []
    for line in text.strip().splitlines():
        if not line.strip():
            if current:
                blocks.append("\n".join(current))
                current = []
        elif _BLOCK_START.match(line) and current:
            blocks.append("\n".join(current))
            current = [line]
        else:
            current.append(line)
    if current:
        blocks.append("\n".join(current))
    return blocks


def split_long(text: str, max_words: int) -> list[str]:
    """Pieces of at most ~max_words words, cut only at block boundaries."""
    pieces, current, words = [], [], 0
    for block in _blocks(text):
        n = len(block.split())
        if current and words + n > max_words:
            pieces.append("\n".join(current))
            current, words = [], 0
        current.append(block)
        words += n
    if current:
        pieces.append("\n".join(current))
    return pieces or [""]


def chunk_document(doc: dict, max_words: int = 250) -> list[dict]:
    parts = re.split(r"(?m)^## ", doc["body"])[1:]
    chunks = []
    for i, part in enumerate(parts):
        heading, _, text = part.partition("\n")
        heading = heading.strip()
        for j, piece in enumerate(split_long(text, max_words)):
            if not piece.strip():
                continue
            chunks.append({
                "chunk_id": f"{doc['doc_id']}-{i:02d}-{j}",
                "doc_id": doc["doc_id"],
                "title": doc["title"],
                "section": heading,
                "version": doc["version"],
                "text": f"{doc['title']} - {heading}\n{piece.strip()}",
            })
    return chunks


def chunk_documents(docs: list[dict], max_words: int = 250) -> list[dict]:
    return [c for d in docs for c in chunk_document(d, max_words)]
