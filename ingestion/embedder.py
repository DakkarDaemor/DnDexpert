"""Voyage AI embedding wrapper."""
import time
from tqdm import tqdm
import voyageai

from config import VOYAGE_API_KEY, VOYAGE_MODEL, EMBED_BATCH_SIZE, EMBED_REQUEST_DELAY
from chunker import Chunk

_client = voyageai.Client(api_key=VOYAGE_API_KEY)


def embed_chunks(chunks: list[Chunk]) -> list[list[float]]:
    """Embed document chunks in batches. Returns vectors in the same order."""
    all_embeddings: list[list[float]] = []
    batches = list(range(0, len(chunks), EMBED_BATCH_SIZE))
    for idx, i in enumerate(tqdm(batches, desc="Embedding")):
        if idx > 0 and EMBED_REQUEST_DELAY > 0:
            time.sleep(EMBED_REQUEST_DELAY)
        batch = chunks[i : i + EMBED_BATCH_SIZE]
        result = _client.embed(
            [c.text for c in batch],
            model=VOYAGE_MODEL,
            input_type="document",
        )
        all_embeddings.extend(result.embeddings)
    return all_embeddings


def embed_query(text: str) -> list[float]:
    """Embed a single query string."""
    result = _client.embed([text], model=VOYAGE_MODEL, input_type="query")
    return result.embeddings[0]
