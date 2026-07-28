# Package format and recovery

The receiver accepts schema `1` legacy ZIPs and schema `2` ZIP or `.zip.age` packages. Schema 2 adds review config, environment/plugin/project metadata, compatibility declarations, profiles, and security assertions.

Destination roots:

- `codex_home` → `$CODEX_HOME` or `~/.codex`
- `agents_home` → `~/.agents`

Merge results:

- missing target → create;
- identical target → skip;
- changed normal target → back up and replace;
- changed memory target → preserve and import incoming copy separately;
- automation → quarantine;
- portable config → deep-merge and back up;
- review config → save review JSON; optional explicit merge;
- destination-only target → preserve.

Operational directories:

```text
$CODEX_HOME/
├── move-staging/<package-id>/
├── move-backups/<package-id>/
│   ├── originals/
│   └── restore-report.json
├── move-reviews/<package-id>/
└── move-quarantine/<package-id>/
```

The receiver rejects duplicate/undeclared/missing members, traversal, unsafe mappings, symlinks, oversize data, invalid config, hash mismatch, target collisions, and Windows-incompatible names.

If a commit fails, the journaled changes are reversed: existing destinations are restored from backup and newly created files are removed individually. Staging and forensic reports may remain for diagnosis; the tool never recursively deletes user data.
