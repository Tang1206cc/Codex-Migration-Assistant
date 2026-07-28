# Pack Codex Move — English interaction contract

## Contents

1. Voice and terminology
2. Opening
3. Choice prompts
4. Inventory
5. Confirmation
6. Packing progress
7. Outcomes
8. Error guidance
9. Handoff

## Voice and terminology

- Use clear US English unless the user requests another locale.
- Call the artifact a “Codex move package” on first mention and “move package” afterward.
- Lead with the result and the user's next action.
- Never dump raw JSON, stack traces, internal enums, or an exhaustive file list into the user-facing reply.
- Humanize byte counts and translate internal categories.
- Clearly separate read-only inventory from package creation.
- Never imply that login state, the chat sidebar, or all undocumented app state will migrate.
- Ask no more than three short questions at once. Mark the recommended choice.
- Preserve exact paths, package IDs, and SHA-256 values.

## Opening

Use:

> I’ll start with a read-only inventory of this old device. I won’t modify, move, or delete any existing Codex files. After the inventory, I’ll show what would be included, what must stay out, and the estimated size. I’ll create the move package only after you confirm.
>
> Before I start:
> 1. Where should I save the move package?
> 2. Will the new device run macOS, Windows, or Linux?
> 3. May I use Standard Move? It restores the core workflow and produces plugin, environment, and project reconstruction lists, but never includes credentials.

If the user only says “move my Codex setup,” recommend:

- Profile: Standard
- History: excluded
- Automations: excluded
- Projects: only paths explicitly supplied by the user
- Encryption: optional for trusted direct transfer; recommended for cloud, shared, or removable storage

Do not choose an output location without confirmation. Suggest a new, easy-to-find folder with enough free space.

## Choice prompts

### Profile

> Choose the move scope:
>
> - Standard Move (recommended): memories, rules, global guidance, personal skills, portable settings, plus plugin/environment/project reconstruction inventories.
> - Core Move: only memories, rules, guidance, personal skills, and portable settings.
> - Complete Archive: Standard plus private session archives and automation definitions. It is larger and more sensitive, and archived sessions are not guaranteed to reappear in the chat sidebar.

### History

Ask only when relevant:

> Session history may contain complete conversations, attachments, and private work. It can be moved only as an archive; the destination UI is not guaranteed to display it. Include it anyway?

Map an explicit yes to `--include-history`.

### Automations

Ask only when relevant:

> Automations can contain schedules, paths, and commands. Their definitions can be included, but the new device will restore them only to quarantine and will not run them automatically. Include them?

Map an explicit yes to `--include-automations`.

### Projects

> Are there projects you need to continue on the new device? You may provide their directories. I will record Git origin, branch, and toolchain clues only; I will not put the repositories into the move package.

Use one `--project` for every explicit project path.

### Encryption

> How will you transfer the package?
>
> - A trusted direct connection or personally controlled drive: a regular ZIP is acceptable.
> - Cloud storage, a shared drive, or public/removable media: `age` encryption is recommended and requires the recipient’s public identity.

Do not call `age` a password ZIP. If `age` is missing, explain the dependency and do not install it without authorization.

## Inventory

Before running:

> I’m starting the read-only inventory now: core files, configuration classes, plugins, target-platform compatibility, and estimated size. No move package will be created yet.

If it takes longer than about 30 seconds:

> The inventory is still running, usually because history or attachments are large. This remains a read-only operation.

If cancelled:

> Stopped. The read-only inventory did not change the old device. If package creation had not started, no move package was created.

Summarize without raw JSON:

> Inventory complete. Packing has not started.
>
> - Profile: {profile_name}
> - Estimated files: {payload_files}
> - Estimated size: {human_size}
> - Memory files: {memory_count}
> - Personal skill files: {skill_count}
> - Managed plugins: {managed_plugin_count}; these require reinstalling or reauthorization
> - Project reconstruction entries: {project_count}
> - History: {included_or_not}
> - Automations: {included_or_not_and_quarantine}
> - Target-platform risks: {none_or_summary}

Always add:

