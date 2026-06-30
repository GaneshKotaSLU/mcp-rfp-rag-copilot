from __future__ import annotations

import math
import re
from dataclasses import dataclass
from pathlib import Path

from rfp_rag_copilot.config import KB_DIR

TOKEN_RE = re.compile(r"[a-zA-Z0-9_]+")


@dataclass
class DocChunk:
    doc_id: str
    title: str
    text: str


def _tokenize(text: str) -> list[str]:
    return [m.group(0).lower() for m in TOKEN_RE.finditer(text)]


class LocalRetriever:
    def __init__(self, kb_dir: Path | None = None):
        self.kb_dir = kb_dir or KB_DIR
        self.docs = self._load_docs()
        self.df = self._doc_frequency()

    def _load_docs(self) -> list[DocChunk]:
        docs: list[DocChunk] = []
        for path in sorted(self.kb_dir.glob("*.md")):
            content = path.read_text(encoding="utf-8").strip()
            title = content.splitlines()[0].lstrip("# ").strip() if content else path.stem
            docs.append(DocChunk(doc_id=path.stem, title=title, text=content))
        return docs

    def _doc_frequency(self) -> dict[str, int]:
        df: dict[str, int] = {}
        for doc in self.docs:
            for token in set(_tokenize(doc.text)):
                df[token] = df.get(token, 0) + 1
        return df

    def _score(self, query_tokens: list[str], doc: DocChunk) -> float:
        if not query_tokens:
            return 0.0

        doc_tokens = _tokenize(doc.text)
        if not doc_tokens:
            return 0.0

        tf: dict[str, int] = {}
        for token in doc_tokens:
            tf[token] = tf.get(token, 0) + 1

        n_docs = max(len(self.docs), 1)
        score = 0.0
        for token in query_tokens:
            freq = tf.get(token, 0)
            if freq == 0:
                continue
            idf = math.log((n_docs + 1) / (1 + self.df.get(token, 0))) + 1.0
            score += (freq / len(doc_tokens)) * idf
        return score

    def search(self, query: str, top_k: int = 3) -> list[dict]:
        query_tokens = _tokenize(query)
        scored: list[tuple[float, DocChunk]] = []
        for doc in self.docs:
            scored.append((self._score(query_tokens, doc), doc))

        scored.sort(key=lambda x: x[0], reverse=True)
        results = []
        for score, doc in scored[:top_k]:
            if score <= 0:
                continue
            results.append(
                {
                    "doc_id": doc.doc_id,
                    "title": doc.title,
                    "score": round(score, 4),
                    "snippet": doc.text[:260].replace("\n", " "),
                }
            )
        return results

    def get_doc(self, doc_id: str) -> dict:
        for doc in self.docs:
            if doc.doc_id == doc_id:
                return {"doc_id": doc.doc_id, "title": doc.title, "content": doc.text}
        return {"error": f"Document '{doc_id}' not found"}
