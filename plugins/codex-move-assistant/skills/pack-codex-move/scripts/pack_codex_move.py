#!/usr/bin/env python3
"""Inventory and package portable Codex state for a device migration."""

from __future__ import annotations

import argparse
import copy
import datetime as dt
import hashlib
import json
import math
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import uuid
import zipfile
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Any, Iterable

try:
    import tomllib
except ModuleNotFoundError as exc:  # pragma: no cover
    raise SystemExit("Python 3.11 or newer is required.") from exc


TOOL_VERSION = "0.2.0"
SCHEMA_VERSION = 2
ARCHIVE_ROOT = "codex-move"
MAX_FILE_BYTES = 1024 * 1024 * 1024
PROFILES = {
    "core": {"guidance", "rules", "memories", "skills", "portable-config"},
    "standard": {
        "guidance", "rules", "memories", "skills", "personal-plugins",
        "portable-config", "review-config", "environment", "projects",
    },
    "complete": {
        "guidance", "rules", "memories", "skills", "personal-plugins",
        "portable-config", "review-config", "environment", "projects",
        "history", "automations",
    },
}
PORTABLE_SCALAR_KEYS = {
    "allow_login_shell", "analytics", "approval_policy", "approvals_reviewer",
    "disable_response_storage", "file_opener", "hide_agent_reasoning", "model",
    "model_reasoning_effort", "model_reasoning_summary", "model_verbosity",
    "personality", "project_doc_fallback_filenames", "project_doc_max_bytes",
    "sandbox_mode", "service_tier", "show_raw_agent_reasoning",
    "tool_output_token_limit", "web_search", "web_search_mode",
}
PORTABLE_TABLE_KEYS = {"features", "memories", "desktop", "plugins"}
REVIEW_CONFIG_KEYS = {
    "mcp_servers", "hooks", "notify", "notifications", "model_providers",
    "profiles", "shell_environment_policy",
}
SENSITIVE_KEY = re.compile(
    r"(?:^|[_-])(api[_-]?key|token|secret|password|credential|authorization|cookie|private[_-]?key)(?:$|[_-])",
    re.IGNORECASE,
)
IGNORED_ANYWHERE = {
    ".DS_Store", ".git", ".pytest_cache", ".ruff_cache", "__pycache__",
    "node_modules", ".venv", "venv",
}
IGNORED_SUFFIXES = {".pyc", ".pyo", ".tmp", ".swp", ".sqlite", ".sqlite3", ".db", ".wal", ".shm"}
PLUGIN_IGNORED_TOP = {"cache", ".plugin-appserver", ".remote-plugin-install-staging"}
WINDOWS_RESERVED = {
    "con", "prn", "aux", "nul", "clock$",
    *(f"com{i}" for i in range(1, 10)),
    *(f"lpt{i}" for i in range(1, 10)),
}
MISSING = object()


@dataclass(frozen=True)
class Candidate:
    source: Path
    target_root: str
    target_path: str
    category: str

    @property
    def archive_path(self) -> str:
        return f"{ARCHIVE_ROOT}/payload/{self.target_root}/{self.target_path}"


def os_family() -> str:
    name = platform.system().lower()
    return {"darwin": "macos", "windows": "windows", "linux": "linux"}.get(name, name)


def codex_home() -> Path:
    configured = os.environ.get("CODEX_HOME")
    return Path(configured).expanduser() if configured else Path.home() / ".codex"


