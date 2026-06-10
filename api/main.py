"""
D&D SRD Expert — FastAPI backend.

Endpoints:
  POST /query   — retrieve relevant SRD chunks and stream Claude's answer via SSE
  GET  /health  — liveness check
"""
import json

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from generator import stream_answer
from retriever import retrieve, RetrievedChunk

app = FastAPI(title="D&D SRD Expert API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["POST", "GET"],
    allow_headers=["*"],
)


class QueryRequest(BaseModel):
    question: str


def _chunk_to_dict(chunk: RetrievedChunk) -> dict:
    return {
        "id": chunk.id,
        "name": chunk.name,
        "entity_type": chunk.entity_type,
        "score": round(chunk.score, 4),
        "text": chunk.text,
    }


def _sse(event_type: str, data: dict) -> str:
    """Format a Server-Sent Event."""
    return f"data: {json.dumps({'type': event_type, **data})}\n\n"


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/query")
def query(request: QueryRequest):
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty")

    def generate():
        # 1. Retrieve relevant chunks
        chunks = retrieve(request.question)

        # 2. Stream Claude's answer token by token
        for token in stream_answer(request.question, chunks):
            yield _sse("token", {"delta": token})

        # 3. Send sources after the answer is complete
        sources = [_chunk_to_dict(c) for c in chunks]
        yield _sse("sources", {"sources": sources})

        yield "data: [DONE]\n\n"

    return StreamingResponse(generate(), media_type="text/event-stream")
