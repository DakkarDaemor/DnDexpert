"""
Converts raw SRD JSON entities into Chunk objects ready for embedding.

Each entity type gets its own handler that:
  1. Builds a human-readable text string optimised for semantic search
  2. Extracts structured metadata for Pinecone filtered queries
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

from config import DATA_DIR


@dataclass
class Chunk:
    id: str
    text: str
    metadata: dict = field(default_factory=dict)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _desc(value) -> str:
    """Normalise a description that may be a string or a list of strings."""
    if isinstance(value, list):
        return " ".join(str(v) for v in value)
    return str(value) if value else ""


def _ability_block(m: dict) -> str:
    return (
        f"STR {m['strength']} DEX {m['dexterity']} CON {m['constitution']} "
        f"INT {m['intelligence']} WIS {m['wisdom']} CHA {m['charisma']}"
    )


# ---------------------------------------------------------------------------
# Entity handlers
# ---------------------------------------------------------------------------

def _chunk_spell(spell: dict) -> Chunk:
    classes = ", ".join(c["name"] for c in spell.get("classes", []))
    components = ", ".join(spell.get("components", []))
    desc = _desc(spell.get("desc", ""))
    higher = _desc(spell.get("higher_level", ""))

    text = (
        f"Spell: {spell['name']}\n"
        f"Level {spell['level']} {spell['school']['name']} | "
        f"Casting Time: {spell['casting_time']} | Range: {spell['range']} | "
        f"Duration: {spell['duration']} | Components: {components}\n"
        f"Classes: {classes}\n"
        f"{desc}"
    )
    if higher:
        text += f"\nAt Higher Levels: {higher}"

    return Chunk(
        id=f"spell-{spell['index']}",
        text=text,
        metadata={
            "name": spell["name"],
            "entity_type": "spell",
            "level": spell["level"],
            "school": spell["school"]["name"].lower(),
            "classes": classes,
            "ritual": spell.get("ritual", False),
            "concentration": spell.get("concentration", False),
        },
    )


def _chunk_monster(monster: dict) -> Chunk:
    ac_list = monster.get("armor_class", [])
    ac = ac_list[0].get("value", "?") if ac_list else "?"
    speed = ", ".join(f"{k} {v}" for k, v in monster.get("speed", {}).items())

    text = (
        f"Monster: {monster['name']}\n"
        f"{monster['size']} {monster['type']}, {monster.get('alignment', 'unaligned')}\n"
        f"AC {ac} | HP {monster['hit_points']} ({monster.get('hit_dice', '?')}) | Speed: {speed}\n"
        f"{_ability_block(monster)}\n"
        f"CR {monster['challenge_rating']} ({monster.get('xp', '?')} XP)"
    )

    for key, label in [
        ("special_abilities", "Special Abilities"),
        ("actions", "Actions"),
        ("legendary_actions", "Legendary Actions"),
    ]:
        items = monster.get(key, [])
        if items:
            parts = [f"{i['name']}: {_desc(i.get('desc', ''))}" for i in items]
            text += f"\n{label}: {'; '.join(parts)}"

    return Chunk(
        id=f"monster-{monster['index']}",
        text=text,
        metadata={
            "name": monster["name"],
            "entity_type": "monster",
            "monster_type": monster.get("type", "unknown"),
            "cr": float(monster.get("challenge_rating", 0)),
            "size": monster.get("size", "").lower(),
            "alignment": monster.get("alignment", ""),
        },
    )


def _chunk_class(cls: dict) -> Chunk:
    profs = ", ".join(p["name"] for p in cls.get("proficiencies", []))
    saves = ", ".join(s["name"] for s in cls.get("saving_throws", []))

    text = (
        f"Class: {cls['name']}\n"
        f"Hit Die: d{cls['hit_die']} | Saving Throws: {saves}\n"
        f"Proficiencies: {profs}"
    )

    return Chunk(
        id=f"class-{cls['index']}",
        text=text,
        metadata={
            "name": cls["name"],
            "entity_type": "class",
            "hit_die": cls.get("hit_die"),
        },
    )


def _chunk_rule_section(section: dict) -> Chunk:
    return Chunk(
        id=f"rule-{section['index']}",
        text=f"Rule: {section['name']}\n{_desc(section.get('desc', ''))}",
        metadata={
            "name": section["name"],
            "entity_type": "rule",
        },
    )


def _chunk_condition(condition: dict) -> Chunk:
    return Chunk(
        id=f"condition-{condition['index']}",
        text=f"Condition: {condition['name']}\n{_desc(condition.get('desc', ''))}",
        metadata={
            "name": condition["name"],
            "entity_type": "condition",
        },
    )


def _chunk_magic_item(item: dict) -> Chunk:
    rarity = item.get("rarity", {}).get("name", "unknown")
    return Chunk(
        id=f"magic-item-{item['index']}",
        text=f"Magic Item: {item['name']}\nRarity: {rarity}\n{_desc(item.get('desc', ''))}",
        metadata={
            "name": item["name"],
            "entity_type": "magic_item",
            "rarity": rarity.lower(),
        },
    )


def _chunk_equipment(item: dict) -> Chunk:
    category = item.get("equipment_category", {}).get("name", "")
    parts = [f"Equipment: {item['name']} ({category})"]

    cost = item.get("cost", {})
    if cost:
        parts.append(f"Cost: {cost.get('quantity', '?')} {cost.get('unit', '')}")

    damage = item.get("damage", {})
    if damage:
        parts.append(
            f"Damage: {damage.get('damage_dice', '?')} "
            f"{damage.get('damage_type', {}).get('name', '')}"
        )

    if item.get("weight"):
        parts.append(f"Weight: {item['weight']} lb")

    props = ", ".join(p["name"] for p in item.get("properties", []))
    if props:
        parts.append(f"Properties: {props}")

    desc = _desc(item.get("desc", ""))
    if desc:
        parts.append(desc)

    return Chunk(
        id=f"equipment-{item['index']}",
        text="\n".join(parts),
        metadata={
            "name": item["name"],
            "entity_type": "equipment",
            "category": category.lower(),
        },
    )


# ---------------------------------------------------------------------------
# File registry and loader
# ---------------------------------------------------------------------------

_FILE_HANDLERS: dict[str, Callable[[dict], Chunk]] = {
    "5e-SRD-Spells.json": _chunk_spell,
    "5e-SRD-Monsters.json": _chunk_monster,
    "5e-SRD-Classes.json": _chunk_class,
    "5e-SRD-Rule-Sections.json": _chunk_rule_section,
    "5e-SRD-Conditions.json": _chunk_condition,
    "5e-SRD-Magic-Items.json": _chunk_magic_item,
    "5e-SRD-Equipment.json": _chunk_equipment,
}


def load_all_chunks() -> list[Chunk]:
    chunks: list[Chunk] = []
    for filename, handler in _FILE_HANDLERS.items():
        path = DATA_DIR / filename
        if not path.exists():
            print(f"  [skip] {filename} — not found in data/srd/")
            continue
        with open(path, encoding="utf-8") as f:
            raw = json.load(f)
        entities = raw if isinstance(raw, list) else raw.get("results", [])
        file_chunks = [handler(e) for e in entities]
        print(f"  [ok]   {filename}: {len(file_chunks)} chunks")
        chunks.extend(file_chunks)
    return chunks
