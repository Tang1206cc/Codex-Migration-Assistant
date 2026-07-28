#!/usr/bin/env python3
"""Verify, plan, transactionally restore, and audit a Codex migration package."""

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
import stat
import subprocess
import sys
import tempfile
import uuid
import zipfile
from pathlib import Path, PurePosixPath
from typing import Any, BinaryIO

try:
    import tomllib
except ModuleNotFoundError as exc:  # pragma: no cover
    raise SystemExit("Python 3.11 or newer is required.") from exc


TOOL_VERSION = "0.2.0"
SUPPORTED_SCHEMAS = {1, 2}
ARCHIVE_ROOT = "codex-move"
MANIFEST_MEMBER = f"{ARCHIVE_ROOT}/manifest.json"
REPORT_MEMBER = f"{ARCHIVE_ROOT}/report.txt"
MAX_MEMBER_BYTES = 1024 * 1024 * 1024
MAX_PACKAGE_BYTES = 10 * 1024 * 1024 * 1024
BARE_KEY = re.compile(r"^[A-Za-z0-9_-]+$")
SENSITIVE_KEY = re.compile(
    r"(?:^|[_-])(api[_-]?key|token|secret|password|credential|authorization|cookie|private[_-]?key)(?:$|[_-])",
    re.IGNORECASE,
)
PORTABLE_CONFIG_KEYS = {
    "allow_login_shell", "analytics", "approval_policy", "approvals_reviewer",
    "desktop", "disable_response_storage", "features", "file_opener",
    "hide_agent_reasoning", "memories", "model", "model_reasoning_effort",
    "model_reasoning_summary", "model_verbosity", "personality", "plugins",
    "project_doc_fallback_filenames", "project_doc_max_bytes", "sandbox_mode",
    "service_tier", "show_raw_agent_reasoning", "tool_output_token_limit",
    "web_search", "web_search_mode",
}
REVIEW_CONFIG_KEYS = {
    "mcp_servers", "hooks", "notify", "notifications", "model_providers",
    "profiles", "shell_environment_policy",
}
WINDOWS_RESERVED = {
    "con", "prn", "aux", "nul", "clock$",
    *(f"com{i}" for i in range(1, 10)),
    *(f"lpt{i}" for i in range(1, 10)),
}


class PackageError(RuntimeError):
    pass


def os_family() -> str:
    name = platform.system().lower()
    return {"darwin": "macos", "windows": "windows", "linux": "linux"}.get(name, name)


def codex_home() -> Path:
    configured = os.environ.get("CODEX_HOME")
    return Path(configured).expanduser() if configured else Path.home() / ".codex"


def destination_roots() -> dict[str, Path]:
    return {"codex_home": codex_home(), "agents_home": Path.home() / ".agents"}


def is_linklike(path: Path) -> bool:
    if path.is_symlink():
        return True
    is_junction = getattr(path, "is_junction", None)
    return bool(is_junction and is_junction())


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def safe_relative(value: str) -> str:
    normalized = value.replace("\\", "/")
    path = PurePosixPath(normalized)
    if (
        not normalized or normalized.startswith("/") or re.match(r"^[A-Za-z]:", normalized)
        or "\x00" in normalized or any(part in {"", ".", ".."} for part in path.parts)
    ):
        raise PackageError(f"Unsafe relative path: {value!r}")
    return path.as_posix()


def validate_archive_name(value: str) -> str:
    normalized = safe_relative(value)
    if not normalized.startswith(f"{ARCHIVE_ROOT}/"):
        raise PackageError(f"ZIP member is outside {ARCHIVE_ROOT}/: {value!r}")
    return normalized


def target_compatibility(target_path: str) -> list[str]:
    issues: list[str] = []
    for part in PurePosixPath(target_path).parts:
        stem = part.split(".", 1)[0].casefold()
        if stem in WINDOWS_RESERVED:
            issues.append(f"windows-reserved-name:{part}")
        if any(char in part for char in '<>:"|?*') or part.endswith((" ", ".")):
            issues.append(f"windows-invalid-name:{part}")
    if len(target_path) > 220:
        issues.append("long-relative-path")
    return issues


