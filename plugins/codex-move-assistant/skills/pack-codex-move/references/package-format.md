# Package format

Schema version: `2`

```text
codex-move/
├── manifest.json
├── report.txt
├── metadata/
│   ├── config/portable/*.json
│   ├── config/review/*.json
│   ├── environment.json
│   ├── managed_plugins.json
│   └── projects.json
└── payload/
    ├── codex_home/<relative paths>
    └── agents_home/<relative paths>
```

The manifest records package/tool/schema identity, creation time, profile, source OS and architecture, every payload/config/metadata member's path, size and SHA-256, POSIX modes, skips, warnings, compatibility results, and security assertions.

Security invariants:

- all ZIP members are declared;
- all destinations use allowlisted logical roots and category/path mappings;
- no raw configuration or credentials;
- review config is redacted;
- automations cannot activate on restore;
- symlinks and junctions are absent;
- individual files are at most 1 GiB.

An optional `.zip.age` is the complete schema-2 ZIP encrypted by the external `age` command. Its printed SHA-256 describes the encrypted file.

Path, hash, security, or activation changes require a new schema version.
