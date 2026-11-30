"""Read the process documents: every FA-*.md file in the knowledge base.

Each file starts with a YAML header between two '---' lines (doc_id, title, owner_role,
version, last_reviewed, language). Files whose name starts with '_' (the template) are skipped.
"""
from pathlib import Path

import yaml

REQUIRED = ("doc_id", "title", "version")


def parse_document(text: str, source: str = "") -> dict:
    """Split one Markdown file into its header fields and its body."""
    if not text.startswith("---"):
        raise ValueError(f"{source}: missing '---' header")
    _, header, body = text.split("---", 2)
    meta = yaml.safe_load(header) or {}
    missing = [k for k in REQUIRED if k not in meta]
    if missing:
        raise ValueError(f"{source}: header misses {missing}")
    return {
        "doc_id": str(meta["doc_id"]),
        "title": str(meta["title"]),
        "owner_role": str(meta.get("owner_role", "")),
        "version": str(meta["version"]),
        "last_reviewed": str(meta.get("last_reviewed", "")),
        "language": str(meta.get("language", "de")),
        "path": source,
        "body": body.strip() + "\n",
    }


def load_documents(folder: Path) -> list[dict]:
    """All documents in the folder, sorted by doc_id."""
    docs = [parse_document(p.read_text(encoding="utf-8"), p.name)
            for p in sorted(Path(folder).glob("*.md")) if not p.name.startswith("_")]
    ids = [d["doc_id"] for d in docs]
    if len(ids) != len(set(ids)):
        raise ValueError(f"duplicate doc_id in {folder}: {ids}")
    return sorted(docs, key=lambda d: d["doc_id"])