def validate_payload_mapping(item: dict[str, Any]) -> None:
    root = item.get("target_root")
    path = safe_relative(str(item.get("target_path", "")))
    category = str(item.get("category", ""))
    parts = tuple(part.casefold() for part in PurePosixPath(path).parts)
    allowed = False
    if category == "guidance":
        allowed = root == "codex_home" and parts in {("agents.md",), ("agents.override.md",)}
    elif category == "rules":
        allowed = root == "codex_home" and len(parts) > 1 and parts[0] == "rules"
    elif category == "memories":
        allowed = root == "codex_home" and len(parts) > 1 and parts[0] == "memories"
    elif category == "skills":
        allowed = root in {"codex_home", "agents_home"} and len(parts) > 1 and parts[0] == "skills"
    elif category == "personal-plugins":
        allowed = (
            root == "codex_home" and len(parts) > 1 and parts[0] == "plugins"
            and parts[1] != "cache" and not parts[1].startswith(".")
        )
    elif category == "history":
        allowed = root == "codex_home" and (
            parts in {("history.jsonl",), ("session_index.jsonl",)}
            or (len(parts) > 1 and parts[0] in {"sessions", "archived_sessions", "attachments"})
        )
    elif category == "automations":
        allowed = root == "codex_home" and len(parts) > 1 and parts[0] == "automations"
    if not allowed:
        raise PackageError(f"Disallowed category/path mapping: {category}:{root}/{path}")
    if root == "codex_home" and (
        parts[0] in {"auth.json", "config.toml"}
        or (len(parts) == 1 and parts[0].endswith(".config.toml"))
    ):
        raise PackageError(f"Protected Codex file in payload: {path}")


def validate_config(value: Any, allowed_top: set[str], path: tuple[str, ...] = ()) -> None:
    if isinstance(value, dict):
        if not path:
            unexpected = set(value) - allowed_top
            if unexpected:
                raise PackageError(f"Config snapshot contains disallowed keys: {sorted(unexpected)!r}")
        for key, child in value.items():
            if not isinstance(key, str) or SENSITIVE_KEY.search(key):
                raise PackageError(f"Sensitive or invalid config key: {key!r}")
            if allowed_top is PORTABLE_CONFIG_KEYS and path == ("plugins",):
                if not isinstance(child, dict) or set(child) - {"enabled"}:
                    raise PackageError(f"Plugin config may contain only enabled: {key}")
                if "enabled" in child and not isinstance(child["enabled"], bool):
                    raise PackageError(f"Plugin enabled must be boolean: {key}")
            validate_config(child, allowed_top, path + (key,))
        return
    if isinstance(value, list):
        for child in value:
            validate_config(child, allowed_top, path)
        return
    if isinstance(value, str):
        return
    if value is None or isinstance(value, (bool, int, float, dt.datetime, dt.date, dt.time)):
        if isinstance(value, float) and not math.isfinite(value):
            raise PackageError("Non-finite config number")
        return
    raise PackageError(f"Unsupported config value at {'.'.join(path)}")


def read_json_member(archive: zipfile.ZipFile, name: str) -> Any:
    try:
        data = archive.read(name)
    except KeyError as exc:
        raise PackageError(f"Missing ZIP member: {name}") from exc
    try:
        return json.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise PackageError(f"Invalid JSON member: {name}") from exc


def verify_member(
    archive: zipfile.ZipFile, name: str, expected_size: int, expected_hash: str,
) -> None:
    if not re.fullmatch(r"[0-9a-f]{64}", expected_hash):
        raise PackageError(f"Invalid SHA-256 declaration for {name}")
    try:
        info = archive.getinfo(name)
    except KeyError as exc:
        raise PackageError(f"Missing declared member: {name}") from exc
    if info.file_size != expected_size:
        raise PackageError(f"Size mismatch for {name}")
    digest = hashlib.sha256()
    read = 0
    with archive.open(info, "r") as handle:
        while chunk := handle.read(1024 * 1024):
            read += len(chunk)
            if read > MAX_MEMBER_BYTES:
                raise PackageError(f"Member exceeds 1 GiB: {name}")
            digest.update(chunk)
    if digest.hexdigest() != expected_hash:
        raise PackageError(f"SHA-256 mismatch for {name}")


