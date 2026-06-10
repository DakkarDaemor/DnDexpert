"use client";

import { useEffect, useRef, useState } from "react";
import MessageBubble from "./MessageBubble";
import type { Message, Source } from "@/types";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

function createId() {
  return Math.random().toString(36).slice(2);
}

async function* streamQuery(question: string): AsyncGenerator<
  { type: "token"; delta: string } | { type: "sources"; sources: Source[] }
> {
  const response = await fetch(`${API_URL}/query`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question }),
  });

  if (!response.ok) throw new Error(`API error: ${response.status}`);
  if (!response.body) throw new Error("No response body");

  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;

    buffer += decoder.decode(value, { stream: true });
    const lines = buffer.split("\n");
    buffer = lines.pop() ?? "";

    for (const line of lines) {
      if (!line.startsWith("data: ") || line === "data: [DONE]") continue;
      const event = JSON.parse(line.slice(6));
      yield event;
    }
  }
}

export default function ChatWindow() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    const question = input.trim();
    if (!question || loading) return;

    setInput("");
    setLoading(true);

    const userMsg: Message = { id: createId(), role: "user", content: question };
    const assistantId = createId();
    const assistantMsg: Message = {
      id: assistantId,
      role: "assistant",
      content: "",
      isStreaming: true,
    };

    setMessages((prev) => [...prev, userMsg, assistantMsg]);

    try {
      for await (const event of streamQuery(question)) {
        if (event.type === "token") {
          setMessages((prev) =>
            prev.map((m) =>
              m.id === assistantId ? { ...m, content: m.content + event.delta } : m
            )
          );
        } else if (event.type === "sources") {
          setMessages((prev) =>
            prev.map((m) =>
              m.id === assistantId ? { ...m, sources: event.sources, isStreaming: false } : m
            )
          );
        }
      }
    } catch (err) {
      setMessages((prev) =>
        prev.map((m) =>
          m.id === assistantId
            ? { ...m, content: "Error: could not reach the API.", isStreaming: false }
            : m
        )
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="flex flex-col h-dvh max-w-3xl mx-auto">
      {/* Header */}
      <header className="flex items-center gap-3 px-4 py-3 sm:px-6 sm:py-4 border-b border-stone-800 shrink-0">
        <span className="text-xl sm:text-2xl">⚔️</span>
        <div>
          <h1 className="font-bold text-stone-100 leading-none text-base sm:text-lg">D&amp;D SRD Expert</h1>
          <p className="text-xs text-stone-500 mt-0.5">Powered by RAG + Claude</p>
        </div>
      </header>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto px-3 py-3 sm:px-6 sm:py-4 flex flex-col gap-3 sm:gap-4">
        {messages.length === 0 && (
          <div className="flex flex-col items-center justify-center h-full gap-3 text-stone-600 px-2">
            <span className="text-5xl">🎲</span>
            <p className="text-sm text-center">Ask about spells, monsters, classes, or rules</p>
            <div className="flex flex-col sm:flex-row flex-wrap gap-2 items-center mt-2 w-full sm:justify-center">
              {[
                "What does the Fireball spell do?",
                "How does grappling work?",
                "What are the stats for a Dragon?",
              ].map((suggestion) => (
                <button
                  key={suggestion}
                  onClick={() => setInput(suggestion)}
                  className="text-xs border border-stone-700 rounded-full px-3 py-2 hover:border-stone-500 hover:text-stone-400 transition-colors w-full sm:w-auto text-center"
                >
                  {suggestion}
                </button>
              ))}
            </div>
          </div>
        )}

        {messages.map((message) => (
          <MessageBubble key={message.id} message={message} />
        ))}
        <div ref={bottomRef} />
      </div>

      {/* Input */}
      <form
        onSubmit={handleSubmit}
        className="px-3 py-3 sm:px-6 sm:py-4 border-t border-stone-800 flex gap-2 sm:gap-3 shrink-0"
      >
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask about D&D 5e…"
          disabled={loading}
          className="flex-1 bg-stone-800 rounded-xl px-3 py-3 sm:px-4 text-sm text-stone-100 placeholder-stone-500 outline-none focus:ring-1 focus:ring-red-700 disabled:opacity-50"
        />
        <button
          type="submit"
          disabled={!input.trim() || loading}
          className="bg-red-800 hover:bg-red-700 disabled:bg-stone-700 disabled:cursor-not-allowed rounded-xl px-4 sm:px-5 py-3 text-sm font-medium transition-colors shrink-0"
        >
          {loading ? "…" : "Ask"}
        </button>
      </form>
    </div>
  );
}
