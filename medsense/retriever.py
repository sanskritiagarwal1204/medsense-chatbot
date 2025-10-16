from __future__ import annotations
from dataclasses import dataclass
from typing import List, Tuple, Optional
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import math, re, warnings

# ---------- Traditional retrievers ----------
@dataclass
class TfidfRetriever:
    texts: List[str]
    k: int = 4

    def __post_init__(self):
        self.vectorizer = TfidfVectorizer(lowercase=True, stop_words='english', ngram_range=(1,2), max_features=12000)
        self.doc_matrix = self.vectorizer.fit_transform(self.texts)

    def query(self, question: str) -> Tuple[List[int], List[float]]:
        q_vec = self.vectorizer.transform([question])
        sims = cosine_similarity(q_vec, self.doc_matrix).ravel()
        top_idx = np.argsort(-sims)[: self.k]
        return top_idx.tolist(), sims[top_idx].tolist()

class BM25Retriever:
    def __init__(self, texts: List[str], k: int = 4, k1: float = 1.5, b: float = 0.75):
        self.texts = texts
        self.k = k
        self.k1 = k1
        self.b = b
        self._tokenize = lambda s: re.findall(r"[a-z0-9]+", s.lower())
        self.docs = [self._tokenize(t) for t in texts]
        self.doc_freq = {}
        self.doc_len = [len(d) for d in self.docs]
        self.avgdl = sum(self.doc_len)/len(self.doc_len) if self.doc_len else 0.0
        for d in self.docs:
            for term in set(d):
                self.doc_freq[term] = self.doc_freq.get(term, 0) + 1
        self.N = len(self.docs)

    def idf(self, term: str) -> float:
        n_qi = self.doc_freq.get(term, 0) + 0.5
        return math.log((self.N - n_qi + 0.5) / n_qi + 1)

    def score(self, q_tokens: List[str], doc_idx: int) -> float:
        if self.N == 0:
            return 0.0
        d = self.docs[doc_idx]
        dl = self.doc_len[doc_idx]
        freq = {}
        for t in d:
            freq[t] = freq.get(t, 0) + 1
        score = 0.0
        for term in q_tokens:
            if term not in freq:
                continue
            idf = self.idf(term)
            tf = freq[term]
            denom = tf + self.k1 * (1 - self.b + self.b * (dl / (self.avgdl or 1e-6)))
            score += idf * (tf * (self.k1 + 1)) / denom
        return score

    def query(self, question: str) -> Tuple[List[int], List[float]]:
        q_tokens = self._tokenize(question)
        scores = [self.score(q_tokens, i) for i in range(self.N)]
        idx = np.argsort(-np.array(scores))[: self.k]
        return idx.tolist(), [scores[i] for i in idx]

# ---------- Embedding retriever (optional) ----------
class SbertRetriever:
    def __init__(self, texts: List[str], k: int = 4, model_name: str = "all-MiniLM-L6-v2"):
        self.texts = texts
        self.k = k
        self.model_name = model_name
        try:
            from sentence_transformers import SentenceTransformer
        except Exception:
            raise ImportError("Install sentence-transformers to use 'sbert' retrieval.")
        self.model = SentenceTransformer(model_name)
        self.doc_embeddings = self.model.encode(texts, normalize_embeddings=True, show_progress_bar=False)

    def query(self, question: str) -> Tuple[List[int], List[float]]:
        import numpy as np
        q = self.model.encode([question], normalize_embeddings=True, show_progress_bar=False)[0]
        sims = np.dot(self.doc_embeddings, q)
        top_idx = np.argsort(-sims)[: self.k]
        return top_idx.tolist(), sims[top_idx].tolist()

# ---------- Factory ----------
def make_retriever(algo: str, texts: List[str], k: int = 4, **kwargs):
    algo = (algo or "tfidf").lower()
    if algo == "bm25":
        return BM25Retriever(texts=texts, k=k)
    if algo == "sbert":
        return SbertRetriever(texts=texts, k=k, model_name=kwargs.get("model_name","all-MiniLM-L6-v2"))
    return TfidfRetriever(texts=texts, k=k)