def command_version(command: list[str]) -> str | None:
    try:
        result = subprocess.run(command, check=False, capture_output=True, text=True, timeout=5)
    except (OSError, subprocess.SubprocessError):
        return None
    text = (result.stdout or result.stderr).strip().splitlines()
    return text[0][:500] if text else None


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def json_bytes(value: Any) -> bytes:
    return (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")


def safe_relative(value: str) -> str:
    normalized = value.replace("\\", "/")
    path = PurePosixPath(normalized)
    if (
        not normalized or normalized.startswith("/") or re.match(r"^[A-Za-z]:", normalized)
        or "\x00" in normalized or any(part in {"", ".", ".."} for part in path.parts)
    ):
        raise ValueError(f"unsafe relative path: {value!r}")
    return path.as_posix()


def target_compatibility(target_path: str) -> list[str]:
    issues: list[str] = []
    parts = PurePosixPath(target_path).parts
    for part in parts:
        stem = part.split(".", 1)[0].casefold()
        if stem in WINDOWS_RESERVED:
            issues.append(f"windows-reserved-name:{part}")
        if any(char in part for char in '<>:"|?*') or part.endswith((" ", ".")):
            issues.append(f"windows-invalid-name:{part}")
    if len(target_path) > 220:
        issues.append("long-relative-path")
    return issues


def should_ignore(relative: Path) -> bool:
    if any(part in IGNORED_ANYWHERE for part in relative.parts):
        return True
    name = relative.name.casefold()
    return (
        relative.suffix.casefold() in IGNORED_SUFFIXES
        or name == ".env" or name.startswith(".env.")
        or name in {"auth.json", "auth.toml"}
    )


def is_linklike(path: Path) -> bool:
    if path.is_symlink():
        return True
    is_junction = getattr(path, "is_junction", None)
    return bool(is_junction and is_junction())


def add_file(
    candidates: list[Candidate], skipped: list[dict[str, str]], source: Path,
    target_root: str, target_path: str, category: str,
) -> None:
    if not source.exists():
        return
    item = f"{target_root}/{target_path}"
    if is_linklike(source):
        skipped.append({"item": item, "reason": "symlink-or-junction"})
        return
    if not source.is_file():
        skipped.append({"item": item, "reason": "not-a-regular-file"})
        return
    try:
        size = source.stat().st_size
    except OSError as exc:
        skipped.append({"item": item, "reason": f"stat-failed:{exc.__class__.__name__}"})
        return
    if size > MAX_FILE_BYTES:
        skipped.append({"item": item, "reason": "over-1-gib"})
        return
    candidates.append(Candidate(source, target_root, safe_relative(target_path), category))


def add_tree(
    candidates: list[Candidate], skipped: list[dict[str, str]], source_root: Path,
    target_root: str, target_prefix: str, category: str,
    excluded_top: set[str] | None = None,
) -> None:
    if not source_root.exists():
        return
    if is_linklike(source_root):
        skipped.append({"item": f"{target_root}/{target_prefix}", "reason": "symlink-or-junction"})
        return
    excluded_top = excluded_top or set()
    for current, dirnames, filenames in os.walk(source_root, topdown=True, followlinks=False):
        current_path = Path(current)
        relative_dir = current_path.relative_to(source_root)
        kept: list[str] = []
        for name in sorted(dirnames):
            child = current_path / name
            rel = relative_dir / name
            excluded = relative_dir == Path(".") and name in excluded_top
            if excluded or should_ignore(rel) or is_linklike(child):
                skipped.append({
                    "item": f"{target_root}/{PurePosixPath(target_prefix, *rel.parts)}",
                    "reason": "symlink-or-junction" if is_linklike(child) else "excluded",
                })
            else:
                kept.append(name)
        dirnames[:] = kept
        for name in sorted(filenames):
            source = current_path / name
            rel = relative_dir / name
            if should_ignore(rel):
                skipped.append({
                    "item": f"{target_root}/{PurePosixPath(target_prefix, *rel.parts)}",
                    "reason": "excluded",
                })
                continue
            add_file(
                candidates, skipped, source, target_root,
                PurePosixPath(target_prefix, *rel.parts).as_posix(), category,
            )


def normalize_path_string(value: str) -> str:
    home = str(Path.home())
    root = str(codex_home())
    normalized = value
    if root in normalized:
        normalized = normalized.replace(root, "${CODEX_HOME}")
    if home in normalized:
        normalized = normalized.replace(home, "${HOME}")
    if normalized != value:
        return normalized.replace("\\", "/")
    if value.startswith(("/", "\\\\")) or re.match(r"^[A-Za-z]:[\\/]", value):
        return "<SOURCE_ABSOLUTE_PATH>"
    return value


def sanitize_value(value: Any, *, keep_paths: bool, key: str = "") -> Any:
    if SENSITIVE_KEY.search(key):
        return MISSING
    if isinstance(value, str):
        if re.search(
            r"(?:\bBearer\s+\S+|\bsk-[A-Za-z0-9_-]{12,}|\bgh[opsu]_[A-Za-z0-9_]{12,}|"
            r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.)",
            value,
            re.IGNORECASE,
        ) or re.match(r"^[a-z][a-z0-9+.-]*://[^/@\s]+:[^/@\s]+@", value, re.IGNORECASE):
            return "<REDACTED_SECRET>"
        return normalize_path_string(value) if keep_paths else (
            MISSING if normalize_path_string(value) != value else value
        )
    if isinstance(value, dict):
        result: dict[str, Any] = {}
        for child_key, child in value.items():
            original_key = str(child_key)
            normalized_key = normalize_path_string(original_key)
            if not keep_paths and normalized_key != original_key:
                continue
            output_key = normalized_key if keep_paths else original_key
            sanitized = sanitize_value(child, keep_paths=keep_paths, key=str(child_key))
            if sanitized is not MISSING:
                if output_key in result:
                    output_key = f"{output_key}#collision-{len(result)}"
                result[output_key] = sanitized
        return result
    if isinstance(value, list):
        result_list: list[Any] = []
        redact_next = False
        for child in value:
            if redact_next:
                result_list.append("<REDACTED_SECRET>")
                redact_next = False
                continue
            if isinstance(child, str) and SENSITIVE_KEY.search(child.lstrip("-/")):
                result_list.append(child)
                redact_next = "=" not in child
                continue
            sanitized = sanitize_value(child, keep_paths=keep_paths, key=key)
            if sanitized is not MISSING:
                result_list.append(sanitized)
        return result_list
    if isinstance(value, float) and not math.isfinite(value):
        return MISSING
    if isinstance(value, (dt.datetime, dt.date, dt.time)):
        return value.isoformat()
    if value is None or isinstance(value, (bool, int, float)):
        return value
    return MISSING


