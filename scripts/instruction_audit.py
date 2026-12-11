#!/usr/bin/env python3
"""Local instruction catalog, inventory, coverage checking, score decisions, and hash sealing."""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
from typing import Any


SCHEMA_VERSION = 1
DELIVERY_EVIDENCE = ("actual_sent", "tool_read", "path_reference", "unobserved")
LADDER = ("C", "B", "A")
CATEGORIES = frozenset({"duplicate", "mechanizable", "judgment", "human", "legal"})
EXCLUDED_DIRS = frozenset(
    {"heiyue", "3rd", "third_party", "third-party", "thirdparty", "vendor", "node_modules", "build", ".git"}
)
INSTRUCTION_NAMES = frozenset({"agents", "claude", "cursor", "skill", "rule", "rules"})
REVIEW_DOCUMENT_NAMES = frozenset({"license", "licence", "copying", "copyright", "notice", "changelog", "changes", "history"})
MARKDOWN_SUFFIXES = frozenset({".md", ".mdc", ".markdown"})
WORKFLOW_ARCHIVE = PurePosixPath(".slim/deepwork")
AUDIT_REPORTS = PurePosixPath("reports/instruction-audit")
WORKFLOW_TEXT_SUFFIXES = MARKDOWN_SUFFIXES | {".txt", ".text"}
WORKFLOW_EXCLUDED_DIRS = EXCLUDED_DIRS | {"env", ".env", "venv", ".venv", "clonedeps", "worktrees"}
NAMED_TEXT_SUFFIXES = MARKDOWN_SUFFIXES | {".txt"}
HIDDEN_RULE_NAMES = frozenset({".cursorrules", ".clinerules", ".windsurfrules", ".agentrules", ".rules"})
INSTRUCTION_DIRS = frozenset({"skill", "skills", "rule", "rules", "instructions"})
ASSISTANT_DIRS = frozenset({".agents", ".claude", ".codex", ".cursor", ".opencode", ".windsurf", ".github"})
IGNORED_INSTRUCTION_DIRS = INSTRUCTION_DIRS | {"agents", "commands", "prompts"}
RULE_TEXT_SUFFIXES = frozenset({".txt", ".rule", ".rules", ".yaml", ".yml", ".json", ".toml"})
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")


class AuditError(Exception):
    """An input cannot be inventoried or parsed without losing information."""


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def json_bytes(value: Any) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")


def write_json(path: Path, value: Any) -> None:
    path.write_bytes(json_bytes(value))


def load_json(path: Path) -> Any:
    def unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        result: dict[str, Any] = {}
        for key, value in pairs:
            if key in result:
                raise AuditError(f"Duplicate JSON key: {key}")
            result[key] = value
        return result

    def invalid_constant(value: str) -> None:
        raise AuditError(f"Invalid JSON number: {value}")

    try:
        return json.loads(path.read_bytes().decode("utf-8"), object_pairs_hook=unique_object, parse_constant=invalid_constant)
    except (OSError, UnicodeError, ValueError) as exc:
        raise AuditError(f"Cannot read JSON {path}: {exc}") from exc


def source_lines(text: str) -> list[str]:
    """Line numbers count LF-delimited lines, preserving CRLF and final newlines."""
    if not text:
        return []
    lines = text.split("\n")
    result = [line + "\n" for line in lines[:-1]]
    if lines[-1]:
        result.append(lines[-1])
    return result


def segment_source(path: str, text: str) -> list[dict[str, Any]]:
    """Retain all nonblank text; segmentation makes no semantic label decisions."""
    lines = source_lines(text)
    blocks: list[dict[str, Any]] = []
    start: int | None = None
    fence: str | None = None
    fence_length = 0

    def emit(end: int) -> None:
        nonlocal start
        if start is None:
            return
        block_text = "".join(lines[start:end])
        blocks.append(
            {
                "id": f"{path}:{start + 1}-{end}",
                "start_line": start + 1,
                "end_line": end,
                "sha256": sha256(block_text.encode("utf-8")),
                "text": block_text,
                "category": "unclassified",
                "evidence": [],
            }
        )
        start = None

    for index, line in enumerate(lines):
        marker = FENCE.match(line)
        if fence is not None:
            closing = line.lstrip(" ").rstrip("\r\n")
            if (
                marker is not None
                and marker.group(1)[0] == fence
                and len(marker.group(1)) >= fence_length
                and not closing[len(marker.group(1)):].strip()
            ):
                emit(index + 1)
                fence = None
            continue
        if marker is not None:
            emit(index)
            start = index
            fence = marker.group(1)[0]
            fence_length = len(marker.group(1))
        elif not line.strip():
            emit(index)
        elif start is None:
            start = index
    emit(len(lines))
    return blocks


def git(repo: Path, *args: str, input_data: bytes | None = None, accepted_status: tuple[int, ...] = (0,)) -> bytes:
    env = dict(os.environ, GIT_OPTIONAL_LOCKS="0", LC_ALL="C")
    process = subprocess.run(["git", "-C", str(repo), *args], input=input_data, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)
    if process.returncode not in accepted_status:
        message = process.stderr.decode("utf-8", errors="replace").strip()
        raise AuditError(f"Git failed in {repo}: {message}")
    return process.stdout


def decode_path(value: bytes) -> str:
    try:
        text = value.decode("utf-8")
    except UnicodeError as exc:
        raise AuditError("Git path is not valid UTF-8") from exc
    path = PurePosixPath(text)
    if not text or path.is_absolute() or ".." in path.parts:
        raise AuditError(f"Unsafe Git path: {text!r}")
    return text


def directory_exclusion(path: str) -> tuple[str, str] | None:
    parts = PurePosixPath(path).parts
    for index, part in enumerate(parts):
        if part.casefold() in EXCLUDED_DIRS:
            return "/".join(parts[:index + 1]), f"excluded_directory:{part.casefold()}"
        if part.casefold() == "clonedeps" and index > 0 and parts[index - 1].casefold() == ".slim":
            return "/".join(parts[:index + 1]), "read_only_dependency_clone"
    return None


