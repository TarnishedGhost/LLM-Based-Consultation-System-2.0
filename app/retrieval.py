import json, math, re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List

TOKEN_RE = re.compile(r"[a-zа-яіїєґ0-9]+", re.IGNORECASE)
STOPWORDS = {"і", "та", "або", "у", "в", "на", "до", "для", "що", "як", "це", "the", "and", "or", "of", "to"}

@dataclass
class DocumentFragment:
    title: str
    text: str
    url: str | None = None

def tokenize(text: str) -> list[str]:
    tokens = [m.group(0).lower() for m in TOKEN_RE.finditer(text)]
    return [t for t in tokens if t not in STOPWORDS and len(t) > 1]

class TfIdfIndex:
    def __init__(self, fragments: list[DocumentFragment]):
        self.fragments = fragments
        self.doc_tokens = [tokenize(f.title + " " + f.text) for f in fragments]
        self.idf = self._build_idf(self.doc_tokens)
        self.vectors = [self._vector(tokens) for tokens in self.doc_tokens]

    @classmethod
    def from_json(cls, path: str | Path):
        raw = json.loads(Path(path).read_text(encoding="utf-8"))
        fragments = [DocumentFragment(**item) for item in raw]
        return cls(fragments)

    def _build_idf(self, docs: list[list[str]]) -> dict[str, float]:
        df: dict[str, int] = {}
        for tokens in docs:
            for t in set(tokens):
                df[t] = df.get(t, 0) + 1
        n = max(len(docs), 1)
        return {t: math.log((n + 1) / (count + 1)) + 1 for t, count in df.items()}

    def _vector(self, tokens: list[str]) -> dict[str, float]:
        tf: dict[str, int] = {}
        for t in tokens:
            tf[t] = tf.get(t, 0) + 1
        length = max(len(tokens), 1)
        return {t: (c / length) * self.idf.get(t, 1.0) for t, c in tf.items()}

    @staticmethod
    def _cosine(a: dict[str, float], b: dict[str, float]) -> float:
        if not a or not b:
            return 0.0
        common = set(a) & set(b)
        dot = sum(a[t] * b[t] for t in common)
        na = math.sqrt(sum(v*v for v in a.values()))
        nb = math.sqrt(sum(v*v for v in b.values()))
        return dot / (na * nb) if na and nb else 0.0

    def search(self, query: str, top_k: int = 4):
        qvec = self._vector(tokenize(query))
        scored = []
        for frag, vec in zip(self.fragments, self.vectors):
            score = self._cosine(qvec, vec)
            if score > 0:
                scored.append((score, frag))
        scored.sort(key=lambda item: item[0], reverse=True)
        return scored[:top_k]
