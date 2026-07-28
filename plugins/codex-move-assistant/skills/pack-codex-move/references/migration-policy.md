# Codex migration policy

## Evidence boundary

OpenAI documents local memory under `~/.codex/memories/`, local state under `CODEX_HOME`, user config in `config.toml`, global guidance in `AGENTS.md`, user rules, file/keychain authentication, and plugin installation/cache behavior. OpenAI does not publish a stable import contract for every desktop database or UI state.

Official references:

- https://learn.chatgpt.com/docs/customization/memories
- https://learn.chatgpt.com/docs/config-file/environment-variables
- https://learn.chatgpt.com/docs/config-file/config-basic
- https://learn.chatgpt.com/docs/config-file/config-advanced
- https://learn.chatgpt.com/docs/agent-configuration/agents-md
- https://learn.chatgpt.com/docs/agent-configuration/rules
- https://learn.chatgpt.com/docs/auth
- https://developers.openai.com/plugins

## Classification

| Class | Examples | Pack treatment |
|---|---|---|
| Portable active | memories, guidance, rules, personal Skills, portable preferences | Include and restore automatically |
| Portable review | MCP launch definitions, Hooks, notifications, providers, profiles | Redact secrets and normalize home paths; require destination review |
| Reinstall | managed plugins/connectors | Record identity/version hint only |
| Reconstruct | projects, toolchains, package managers, OS permissions | Record metadata only |
| Sensitive | login, tokens, keys, OAuth, keychain/keyring, `.env` | Never collect |
| Unsupported internal | databases, caches, logs, UI/global state | Never collect |

## Profiles

- `core`: portable active state.
- `standard`: core plus review/reinstall/reconstruct metadata and personal plugin source.
- `complete`: standard plus session archives and automation definitions. This profile is more private; UI history restoration remains unsupported.

## Config rules

Parse TOML; never copy it raw. Allowlist portable values. For review-only sections, remove sensitive-looking keys and secret-like values, replace source home/Codex paths with `${HOME}` and `${CODEX_HOME}`, and replace other absolute paths with `<SOURCE_ABSOLUTE_PATH>`.

## Platform rules

- Use logical `codex_home` and `agents_home` roots.
- Reject traversal and detect case-insensitive collisions, Windows reserved names, invalid characters, and long relative paths.
- Skip symlinks, junctions, compiled dependencies, caches, databases, and temporary files.
- Never rewrite shell commands or install runtimes automatically.
- Record architecture and observed tools so the receiver can calculate gaps.
- Keep repositories outside the package; record explicit project metadata only.

## Encryption

Plain ZIP is integrity-checked but not confidential or authenticated. When privacy requires it, wrap the entire ZIP with `age`; carry the identity separately. Keep the separately printed whole-package SHA-256 for transfer verification.