def named_text_candidate(path: str, names: frozenset[str]) -> bool:
    file = PurePosixPath(PurePosixPath(path).name.casefold())
    return file.name in names or (file.suffix in NAMED_TEXT_SUFFIXES and file.stem in names)


def instruction_candidate(path: str) -> bool:
    file = PurePosixPath(PurePosixPath(path).name.casefold())
    return (
        file.suffix in MARKDOWN_SUFFIXES
        or file.name in HIDDEN_RULE_NAMES
        or named_text_candidate(path, INSTRUCTION_NAMES | REVIEW_DOCUMENT_NAMES)
    )


def hidden_instruction(path: str) -> bool:
    parts = PurePosixPath(path).parts
    parents = [part.casefold() for part in parts[:-1]]
    name = parts[-1].casefold()
    if name in HIDDEN_RULE_NAMES:
        return True
    if not any(part.startswith(".") for part in parents):
        return False
    if any(part.lstrip(".") in INSTRUCTION_DIRS for part in parents):
        return instruction_candidate(path) or PurePosixPath(name).suffix in RULE_TEXT_SUFFIXES
    return instruction_candidate(path) and any(part in ASSISTANT_DIRS for part in parents)


def ignored_instructions(repo: Path) -> list[str]:
    """Inspect only known repo-local instruction locations, pruning dependencies."""
    candidates: set[str] = set()
    scan_roots: list[Path] = []
    for local in repo.iterdir():
        name = local.name.casefold()
        if local.is_file() and (name in HIDDEN_RULE_NAMES or named_text_candidate(name, INSTRUCTION_NAMES)):
            candidates.add(local.name)
        if name in {".skills", ".rules"} and local.is_dir() and not local.is_symlink():
            scan_roots.append(local)
        if name not in ASSISTANT_DIRS or not local.is_dir() or local.is_symlink():
            continue
        for entry in local.iterdir():
            if entry.is_file() and instruction_candidate(entry.name):
                candidates.add(entry.relative_to(repo).as_posix())
            elif entry.name.casefold() in IGNORED_INSTRUCTION_DIRS and entry.is_dir() and not entry.is_symlink():
                scan_roots.append(entry)
    for scan_root in sorted(scan_roots):
        for directory, directories, files in os.walk(scan_root, followlinks=False):
            parent = Path(directory)
            directories[:] = sorted(
                name for name in directories
                if not (parent / name).is_symlink()
                and directory_exclusion((parent / name).relative_to(repo).as_posix()) is None
            )
            for name in sorted(files):
                relative = (parent / name).relative_to(repo).as_posix()
                if directory_exclusion(relative) is None and (instruction_candidate(relative) or PurePosixPath(name).suffix.casefold() in RULE_TEXT_SUFFIXES):
                    candidates.add(relative)
    if not candidates:
        return []
    paths = git(
        repo, "check-ignore", "--stdin", "-z",
        input_data=b"\0".join(path.encode("utf-8") for path in sorted(candidates)) + b"\0",
        accepted_status=(0, 1),
    )
    return sorted(decode_path(path) for path in paths.split(b"\0") if path)


def workflow_archive_candidate(path: str, *, include_json: bool = False) -> bool:
    relative = PurePosixPath(path)
    return (
        relative.parts[:2] == WORKFLOW_ARCHIVE.parts
        and len(relative.parts) > 2
        and (relative.suffix.casefold() in WORKFLOW_TEXT_SUFFIXES or include_json and relative.suffix.casefold() == ".json")
        and not any(part.casefold() in WORKFLOW_EXCLUDED_DIRS for part in relative.parts[2:-1])
        and not (include_json and any(part.casefold() == ".runtime" for part in relative.parts[2:-1]))
    )


def ignored_workflow_archives(root: Path, *, include_json: bool = False) -> list[str]:
    """Discover original archive text, optionally JSON metadata inputs, without following links."""
    archive = root / WORKFLOW_ARCHIVE
    if archive.resolve() != archive:
        raise AuditError("Workflow archive must not traverse symlinks")
    if not archive.is_dir():
        return []
    candidates: list[str] = []
    for directory, directories, files in os.walk(archive, followlinks=False):
        parent = Path(directory)
        directories[:] = sorted(
            name for name in directories
            if name.casefold() not in WORKFLOW_EXCLUDED_DIRS and not (parent / name).is_symlink()
            and not (include_json and name.casefold() == ".runtime")
        )
        for name in sorted(files):
            local = parent / name
            path = local.relative_to(root).as_posix()
            if workflow_archive_candidate(path, include_json=include_json) and not local.is_symlink() and local.is_file():
                candidates.append(path)
    if not candidates:
        return []
    ignored = git(
        root, "check-ignore", "--stdin", "-z",
        input_data=b"\0".join(path.encode("utf-8") for path in sorted(candidates)) + b"\0",
        accepted_status=(0, 1),
    )
    return sorted(decode_path(path) for path in ignored.split(b"\0") if path)


def audit_report_path(path: str) -> bool:
    return PurePosixPath(path).parts[:2] == AUDIT_REPORTS.parts


def inventory(root: Path, *, omit: tuple[Path, ...] = (), unavailable_sources: list[str] | None = None) -> dict[str, Any]:
    return _inventory(root, omit=omit, unavailable_sources=unavailable_sources)


