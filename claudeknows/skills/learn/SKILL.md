---
name: learn
description: Summarize the current conversation and save it as a persistent memory entry. Use when the user wants to record what was discussed, decided, or built.
model: claude-haiku-4-5
allowed-tools: Bash(uv *)
argument-hint: [optional tag, e.g. myproject]
---

Save a summary of the current conversation to persistent memory.

## Instructions

1. Review the full conversation.
2. Write a dense summary (100–300 words) covering:
   - Main topic or problem addressed
   - Key decisions and their rationale
   - Code, commands, or configurations produced
   - Outcomes and next steps
3. Determine the tag:
   - Use $ARGUMENTS if provided (will be sanitized by the script)
   - Otherwise use "general"
4. Run the save script, piping the summary via stdin:

```bash
uv run skills/learn/scripts/save_memory.py --tag TAG <<'MEMSUMMARY'
YOUR SUMMARY TEXT HERE
MEMSUMMARY
```

5. Report back with the filename saved (the script prints it).

## Storage

- Saves to `~/.claude/memory/` by default
- Respects `CLAUDE_MEMORY_DIR` when set

## Edge Cases

- If the tag argument contains spaces or special characters, pass it as-is — the script sanitizes it
- If the script fails, report the error
- Do not save summaries shorter than 20 words — ask the user to provide more context first
