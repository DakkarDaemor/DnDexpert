# D&D SRD Expert

A RAG (Retrieval-Augmented Generation) application for querying the Dungeons & Dragons 5.1 System Reference Document, built from scratch to demonstrate core RAG concepts.

## Architecture

```
data/srd/          ← SRD 5.1 JSON files (5e-database)
ingestion/         ← Python pipeline: parse → chunk → embed → upsert to Pinecone
api/               ← FastAPI: query → embed → retrieve → generate with Claude
web/               ← Next.js: chat UI with source citations
```

## RAG Pipeline

1. **Chunking**: Each SRD entity (spell, monster, class, rule) becomes one or more chunks with structured metadata
2. **Embedding**: Voyage AI `voyage-4-lite` generates 1024-dim vectors
3. **Storage**: Pinecone stores vectors + metadata for filtered retrieval
4. **Retrieval**: User query → embed → top-k nearest neighbors (with optional metadata filters)
5. **Generation**: Claude Sonnet synthesizes an answer from retrieved chunks + original question

## Stack

| Layer | Technology |
|---|---|
| LLM | Claude Sonnet (Anthropic) |
| Embeddings | Voyage AI `voyage-4-lite` |
| Vector DB | Pinecone |
| Backend | Python + FastAPI |
| Frontend | Next.js + TypeScript |

## Setup

### 1. Clone and configure

```bash
git clone <repo>
cp .env.example .env
# Fill in your API keys
```

### 2. Download SRD data

```bash
cd data/srd
# Download from https://github.com/5e-bits/5e-database/releases
# Extract the JSON files here
```

### 3. Run ingestion pipeline

```bash
cd ingestion
python -m venv .venv && source .venv/bin/activate  # or .venv\Scripts\activate on Windows
pip install -r requirements.txt
python ingest.py
```

### 4. Start the API

```bash
cd api
pip install -r requirements.txt
uvicorn main:app --reload
```

### 5. Start the frontend

```bash
cd web
npm install
npm run dev
```

## Data source

SRD 5.1 JSON data from [5e-bits/5e-database](https://github.com/5e-bits/5e-database) — released under the D&D 5.1 SRD Creative Commons license.