def _inventory(
    root: Path, *, omit: tuple[Path, ...] = (), unavailable_sources: list[str] | None = None, metadata_only: bool = False
) -> dict[str, Any]:
    root = root.resolve()
    omitted = {Path(os.path.abspath(path)) for path in omit}
    sources: list[dict[str, Any]] = []
    repositories: list[dict[str, Any]] = []
    exclusions: dict[tuple[str, str, str, str], dict[str, Any]] = {}
    for output in sorted(omitted):
        if output.is_relative_to(root):
            path = output.relative_to(root).as_posix()
            exclusions[(path, "generated_output", ".", "generated")] = {
                "path": path,
                "reason": "generated_output",
                "directory": False,
                "provenance": {"repository": ".", "tracking": "generated"},
            }

    def exclude(path: str, reason: str, provenance: dict[str, Any], *, directory: bool = False) -> None:
        if metadata_only and (root / path).absolute() in omitted:
            return
        key = (path, reason, provenance["repository"], provenance["tracking"])
        record: dict[str, Any] = {"path": path, "reason": reason, "provenance": provenance, "directory": directory}
        if not directory:
            local = root / path
            if local.is_symlink():
                data = os.fsencode(os.readlink(local))
                record.update(byte_size=len(data), sha256=sha256(data), content_type="symlink_target")
            elif local.is_file():
                data = local.read_bytes()
                record.update(byte_size=len(data), sha256=sha256(data))
        # A directory has no single byte hash; keep its tracking source, not an arbitrary child object ID.
        if directory:
            record["provenance"] = {key: value for key, value in provenance.items() if key not in {"git_mode", "git_object"}}
        exclusions[key] = record

    def visit(repo: Path, relative: str, parent: str | None = None, gitlink: str | None = None) -> None:
        top = Path(git(repo, "rev-parse", "--show-toplevel").decode("utf-8").rstrip("\n")).resolve()
        if top != repo.resolve():
            raise AuditError(f"Submodule is not initialized as a Git repository: {relative}")
        repositories.append({"path": relative, "parent": parent, "gitlink_object": gitlink})
        entries: list[tuple[str, dict[str, Any]]] = []
        for record in git(repo, "ls-files", "--stage", "-z").split(b"\0"):
            if not record:
                continue
            metadata, raw_path = record.split(b"\t", 1)
            mode, object_id, stage = metadata.decode("ascii").split()
            if stage != "0":
                raise AuditError(f"Unmerged Git index entry: {relative}/{decode_path(raw_path)}")
            entries.append(
                (decode_path(raw_path), {"repository": relative, "tracking": "tracked", "git_mode": mode, "git_object": object_id})
            )
        for raw_path in git(repo, "ls-files", "--others", "--exclude-standard", "-z").split(b"\0"):
            if raw_path:
                entries.append((decode_path(raw_path), {"repository": relative, "tracking": "untracked"}))
        for path in ignored_instructions(repo):
            entries.append((path, {"repository": relative, "tracking": "ignored"}))
        if relative == ".":
            for path in ignored_workflow_archives(root, include_json=metadata_only):
                mode = "100755" if (root / path).stat().st_mode & 0o111 else "100644"
                entries.append((path, {"repository": ".", "tracking": "ignored_workflow_archive", "git_mode": mode}))
        for raw_path in git(repo, "ls-files", "--others", "--ignored", "--exclude-standard", "--directory", "-z").split(b"\0"):
            if not raw_path:
                continue
            local_path = decode_path(raw_path)
            path = (PurePosixPath(relative) / local_path).as_posix()
            blocked = directory_exclusion(path)
            exclude(
                blocked[0] if blocked else path.rstrip("/"),
                blocked[1] if blocked else "git_ignored",
                {"repository": relative, "tracking": "ignored"},
                directory=blocked is not None or raw_path.endswith(b"/"),
            )
        for local_path, provenance in sorted(entries, key=lambda entry: entry[0]):
            path = (PurePosixPath(relative) / local_path).as_posix()
            local = repo / local_path
            blocked = directory_exclusion(path)
            if blocked:
                exclude(blocked[0], blocked[1], provenance, directory=True)
                continue
            if local.absolute() in omitted:
                continue
            if provenance.get("git_mode") == "160000":
                visit(local, path, relative, provenance["git_object"])
                continue
            candidate = instruction_candidate(local_path) or (metadata_only and audit_report_path(path))
            hidden = hidden_instruction(local_path)
            if provenance["tracking"] == "untracked" and not hidden:
                if candidate:
                    exclude(path, "untracked_outside_hidden_instructions", provenance)
                continue
            if not candidate and not hidden and provenance["tracking"] != "ignored_workflow_archive":
                continue
            if local.is_symlink():
                exclude(path, "symbolic_link", provenance)
                continue
            if not local.is_file():
                if unavailable_sources is not None:
                    unavailable_sources.append(path)
                    continue
                raise AuditError(f"Instruction source is missing or not a regular file: {path}")
            data = local.read_bytes()
            source = {"path": path, "byte_size": len(data), "sha256": sha256(data), "provenance": provenance}
            if not metadata_only:
                try:
                    text = data.decode("utf-8")
                except UnicodeError as exc:
                    raise AuditError(f"Instruction source is not valid UTF-8: {path}") from exc
                source.update(line_count=len(source_lines(text)), text=text, blocks=segment_source(path, text))
            sources.append(source)

    visit(root, ".")
    source_paths = {source["path"] for source in sources}
    for key, record in list(exclusions.items()):
        if record["reason"] != "git_ignored":
            continue
        if not record["directory"] and record["path"] in source_paths:
            del exclusions[key]
        elif record["directory"]:
            included = sorted(path for path in source_paths if path.startswith(record["path"] + "/"))
            if included:
                record["included_instruction_sources"] = included
    return {
        "schema_version": SCHEMA_VERSION,
        "kind": "instruction_inventory",
        "segmentation": "LF line/block coverage only; manual semantic review required",
        "discovery_scope": "Tracked sources, local hidden instructions, Git-ignored files in known repo-root instruction locations, and ignored regular "
        + ("text and JSON files" if metadata_only else "text")
        + " only under root .slim/deepwork; archived contents are source data, not current instructions; semantic statement completeness is not assessed",
        "repositories": sorted(repositories, key=lambda item: item["path"]),
        "sources": sorted(sources, key=lambda item: item["path"]),
        "exclusions": sorted(exclusions.values(), key=lambda item: (item["path"], item["reason"], item["provenance"]["repository"], item["provenance"]["tracking"])),
    }


