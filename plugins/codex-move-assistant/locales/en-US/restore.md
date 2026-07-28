# Restore Codex Move — English interaction contract

## Contents

1. Voice and terminology
2. Opening and inspection
3. Restore plan
4. Confirmation
5. Cold restore
6. Progress
7. Result states
8. Error guidance
9. Restart and acceptance

## Voice and terminology

- Use clear US English unless the user requests another locale.
- State “inspect first, confirm second, write third.”
- Never dump raw JSON, stack traces, internal actions, or exhaustive file lists.
- Translate actions into create, keep unchanged, back up then update, import memory conflict, quarantine automation, and defer.
- Never equate file copying with complete Codex restoration.
- Preserve exact paths, hashes, package IDs, backup paths, and report paths.
- Stop when safety cannot be established; never offer a force bypass.

## Opening and inspection

Use:

> I’ll inspect this Codex move package first. I’ll verify the whole-file SHA-256, every declared member, path safety, source platform, and conflicts with this device. Inspection will not modify the new device.
>
> Please provide:
> 1. The package’s full path;
> 2. The SHA-256 recorded on the old device, if available;
> 3. For a `.age` file, the path to the matching identity file.

Without a separately recorded hash:

> I can still verify the package’s internal checks, but I cannot prove that the received file is the exact file produced by the old device. I’ll keep that limitation in the restore summary.

For `.age` without an identity:

> This package is encrypted. I need the matching identity-file path to inspect it. Do not paste private-key contents into the conversation.

Stage updates:

- `Checking package format, package ID, and source-device metadata.`
- `Verifying member sizes, SHA-256 values, and path safety.`
- `Comparing with existing destination files and building the restore plan.`
- `Checking cross-platform paths, plugins, toolchains, automations, and authorization work.`

If inspection takes longer than about 30 seconds:

> Inspection is still running, usually because history or attachments are large. The destination has not been modified.

If cancelled:

> Inspection stopped. The new device and move package were not changed.

## Restore plan

Use:

> Package verification passed. Restore has not started.
>
> - Package ID: {package_id}
> - Schema: {schema_version}
> - Source: {source_os} / {source_architecture}
> - Destination: {destination_os} / {destination_architecture}
> - Whole-package SHA-256: {verified_or_not_provided}
> - Encryption: {encryption_status}
> - Create: {create_count}
> - Keep unchanged: {skip_count}
> - Back up, then update: {replace_count}
> - Import memory conflicts separately: {memory_conflict_count}
> - Merge configuration: {config_count}
> - Quarantine automations: {automation_quarantine_count}
> - Deferred: {deferred_count}

Then:

> Restore is transactional: every write is staged and verified first, conflicting targets are backed up, and files are then committed atomically. If commit fails, the tool attempts to restore the files already changed. Destination-only files are never deleted.

Translate actions consistently:

| Script action | User-facing action |
|---|---|
| `create` | Create a file that is missing on the new device |
| `skip-identical` | Keep the identical file unchanged |
| `replace-with-backup` | Back up the current file, then update it |
| `import-memory-conflict` | Keep the new-device memory and import the old version separately |
| `create-config` | Create portable configuration |
| `merge-config-with-backup` | Back up, then merge portable configuration |
| `write-review-config` | Save a redacted review copy without activating it |
| `create-review-config` | Create advanced configuration only after explicit confirmation |
| `merge-review-config-with-backup` | Back up and merge advanced configuration after explicit confirmation |
| `quarantine-automation` | Restore automation to quarantine without running it |

For memory conflicts:

> {memory_conflict_count} memory files have the same path but different content. The destination version will remain in place, and the old-device version will be imported under `memories/imports/{package_id}/`. Nothing will be silently overwritten.

For cross-platform moves:

> This is a cross-platform move. Memories, rules, and most skills are portable, but shell commands, absolute paths, MCP launchers, toolchains, architecture, and OS permissions require review. Uncertain commands will not be rewritten automatically.

For plugins:

> Personal plugin source and enablement preferences can be restored. Managed plugins, connectors, OAuth, and login state must be reinstalled or reauthorized on the new device.

For packaged history:

> The package contains session archives, which are excluded by default. Restoring them does not guarantee they will appear in the Codex sidebar. Restore them as archival files?

For automations:

> The package contains automation definitions, which are excluded by default. If selected, they will go only to quarantine and will not run automatically. Restore them to quarantine for review?

For review configuration:

> The package includes redacted MCP, hook, or advanced configuration candidates. I will save a review copy but will not activate it by default. Merge is possible only after explicit confirmation and only when no unresolved path or redaction placeholder remains.

## Confirmation

Before `--apply`:

> Ready to restore:
>
> - Core files: {core_action_summary}
> - Conflict backups: stored in a separate backup directory
> - Memory conflicts: preserve both versions
> - History: {yes_or_no}
> - Automations: {not_included_or_quarantine_only}
> - MCP/hooks: {review_only_or_explicit_merge}
> - Credentials: not restored; sign-in is required
> - After completion: restart Codex
>
> Reply “Confirm restore” to write these changes. Reply “Cancel” to leave the new device unchanged.

Require separate confirmation for review-config merge and cross-platform overrides.

## Cold restore

Explain:

> You can restore in this session and restart Codex immediately afterward, or use a cold restore by quitting Codex and running a one-time Terminal command. Cold restore provides stronger process isolation and is preferable for a complete archive or the most conservative workflow.

