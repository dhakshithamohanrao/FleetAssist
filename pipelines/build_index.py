"""Stages 1-4: load the documents, chunk them, embed the chunks, save the index.

Run from the project root:  python pipelines/build_index.py
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.ingestion.chunker import chunk_documents          # noqa: E402
from src.ingestion.load_documents import load_documents    # noqa: E402
from src.retrieval.embedder import Embedder                # noqa: E402
from src.retrieval.index_store import save_index           # noqa: E402
from src.utils.helpers import load_config, resolve, set_seed  # noqa: E402
from src.utils.logger import get_logger                    # noqa: E402

log = get_logger("build_index")


def main() -> None:
    cfg = load_config()
    set_seed(cfg["seed"])
    start = time.time()

    docs = load_documents(resolve(cfg["paths"]["knowledge_base"]))
    log.info("1. Loaded %d documents: %s", len(docs), ", ".join(d["doc_id"] for d in docs))

    chunks = chunk_documents(docs, cfg["chunking"]["max_words"])
    words = [len(c["text"].split()) for c in chunks]
    log.info("2. Made %d chunks, %.0f words on average (max %d)",
             len(chunks), sum(words) / len(words), max(words))

    model = cfg["retrieval"]["embedding_model"]
    log.info("3. Embedding with %s (first run downloads the model)", model)
    vectors = Embedder(model).embed([c["text"] for c in chunks])

    index_dir = resolve(cfg["paths"]["index_dir"])
    save_index(index_dir, chunks, vectors, model)
    log.info("4. Saved %s vectors to %s in %.1f s", vectors.shape, index_dir, time.time() - start)

    print("\nSummary")
    print(f"  documents          {len(docs)}")
    print(f"  chunks             {len(chunks)}")
    print(f"  avg words / chunk  {sum(words) / len(words):.0f}")
    print(f"  vector size        {vectors.shape[1]}")


if __name__ == "__main__":
    main()
