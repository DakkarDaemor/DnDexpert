"""
D&D SRD ingestion pipeline — run once to populate Pinecone.

Usage:
    python ingest.py           # incremental upsert (safe to re-run)
    python ingest.py --reset   # wipe index first, then ingest
"""
import argparse

from chunker import load_all_chunks
from embedder import embed_chunks
from store import get_or_create_index, upsert_chunks


def main(reset: bool) -> None:
    print("=== D&D SRD Ingestion Pipeline ===\n")

    print("Step 1/3  Loading and chunking SRD data...")
    chunks = load_all_chunks()
    print(f"          Total: {len(chunks)} chunks\n")

    print("Step 2/3  Connecting to Pinecone...")
    index = get_or_create_index()
    if reset:
        print("          Deleting all existing vectors...")
        index.delete(delete_all=True)
    print()

    print("Step 3/3  Embedding and upserting...")
    embeddings = embed_chunks(chunks)
    upsert_chunks(index, chunks, embeddings)

    print(f"\n=== Done — {len(chunks)} chunks in Pinecone ===")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--reset", action="store_true", help="Wipe index before ingesting")
    args = parser.parse_args()
    main(reset=args.reset)