def load_and_verify(archive: zipfile.ZipFile) -> dict[str, Any]:
    infos = archive.infolist()
    names = [info.filename for info in infos]
    if len(names) != len(set(names)):
        raise PackageError("ZIP contains duplicate member names")
    total = 0
    for info in infos:
        validate_archive_name(info.filename)
        if info.file_size > MAX_MEMBER_BYTES:
            raise PackageError(f"Member exceeds 1 GiB: {info.filename}")
        total += info.file_size
        if total > MAX_PACKAGE_BYTES:
            raise PackageError("Package exceeds 10 GiB uncompressed")
        mode = info.external_attr >> 16
        if stat.S_ISLNK(mode):
            raise PackageError(f"ZIP symlink is forbidden: {info.filename}")

    manifest = read_json_member(archive, MANIFEST_MEMBER)
    if not isinstance(manifest, dict) or manifest.get("schema_version") not in SUPPORTED_SCHEMAS:
        raise PackageError(f"Unsupported schema version: {manifest.get('schema_version') if isinstance(manifest, dict) else None}")
    try:
        uuid.UUID(str(manifest.get("package_id")))
    except (ValueError, TypeError) as exc:
        raise PackageError("Manifest package_id is not a UUID") from exc
    if manifest.get("schema_version") == 2:
        security = manifest.get("security")
        expected_security = {
            "credentials_included": False,
            "raw_config_included": False,
            "review_config_redacted": True,
            "automations_activate_on_restore": False,
        }
        if not isinstance(security, dict) or any(
            security.get(key) != expected for key, expected in expected_security.items()
        ):
            raise PackageError("Schema-2 security assertions are missing or unsafe")
    files = manifest.get("files")
    portable = manifest.get("portable_configs")
    if not isinstance(files, list) or not isinstance(portable, list):
        raise PackageError("Manifest files and portable_configs must be arrays")
    review = manifest.get("review_configs", [])
    metadata = manifest.get("metadata", {})
    if not isinstance(review, list) or not isinstance(metadata, dict):
        raise PackageError("Manifest review_configs/metadata shape is invalid")

    declared = {MANIFEST_MEMBER, REPORT_MEMBER}
    targets: dict[tuple[str, str], str] = {}
    for item in files:
        if not isinstance(item, dict):
            raise PackageError("Invalid file entry")
        archive_path = validate_archive_name(str(item.get("archive_path", "")))
        root = str(item.get("target_root", ""))
        if root not in destination_roots():
            raise PackageError(f"Unknown target root: {root!r}")
        target_path = safe_relative(str(item.get("target_path", "")))
        validate_payload_mapping(item)
        key = (root, target_path.casefold())
        previous = targets.get(key)
        if previous is not None and previous != target_path:
            raise PackageError(f"Case-insensitive target collision: {previous!r} / {target_path!r}")
        if previous is not None:
            raise PackageError(f"Duplicate payload target: {root}/{target_path}")
        targets[key] = target_path
        expected = f"{ARCHIVE_ROOT}/payload/{root}/{target_path}"
        if archive_path != expected:
            raise PackageError(f"Payload mapping mismatch: {archive_path}")
        if os_family() == "windows" and target_compatibility(target_path):
            raise PackageError(f"Target is incompatible with Windows: {target_path}")
        verify_member(archive, archive_path, int(item.get("size", -1)), str(item.get("sha256", "")))
        declared.add(archive_path)

    config_targets: set[str] = set()
    for group, allowed, prefix in (
        (portable, PORTABLE_CONFIG_KEYS, f"{ARCHIVE_ROOT}/metadata/config/"),
        (review, REVIEW_CONFIG_KEYS, f"{ARCHIVE_ROOT}/metadata/config/review/"),
    ):
        for item in group:
            if not isinstance(item, dict):
                raise PackageError("Invalid config entry")
            archive_path = validate_archive_name(str(item.get("archive_path", "")))
            if not archive_path.startswith(prefix):
                raise PackageError(f"Invalid config member location: {archive_path}")
            target_name = safe_relative(str(item.get("target_name", "")))
            if "/" in target_name or not (
                target_name == "config.toml" or target_name.endswith(".config.toml")
            ):
                raise PackageError(f"Invalid config target: {target_name}")
            key = f"{id(group)}:{target_name.casefold()}"
            if key in config_targets:
                raise PackageError(f"Duplicate config target: {target_name}")
            config_targets.add(key)
            verify_member(archive, archive_path, int(item.get("size", -1)), str(item.get("sha256", "")))
            value = read_json_member(archive, archive_path)
            if not isinstance(value, dict):
                raise PackageError(f"Config snapshot must be an object: {archive_path}")
            validate_config(value, allowed)
            declared.add(archive_path)

    for name, item in metadata.items():
        if not isinstance(name, str) or not isinstance(item, dict):
            raise PackageError("Invalid metadata entry")
        archive_path = validate_archive_name(str(item.get("archive_path", "")))
        if archive_path != f"{ARCHIVE_ROOT}/metadata/{name}.json":
            raise PackageError(f"Invalid metadata mapping: {archive_path}")
        verify_member(archive, archive_path, int(item.get("size", -1)), str(item.get("sha256", "")))
        read_json_member(archive, archive_path)
        declared.add(archive_path)

    extras = set(names) - declared
    missing = declared - set(names)
    if extras:
        raise PackageError(f"ZIP contains undeclared members: {sorted(extras)!r}")
    if missing:
        raise PackageError(f"ZIP is missing declared members: {sorted(missing)!r}")
    return manifest


