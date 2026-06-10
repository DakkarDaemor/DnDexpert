import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent / ".env")

ANTHROPIC_API_KEY = os.environ["ANTHROPIC_API_KEY"]
VOYAGE_API_KEY = os.environ["VOYAGE_API_KEY"]
PINECONE_API_KEY = os.environ["PINECONE_API_KEY"]
PINECONE_INDEX_NAME = os.environ.get("PINECONE_INDEX_NAME", "dnd-srd")

DATA_DIR = Path(__file__).parent.parent / "data" / "srd"

VOYAGE_MODEL = "voyage-4-lite"
PINECONE_DIMENSION = 1024  # voyage-4-lite default
EMBED_BATCH_SIZE = 128      # Voyage AI max per request
EMBED_REQUEST_DELAY = 0     # no delay needed with payment method on account
UPSERT_BATCH_SIZE = 100     # Pinecone recommended batch size