def scrub_desktop_table(table: dict[str, Any]) -> dict[str, Any]:
    result = copy.deepcopy(table)
    preferences = result.get("open-in-target-preferences")
    if isinstance(preferences, dict):
        preferences.pop("perPath", None)
    return result


def scrub_plugins_table(table: dict[str, Any]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for plugin, settings in table.items():
        if isinstance(settings, dict) and isinstance(settings.get("enabled"), bool):
            result[str(plugin)] = {"enabled": settings["enabled"]}
    return result


def parse_config(source: Path) -> tuple[dict[str, Any] | None, str | None]:
    try:
        with source.open("rb") as handle:
            return tomllib.load(handle), None
    except (OSError, tomllib.TOMLDecodeError) as exc:
        return None, f"{source.name}:{exc.__class__.__name__}"


def config_sources() -> Iterable[tuple[str, Path]]:
    root = codex_home()
    for source in [root / "config.toml", *sorted(root.glob("*.config.toml"))]:
        if source.is_file() and not is_linklike(source):
            yield source.name, source


def build_config_snapshots(
    include_review: bool,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, bytes], list[str], list[str]]:
    portable_entries: list[dict[str, Any]] = []
    review_entries: list[dict[str, Any]] = []
    members: dict[str, bytes] = {}
    excluded_keys: set[str] = set()
    warnings: list[str] = []
    for target_name, source in config_sources():
        parsed, error = parse_config(source)
        if error:
            warnings.append(f"Could not parse {error}; config snapshots omitted.")
            continue
        assert parsed is not None
        portable: dict[str, Any] = {}
        for key in sorted(PORTABLE_SCALAR_KEYS):
            if key in parsed:
                value = sanitize_value(copy.deepcopy(parsed[key]), keep_paths=False, key=key)
                if value is not MISSING:
                    portable[key] = value
        for key in sorted(PORTABLE_TABLE_KEYS):
            value = parsed.get(key)
            if isinstance(value, dict):
                if key == "desktop":
                    candidate = scrub_desktop_table(value)
                elif key == "plugins":
                    candidate = scrub_plugins_table(value)
                else:
                    candidate = copy.deepcopy(value)
                sanitized = sanitize_value(candidate, keep_paths=False, key=key)
                if sanitized is not MISSING:
                    portable[key] = sanitized
        data = json_bytes(portable)
        archive_name = f"{ARCHIVE_ROOT}/metadata/config/portable/{target_name}.json"
        members[archive_name] = data
        portable_entries.append({
            "target_name": target_name, "archive_path": archive_name,
            "size": len(data), "sha256": sha256_bytes(data),
        })

        if include_review:
            review: dict[str, Any] = {}
            for key in sorted(REVIEW_CONFIG_KEYS):
                if key in parsed:
                    value = sanitize_value(copy.deepcopy(parsed[key]), keep_paths=True, key=key)
                    if value is not MISSING:
                        review[key] = value
            if review:
                review_data = json_bytes(review)
                review_name = f"{ARCHIVE_ROOT}/metadata/config/review/{target_name}.json"
                members[review_name] = review_data
                review_entries.append({
                    "target_name": target_name, "archive_path": review_name,
                    "size": len(review_data), "sha256": sha256_bytes(review_data),
                    "activation": "manual-review-required",
                })
        excluded_keys.update(set(parsed) - set(portable))
    return portable_entries, review_entries, members, sorted(excluded_keys), warnings


