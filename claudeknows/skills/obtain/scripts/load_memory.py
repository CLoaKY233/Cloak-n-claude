#!/usr/bin/env python3
"""
load_memory.py — Load full memory entries for Claude ingestion.

Output is structured plain text optimized for Claude context loading.

Usage:
    uv run load_memory.py                      # load all (warns if >10)
    uv run load_memory.py --keyword auth
    uv run load_memory.py --tag myproject
    uv run load_memory.py --limit 5
"""

import argparse
import json
import os
import sys
from pathlib import Path

CONTEXT_WARNING_THRESHOLD = 10


def resolve_memory_dir() -> Path:
    override = os.environ.get("CLAUDE_MEMORY_DIR")
    if override:
        return Path(override).expanduser()
    return Path.home() / ".claude" / "memory"


def load_all_entries():
    memory_dir = resolve_memory_dir()
    if not memory_dir.exists():
        return []
    entries = []
    for fpath in sorted(memory_dir.glob("*.json"), reverse=True):  # newest first
        try:
            data = json.loads(fpath.read_text(encoding="utf-8"))
            entries.append(data)
        except (json.JSONDecodeError, OSError) as exc:
            print(f"WARNING: Could not read {fpath.name}: {exc}", file=sys.stderr)
    return entries


def format_for_ingestion(entries):
    lines = []
    lines.append("=== LOADED MEMORY CONTEXT ===")
    lines.append(f"Total entries: {len(entries)}")
    lines.append("")

    for i, entry in enumerate(entries, 1):
        ts = entry.get("timestamp", "unknown")
        tag = entry.get("tag", "general")
        summary = entry.get("summary", "")
        entry_id = entry.get("id", "unknown")
        wc = entry.get("word_count", len(summary.split()))

        lines.append(f"--- Memory {i} of {len(entries)} ---")
        lines.append(f"ID: {entry_id}")
        lines.append(f"Timestamp: {ts}")
        lines.append(f"Tag: {tag}")
        lines.append(f"Words: {wc}")
        lines.append("")
        lines.append(summary)
        lines.append("")

    lines.append("=== END MEMORY CONTEXT ===")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Load memory entries for Claude ingestion.")
    parser.add_argument("--keyword", default=None)
    parser.add_argument("--tag", default=None)
    parser.add_argument("--limit", type=int, default=0, help="Max entries to load (0 = unlimited)")
    args = parser.parse_args()

    entries = load_all_entries()

    if not entries:
        print("=== LOADED MEMORY CONTEXT ===")
        print("No memory entries found.")
        print("=== END MEMORY CONTEXT ===")
        return

    results = entries

    if args.tag:
        needle = args.tag.lower().strip()
        results = [e for e in results if e.get("tag", "").lower() == needle]

    if args.keyword:
        needle = args.keyword.lower()
        results = [
            e for e in results
            if needle in e.get("summary", "").lower()
            or needle in e.get("tag", "").lower()
        ]

    if len(results) > CONTEXT_WARNING_THRESHOLD and args.limit == 0:
        print(
            f"CONTEXT_WARNING: {len(results)} entries matched. "
            "Consider narrowing your search or use --limit to cap results.",
            file=sys.stderr,
        )

    if args.limit > 0:
        results = results[: args.limit]

    print(format_for_ingestion(results))


if __name__ == "__main__":
    main()