def ensure_no_symlink_ancestors(root: Path, relative: str) -> Path:
    root = root.expanduser().absolute()
    if root.exists() and is_linklike(root):
        raise PackageError(f"Destination root is a symlink: {root}")
    current = root
    for part in PurePosixPath(relative).parts[:-1]:
        current = current / part
        if current.exists() and is_linklike(current):
            raise PackageError(f"Destination ancestor is a symlink: {current}")
        if current.exists() and not current.is_dir():
            raise PackageError(f"Destination ancestor is not a directory: {current}")
    destination = root.joinpath(*PurePosixPath(relative).parts)
    if destination.exists() and is_linklike(destination):
        raise PackageError(f"Destination file is a symlink: {destination}")
    return destination


def quote_key(value: str) -> str:
    return value if BARE_KEY.fullmatch(value) else json.dumps(value, ensure_ascii=False)


def format_value(value: Any) -> str:
    if isinstance(value, str):
        return json.dumps(value, ensure_ascii=False)
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int) and not isinstance(value, bool):
        return str(value)
    if isinstance(value, float):
        if not math.isfinite(value):
            raise PackageError("Non-finite TOML number")
        return repr(value)
    if isinstance(value, (dt.datetime, dt.date, dt.time)):
        return value.isoformat()
    if isinstance(value, list):
        if any(isinstance(item, dict) for item in value):
            raise PackageError("Array tables are emitted separately")
        return "[" + ", ".join(format_value(item) for item in value) + "]"
    raise PackageError(f"Unsupported TOML value: {type(value).__name__}")


def emit_toml(table: dict[str, Any], path: tuple[str, ...], lines: list[str], header: bool) -> None:
    scalars: list[tuple[str, Any]] = []
    tables: list[tuple[str, dict[str, Any]]] = []
    arrays: list[tuple[str, list[dict[str, Any]]]] = []
    for key, value in table.items():
        if isinstance(value, dict):
            tables.append((key, value))
        elif isinstance(value, list) and value and all(isinstance(item, dict) for item in value):
            arrays.append((key, value))
        else:
            scalars.append((key, value))
    if header:
        if lines and lines[-1]:
            lines.append("")
        lines.append("[" + ".".join(quote_key(part) for part in path) + "]")
    lines.extend(f"{quote_key(key)} = {format_value(value)}" for key, value in scalars)
    for key, child in tables:
        emit_toml(child, path + (key,), lines, True)
    for key, entries in arrays:
        for entry in entries:
            if lines and lines[-1]:
                lines.append("")
            lines.append("[[" + ".".join(quote_key(part) for part in path + (key,)) + "]]")
            emit_toml(entry, path + (key,), lines, False)


def dump_toml(value: dict[str, Any]) -> bytes:
    lines: list[str] = []
    emit_toml(value, (), lines, False)
    return ("\n".join(lines).rstrip() + "\n").encode("utf-8")


def deep_merge(destination: dict[str, Any], source: dict[str, Any]) -> dict[str, Any]:
    result = copy.deepcopy(destination)
    for key, value in source.items():
        if isinstance(value, dict) and isinstance(result.get(key), dict):
            result[key] = deep_merge(result[key], value)
        else:
            result[key] = copy.deepcopy(value)
    return result


