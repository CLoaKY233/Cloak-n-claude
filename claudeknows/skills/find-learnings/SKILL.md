---
name: find-learnings
description: Search stored conversation memories by keyword or project tag. Supports project:tag filtering and keyword search. Use when the user wants to find past learnings, decisions, or context.
allowed-tools: Bash(uv *)
argument-hint: [keyword or project:tag]
model: claude-haiku-4-5
---

Search stored memory entries.

## Instructions

1. Parse $ARGUMENTS:
   - `project:tagname` → pass `--tag tagname`
   - plain word → pass `--keyword WORD`
   - empty → run with no flags (list all)
2. Run:

```bash
uv run skills/find-learnings/scripts/find_memory.py --keyword KEYWORD
# or
uv run skills/find-learnings/scripts/find_memory.py --tag TAGNAME
# or (no args = list all)
uv run skills/find-learnings/scripts/find_memory.py
```

3. The script outputs JSON. Display results grouped by tag, showing:
   - Timestamp (human-readable date)
   - Tag
   - First 2 sentences of the summary as a preview
   - Memory ID for reference
4. If no results, say no memories exist yet and suggest `/learn` to save some.
5. Remind the user they can run `/obtain KEYWORD` to load full context into the session.

## Storage

- Reads from `~/.claude/memory/` by default
- Respects `CLAUDE_MEMORY_DIR` when set