def managed_plugin_inventory() -> list[dict[str, str]]:
    cache = codex_home() / "plugins" / "cache"
    result: list[dict[str, str]] = []
    if not cache.is_dir() or is_linklike(cache):
        return result
    for publisher in sorted(cache.iterdir(), key=lambda p: p.name.casefold()):
        if not publisher.is_dir() or is_linklike(publisher):
            continue
        for plugin in sorted(publisher.iterdir(), key=lambda p: p.name.casefold()):
            if plugin.is_dir() and not is_linklike(plugin):
                versions = sorted(
                    (child.name for child in plugin.iterdir() if child.is_dir() and not is_linklike(child)),
                    reverse=True,
                )
                result.append({
                    "publisher": publisher.name,
                    "plugin": plugin.name,
                    "observed_version": versions[0] if versions else "unknown",
                    "action": "reinstall-and-reauthorize",
                })
    return result


def project_inventory(projects: list[Path]) -> tuple[list[dict[str, Any]], list[str]]:
    result: list[dict[str, Any]] = []
    warnings: list[str] = []
    for requested in projects:
        path = requested.expanduser().resolve()
        if not path.is_dir():
            warnings.append(f"Project does not exist or is not a directory: {path}")
            continue
        fixed_markers = (
            "AGENTS.md", ".codex", ".git", "package.json", "pyproject.toml",
            "requirements.txt", "Cargo.toml", "Package.swift",
        )
        entry: dict[str, Any] = {
            "name": path.name,
            "source_path_hint": normalize_path_string(str(path)),
            "markers": [marker for marker in fixed_markers if (path / marker).exists()]
            + [item.name for item in sorted(path.glob("*.xcodeproj"))],
            "restore_policy": "transfer-or-clone-separately",
        }
        if (path / ".git").exists():
            try:
                remote = subprocess.run(
                    ["git", "-C", str(path), "remote", "get-url", "origin"],
                    check=False, capture_output=True, text=True, timeout=5,
                ).stdout.strip()
            except (OSError, subprocess.SubprocessError):
                remote = ""
            if remote:
                remote = re.sub(r"://[^/@\s]+@", "://<redacted>@", remote)
                entry["git_origin"] = remote
            entry["git_branch"] = command_version(["git", "-C", str(path), "branch", "--show-current"])
        result.append(entry)
    return result, warnings


def environment_inventory() -> dict[str, Any]:
    shell = os.environ.get("SHELL") or os.environ.get("COMSPEC")
    commands = {
        "codex": ["codex", "--version"], "git": ["git", "--version"],
        "python": [sys.executable, "--version"], "node": ["node", "--version"],
        "npm": ["npm", "--version"], "pnpm": ["pnpm", "--version"],
        "brew": ["brew", "--version"], "winget": ["winget", "--version"],
        "choco": ["choco", "--version"], "rustc": ["rustc", "--version"],
        "swift": ["swift", "--version"], "xcodebuild": ["xcodebuild", "-version"],
    }
    return {
        "os_family": os_family(), "platform": platform.platform(),
        "architecture": platform.machine(), "python": platform.python_version(),
        "shell_name": Path(shell).name if shell else None,
        "tools": {name: version for name, command in commands.items() if (version := command_version(command))},
        "note": "Inventory only; install and permission changes require destination confirmation.",
    }


