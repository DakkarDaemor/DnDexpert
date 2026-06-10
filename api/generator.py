"""
Generation step: build a prompt from retrieved chunks and stream Claude's answer.
"""
from collections.abc import Iterator

import anthropic

from config import ANTHROPIC_API_KEY, CLAUDE_MODEL, MAX_TOKENS
from retriever import RetrievedChunk

_client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

_SYSTEM_PROMPT = """\
You are an expert Dungeon Master assistant for D&D 5th Edition.
Answer questions using only the provided SRD context.
Be precise and cite the relevant rules, spells, or creatures by name.
If the context does not contain enough information to answer, say so clearly.\
"""


def _build_context(chunks: list[RetrievedChunk]) -> str:
    parts = []
    for i, chunk in enumerate(chunks, 1):
        parts.append(f"[{i}] {chunk.text}")
    return "\n\n---\n\n".join(parts)


def stream_answer(query: str, chunks: list[RetrievedChunk]) -> Iterator[str]:
    """Yield Claude's answer token by token."""
    context = _build_context(chunks)
    user_message = f"Context from the SRD:\n\n{context}\n\n---\n\nQuestion: {query}"

    with _client.messages.stream(
        model=CLAUDE_MODEL,
        max_tokens=MAX_TOKENS,
        system=_SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_message}],
    ) as stream:
        for text in stream.text_stream:
            yield text