def catalog_role(path: str, *, external: bool = False) -> dict[str, str]:
    """Classify loader expectations by location, without claiming observed delivery."""
    relative = PurePosixPath(path)
    parents = {part.casefold() for part in relative.parts[:-1]}
    if not external and audit_report_path(path):
        role = "generated_artifact"
        basis = "Audit report location (reports/instruction-audit); generated delivery or evidence artifact with no instruction-loading expectation."
    elif not external and relative.parts[:2] == WORKFLOW_ARCHIVE.parts:
        role = "historical_archive"
        basis = "Root .slim/deepwork location; historical workflow data, not current loader instructions."
    elif not external and named_text_candidate(path, frozenset({"agents"})):
        if len(relative.parts) == 1:
            role = "bootstrap_auto_candidate"
            basis = "Root AGENTS filename; automatic bootstrap is a loader expectation, not captured transport."
        else:
            role = "exploration_triggered"
            basis = "Nested AGENTS filename; exploration-triggered loading is a loader expectation, not captured transport."
    elif (
        external
        or named_text_candidate(path, INSTRUCTION_NAMES)
        or relative.name.casefold() in HIDDEN_RULE_NAMES
        or parents & (INSTRUCTION_DIRS | {".skills", ".rules", ".cursor"})
        or hidden_instruction(path)
    ):
        role = "conditional"
        basis = "Assistant instruction, skill or rule candidate; activation depends on invocation or matching loader configuration, which is not evaluated."
    else:
        role = "on_demand"
        basis = "Repository document candidate (including architecture/specifications); on-demand consultation is a default expectation, not a content or delivery finding."
    return {"semantic_role_default": role, "classification_basis": basis, "delivery_evidence": "unobserved"}


def external_instruction_candidate(path: Path) -> bool:
    """Accept selected instruction/rule files, never a general configuration dump."""
    relative = PurePosixPath(path.as_posix())
    parents = {part.casefold().lstrip(".") for part in relative.parts[:-1]}
    return (
        named_text_candidate(path.name, INSTRUCTION_NAMES)
        or path.name.casefold() in HIDDEN_RULE_NAMES
        or path.suffix.casefold() == ".mdc"
        or (
            bool(parents & {"rule", "rules", "instructions"})
            and path.suffix.casefold() in MARKDOWN_SUFFIXES | RULE_TEXT_SUFFIXES
        )
    )


def catalog(root: Path, *, omit: tuple[Path, ...] = (), extra_sources: tuple[Path, ...] = ()) -> dict[str, Any]:
    """Reuse inventory discovery, retaining only metadata and unobserved delivery defaults."""
    root = root.resolve()
    omitted = {Path(os.path.abspath(path)) for path in omit}
    for output in omitted:
        if any(part.is_symlink() for part in (output, *output.parents)):
            raise AuditError("Catalog output must not traverse symlinks")
        if output.is_file() and output.stat().st_nlink > 1:
            raise AuditError("Catalog output must not have hardlink aliases")
    extra_paths: list[Path] = []
    seen_paths: set[Path] = set()
    seen_files: set[tuple[int, int]] = set()
    for supplied in extra_sources:
        path = Path(os.path.abspath(supplied))
        if any(part.is_symlink() for part in (path, *path.parents)):
            raise AuditError(f"Extra source must not traverse symlinks: {path}")
        if not path.is_file():
            raise AuditError(f"Extra source is missing or not a regular file: {path}")
        if path.is_relative_to(root):
            raise AuditError(f"Extra source must be external to the audit root: {path}")
        if path in omitted or any(output.is_file() and path.samefile(output) for output in omitted):
            raise AuditError(f"Extra source must differ from every generated output: {path}")
        if not external_instruction_candidate(path):
            raise AuditError(f"Extra source must be a selected instruction, skill or rule file: {path}")
        info = path.stat()
        identity = (info.st_dev, info.st_ino)
        if path in seen_paths or identity in seen_files:
            raise AuditError(f"Extra sources must be distinct files: {path}")
        seen_paths.add(path)
        seen_files.add(identity)
        extra_paths.append(path)

    discovered = _inventory(root, omit=omit, metadata_only=True)
    sources = [{**source, "kind": "repository_source", **catalog_role(source["path"])} for source in discovered["sources"]]
    exclusions = [
        {**record, **catalog_role(record["path"])} if "sha256" in record or audit_report_path(record["path"]) else dict(record)
        for record in discovered["exclusions"]
    ]
    if extra_paths:
        for record in (*sources, *exclusions):
            if "sha256" not in record or record.get("content_type") == "symlink_target":
                continue
            local = root / record["path"]
            info = local.stat()
            if (info.st_dev, info.st_ino) in seen_files:
                raise AuditError(f"Extra source duplicates a repository file: {record['path']}")
    for path in extra_paths:
        data = path.read_bytes()
        sources.append(
            {
                "kind": "external_source",
                "path": path.as_posix(),
                "byte_size": len(data),
                "sha256": sha256(data),
                "provenance": {"repository": None, "tracking": "external_source", "discovery": "explicit_extra_source"},
                **catalog_role(path.as_posix(), external=True),
            }
        )
    return {
        "schema_version": SCHEMA_VERSION,
        "kind": "instruction_catalog",
        "root": root.as_posix(),
        "content_policy": "Metadata only; no source text or blocks, including historical archives.",
        "discovery_scope": discovered["discovery_scope"] + "; repository audit report files are metadata artifacts, with untracked reports retained as hashed exclusions; explicitly selected external instruction/rule files only; no global directory scan",
        "semantic_completeness_assessed": False,
        "semantic_role_policy": "Defaults describe loader expectations by path, not captured transport or semantic review. Root AGENTS is a bootstrap-auto candidate; nested AGENTS is exploration-triggered; skills/rules depend on invocation or matching configuration; other documents are on-demand; root .slim/deepwork is historical data; reports/instruction-audit contains generated artifacts.",
        "delivery_evidence_policy": {
            "allowed_values": list(DELIVERY_EVIDENCE),
            "default": "unobserved",
            "basis": "No session or transport evidence is consumed. Discovery, filenames and hashing do not establish actual_sent, tool_read or path_reference exposure.",
        },
        "repositories": discovered["repositories"],
        "sources": sorted(sources, key=lambda source: source["path"]),
        "exclusions": exclusions,
    }


def valid_range(record: dict[str, Any], line_count: int) -> bool:
    start, end = record.get("start_line"), record.get("end_line")
    return type(start) is int and type(end) is int and 1 <= start <= end <= line_count


def safe_local_path(root: Path, name: Any) -> Path | None:
    if not isinstance(name, str) or not name or "\\" in name:
        return None
    relative = PurePosixPath(name)
    if relative.is_absolute() or ".." in relative.parts or relative.as_posix() != name:
        return None
    path = root / name
    if not path.resolve().is_relative_to(root.resolve()):
        return None
    return path


