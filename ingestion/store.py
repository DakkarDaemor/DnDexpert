"""Pinecone vector store wrapper."""
from pinecone import Pinecone, ServerlessSpec

from config import (
    PINECONE_API_KEY,
    PINECONE_INDEX_NAME,
    PINECONE_DIMENSION,
    UPSERT_BATCH_SIZE,
)
from chunker import Chunk

_pc = Pinecone(api_key=PINECONE_API_KEY)


def get_or_create_index():
    existing = [idx.name for idx in _pc.list_indexes()]
    if PINECONE_INDEX_NAME not in existing:
        _pc.create_index(
            name=PINECONE_INDEX_NAME,
            dimension=PINECONE_DIMENSION,
            metric="cosine",
            spec=ServerlessSpec(cloud="aws", region="us-east-1"),
        )
        print(f"  [ok]   Created Pinecone index '{PINECONE_INDEX_NAME}'")
    else:
        print(f"  [ok]   Using existing index '{PINECONE_INDEX_NAME}'")
    return _pc.Index(PINECONE_INDEX_NAME)


def upsert_chunks(index, chunks: list[Chunk], embeddings: list[list[float]]) -> None:
    vectors = [
        {
            "id": chunk.id,
            "values": emb,
            # Store the full text in metadata so retrieval needs no separate DB
            "metadata": {**chunk.metadata, "text": chunk.text},
        }
        for chunk, emb in zip(chunks, embeddings)
    ]
    for i in range(0, len(vectors), UPSERT_BATCH_SIZE):
        index.upsert(vectors=vectors[i : i + UPSERT_BATCH_SIZE])
    print(f"  [ok]   Upserted {len(vectors)} vectors")