def current_config(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    if is_linklike(path) or not path.is_file():
        raise PackageError(f"Config target is not a regular file: {path}")
    try:
        with path.open("rb") as handle:
            return tomllib.load(handle)
    except (OSError, tomllib.TOMLDecodeError) as exc:
        raise PackageError(f"Cannot parse destination config {path}: {exc}") from exc


def expand_review_tokens(value: Any) -> Any:
    if isinstance(value, str):
        value = value.replace("${CODEX_HOME}", str(codex_home()))
        value = value.replace("${HOME}", str(Path.home()))
        return value
    if isinstance(value, dict):
        return {
            str(expand_review_tokens(key)): expand_review_tokens(child)
            for key, child in value.items()
        }
    if isinstance(value, list):
        return [expand_review_tokens(child) for child in value]
    return value


def contains_unresolved_placeholder(value: Any) -> bool:
    if isinstance(value, str):
        return any(marker in value for marker in (
            "<SOURCE_ABSOLUTE_PATH>", "<REDACTED_SECRET>", "#collision-",
        ))
    if isinstance(value, dict):
        return any(
            contains_unresolved_placeholder(key) or contains_unresolved_placeholder(child)
            for key, child in value.items()
        )
    if isinstance(value, list):
        return any(contains_unresolved_placeholder(child) for child in value)
    return False


def allowed_category(
    category: str, manifest: dict[str, Any], args: argparse.Namespace,
) -> tuple[bool, str | None]:
    cross_os = manifest.get("source", {}).get("os_family") != os_family()
    if category == "history":
        if not args.include_history:
            return False, "history-needs-explicit-flag"
        if cross_os and not args.allow_cross_os_history:
            return False, "cross-os-history-needs-explicit-override"
    if category == "automations" and not args.include_automations:
        return False, "automations-need-explicit-flag"
    return True, None


def memory_conflict_destination(destination: Path, item: dict[str, Any], package_id: str) -> Path:
    relative = PurePosixPath(str(item["target_path"]))
    tail = relative.parts[1:]
    return codex_home() / "memories" / "imports" / package_id / Path(*tail)


def plan_restore(
    archive: zipfile.ZipFile, manifest: dict[str, Any], args: argparse.Namespace,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[str]]:
    actions: list[dict[str, Any]] = []
    deferred: list[dict[str, Any]] = []
    warnings: list[str] = []
    roots = destination_roots()
    package_id = str(manifest["package_id"])
    for item in manifest["files"]:
        allowed, reason = allowed_category(str(item["category"]), manifest, args)
        if not allowed:
            deferred.append({"target": item["target_path"], "category": item["category"], "reason": reason})
            continue
        destination = ensure_no_symlink_ancestors(roots[item["target_root"]], item["target_path"])
        original_destination = destination
        if destination.exists():
            if not destination.is_file():
                raise PackageError(f"Destination is not a regular file: {destination}")
            current_hash = file_sha256(destination)
            if current_hash == item["sha256"]:
                kind = "skip-identical"
            elif item["category"] == "memories":
                destination = memory_conflict_destination(destination, item, package_id)
                destination = ensure_no_symlink_ancestors(codex_home(), str(destination.relative_to(codex_home())))
                kind = "import-memory-conflict"
            else:
                kind = "replace-with-backup"
        else:
            kind = "create"
        if item["category"] == "automations":
            tail = PurePosixPath(item["target_path"]).parts[1:]
            destination = codex_home() / "move-quarantine" / package_id / "automations" / Path(*tail)
            kind = "quarantine-automation"
        actions.append({
            "kind": kind, "item": item, "destination": destination,
            "original_destination": original_destination,
            "expected_hash": item["sha256"],
        })

    for config in manifest["portable_configs"]:
        destination = ensure_no_symlink_ancestors(codex_home(), str(config["target_name"]))
        source = read_json_member(archive, config["archive_path"])
        data = dump_toml(deep_merge(current_config(destination), source))
        kind = "skip-identical" if destination.exists() and file_sha256(destination) == sha256_bytes(data) else (
            "merge-config-with-backup" if destination.exists() else "create-config"
        )
        actions.append({
            "kind": kind, "config": config, "destination": destination,
            "data": data, "expected_hash": sha256_bytes(data),
        })

    cross_os = manifest.get("source", {}).get("os_family") != os_family()
    for config in manifest.get("review_configs", []):
        source = read_json_member(archive, config["archive_path"])
        review_path = codex_home() / "move-reviews" / package_id / f"{config['target_name']}.review.json"
        review_data = json.dumps(source, ensure_ascii=False, indent=2, sort_keys=True).encode("utf-8") + b"\n"
        actions.append({
            "kind": "write-review-config", "config": config, "destination": review_path,
            "data": review_data, "expected_hash": sha256_bytes(review_data),
        })
        if args.apply_review_config:
            if cross_os and not args.allow_cross_os_config:
                raise PackageError("--apply-review-config across OS families requires --allow-cross-os-config")
            if contains_unresolved_placeholder(source):
                raise PackageError(
                    "Review config contains unresolved source paths; edit the saved review copy before activation"
                )
            destination = ensure_no_symlink_ancestors(codex_home(), str(config["target_name"]))
            merged = deep_merge(current_config(destination), expand_review_tokens(source))
            data = dump_toml(merged)
            actions.append({
                "kind": "merge-review-config-with-backup" if destination.exists() else "create-review-config",
                "config": config, "destination": destination, "data": data,
                "expected_hash": sha256_bytes(data),
            })
    if cross_os:
        warnings.append("Cross-OS move: review shell commands, paths, MCP launchers, toolchains, and permissions.")
    return actions, deferred, warnings


def process_running() -> bool:
    try:
        if os_family() == "windows":
            output = subprocess.run(
                ["tasklist", "/FI", "IMAGENAME eq Codex.exe"], check=False,
                capture_output=True, text=True, timeout=5,
            ).stdout.casefold()
            return "codex.exe" in output
        output = subprocess.run(
            ["pgrep", "-af", r"Codex\.app/Contents/MacOS/Codex|/codex-desktop(?:\s|$)"],
            check=False, capture_output=True, text=True, timeout=5,
        ).stdout.strip()
        return bool(output)
    except (OSError, subprocess.SubprocessError):
        return False


def backup_path(package_id: str, destination: Path) -> Path:
    roots = destination_roots()
    for name, root in roots.items():
        try:
            relative = destination.relative_to(root)
            return codex_home() / "move-backups" / package_id / "originals" / name / relative
        except ValueError:
            pass
    safe_name = hashlib.sha256(str(destination).encode()).hexdigest()
    return codex_home() / "move-backups" / package_id / "originals" / "external" / safe_name


def copy_member(archive: zipfile.ZipFile, member: str, handle: BinaryIO) -> None:
    with archive.open(member, "r") as source:
        shutil.copyfileobj(source, handle, length=1024 * 1024)


def stage_actions(
    archive: zipfile.ZipFile, actions: list[dict[str, Any]], staging: Path,
) -> None:
    for index, action in enumerate(actions):
        if action["kind"] == "skip-identical":
            continue
        staged = staging / f"{index:08d}.stage"
        staged.parent.mkdir(parents=True, exist_ok=True)
        with staged.open("xb") as handle:
            if "item" in action:
                copy_member(archive, action["item"]["archive_path"], handle)
            else:
                handle.write(action["data"])
            handle.flush()
            os.fsync(handle.fileno())
        if file_sha256(staged) != action["expected_hash"]:
            raise PackageError(f"Staging verification failed for {action['destination']}")
        action["staged"] = staged


def write_json_atomic(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(f".{path.name}.{uuid.uuid4().hex}.tmp")
    with temp.open("xb") as handle:
        handle.write(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True).encode("utf-8") + b"\n")
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(temp, path)


def apply_transaction(
    archive: zipfile.ZipFile, manifest: dict[str, Any], actions: list[dict[str, Any]],
    deferred: list[dict[str, Any]], warnings: list[str],
) -> dict[str, Any]:
    package_id = str(manifest["package_id"])
    backup_root = codex_home() / "move-backups" / package_id
    report_path = backup_root / "restore-report.json"
    if report_path.exists():
        raise PackageError(f"Package was already applied: {report_path}")
    staging = codex_home() / "move-staging" / package_id
    if staging.exists():
        raise PackageError(f"Staging directory already exists: {staging}")
    staging.mkdir(parents=True, exist_ok=False)
    journal: list[dict[str, Any]] = []
    journal_path = backup_root / "transaction-journal.json"
    applied: list[dict[str, str]] = []
    try:
        stage_actions(archive, actions, staging)
        write_json_atomic(journal_path, {
            "package_id": package_id, "phase": "staged", "committed": [],
        })
        for action in actions:
            kind = action["kind"]
            destination: Path = action["destination"]
            if kind == "skip-identical":
                applied.append({"action": kind, "destination": str(destination), "status": "verified"})
                continue
            destination.parent.mkdir(parents=True, exist_ok=True)
            existed = destination.exists()
            backup: Path | None = None
            if existed:
                if not destination.is_file() or is_linklike(destination):
                    raise PackageError(f"Unsafe destination at commit: {destination}")
                backup = backup_path(package_id, destination)
                if backup.exists():
                    raise PackageError(f"Refusing to overwrite backup: {backup}")
                backup.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(destination, backup, follow_symlinks=False)
            journal.append({"destination": destination, "existed": existed, "backup": backup})
            write_json_atomic(journal_path, {
                "package_id": package_id, "phase": "committing",
                "committed": [
                    {
                        "destination": str(entry["destination"]),
                        "existed": entry["existed"],
                        "backup": str(entry["backup"]) if entry["backup"] else None,
                    }
                    for entry in journal
                ],
            })
            mode = 0o600
            if "item" in action:
                mode = int(action["item"].get("mode", 0o600)) & 0o777 or 0o600
            if os.name != "nt":
                os.chmod(action["staged"], mode)
            os.replace(action["staged"], destination)
            if file_sha256(destination) != action["expected_hash"]:
                raise PackageError(f"Post-write verification failed: {destination}")
            applied.append({"action": kind, "destination": str(destination), "status": "verified"})
        write_json_atomic(journal_path, {
            "package_id": package_id, "phase": "committed",
            "committed": [
                {
                    "destination": str(entry["destination"]),
                    "existed": entry["existed"],
                    "backup": str(entry["backup"]) if entry["backup"] else None,
                }
                for entry in journal
            ],
        })
    except Exception:
        rollback_errors: list[str] = []
        for entry in reversed(journal):
            destination = entry["destination"]
            try:
                if entry["existed"]:
                    shutil.copy2(entry["backup"], destination, follow_symlinks=False)
                elif destination.exists() and destination.is_file() and not is_linklike(destination):
                    destination.unlink()
            except Exception as rollback_exc:  # pragma: no cover - exceptional recovery
                rollback_errors.append(f"{destination}: {rollback_exc}")
        if rollback_errors:
            write_json_atomic(backup_root / "rollback-errors.json", rollback_errors)
        write_json_atomic(journal_path, {
            "package_id": package_id, "phase": "rolled-back",
            "rollback_errors": rollback_errors,
        })
        raise

    verification = verify_applied(actions)
    metadata = {
        name: read_json_member(archive, item["archive_path"])
        for name, item in manifest.get("metadata", {}).items()
    }
    report = {
        "tool_version": TOOL_VERSION, "package_id": package_id,
        "restored_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "source_os": manifest.get("source", {}).get("os_family"),
        "destination_os": os_family(), "actions": applied, "deferred": deferred,
        "warnings": warnings, "verification": verification,
        "backup_root": str(backup_root),
        "quarantine_root": str(codex_home() / "move-quarantine" / package_id),
        "review_root": str(codex_home() / "move-reviews" / package_id),
        "managed_plugins": metadata.get("managed_plugins", []),
        "environment_comparison": compare_environment(metadata.get("environment", {})),
        "projects": metadata.get("projects", []),
        "memory_status": {
            "files_verified": verification["categories"].get("memories", 0),
            "conflicts_preserved_under": str(codex_home() / "memories" / "imports" / package_id),
            "recognition_requires_codex_restart": True,
            "continuous_sync_enabled": False,
        },
        "next_steps": [
            "Restart Codex and sign in again if needed.",
            "Confirm restored memories and invoke one restored skill.",
            "Reinstall and reauthorize managed plugins/connectors from the report.",
            "Review MCP/hooks candidates; never add missing secrets to the migration report.",
            "Review quarantined automations before recreating or enabling them.",
            "Transfer/clone listed projects separately and reconcile toolchains and OS permissions.",
        ],
    }
    write_json_atomic(report_path, report)
    write_json_atomic(journal_path, {
        "package_id": package_id, "phase": "verified",
        "report": str(report_path), "verification_ok": verification["ok"],
    })
    try:
        staging.rmdir()
    except OSError:
        warnings.append(f"Staging directory retained for inspection: {staging}")
    return report


def verify_applied(actions: list[dict[str, Any]]) -> dict[str, Any]:
    failures: list[str] = []
    categories: dict[str, int] = {}
    for action in actions:
        destination: Path = action["destination"]
        category = action.get("item", {}).get("category", "config")
        if action["kind"] == "skip-identical" or destination.exists():
            if not destination.is_file() or file_sha256(destination) != action["expected_hash"]:
                failures.append(str(destination))
            else:
                categories[category] = categories.get(category, 0) + 1
    for action in actions:
        if "config" in action and action["destination"].suffix == ".toml":
            current_config(action["destination"])
    return {"ok": not failures, "failures": failures, "categories": categories}


def compare_environment(source: dict[str, Any]) -> dict[str, Any]:
    if not source:
        return {"available": False}
    current_tools: dict[str, str] = {}
    for name in source.get("tools", {}):
        executable = shutil.which(name)
        if executable:
            try:
                result = subprocess.run(
                    [executable, "--version"], check=False, capture_output=True,
                    text=True, timeout=5,
                )
                current_tools[name] = (result.stdout or result.stderr).strip().splitlines()[0][:500]
            except (OSError, subprocess.SubprocessError, IndexError):
                pass
    missing = sorted(set(source.get("tools", {})) - set(current_tools))
    return {
        "available": True, "source_architecture": source.get("architecture"),
        "destination_architecture": platform.machine(), "detected_tools": current_tools,
        "missing_tools": missing, "automatic_install_performed": False,
    }


def summarize(
    manifest: dict[str, Any], actions: list[dict[str, Any]], deferred: list[dict[str, Any]],
    warnings: list[str], package: Path, package_hash: str, encrypted: bool,
) -> dict[str, Any]:
    counts: dict[str, int] = {}
    categories: dict[str, int] = {}
    for action in actions:
        counts[action["kind"]] = counts.get(action["kind"], 0) + 1
        category = action.get("item", {}).get("category", "config")
        categories[category] = categories.get(category, 0) + 1
    source_os = manifest.get("source", {}).get("os_family")
    report_path = codex_home() / "move-backups" / str(manifest["package_id"]) / "restore-report.json"
    return {
        "mode": "inspect", "verified": True, "encrypted": encrypted,
        "package": str(package), "package_sha256": package_hash,
        "package_id": manifest["package_id"], "schema_version": manifest["schema_version"],
        "profile": manifest.get("profile", "legacy"),
        "source_os": source_os, "destination_os": os_family(), "cross_os": source_os != os_family(),
        "actions": counts, "categories": categories, "deferred": len(deferred),
        "deferred_reasons": sorted({item["reason"] for item in deferred}),
        "warnings": warnings, "codex_desktop_running": process_running(),
        "already_applied": report_path.exists(), "restore_report_if_applied": str(report_path),
        "transaction": {
            "staged_before_commit": True, "conflicts_backed_up": True,
            "rollback_on_failure": True, "destination_only_files_preserved": True,
        },
        "memory_policy": "identical files skip; conflicts preserve destination and import incoming copy separately",
        "automation_policy": "always quarantine; never auto-activate",
        "review_config_policy": "always write redacted review copy; merge only with explicit flag",
    }


def decrypt_if_needed(package: Path, identity: Path | None) -> tuple[Path, Path | None]:
    encrypted = package.name.casefold().endswith(".age")
    if not encrypted:
        return package, None
    if identity is None:
        raise PackageError("Encrypted package requires --age-identity")
    age = shutil.which("age")
    if not age:
        raise PackageError("age is required to decrypt this package")
    handle, temp_name = tempfile.mkstemp(prefix="codex-move-decrypted-", suffix=".zip")
    os.close(handle)
    temp = Path(temp_name)
    temp.unlink()
    result = subprocess.run(
        [age, "--decrypt", "--identity", str(identity.expanduser()), "--output", str(temp), str(package)],
        check=False, capture_output=True, text=True,
    )
    if result.returncode != 0:
        if temp.exists():
            temp.unlink()
        raise PackageError(f"age decryption failed: {(result.stderr or result.stdout).strip()}")
    return temp, temp


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path)
    parser.add_argument("--expected-sha256", help="Hash recorded separately on the source device")
    parser.add_argument("--age-identity", type=Path, help="Identity file for a .age package")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--include-history", action="store_true")
    parser.add_argument("--allow-cross-os-history", action="store_true")
    parser.add_argument("--include-automations", action="store_true")
    parser.add_argument("--apply-review-config", action="store_true")
    parser.add_argument("--allow-cross-os-config", action="store_true")
    parser.add_argument("--require-codex-stopped", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    package = args.package.expanduser().resolve()
    if not package.is_file():
        print(f"Package does not exist: {package}", file=sys.stderr)
        return 2
    package_hash = file_sha256(package)
    if args.expected_sha256:
        expected = args.expected_sha256.strip().casefold()
        if not re.fullmatch(r"[0-9a-f]{64}", expected) or package_hash != expected:
            print("Restore refused: whole-package SHA-256 is invalid or does not match", file=sys.stderr)
            return 2
    decrypted_temp: Path | None = None
    try:
        zip_path, decrypted_temp = decrypt_if_needed(package, args.age_identity)
        with zipfile.ZipFile(zip_path, "r") as archive:
            manifest = load_and_verify(archive)
            actions, deferred, warnings = plan_restore(archive, manifest, args)
            summary = summarize(
                manifest, actions, deferred, warnings, package, package_hash,
                package.name.casefold().endswith(".age"),
            )
            if not args.apply:
                print(json.dumps(summary, ensure_ascii=False, indent=2, sort_keys=True))
                return 0
            if summary["already_applied"]:
                raise PackageError(f"Package already applied: {summary['restore_report_if_applied']}")
            if args.require_codex_stopped and summary["codex_desktop_running"]:
                raise PackageError("Codex desktop is running; quit it before cold restore")
            if summary["codex_desktop_running"]:
                warnings.append("Codex desktop appears to be running; restart is mandatory after restore.")
            report = apply_transaction(archive, manifest, actions, deferred, warnings)
            result = copy.deepcopy(summary)
            result.update({
                "mode": "applied", "restore_report": str(
                    codex_home() / "move-backups" / str(manifest["package_id"]) / "restore-report.json"
                ),
                "applied_actions": len(report["actions"]),
                "verification": report["verification"],
                "memory_status": report["memory_status"],
            })
            print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
            return 0
    except (PackageError, zipfile.BadZipFile, OSError, ValueError) as exc:
        print(f"Restore refused: {exc}", file=sys.stderr)
        return 2
    finally:
        if decrypted_temp is not None and decrypted_temp.exists():
            decrypted_temp.unlink()


if __name__ == "__main__":
    raise SystemExit(main())