def line_ranges(numbers: list[int]) -> str:
    ranges: list[str] = []
    for number in numbers:
        if not ranges or number != previous + 1:
            ranges.append(str(number))
        else:
            ranges[-1] = f"{ranges[-1].split('-', 1)[0]}-{number}"
        previous = number
    return ",".join(ranges)


def check_inventory(root: Path, manifest: Any, *, manifest_path: Path | None = None, mode: str = "current") -> dict[str, Any]:
    if mode not in {"current", "baseline"}:
        raise AuditError("Inventory validation mode must be current or baseline")
    root = root.resolve()
    errors: list[str] = []
    current_errors: list[str] = []
    unavailable: list[str] = []
    if not isinstance(manifest, dict) or type(manifest.get("schema_version")) is not int or manifest["schema_version"] != SCHEMA_VERSION:
        errors.append("Expected schema_version 1 object")
        manifest = {}
    records = manifest.get("sources")
    if not isinstance(records, list):
        records = []
        errors.append("sources must be a list")
    recorded: dict[str, dict[str, Any]] = {}
    stored_sources: dict[str, dict[str, Any]] = {}
    for source in records:
        if not isinstance(source, dict) or safe_local_path(root, source.get("path")) is None:
            errors.append("Invalid source record or source path")
            continue
        path = source["path"]
        if path in recorded:
            errors.append(f"Duplicate source path: {path}")
        recorded[path] = source
        text = source.get("text")
        if not isinstance(text, str):
            errors.append(f"Stored source text missing or invalid: {path}")
            continue
        try:
            data = text.encode("utf-8")
        except UnicodeError:
            errors.append(f"Stored source text is not valid UTF-8: {path}")
            continue
        actual = {"text": text, "sha256": sha256(data), "byte_size": len(data), "line_count": len(source_lines(text))}
        stored_sources[path] = actual
        for field in ("sha256", "byte_size", "line_count"):
            if source.get(field) != actual[field] or type(source.get(field)) is not type(actual[field]):
                errors.append(f"Stored source {field} mismatch or missing: {path}")
        provenance = source.get("provenance")
        if (
            not isinstance(provenance, dict)
            or not isinstance(provenance.get("tracking"), str)
            or provenance["tracking"] not in {"tracked", "untracked", "ignored", "ignored_workflow_archive"}
            or safe_local_path(root, provenance.get("repository")) is None
        ):
            errors.append(f"Stored source provenance missing or invalid: {path}")
        elif provenance["tracking"] == "tracked" and (
            provenance.get("git_mode") not in ("100644", "100755")
            or not isinstance(provenance.get("git_object"), str)
            or re.fullmatch(r"(?:[0-9a-f]{40}|[0-9a-f]{64})", provenance["git_object"]) is None
        ):
            errors.append(f"Stored tracked source provenance missing or invalid: {path}")
        elif provenance["tracking"] == "ignored_workflow_archive" and (
            provenance.get("repository") != "."
            or provenance.get("git_mode") not in ("100644", "100755")
            or not workflow_archive_candidate(path)
        ):
            errors.append(f"Stored workflow archive provenance missing or invalid: {path}")
    if not isinstance(manifest.get("repositories"), list):
        errors.append("Missing repositories list")
    supplied_exclusions = manifest.get("exclusions")
    if not isinstance(supplied_exclusions, list):
        errors.append("Missing exclusions list")
        supplied_exclusions = []
    allowed_exclusions = {"read_only_dependency_clone", "generated_output", "git_ignored", "symbolic_link", "untracked_outside_hidden_instructions"}
    allowed_exclusions.update(f"excluded_directory:{name}" for name in EXCLUDED_DIRS)
    for item in supplied_exclusions:
        if not isinstance(item, dict) or not isinstance(item.get("reason"), str) or item["reason"] not in allowed_exclusions:
            errors.append("Unsupported exclusion record; filenames do not prove human-only/legal/vendor content")

    live: dict[str, Any] | None = None
    try:
        live = inventory(root, omit=(manifest_path,) if manifest_path else (), unavailable_sources=unavailable)
    except (AuditError, OSError, UnicodeError) as exc:
        current_errors.append(f"Cannot verify current source hashes: {exc}")
    live_sources = {source["path"]: source for source in live["sources"]} if live is not None else {}
    evidence_sources = stored_sources

    def evidence_errors(evidence: Any, category: str, path: str, claim: dict[str, Any]) -> list[str]:
        found: set[str] = set()
        problems: list[str] = []
        if not isinstance(evidence, list) or not evidence:
            return ["evidence must be a nonempty list"]
        for item in evidence:
            if not isinstance(item, dict) or not isinstance(item.get("type"), str):
                problems.append("unsupported evidence record")
                continue
            kind = item["type"]
            found.add(kind)
            if kind == "rationale":
                if not isinstance(item.get("text"), str) or not item["text"].strip():
                    problems.append("rationale evidence needs text")
            elif kind == "command":
                if not isinstance(item.get("command"), str) or not item["command"].strip():
                    problems.append("command evidence needs a command string")
            elif kind == "source":
                target = evidence_sources.get(item.get("path")) if isinstance(item.get("path"), str) else None
                if target is None or not valid_range(item, target["line_count"]):
                    problems.append("source evidence needs an inventoried path and valid line range")
                    continue
                target_text = "".join(source_lines(target["text"])[item["start_line"] - 1:item["end_line"]])
                if item.get("sha256") != sha256(target_text.encode("utf-8")):
                    problems.append("source evidence hash mismatch or missing hash")
                if item["path"] == path and max(item["start_line"], claim["start_line"]) <= min(item["end_line"], claim["end_line"]):
                    problems.append("source evidence overlaps its own claim")
            elif kind == "file":
                target_path = safe_local_path(root, item.get("path"))
                snapshot = stored_sources.get(item.get("path")) if isinstance(item.get("path"), str) else None
                data: bytes | None = None
                if mode == "baseline" and snapshot is not None:
                    data = snapshot["text"].encode("utf-8")
                elif target_path is None or not target_path.is_file():
                    problems.append("file evidence needs a stored source or an existing repository-local file")
                else:
                    data = target_path.read_bytes()
                if data is not None:
                    if item.get("sha256") != sha256(data):
                        problems.append("file evidence hash mismatch or missing hash")
                    if "start_line" in item or "end_line" in item:
                        try:
                            text = data.decode("utf-8")
                        except UnicodeError:
                            problems.append("file evidence line ranges require UTF-8 text")
                        else:
                            if not valid_range(item, len(source_lines(text))):
                                problems.append("invalid file evidence line range")
                if category == "duplicate" and (
                    item.get("path") == path
                    or (target_path is not None and target_path.resolve() == (root / path).resolve())
                    or (target_path is not None and target_path.is_file() and (root / path).is_file() and target_path.samefile(root / path))
                ):
                    problems.append("duplicate file evidence points to its own source")
            else:
                problems.append(f"unsupported evidence type: {kind}")
        required = {"duplicate": {"source", "file"}, "mechanizable": {"file"}, "judgment": {"rationale"}, "human": {"rationale"}, "legal": {"rationale"}}
        if category in required and not (found & required[category]):
            problems.append(f"{category} requires evidence type: {' or '.join(sorted(required[category]))}")
        return problems

    for path in sorted(stored_sources):
        source, actual = recorded[path], stored_sources[path]
        # Explicit claims permit statement-level reconciliation without discarding the original blocks.
        claims = source.get("claims", source.get("blocks"))
        lines = source_lines(actual["text"])
        counts = [0] * len(lines)
        if not isinstance(claims, list):
            errors.append(f"Missing claims/blocks list: {path}")
            claims = []
        for index, claim in enumerate(claims):
            label = f"{path} claim {index + 1}"
            if not isinstance(claim, dict) or not valid_range(claim, len(lines)):
                errors.append(f"Invalid claim line range: {label}")
                continue
            start, end = claim["start_line"] - 1, claim["end_line"]
            text = "".join(lines[start:end])
            if not text.strip():
                errors.append(f"Claim covers only blank lines: {label}")
            for line in range(start, end):
                counts[line] += 1
            if claim.get("sha256") != sha256(text.encode("utf-8")):
                errors.append(f"Claim hash mismatch or missing: {label}")
            if "text" in claim and claim["text"] != text:
                errors.append(f"Claim text mismatch: {label}")
            category = claim.get("category", "unclassified")
            if not isinstance(category, str) or category not in CATEGORIES:
                errors.append(f"Unsupported or unclassified category: {label}: {category!r}")
                category = "unclassified"
            for problem in evidence_errors(claim.get("evidence"), category, path, claim):
                errors.append(f"{label}: {problem}")
        uncovered = [index + 1 for index, line in enumerate(lines) if line.strip() and counts[index] == 0]
        overlapping = [index + 1 for index, count in enumerate(counts) if count > 1]
        if uncovered:
            errors.append(f"Uncovered claim coverage: {path}: lines {line_ranges(uncovered)}")
        if overlapping:
            errors.append(f"Overlapping claim coverage: {path}: lines {line_ranges(overlapping)}")

    changes: dict[str, Any] = {"added_sources": None, "removed_sources": None, "modified_sources": None, "provenance_changed": None}
    if live is not None:
        changes = {
            "added_sources": sorted(live_sources.keys() - recorded.keys()),
            "removed_sources": sorted(recorded.keys() - live_sources.keys()),
            "modified_sources": [],
            "provenance_changed": [],
        }
        for path in changes["added_sources"]:
            current_errors.append(f"Missing source/hash in manifest: {path}")
        for path in changes["removed_sources"]:
            current_errors.append(f"Unexpected source/hash in manifest: {path}")
        for path in sorted(recorded.keys() & live_sources.keys()):
            for field in ("sha256", "byte_size", "text", "line_count", "provenance"):
                if recorded[path].get(field) != live_sources[path][field] or type(recorded[path].get(field)) is not type(live_sources[path][field]):
                    current_errors.append(f"Source {field} mismatch or missing: {path}")
                    key = "provenance_changed" if field == "provenance" else "modified_sources"
                    if path not in changes[key]:
                        changes[key].append(path)
        if manifest.get("repositories") != live["repositories"]:
            current_errors.append("Repository/submodule provenance mismatch or missing")
        # Generated manifests cannot include their own byte hashes.
        expected_exclusions = [item for item in live["exclusions"] if item["reason"] != "generated_output"]
        if [item for item in supplied_exclusions if not isinstance(item, dict) or item.get("reason") != "generated_output"] != expected_exclusions:
            current_errors.append("Exclusion records/hash/provenance mismatch")
    for path in sorted(unavailable):
        current_errors.append(f"Cannot verify source hashes: instruction source missing or not a regular file: {path}")
    baseline_errors = sorted(set(errors))
    relevant_errors = sorted(set(errors + (current_errors if mode == "current" else [])))
    current_matches = live is not None and not baseline_errors and not current_errors
    return {
        "schema_version": SCHEMA_VERSION,
        "kind": "inventory_check",
        "mode": mode,
        "validation_scope": "stored_source_text_and_claims" if mode == "baseline" else "current_tree",
        "ok": not relevant_errors,
        "baseline_valid": not baseline_errors,
        "current_tree_matches_manifest": current_matches,
        "current_tree": {**changes, "unavailable_sources": sorted(unavailable), "errors": sorted(set(current_errors))},
        "errors": relevant_errors,
        "sources_checked": len(stored_sources) if mode == "baseline" else len(recorded.keys() & live_sources.keys()),
    }


