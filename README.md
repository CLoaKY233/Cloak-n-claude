# claudeknows

Claude Code plugin for persistent conversation memory.

## Included Skills

- `learn`
- `find-learnings`
- `obtain`
- `delete-memory`

## Storage

The plugin stores memory in `~/.claude/memory/` by default so it works across projects after installation.

Set `CLAUDE_MEMORY_DIR` to override the storage location during local testing or for a custom setup.

## Local Test

```bash
claude --plugin-dir ./claudeknows
```

Then invoke:

```text
/claudeknows:learn
/claudeknows:find-learnings
/claudeknows:obtain
/claudeknows:delete-memory
```
