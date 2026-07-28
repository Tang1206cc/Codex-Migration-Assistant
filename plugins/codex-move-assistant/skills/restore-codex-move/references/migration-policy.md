# Codex restore policy

## Restoration classes

| Class | Restore treatment |
|---|---|
| Memories, guidance, rules, Skills, personal plugin source | Transactional file merge |
| Portable preferences | Deep-merge into destination config with backup |
| Redacted MCP/Hooks/review config | Save review JSON; activate only after explicit approval |
| Managed plugins/connectors | Reinstall through supported management and reauthorize |
| Automations | Quarantine by package ID; never auto-enable |
| History | Explicit opt-in; cross-OS needs an additional override; UI restoration unsupported |
| Projects/toolchains | Compare inventory; transfer/install separately |
| Auth/secrets/keychains/databases/UI state | Never restore |

## Transaction

1. Verify ZIP structure, schema, all declarations, hashes, mappings, path compatibility, and config shape.
2. Plan without writes.
3. Stage every changed byte under `move-staging/<package-id>/` and hash it.
4. Back up each conflicting destination under `move-backups/<package-id>/originals/`.
5. Atomically replace per file.
6. Roll back committed destinations if commit fails.
7. Verify final hashes and TOML parsing.
8. Write `restore-report.json`.

Never mirror or remove destination-only files.

## Memory semantics

Hash-identical memory files are deduplicated. When the same path differs, retain the destination and place the incoming file under `memories/imports/<package-id>/`. This avoids silent semantic loss. Restart Codex and test recognition. The package performs a one-time local migration, not cloud or bidirectional synchronization.

## Post-restore gates

- Restart and sign in.
- Confirm memories and one restored Skill.
- Reinstall/reauthorize plugins and connectors.
- Supply secrets through destination credential mechanisms.
- Review MCP commands, Hooks, notifications, and providers.
- Review quarantined automations before recreating/enabling.
- Clone or transfer projects and reconcile absolute paths, runtimes, architectures, Git hooks, and OS permissions.

Official evidence:

- https://learn.chatgpt.com/docs/customization/memories
- https://learn.chatgpt.com/docs/config-file/environment-variables
- https://learn.chatgpt.com/docs/config-file/config-basic
- https://learn.chatgpt.com/docs/config-file/config-advanced
- https://learn.chatgpt.com/docs/agent-configuration/agents-md
- https://learn.chatgpt.com/docs/agent-configuration/rules
- https://learn.chatgpt.com/docs/auth
- https://developers.openai.com/plugins