def selected_categories(args: argparse.Namespace) -> set[str]:
    categories = set(PROFILES[args.profile])
    if args.include_history:
        categories.add("history")
    if args.include_automations:
        categories.add("automations")
    return categories


def collect_candidates(
    categories: set[str],
) -> tuple[list[Candidate], list[dict[str, str]], list[str]]:
    root = codex_home()
    candidates: list[Candidate] = []
    skipped: list[dict[str, str]] = []
    warnings: list[str] = []
    if "guidance" in categories:
        for name in ("AGENTS.md", "AGENTS.override.md"):
            add_file(candidates, skipped, root / name, "codex_home", name, "guidance")
    if "rules" in categories:
        add_tree(candidates, skipped, root / "rules", "codex_home", "rules", "rules")
    if "memories" in categories:
        add_tree(candidates, skipped, root / "memories", "codex_home", "memories", "memories")
    if "skills" in categories:
        add_tree(candidates, skipped, root / "skills", "codex_home", "skills", "skills", {".system"})
        add_tree(candidates, skipped, Path.home() / ".agents" / "skills", "agents_home", "skills", "skills")
    if "personal-plugins" in categories:
        add_tree(
            candidates, skipped, root / "plugins", "codex_home", "plugins",
            "personal-plugins", PLUGIN_IGNORED_TOP,
        )
    if "history" in categories:
        for name in ("history.jsonl", "session_index.jsonl"):
            add_file(candidates, skipped, root / name, "codex_home", name, "history")
        for name in ("sessions", "archived_sessions", "attachments"):
            add_tree(candidates, skipped, root / name, "codex_home", name, "history")
        warnings.append("History is archival; destination UI restoration is not guaranteed.")
    if "automations" in categories:
        add_tree(candidates, skipped, root / "automations", "codex_home", "automations", "automations")
        warnings.append("Automations will be quarantined on restore and never activated automatically.")
    unique: dict[tuple[str, str], Candidate] = {}
    for candidate in candidates:
        unique[(candidate.target_root, candidate.target_path)] = candidate
    return sorted(unique.values(), key=lambda item: (item.target_root, item.target_path)), skipped, warnings


def collision_report(candidates: list[Candidate]) -> list[dict[str, Any]]:
    folded: dict[tuple[str, str], list[str]] = {}
    for candidate in candidates:
        key = (candidate.target_root, candidate.target_path.casefold())
        folded.setdefault(key, []).append(candidate.target_path)
    return [
        {"target_root": root, "paths": paths}
        for (root, _), paths in folded.items() if len(set(paths)) > 1
    ]


def zip_info(name: str, mode: int = 0o644) -> zipfile.ZipInfo:
    info = zipfile.ZipInfo(name)
    info.date_time = dt.datetime.now().timetuple()[:6]
    info.compress_type = zipfile.ZIP_DEFLATED
    info.create_system = 3
    info.external_attr = (mode & 0xFFFF) << 16
    return info


def write_candidate(archive: zipfile.ZipFile, candidate: Candidate) -> dict[str, Any]:
    digest = hashlib.sha256()
    written = 0
    mode = candidate.source.stat().st_mode & 0o777
    with candidate.source.open("rb") as source, archive.open(zip_info(candidate.archive_path, mode), "w") as dest:
        while chunk := source.read(1024 * 1024):
            dest.write(chunk)
            digest.update(chunk)
            written += len(chunk)
            if written > MAX_FILE_BYTES:
                raise RuntimeError(f"File grew beyond 1 GiB: {candidate.source}")
    return {
        "archive_path": candidate.archive_path, "target_root": candidate.target_root,
        "target_path": candidate.target_path, "category": candidate.category,
        "size": written, "sha256": digest.hexdigest(), "mode": mode,
        "compatibility_issues": target_compatibility(candidate.target_path),
    }


