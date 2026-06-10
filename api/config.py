import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent / ".env")

ANTHROPIC_API_KEY = os.environ["ANTHROPIC_API_KEY"]
VOYAGE_API_KEY = os.environ["VOYAGE_API_KEY"]
PINECONE_API_KEY = os.environ["PINECONE_API_KEY"]
PINECONE_INDEX_NAME = os.environ.get("PINECONE_INDEX_NAME", "dnd-srd")

VOYAGE_MODEL = "voyage-4-lite"
CLAUDE_MODEL = "claude-sonnet-4-6"
TOP_K = 6          # number of chunks to retrieve per query
MAX_TOKENS = 1024  # max tokens in Claude's response