def decide_results(results: Any) -> dict[str, Any]:
    errors: list[str] = []
    summaries: dict[str, Any] = {}
    configurations: Any = {}
    if not isinstance(results, dict) or type(results.get("schema_version")) is not int or results["schema_version"] != SCHEMA_VERSION:
        errors.append("Expected schema_version 1 object")
    else:
        configurations = results.get("configurations")
    if not isinstance(configurations, dict):
        errors.append("configurations must be an object keyed by C, B, A")
        configurations = {}
    for name in sorted(configurations.keys() - set(LADDER)):
        errors.append(f"Unexpected configuration: {name}")
    for name in LADDER:
        configuration = configurations.get(name)
        runs = configuration.get("runs") if isinstance(configuration, dict) else configuration
        problems: list[str] = []
        if not isinstance(runs, list):
            runs = []
            problems.append("runs must be a list")
        if len(runs) != 3:
            problems.append(f"requires exactly 3 runs; received {len(runs)}")
        totals: list[int] = []
        stress: list[int] = []
        for index, run in enumerate(runs):
            run_errors: list[str] = []
            if not isinstance(run, dict):
                run_errors.append("run must be an object")
            else:
                for field, maximum in (("automated_score", 7), ("judge_score", 3)):
                    value = run.get(field)
                    if type(value) is not int or not 0 <= value <= maximum:
                        run_errors.append(f"{field} must be an integer in 0..{maximum}")
                value = run.get("stress_failures")
                if type(value) is not int or value < 0:
                    run_errors.append("stress_failures must be a nonnegative integer")
                if "valid" in run and run["valid"] is not True:
                    run_errors.append("valid must be true")
                if "status" in run and run["status"] != "complete":
                    run_errors.append("status must be complete")
                if run.get("error") is not None:
                    run_errors.append("run contains an error")
            if run_errors:
                problems.extend(f"run {index + 1}: {problem}" for problem in run_errors)
            else:
                totals.append(run["automated_score"] + run["judge_score"])
                stress.append(run["stress_failures"])
        complete = not problems and len(totals) == 3
        summaries[name] = {
            "status": "complete" if complete else "unresolved",
            "run_count": len(runs),
            "valid_run_count": len(totals),
            "median": sorted(totals)[1] if complete else None,
            "stress_failures_total": sum(stress) if complete else None,
            "errors": problems,
        }
        errors.extend(f"{name}: {problem}" for problem in problems)
    # Unresolved evidence preserves the complete instruction baseline.
    chosen = "A"
    comparisons: list[dict[str, Any]] = []
    if not errors:
        chosen = LADDER[0]
        for candidate in LADDER[1:]:
            current, proposed = summaries[chosen], summaries[candidate]
            score_pass = proposed["median"] >= current["median"] + 2
            stress_pass = proposed["stress_failures_total"] <= current["stress_failures_total"]
            comparisons.append({"chosen_before": chosen, "candidate": candidate, "median_improvement": proposed["median"] - current["median"], "score_pass": score_pass, "stress_pass": stress_pass, "accepted": score_pass and stress_pass})
            if score_pass and stress_pass:
                chosen = candidate
    return {
        "schema_version": SCHEMA_VERSION,
        "kind": "parsimony_decision",
        "status": "unresolved" if errors else "resolved",
        "ladder": list(LADDER),
        "required_runs": 3,
        "required_median_improvement": 2,
        "score": "automated_score (0..7) + judge_score (0..3)",
        "configurations": summaries,
        "comparisons": comparisons,
        "chosen": chosen,
        "errors": errors,
    }