def resolve_output(value: Path, encrypted: bool) -> Path:
    value = value.expanduser().resolve()
    if value.suffix.casefold() in {".zip", ".age"}:
        value.parent.mkdir(parents=True, exist_ok=True)
        if encrypted:
            if value.name.casefold().endswith(".zip.age"):
                return value
            if value.suffix.casefold() == ".zip":
                return value.with_name(value.name + ".age")
            return value.with_name(value.stem + ".zip.age")
        if value.suffix.casefold() == ".age":
            raise ValueError("A .age output requires --age-recipient")
        return value
    value.mkdir(parents=True, exist_ok=True)
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    return value / f"codex-move-{stamp}.zip{'.age' if encrypted else ''}"


def package_report(manifest: dict[str, Any]) -> str:
    categories: dict[str, int] = {}
    total = 0
    for item in manifest["files"]:
        categories[item["category"]] = categories.get(item["category"], 0) + 1
        total += item["size"]
    lines = [
        "Codex Move package report",
        f"Package ID: {manifest['package_id']}",
        f"Profile: {manifest['profile']}",
        f"Created: {manifest['created_at']}",
        f"Source: {manifest['source']['os_family']} / {manifest['source']['architecture']}",
        f"Payload: {len(manifest['files'])} files, {total} bytes",
        "", "Included categories:",
        *(f"- {name}: {count}" for name, count in sorted(categories.items())),
        "", "Security boundary:",
        "- no auth.json, keychain/keyring, tokens, API keys, raw config, environment files, caches, or databases",
        "- review-only config is redacted and is never activated automatically",
        "- automations are restored into quarantine",
        "- repositories and toolchains are inventory-only",
    ]
    if manifest["warnings"]:
        lines += ["", "Warnings:", *(f"- {item}" for item in manifest["warnings"])]
    return "\n".join(lines) + "\n"


def build_manifest(args: argparse.Namespace) -> tuple[dict[str, Any], list[Candidate], dict[str, bytes]]:
    categories = selected_categories(args)
    candidates, skipped, warnings = collect_candidates(categories)
    include_review = "review-config" in categories
    portable, review, members, excluded, config_warnings = build_config_snapshots(include_review)
    warnings.extend(config_warnings)
    projects, project_warnings = project_inventory(args.project)
    warnings.extend(project_warnings)
    collisions = collision_report(candidates)
    if collisions:
        warnings.append("Case-insensitive destination collisions detected; receiver will refuse them.")
    metadata: dict[str, Any] = {
        "managed_plugins": managed_plugin_inventory() if args.profile != "core" else [],
        "environment": environment_inventory() if args.profile != "core" else {},
        "projects": projects,
    }
    for name, value in metadata.items():
        data = json_bytes(value)
        members[f"{ARCHIVE_ROOT}/metadata/{name}.json"] = data
    manifest: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION, "tool_version": TOOL_VERSION,
        "package_id": str(uuid.uuid4()), "created_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "profile": args.profile,
        "selected_categories": sorted(categories),
        "source": {
            "os_family": os_family(), "platform_release": platform.release(),
            "architecture": platform.machine(), "python_version": platform.python_version(),
            "codex_version": command_version(["codex", "--version"]),
            "case_sensitivity_assumption": (
                "usually-insensitive" if os_family() in {"macos", "windows"} else "usually-sensitive"
            ),
        },
        "files": [], "portable_configs": portable, "review_configs": review,
        "metadata": {
            name: {
                "archive_path": f"{ARCHIVE_ROOT}/metadata/{name}.json",
                "size": len(members[f"{ARCHIVE_ROOT}/metadata/{name}.json"]),
                "sha256": sha256_bytes(members[f"{ARCHIVE_ROOT}/metadata/{name}.json"]),
            } for name in metadata
        },
        "excluded_config_keys": excluded, "skipped": skipped, "warnings": warnings,
        "compatibility": {"case_collisions": collisions},
        "security": {
            "credentials_included": False, "raw_config_included": False,
            "review_config_redacted": True, "automations_activate_on_restore": False,
        },
    }
    return manifest, candidates, members


