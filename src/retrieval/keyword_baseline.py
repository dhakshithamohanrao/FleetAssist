"""The bar to beat: TF-IDF keyword search over the same chunks, same search() interface."""
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from src.retrieval.retriever import expand_query


class KeywordIndex:
    def __init__(self, chunks: list[dict]):
        self.chunks = chunks
        # Character n-grams inside word boundaries cope with German compounds and typos.
        self.vectorizer = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5),
                                          lowercase=True, sublinear_tf=True)
        self.matrix = self.vectorizer.fit_transform(c["text"] for c in chunks)

    def search(self, question: str, glossary: dict | None = None, k: int = 4) -> list[dict]:
        query = expand_query(question, glossary or {})
        scores = (self.matrix @ self.vectorizer.transform([query]).T).toarray().ravel()
        top = np.argsort(scores)[::-1][:k]
        return [{**self.chunks[i], "score": float(scores[i])} for i in top]