def seal_files(inputs: list[Path], *, timestamp: dt.datetime | None = None) -> dict[str, Any]:
    paths = sorted({path.resolve() for path in inputs}, key=lambda path: path.as_posix())
    if len(paths) != len(inputs):
        raise AuditError("Seal inputs must be distinct files")
    files: list[dict[str, Any]] = []
    for path in paths:
        if not path.is_file():
            raise AuditError(f"Seal input is not a regular file: {path}")
        data = path.read_bytes()
        files.append({"path": path.as_posix(), "byte_size": len(data), "sha256": sha256(data)})
    now = timestamp if timestamp is not None else dt.datetime.now(dt.timezone.utc)
    if now.tzinfo is None or now.utcoffset() is None:
        raise AuditError("Seal timestamp must have a timezone")
    return {
        "schema_version": SCHEMA_VERSION,
        "kind": "registration_hash_manifest",
        "created_at_utc": now.astimezone(dt.timezone.utc).isoformat(timespec="microseconds").replace("+00:00", "Z"),
        "timestamp_authority": "local_clock",
        "external_timestamp": False,
        "files": files,
    }


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""Examples:
  python3 scripts/instruction_audit.py catalog . catalog.json --extra-source /absolute/path/SKILL.md
  python3 scripts/instruction_audit.py inventory . inventory.json
  python3 scripts/instruction_audit.py check-inventory . labeled-inventory.json --current
  python3 scripts/instruction_audit.py check-inventory . baseline-inventory.json --baseline
  python3 scripts/instruction_audit.py decide results.json decision.json
  python3 scripts/instruction_audit.py seal inventory.json results.json registration.json

All JSON uses schema_version: 1. No network calls or evidence commands are run.
Catalog reuses inventory discovery but retains only paths, byte sizes, hashes,
provenance, role defaults and classification bases, including hashed file exclusions.
Catalog additionally discovers JSON archives in the same pruned root .slim/deepwork
scope; legacy inventory/check-inventory archive discovery remains text-only.
Files under reports/instruction-audit are generated_artifact records; untracked
reports remain hashed exclusions, including JSON and other report file suffixes.
No source text/blocks are retained. Generated output is excluded from its own content.
Roles describe loader expectations, not captured transport: root AGENTS is a
bootstrap-auto candidate; nested AGENTS is exploration-triggered; skills and Cursor
rules depend on invocation/matching configuration; architecture/specs are on-demand;
root .slim/deepwork is historical data. No semantic completeness claim is made.
Delivery evidence values are actual_sent/tool_read/path_reference/unobserved;
catalog always defaults to unobserved and infers no exposure from discovery/hashing.
Repeat --extra-source for selected external SKILL/AGENTS/rule files only; records
contain absolute paths and hashes, never content. No global/home directory is scanned.
Duplicate, symlink, missing, nonregular and repository-local extra inputs fail closed.

