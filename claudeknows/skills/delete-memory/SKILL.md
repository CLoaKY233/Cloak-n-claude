---
name: delete-memory
description: Delete one or more stored memory entries by ID, tag, or keyword. Use when the user wants to remove saved memories.
model: claude-haiku-4-5
allowed-tools: Bash(uv *)
model: claude-haiku-4-5
argument-hint: [id:ENTRYID | project:TAG | keyword]
---

Delete stored memory entries.

## Instructions

1. Parse $ARGUMENTS:
   - `id:ENTRYID` → pass `--id ENTRYID` (delete single entry by ID)
   - `project:tagname` → pass `--tag tagname` (delete all entries with that tag)
   - plain word → pass `--keyword WORD` (delete all entries matching keyword)
   - empty → ask the user to provide an ID, tag, or keyword first
2. Run:

```bash
uv run skills/delete-memory/scripts/delete_memory.py --id ENTRYID
# or
uv run skills/delete-memory/scripts/delete_memory.py --tag TAGNAME
# or
uv run skills/delete-memory/scripts/delete_memory.py --keyword KEYWORD
```

3. The script lists what it will delete and asks for confirmation via `--confirm` flag.
   - First run (no `--confirm`): shows a preview of matching entries, does NOT delete
   - Re-run with `--confirm`: actually deletes

4. Show the user what was found, then ask: "Should I delete these N entries? (run with --confirm to proceed)"
5. If the user says yes, re-run the same command with `--confirm` appended.
6. Report how many entries were deleted.

## Edge Cases

- If no entries match, say so clearly
- Never delete without showing the user what will be affected first

## Storage

- Reads from `~/.claude/memory/` by default
- Respects `CLAUDE_MEMORY_DIR` when set
