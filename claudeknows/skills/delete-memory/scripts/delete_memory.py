#!/usr/bin/env python3
"""
delete_memory.py — Delete memory entries by ID, tag, or keyword.

Usage:
    uv run delete_memory.py --id 20260321T143022          # single entry
    uv run delete_memory.py --tag myproject               # all with tag
    uv run delete_memory.py --keyword auth                # all matching keyword
    uv run delete_memory.py --tag myproject --confirm     # actually delete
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
    for fpath in sorted(memory_dir.glob("*.json"), reverse=True):
        try:
            data = json.loads(fpath.read_text(encoding="utf-8"))
            data["_filepath"] = str(fpath)
            entries.append(data)
        except (json.JSONDecodeError, OSError) as exc:
            print(f"WARNING: Could not read {fpath.name}: {exc}", file=sys.stderr)
    return entries


def main():
    parser = argparse.ArgumentParser(description="Delete memory entries.")
    parser.add_argument("--id", default=None, help="Delete entry by ID")
    parser.add_argument("--tag", default=None, help="Delete all entries with this tag")
    parser.add_argument("--keyword", default=None, help="Delete all entries matching keyword")
    parser.add_argument("--confirm", action="store_true", help="Actually perform the deletion")
    args = parser.parse_args()

    if not any([args.id, args.tag, args.keyword]):
        print("ERROR: Provide --id, --tag, or --keyword to specify what to delete.", file=sys.stderr)
        sys.exit(1)

    entries = load_all_entries()

    if not entries:
        print("No memory entries found.")
        return

    targets = entries

    if args.id:
        targets = [e for e in targets if e.get("id") == args.id]

    if args.tag:
        needle = args.tag.lower().strip()
        targets = [e for e in targets if e.get("tag", "").lower() == needle]

    if args.keyword:
        needle = args.keyword.lower()
        targets = [
            e for e in targets
            if needle in e.get("summary", "").lower()
            or needle in e.get("tag", "").lower()
        ]

    if not targets:
        print("No matching entries found.")
        return

    # Preview
    print(f"{'Would delete' if not args.confirm else 'Deleting'} {len(targets)} entr{'y' if len(targets) == 1 else 'ies'}:\n")
    for e in targets:
        ts = e.get("timestamp", "unknown")[:10]
        tag = e.get("tag", "general")
        entry_id = e.get("id", "unknown")
        preview = e.get("summary", "")[:80].replace("\n", " ")
        print(f"  [{ts}] [{tag}] {entry_id}")
        print(f"  {preview}...")
        print()

    if not args.confirm:
        print("Run with --confirm to permanently delete these entries.")
        return

    deleted = 0
    for e in targets:
        fpath = Path(e["_filepath"])
        try:
            fpath.unlink()
            deleted += 1
        except OSError as exc:
            print(f"ERROR: Could not delete {fpath.name}: {exc}", file=sys.stderr)

    print(f"Deleted {deleted} entr{'y' if deleted == 1 else 'ies'}.")


if __name__ == "__main__":
    main()