def dry_run(
    manifest: dict[str, Any], candidates: list[Candidate], members: dict[str, bytes],
) -> dict[str, Any]:
    categories: dict[str, int] = {}
    size = 0
    for item in candidates:
        categories[item.category] = categories.get(item.category, 0) + 1
        try:
            size += item.source.stat().st_size
        except OSError:
            pass
    return {
        "mode": "dry-run", "schema_version": SCHEMA_VERSION, "profile": manifest["profile"],
        "source": manifest["source"], "payload_files": len(candidates),
        "estimated_payload_bytes": size, "categories": categories,
        "portable_config_snapshots": len(manifest["portable_configs"]),
        "review_config_snapshots": len(manifest["review_configs"]),
        "managed_plugins": len(json.loads(
            members[f"{ARCHIVE_ROOT}/metadata/managed_plugins.json"].decode("utf-8")
        )),
        "projects": len(json.loads(
            members[f"{ARCHIVE_ROOT}/metadata/projects.json"].decode("utf-8")
        )),
        "skipped_count": len(manifest["skipped"]), "warnings": manifest["warnings"],
        "security": manifest["security"],
    }


def encrypt_age(source_zip: Path, output: Path, recipient: str) -> None:
    age = shutil.which("age")
    if not age:
        raise RuntimeError("age is required for --age-recipient but was not found on PATH")
    result = subprocess.run(
        [age, "--encrypt", "--recipient", recipient, "--output", str(output), str(source_zip)],
        check=False, capture_output=True, text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(f"age encryption failed: {(result.stderr or result.stdout).strip()}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path, help="Output directory or new .zip/.zip.age path")
    parser.add_argument("--profile", choices=sorted(PROFILES), default="standard")
    parser.add_argument("--include-history", action="store_true", help="Add private session archives")
    parser.add_argument("--include-automations", action="store_true", help="Add inactive automation definitions")
    parser.add_argument("--project", action="append", type=Path, default=[], help="Add project metadata; repeatable")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--age-recipient", help="Encrypt the complete package for this age recipient")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if not codex_home().is_dir():
        print(f"Codex home does not exist: {codex_home()}", file=sys.stderr)
        return 2
    manifest, candidates, members = build_manifest(args)
    if args.dry_run:
        print(json.dumps(dry_run(manifest, candidates, members), ensure_ascii=False, indent=2, sort_keys=True))
        return 0

    try:
        output = resolve_output(args.output, bool(args.age_recipient))
    except ValueError as exc:
        print(f"Package creation refused: {exc}", file=sys.stderr)
        return 2
    if output.exists():
        print(f"Refusing to overwrite existing package: {output}", file=sys.stderr)
        return 2
    temp_zip: Path | None = None
    zip_output = output
    if args.age_recipient:
        handle, temp_name = tempfile.mkstemp(prefix="codex-move-", suffix=".zip", dir=str(output.parent))
        os.close(handle)
        temp_zip = Path(temp_name)
        temp_zip.unlink()
        zip_output = temp_zip
    try:
        with zipfile.ZipFile(zip_output, "x", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
            for candidate in candidates:
                manifest["files"].append(write_candidate(archive, candidate))
            for name, data in sorted(members.items()):
                archive.writestr(zip_info(name), data)
            archive.writestr(zip_info(f"{ARCHIVE_ROOT}/report.txt"), package_report(manifest).encode("utf-8"))
            archive.writestr(zip_info(f"{ARCHIVE_ROOT}/manifest.json"), json_bytes(manifest))
        if args.age_recipient:
            assert temp_zip is not None
            encrypt_age(temp_zip, output, args.age_recipient)
    except Exception as exc:
        print(f"Package creation failed; inspect output paths before retrying: {exc}", file=sys.stderr)
        return 2
    finally:
        if temp_zip is not None and temp_zip.exists():
            temp_zip.unlink()

    digest = hashlib.sha256()
    with output.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    print(json.dumps({
        "package": str(output), "encrypted": bool(args.age_recipient),
        "size": output.stat().st_size, "sha256": digest.hexdigest(),
        "package_id": manifest["package_id"], "profile": args.profile,
        "payload_files": len(manifest["files"]),
        "portable_config_snapshots": len(manifest["portable_configs"]),
        "review_config_snapshots": len(manifest["review_configs"]),
        "warnings": manifest["warnings"],
    }, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