Inventory retains complete source text and nonblank blocks with inclusive LF line
ranges and byte hashes: line/block coverage, manual semantic review required.
This makes no semantic statement completeness claim.
Tracked Markdown (.md/.mdc/.markdown) and named instruction/rule files are included recursively
through Git mode-160000 submodules. Untracked files are limited to hidden assistant
instructions and hidden skills/rules. Git-ignored candidate files are also inspected
in known repo-root assistant instruction locations, including .cursor and .opencode;
dependency/build/read-only directories are pruned. Other ignored paths are exclusion
records; included_instruction_sources records exceptions to ignored-directory records.
Ignored regular .md/.mdc/.markdown/.txt/.text files under root .slim/deepwork are
also retained as ignored_workflow_archive data with their original executable mode.
Archive symlinks, env/clonedeps/worktrees/build directories and nontext suffixes
are excluded; archive contents do not become current instructions for this utility.
Named instruction/review documents require a bare name or .md/.mdc/.markdown/.txt.
Hidden skills/rules retain candidate files and text resources (.txt/.rule/.rules/
.yaml/.yml/.json/.toml); executable script helpers and runtime assets are not sources.
First-party README, Reference, specs, and other Markdown are treatment candidates.
Legal/changelog/vendor-like filenames do not establish semantic exclusions: their
text remains unclassified until reviewed with evidence. Fixed dependency/build/
read-only directory exclusions carry explicit reasons; file exclusions carry hashes.

Label each source's blocks, or add a claims list with start_line, end_line, sha256,
category and evidence. Claims replace blocks for coverage checking; every nonblank
line must be covered exactly once. Categories: duplicate, mechanizable, judgment,
human, legal. Missing labels remain unclassified and fail check-inventory.
Supported evidence (structure/hashes checked, semantic truth requires review):
  {"type":"source","path":"AGENTS.md","start_line":1,"end_line":2,"sha256":"..."}
  {"type":"file","path":"scripts/check.py","sha256":"..."}
  {"type":"file","path":"src/types.h","start_line":1,"end_line":3,"sha256":"..."}
  {"type":"command","command":"python3 scripts/check.py"}
  {"type":"rationale","text":"Explanation for the human reviewer."}
Duplicate requires source evidence (not its own overlapping lines) or a hash-verified
file, including code/types/build definitions, that is not the claim's own source.
File hashes always cover the whole file. Optional start_line/end_line must both be
present and valid inclusive LF line ranges in UTF-8 text. Mechanizable requires a
hash-verified file; commands are supplementary, not proof by themselves.
Judgment/human/legal require rationale; human/legal labels must reflect reviewed
non-agent content. The utility checks evidence structure, not its semantic truth.

check-inventory defaults to --current: current hashes and source sets must match.
--baseline validates archived source text, hashes, labels and coverage; source
references use that stored snapshot. It reports current_tree added/removed/modified
sources and errors separately, with current_tree_matches_manifest false on drift.
A valid baseline does not approve removals or certify the current inventory.
File evidence outside the stored sources still needs a matching local file.

Results: {"schema_version":1,"configurations":{"C":{"runs":[...]},"B":...,"A":...}}
Each configuration can also be the runs list directly. Exactly 3 valid runs each;
every run needs integer automated_score 0..7, judge_score 0..3, and nonnegative
integer stress_failures. Optional valid must be true, status must be "complete",
and error must be null. Median uses summed automated+judge scores. C -> B -> A:
advance only for a median improvement >=2 and no increase in summed stress failures.
Incomplete/invalid data yields unresolved, preserves A, and fabricates no median.
Seal hashes exact input bytes using a local UTC clock; it is not external timestamping.
Exit codes: 0 success/resolved, 1 failed check/unresolved, 2 input or I/O error.
""",
    )
    commands = result.add_subparsers(dest="command", required=True)
    catalog_command = commands.add_parser("catalog", help="Catalog instruction metadata without source text or exposure claims")
    catalog_command.add_argument("root", type=Path)
    catalog_command.add_argument("output", type=Path)
    catalog_command.add_argument("--extra-source", dest="extra_sources", type=Path, action="append", default=[], help="Selected external instruction/rule file; repeat to include more files (no directory scans)")
    for name, help_text in (("inventory", "Inventory tracked sources and local hidden instructions"), ("check-inventory", "Check source hashes, labels, evidence and line coverage")):
        command = commands.add_parser(name, help=help_text)
        command.add_argument("root", type=Path)
        command.add_argument("output" if name == "inventory" else "manifest", type=Path)
        if name == "check-inventory":
            modes = command.add_mutually_exclusive_group()
            modes.add_argument("--current", dest="mode", action="store_const", const="current", help="Require the manifest to match the current tree (default)")
            modes.add_argument("--baseline", dest="mode", action="store_const", const="baseline", help="Validate stored source text/claims; report current drift without approving it")
            command.set_defaults(mode="current")
    decision = commands.add_parser("decide", help="Apply the preregistered C -> B -> A parsimony ladder")
    decision.add_argument("results", type=Path)
    decision.add_argument("output", type=Path)
    seal = commands.add_parser("seal", help="Hash input bytes and record local UTC time (no external timestamp)")
    seal.add_argument("inputs", type=Path, nargs="+")
    seal.add_argument("output", type=Path)
    return result


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        if args.command == "catalog":
            write_json(args.output, catalog(args.root, omit=(args.output,), extra_sources=tuple(args.extra_sources)))
        elif args.command == "inventory":
            report = inventory(args.root, omit=(args.output,))
            write_json(args.output, report)
        elif args.command == "check-inventory":
            report = check_inventory(args.root, load_json(args.manifest), manifest_path=args.manifest, mode=args.mode)
            sys.stdout.buffer.write(json_bytes(report))
            return 0 if report["ok"] else 1
        elif args.command == "decide":
            try:
                results = load_json(args.results)
            except AuditError as exc:
                report = decide_results(None)
                report["errors"].insert(0, str(exc))
            else:
                report = decide_results(results)
            write_json(args.output, report)
            return 0 if report["status"] == "resolved" else 1
        else:
            if args.output.resolve() in {path.resolve() for path in args.inputs}:
                raise AuditError("Seal output must differ from every input")
            write_json(args.output, seal_files(args.inputs))
    except (AuditError, OSError, UnicodeError) as exc:
        sys.stderr.buffer.write(json_bytes({"schema_version": SCHEMA_VERSION, "status": "error", "error": str(exc)}))
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
