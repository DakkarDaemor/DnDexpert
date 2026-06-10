"use client";

import { useState } from "react";
import type { Source } from "@/types";

const ENTITY_LABELS: Record<string, string> = {
  spell: "Spell",
  monster: "Monster",
  class: "Class",
  rule: "Rule",
  condition: "Condition",
  magic_item: "Magic Item",
  equipment: "Equipment",
};

const ENTITY_COLORS: Record<string, string> = {
  spell: "text-violet-400 border-violet-800",
  monster: "text-red-400 border-red-800",
  class: "text-amber-400 border-amber-800",
  rule: "text-sky-400 border-sky-800",
  condition: "text-orange-400 border-orange-800",
  magic_item: "text-emerald-400 border-emerald-800",
  equipment: "text-stone-400 border-stone-700",
};

export default function SourceCard({ source }: { source: Source }) {
  const [expanded, setExpanded] = useState(false);
  const colorClass = ENTITY_COLORS[source.entity_type] ?? "text-stone-400 border-stone-700";
  const label = ENTITY_LABELS[source.entity_type] ?? source.entity_type;

  return (
    <div className={`rounded border ${colorClass.split(" ")[1]} bg-stone-900 text-sm`}>
      <button
        onClick={() => setExpanded((v) => !v)}
        className="flex w-full items-center justify-between px-3 py-2 text-left hover:bg-stone-800 transition-colors"
      >
        <span className="flex items-center gap-2">
          <span className={`text-xs font-semibold uppercase tracking-wide ${colorClass.split(" ")[0]}`}>
            {label}
          </span>
          <span className="font-medium text-stone-200">{source.name}</span>
        </span>
        <span className="text-stone-500 text-xs ml-2">
          {(source.score * 100).toFixed(0)}% match {expanded ? "▲" : "▼"}
        </span>
      </button>

      {expanded && (
        <div className="px-3 pb-3 pt-1 text-stone-300 text-xs leading-relaxed whitespace-pre-line border-t border-stone-800">
          {source.text}
        </div>
      )}
    </div>
  );
}