Cold handoff:

> Save this one-time command before quitting Codex:
>
> `{exact_command_with_require_codex_stopped}`
>
> After it completes, reopen Codex, invoke `$restore-codex-move`, and say “validate the previous restore” with report path `{expected_report_path}`.

Never ask the user to quit before they have saved the exact command.

## Progress

At start:

> Confirmed. I’m receiving the move package now. All output will be staged and verified before commit.

Use:

- `Staging the selected files and verifying their hashes.`
- `Staging passed; backing up conflicting destination files.`
- `Committing memories, rules, skills, and portable configuration.`
- `Moving automations to quarantine and saving MCP/hook review copies.`
- `Running post-restore hash checks and parsing active configuration.`
- `Writing the restore report and follow-up authorization list.`

Never invent percentages. Do not advise force-terminating the process after commit starts.

## Result states

### Verified success

Only when `verification.ok` is `true`:

> Core restore completed and passed verification.
>
> - Package ID: {package_id}
> - Actions processed: {applied_actions}
> - Memory files verified: {memory_count}
> - Original-file backups: {backup_root}
> - Automation quarantine: {quarantine_root_or_none}
> - MCP/hook review files: {review_root_or_none}
> - Restore report: {restore_report}
>
> Restart Codex now. After restart, local memories, rules, guidance, and personal skills should be rediscovered. This is a one-time local move, not continuous synchronization.

### Success with follow-up

> The core files were restored and verified. These safe follow-up steps remain:
>
> {numbered_next_steps}
>
> They are not restore failures; they require user authorization or platform-specific decisions.

### Safely refused without writes

> Restore did not start. Safety verification rejected the package: {reason}.
>
> The new device was not modified. Recommended action: {remediation}

### Failed and rolled back

> Restore failed, and the transaction was rolled back.
>
> - Error: {plain_reason}
> - Rollback: the affected targets were restored to their pre-run state
> - Diagnostic location: {staging_or_backup_path}
>
> Do not force a retry. First: {remediation}

### Rollback incomplete

> Restore failed, and some files could not be rolled back automatically. Immediate review is required.
>
> - Rollback report: {rollback_report}
> - Affected files: {affected_files}
>
> Do not start another restore or delete backups. Preserve the package, staging area, and backup directory.

Use this state only when rollback errors are actually recorded.

## Error guidance

| Signal | User message | Action |
|---|---|---|
| `Package does not exist` | The move package was not found | Check the full path and confirm transfer completed |
| `whole-package SHA-256` | Whole-package verification failed | Stop using this copy, transfer again, and compare the old-device hash |
| `age identity` / `age decryption` | The package could not be decrypted | Verify the matching identity file; never paste the private key |
| `BadZipFile` / `File is not a zip file` | The package is damaged, incomplete, or unsupported | Wait for transfer to finish or copy it again |
| `Unsupported schema` | This receiver does not support the package version | Update the plugin; do not manually extract and copy |
| `duplicate` / `undeclared` | Package contents do not match the manifest | Treat it as modified or damaged and stop |
| `Unsafe relative path` / `outside` | The package contains an unsafe path | Refuse restore; do not bypass |
| `SHA-256 mismatch` / `Size mismatch` | A member failed integrity verification | Re-transfer or repack |
| `symlink` | A destination path passes through a link | Use a real directory and review it |
| `incompatible with Windows` | A filename cannot be created safely on Windows | Rename it on the old device and repack |
| `already applied` | This package was already restored | Open the existing restore report; do not apply again |
| `Codex desktop is running` | Cold restore requires Codex to be closed | Save the command, quit Codex, and run it in Terminal |
| `review config contains unresolved` | Advanced config still has source paths or redactions | Rebuild it manually from the review copy |
| `Refusing to overwrite backup` | A backup for this package already exists | Inspect the previous transaction; do not delete its backup |
| `Staging directory already exists` | An unfinished staging area exists | Inspect the transaction journal before retrying |
| `PermissionError` | The current account cannot write the destination | Correct permissions without disabling system security |
| `No space left` | The destination is out of space | Free space and preserve existing backups |

Unknown error:

> Restore stopped safely: {short_error}. I will not skip checks or force overwrites. I’ll inspect the transaction journal, backups, and staging state before recommending a retry.

## Restart and acceptance

Before restart:

> Save the restore-report path: `{restore_report}`. Restart Codex now so it can reload local configuration, rules, memories, and skills.

After restart:

1. Confirm the user can sign in.
2. Verify global guidance and rules are present and readable.
3. Verify the memory files named in the restore report still exist.
4. Invoke one restored personal skill.
5. Parse active TOML and confirm it is valid.
6. List plugins or connectors requiring reinstall or authorization.
7. List missing toolchains and project-transfer work.
8. Confirm automations remain quarantined.

When the user says “validate the previous restore,” read the supplied `restore-report.json` and current target files only. Never run `--apply` again.

Final acceptance:

> Codex move validation is complete.
>
> - Core memories, rules, guidance, and skills: restored and file-verified
> - Configuration: parses successfully
> - Plugins and connectors: {complete_or_remaining}
> - Projects and toolchains: {complete_or_remaining}
> - Automations: still quarantined and never auto-started
>
> This device can now continue the core Codex workflow. New memories created on the old and new devices will not synchronize automatically.

If semantic recognition of a memory cannot be proven, say “the file is restored and ready for Codex to read,” never “Codex understands every restored memory.”
