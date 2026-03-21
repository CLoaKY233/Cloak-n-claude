#!/usr/bin/env python3
"""
save_memory.py — Read a summary from stdin and save it as a JSON memory entry.

Usage:
    echo "summary text" | uv run save_memory.py --tag mytag
    uv run save_memory.py --tag mytag  (then type summary, end with EOF)
"""

import argparse
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path


def resolve_memory_dir() -> Path:
    override = os.environ.get("CLAUDE_MEMORY_DIR")
    if override:
        return Path(override).expanduser()
    return Path.home() / ".claude" / "memory"


def sanitize_tag(tag: str) -> str:
    tag = tag.lower().strip()
    tag = re.sub(r"[^a-z0-9-]", "-", tag)
    tag = re.sub(r"-+", "-", tag).strip("-")
    return tag or "general"


def main():
    parser = argparse.ArgumentParser(description="Save a memory entry from stdin.")
    parser.add_argument("--tag", default="general", help="Project tag for this memory")
    args = parser.parse_args()

    tag = sanitize_tag(args.tag)
    summary = sys.stdin.read().strip()

    if not summary:
        print("ERROR: No summary provided on stdin.", file=sys.stderr)
        sys.exit(1)

    word_count = len(summary.split())
    if word_count < 5:
        print(f"ERROR: Summary too short ({word_count} words). Minimum is 5.", file=sys.stderr)
        sys.exit(1)

    memory_dir = resolve_memory_dir()
    memory_dir.mkdir(parents=True, exist_ok=True)

    now = datetime.now(timezone.utc)
    entry_id = now.strftime("%Y%m%dT%H%M%S")
    filename = f"{entry_id}_{tag}.json"
    filepath = memory_dir / filename

    # Avoid collisions on the same second
    counter = 0
    while filepath.exists():
        counter += 1
        filename = f"{entry_id}_{counter:02d}_{tag}.json"
        filepath = memory_dir / filename

    entry = {
        "id": entry_id,
        "timestamp": now.isoformat(),
        "tag": tag,
        "summary": summary,
        "word_count": word_count,
        "source": "learn",
    }

    filepath.write_text(json.dumps(entry, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Saved: {filepath.name}")


if __name__ == "__main__":
    main()