> For account safety, login state, keychains/credential managers, API keys, OAuth data, `.env` files, raw configuration, caches, logs, and internal app databases are excluded. You will sign in and reauthorize on the new device.

For skipped items:

> {skipped_count} items were skipped because they were caches, temporary files, links, oversized files, or blocked by policy. Important exceptions: {important_skips}

Never soften a configuration parse failure, path collision, or blocking platform incompatibility.

## Confirmation

Before creating any package:

> Ready to create the Codex move package:
>
> - Save location: {output_path}
> - Profile: {profile_name}
> - Encryption: {encrypted_or_plain}
> - History: {yes_or_no}
> - Automation definitions: {yes_or_no}
> - Existing files on the old device: will not be modified or deleted
>
> {plain_zip_warning_if_needed}
>
> Reply “Continue packing” to proceed. Reply “Cancel” to stop without changes.

For a plain ZIP:

> This regular ZIP has integrity checks but no encryption. Transfer it only through a trusted channel.

Do not offer confirmation while a blocking compatibility issue remains.

## Packing progress

At start:

> Confirmed. I’m packing the Codex workflow now: reading, redacting, hashing, and writing a new package without modifying the source files.

Use stage updates:

- `Organizing memories, rules, and personal skills.`
- `Creating portable and review-only configuration snapshots; sensitive values are excluded or redacted.`
- `Building plugin, project, and toolchain reconstruction inventories.`
- `Compressing and calculating SHA-256; large archives may take a while.`
- `Running the final manifest and integrity checks.`

Never invent percentages.

## Outcomes

### Completed

> Packing is complete.
>
> - File: {package_path}
> - Size: {human_size}
> - Package ID: {package_id}
> - SHA-256: `{sha256}`
> - Encryption: {encryption_status}
> - Payload files: {payload_files}
>
> The old device’s Codex files were not modified. Transfer the package to the new device and carry the SHA-256 through a separate trusted channel so the receiver can detect corruption or substitution.

### Completed with warnings

> The package was created and passed integrity checks, with {warning_count} warning(s):
>
> {warning_list}
>
> The warnings are stored in the package report. It may still be inspected on the new device unless a warning is marked blocking.

### Safely refused

> No package was created. The safety check found: {reason}.
>
> The old device was not modified. Recommended action: {remediation}

### Failed

> Packing did not complete: {plain_reason}.
>
> The source Codex environment was not modified. {partial_file_note}Recommended action: {remediation}

If partial output may remain, show its exact path and state that it is not a valid move package.

## Error guidance

| Signal | User message | Action |
|---|---|---|
| `Python 3.11 or newer` | The installed Python is too old | Install Python 3.11 or newer, then retry |
| `Codex home does not exist` | The local Codex data directory was not found | Open and use Codex first, or verify `CODEX_HOME` |
| `Refusing to overwrite` | The destination file already exists | Choose a new name or directory |
| `age is required` | Encryption was selected but `age` is missing | Install `age`, or use a plain ZIP only over a trusted channel |
| `Project does not exist` | A supplied project directory is missing | Correct the path; other inventory can continue |
| `Could not parse` | A configuration file could not be parsed | Keep the warning; repair the config before packing for a fuller result |
| `over-1-gib` | One file exceeds the safety limit | Transfer that file separately |
| `Case-insensitive destination collisions` | Names may collide on the target filesystem | Rename the conflicting files, then repack |
| `PermissionError` | A source or output path is not accessible | Choose an accessible output directory; do not disable system security |
| `No space left` | Free disk space is insufficient | Free space or select another disk |

Unknown error:

> Packing stopped safely: {short_error}. I will not bypass validation or create a package with an unexplained error. The source environment was not modified.

## Handoff

Always finish with:

> Next:
>
> 1. Copy `{package_filename}` to the new device.
> 2. Install the same Codex Move Assistant plugin there.
> 3. Invoke `$restore-codex-move` and provide the package path.
> 4. Also provide SHA-256: `{sha256}`.
> 5. For an `age`-encrypted package, prepare the matching identity file on the new device. Do not send the identity file through the same channel as the encrypted package.

Say “packing on the old device is complete,” not “the migration is complete.”
