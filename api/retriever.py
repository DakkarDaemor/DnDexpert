"""
Retrieval step: embed the user query with Voyage AI,
then find the top-k nearest chunks in Pinecone.
"""
from dataclasses import dataclass

import voyageai
from pinecone import Pinecone

from config import (
    VOYAGE_API_KEY,
    VOYAGE_MODEL,
    PINECONE_API_KEY,
    PINECONE_INDEX_NAME,
    TOP_K,
)

_voyage = voyageai.Client(api_key=VOYAGE_API_KEY)
_pc = Pinecone(api_key=PINECONE_API_KEY)
_index = _pc.Index(PINECONE_INDEX_NAME)


@dataclass
class RetrievedChunk:
    id: str
    score: float
    name: str
    entity_type: str
    text: str
    metadata: dict


def retrieve(query: str, top_k: int = TOP_K) -> list[RetrievedChunk]:
    """Embed query and return the top-k most relevant SRD chunks."""
    result = _voyage.embed([query], model=VOYAGE_MODEL, input_type="query")
    query_vector = result.embeddings[0]

    matches = _index.query(
        vector=query_vector,
        top_k=top_k,
        include_metadata=True,
    ).matches

    return [
        RetrievedChunk(
            id=m.id,
            score=m.score,
            name=m.metadata.get("name", ""),
            entity_type=m.metadata.get("entity_type", ""),
            text=m.metadata.get("text", ""),
            metadata=m.metadata,
        )
        for m in matches
    ]
