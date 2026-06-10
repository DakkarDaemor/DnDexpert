"use client";

import { useState } from "react";
import ReactMarkdown from "react-markdown";
import SourceCard from "./SourceCard";
import type { Message } from "@/types";

export default function MessageBubble({ message }: { message: Message }) {
  const [showSources, setShowSources] = useState(false);
  const isUser = message.role === "user";

  if (isUser) {
    return (
      <div className="flex justify-end">
        <div className="max-w-[88%] sm:max-w-[75%] rounded-2xl rounded-tr-sm bg-red-900 px-4 py-3 text-stone-100 text-sm">
          {message.content}
        </div>
      </div>
    );
  }

  return (
    <div className="flex flex-col gap-2 max-w-[95%] sm:max-w-[85%]">
      <div className="rounded-2xl rounded-tl-sm bg-stone-800 px-4 py-3 text-stone-100 leading-relaxed prose prose-invert prose-sm max-w-none">
        <ReactMarkdown>{message.content}</ReactMarkdown>
        {message.isStreaming && (
          <span className="ml-1 inline-block h-4 w-0.5 bg-stone-400 animate-pulse" />
        )}
      </div>

      {message.sources && message.sources.length > 0 && (
        <div>
          <button
            onClick={() => setShowSources((v) => !v)}
            className="text-xs text-stone-500 hover:text-stone-300 transition-colors ml-1"
          >
            {showSources ? "▲ Hide" : "▼ Show"} {message.sources.length} source
            {message.sources.length !== 1 ? "s" : ""}
          </button>

          {showSources && (
            <div className="mt-2 flex flex-col gap-2">
              {message.sources.map((source) => (
                <SourceCard key={source.id} source={source} />
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
