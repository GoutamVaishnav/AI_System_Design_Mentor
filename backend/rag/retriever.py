import os
import re
import hashlib
import math
from pathlib import Path
from typing import List

from dotenv import load_dotenv
from langchain_core.embeddings import Embeddings
from langchain_community.vectorstores import FAISS
from langchain_google_genai import GoogleGenerativeAIEmbeddings

load_dotenv()

VECTOR_DIR = Path("vector_store")


class LocalHashEmbeddings(Embeddings):
    """Small deterministic embeddings for local demos when Google embeddings fail."""

    def __init__(self, size: int = 384):
        self.size = size

    def _embed(self, text: str) -> List[float]:
        vector = [0.0] * self.size
        words = re.findall(r"[a-zA-Z0-9]+", text.lower())
        for word in words:
            digest = hashlib.md5(word.encode("utf-8")).hexdigest()
            index = int(digest[:8], 16) % self.size
            vector[index] += 1.0

        norm = math.sqrt(sum(value * value for value in vector)) or 1.0
        return [value / norm for value in vector]

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        return [self._embed(text) for text in texts]

    def embed_query(self, text: str) -> List[float]:
        return self._embed(text)


def _embeddings():
    provider = os.getenv("EMBEDDING_PROVIDER", "local").lower()
    if provider == "google":
        return GoogleGenerativeAIEmbeddings(model="models/text-embedding-004")
    return LocalHashEmbeddings()


def _load_db():
    if not VECTOR_DIR.exists():
        return None
    return FAISS.load_local(
        str(VECTOR_DIR),
        _embeddings(),
        allow_dangerous_deserialization=True,
    )


def retrieve_context(query: str, k: int = 4) -> str:
    db = _load_db()
    if not db:
        return "No uploaded notes found yet. Use general system design knowledge."

    docs = db.similarity_search(query, k=k)
    parts = []
    for i, doc in enumerate(docs, start=1):
        source = doc.metadata.get("source", "uploaded notes")
        page = doc.metadata.get("page", "?")
        parts.append(f"[S{i}] {source}, page {page}\n{doc.page_content}")
    return "\n\n".join(parts)


def get_sources(query: str, k: int = 4) -> List[str]:
    db = _load_db()
    if not db:
        return []
    docs = db.similarity_search(query, k=k)
    sources = []
    for doc in docs:
        source = doc.metadata.get("source", "uploaded notes")
        page = doc.metadata.get("page", "?")
        label = f"{source} page {page}"
        if label not in sources:
            sources.append(label)
    return sources
