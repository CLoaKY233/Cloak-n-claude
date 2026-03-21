#!/usr/bin/env python3
"""
find_memory.py — Search memory entries by keyword or project tag.

Usage:
    uv run find_memory.py                      # list all
    uv run find_memory.py --keyword auth       # keyword search
    uv run find_memory.py --tag myproject      # filter by tag
"""

import argparse
import json
import os
import sys
from pathlib import Path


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


def main():
    parser = argparse.ArgumentParser(description="Search memory entries.")
    parser.add_argument("--keyword", default=None, help="Search term (case-insensitive)")
    parser.add_argument("--tag", default=None, help="Filter by exact project tag")
    args = parser.parse_args()

    entries = load_all_entries()

    if not entries:
        print(json.dumps({"results": [], "total": 0, "message": "No memories found."}))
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

    output = {
        "results": results,
        "total": len(results),
        "message": f"Found {len(results)} entr{'y' if len(results) == 1 else 'ies'}.",
    }
    print(json.dumps(output, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
