# video-automation-log.md — line format

`- <YYYY-MM-DD HH:MM> \`[TAG]\` message`

| Tag | Use for |
| :-- | :-- |
| `[DECISION]` | Creative/architectural direction confirmed (route chosen, config version, assumptions) |
| `[TOOL_ACCESS]` | MCP/CLI calls: `edit_item`, `edit_captions`, `manage_template`, `duplicate_project`, `target_project` |
| `[COMMAND]` | Terminal commands run (script + args) |
| `[PROJECT]` | Project ID, timeline ID, asset registration, snapshot IDs |
| `[EDIT]` | Timeline modifications: cuts, overlays, SFX placed (reference item IDs) |
| `[EXPORT]` | Render settings, checksums, staging files |
| `[TUNE]` | Human deltas: `ID: op | before -> after (reason)` |
