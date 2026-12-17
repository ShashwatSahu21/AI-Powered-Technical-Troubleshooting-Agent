"""Documentation retrieval on Qdrant."""
import hashlib
import math
import os
import re
import uuid
from pathlib import Path

from qdrant_client import QdrantClient, models

KNOWLEDGE_DIR = Path(__file__).resolve().parents[1] / "knowledge"
COLLECTION_PREFIX = "docs"


class Embedder:
    """fastembed (semantic) by default; EMBEDDER=hash is a word-overlap stand-in for offline tests."""

    def __init__(self):
        self.kind = os.getenv("EMBEDDER", "fastembed")
        if self.kind == "fastembed":
            from fastembed import TextEmbedding
            self.model, self.size = TextEmbedding("BAAI/bge-small-en-v1.5"), 384
        else:
            self.size = 512

    def __call__(self, text: str) -> list[float]:
        if self.kind == "fastembed":
            return next(iter(self.model.embed([text]))).tolist()
        vector = [0.0] * self.size
        for word in re.findall(r"[a-z0-9_]+", text.lower()):
            vector[int(hashlib.md5(word.encode()).hexdigest(), 16) % self.size] += 1
        norm = math.sqrt(sum(v * v for v in vector)) or 1
        return [v / norm for v in vector]


class Store:
    def __init__(self):
        url = os.getenv("QDRANT_URL")
        self.client = QdrantClient(url=url) if url else QdrantClient(":memory:")
        self.embed = Embedder()
        self.collection = f"{COLLECTION_PREFIX}_{self.embed.kind}"
        if not self.client.collection_exists(self.collection):
            self.client.create_collection(self.collection, vectors_config=models.VectorParams(
                size=self.embed.size, distance=models.Distance.COSINE))
        for path in sorted(KNOWLEDGE_DIR.glob("*.md")):
            self.add(path.stem, path.read_text(encoding="utf-8"))

    def add(self, title: str, text: str) -> int:
        chunks = [c.strip() for c in re.split(r"\n\s*\n", text) if c.strip()]
        points = [models.PointStruct(
            id=str(uuid.uuid5(uuid.NAMESPACE_URL, f"{title}:{c}")),  # re-adding is harmless
            vector=self.embed(f"{title}. {c}"), payload={"title": title, "text": c})
            for c in chunks]
        if points:
            self.client.upsert(self.collection, points)
        return len(points)

    def search(self, query: str, limit: int = 4) -> list[dict]:
        hits = self.client.query_points(self.collection, query=self.embed(query[:4000]),
                                        limit=limit).points
        return [{"id": f"S{n}", **h.payload, "score": round(h.score, 3)}
                for n, h in enumerate(hits, 1)]
