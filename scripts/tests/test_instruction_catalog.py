"""Focused metadata catalog tests using temporary repositories only."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock


SCRIPT = Path(__file__).resolve().parents[1] / "instruction_audit.py"
SPEC = importlib.util.spec_from_file_location("instruction_catalog_audit", SCRIPT)
assert SPEC is not None and SPEC.loader is not None
audit = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(audit)


class CatalogTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory(prefix="instruction-catalog-")
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name).resolve()
        self.root = self.base / "root"
        self.init_repo(self.root)

    def git(self, root: Path, *args: str) -> bytes:
        return subprocess.run(
            ["git", "-C", str(root), *args], stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True
        ).stdout

    def init_repo(self, root: Path) -> None:
        root.mkdir(parents=True)
        self.git(root, "init", "--quiet")
        self.git(root, "config", "user.name", "Catalog Test")
        self.git(root, "config", "user.email", "catalog-test@example.invalid")

    def put(self, name: str, text: str, *, root: Path | None = None, tracked: bool = True) -> Path:
        repo = root or self.root
        path = repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode("utf-8"))
        if tracked:
            self.git(repo, "add", "--", name)
        return path

    def external(self, name: str = "global/SKILL.md", text: str = "External source body.\n") -> Path:
        path = self.base / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode("utf-8"))
        return path

    def cli(self, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, str(SCRIPT), *args], stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    def test_archive_contains_hashes_and_no_text_or_blocks(self) -> None:
        self.put(".gitignore", ".slim/\n")
        self.put("AGENTS.md", "ROOT_BODY_MUST_NOT_BE_COPIED\n")
        archive = self.put(".slim/deepwork/session/AGENTS.md", "ARCHIVE_BODY_MUST_NOT_BE_COPIED\r\n", tracked=False)
        archive.write_bytes(archive.read_bytes() + b"\xff")
        with mock.patch.object(audit, "segment_source", side_effect=AssertionError("Catalog must not segment text")):
            report = audit.catalog(self.root)
        record = next(source for source in report["sources"] if source["path"].startswith(".slim/"))
        self.assertEqual(record["semantic_role_default"], "historical_archive")
        self.assertEqual(record["provenance"]["tracking"], "ignored_workflow_archive")
        self.assertEqual(record["byte_size"], len(archive.read_bytes()))
        self.assertEqual(record["sha256"], audit.sha256(archive.read_bytes()))
        encoded = audit.json_bytes(report)
        self.assertNotIn(b"BODY_MUST_NOT_BE_COPIED", encoded)

        def check_keys(value: object) -> None:
            if isinstance(value, dict):
                self.assertFalse({"text", "blocks", "claims", "line_count"} & value.keys())
                for child in value.values():
                    check_keys(child)
            elif isinstance(value, list):
                for child in value:
                    check_keys(child)

        check_keys(report)
        self.assertFalse(report["semantic_completeness_assessed"])
        self.assertEqual(audit.json_bytes(audit.catalog(self.root)), encoded)

    def test_catalog_archive_json_metadata_keeps_legacy_inventory_text_only(self) -> None:
        self.put(".gitignore", ".slim/\n")
        text_paths = {".slim/deepwork/session/handoff.md", ".slim/deepwork/session/prompt.txt"}
        for path in text_paths:
            self.put(path, "Original text archive.\n", tracked=False)
        baseline = audit.inventory(self.root)
        for source in baseline["sources"]:
            for block in source["blocks"]:
                block.update(category="judgment", evidence=[{"type": "rationale", "text": "Fixture reviewed."}])
        archive = self.put(
            ".slim/deepwork/session/messages.json",
            '{"text":"JSON_ARCHIVE_BODY_MUST_NOT_BE_COPIED","blocks":[{"prompt":"Original archive"}]}\n',
            tracked=False,
        )
        json_paths = {archive.relative_to(self.root).as_posix(), ".slim/deepwork/session/state.JSON"}
        self.put(".slim/deepwork/session/state.JSON", '{"state":"JSON_ARCHIVE_BODY_MUST_NOT_BE_COPIED"}\n', tracked=False)
        for directory in ("env", ".env", "venv", ".venv", "clonedeps", "worktrees", "build", "vendor", ".runtime"):
            self.put(f".slim/deepwork/{directory}/private.json", "PRUNED_JSON_BODY\n", tracked=False)
        self.put(".slim/other/private.json", "OUTSIDE_ARCHIVE_BODY\n", tracked=False)
        target = self.external("fixture/messages.json", "SYMLINK_JSON_BODY\n")
        (archive.parent / "linked.json").symlink_to(target)
        (archive.parent / "linked-directory").symlink_to(target.parent, target_is_directory=True)

        with mock.patch.object(audit, "segment_source", side_effect=AssertionError("Catalog must not segment text")):
            report = audit.catalog(self.root)
        self.assertEqual({source["path"] for source in report["sources"]}, text_paths | json_paths)
        records = {source["path"]: source for source in report["sources"]}
        for path in json_paths:
            source = records[path]
            data = (self.root / path).read_bytes()
            self.assertEqual(source["byte_size"], len(data))
            self.assertEqual(source["sha256"], audit.sha256(data))
            self.assertEqual(source["semantic_role_default"], "historical_archive")
            self.assertEqual(source["provenance"]["tracking"], "ignored_workflow_archive")
            self.assertEqual(source["delivery_evidence"], "unobserved")
            self.assertNotIn("text", source)
            self.assertNotIn("blocks", source)
        self.assertNotIn(b"JSON_ARCHIVE_BODY_MUST_NOT_BE_COPIED", audit.json_bytes(report))
        self.assertIn("text and JSON", report["discovery_scope"])
        self.assertEqual({source["path"] for source in audit.inventory(self.root)["sources"]}, text_paths)
        self.assertEqual(set(audit.ignored_workflow_archives(self.root)), text_paths)
        self.assertFalse(audit.workflow_archive_candidate(archive.relative_to(self.root).as_posix()))
        self.assertTrue(audit.check_inventory(self.root, baseline)["ok"])

    def test_audit_reports_are_generated_artifacts_and_untracked_hash_exclusions(self) -> None:
        tracked = {
            "reports/instruction-audit/old/AGENTS.md",
            "reports/instruction-audit/old/README.md",
            "reports/instruction-audit/old/metadata.json",
        }
        untracked = {
            "reports/instruction-audit/restart/notes.md",
            "reports/instruction-audit/restart/catalog.previous.json",
            "reports/instruction-audit/restart/attachment.bin",
        }
        for path in tracked | untracked:
            self.put(path, "REPORT_BODY_MUST_NOT_BE_COPIED\n", tracked=path in tracked)
        report = audit.catalog(self.root)
        self.assertEqual({source["path"] for source in report["sources"]}, tracked)
        excluded = {record["path"]: record for record in report["exclusions"]}
        self.assertEqual(set(excluded), untracked)
        for path in untracked:
            self.assertEqual(excluded[path]["reason"], "untracked_outside_hidden_instructions")
        for record in report["sources"] + report["exclusions"]:
            data = (self.root / record["path"]).read_bytes()
            self.assertEqual(record["semantic_role_default"], "generated_artifact")
            self.assertIn("reports/instruction-audit", record["classification_basis"])
            self.assertEqual(record["delivery_evidence"], "unobserved")
            self.assertEqual(record["sha256"], audit.sha256(data))
            self.assertEqual(record["byte_size"], len(data))
        self.assertNotIn(b"REPORT_BODY_MUST_NOT_BE_COPIED", audit.json_bytes(report))

    def test_root_nested_conditional_and_document_role_defaults(self) -> None:
        expected = {
            "AGENTS.md": "bootstrap_auto_candidate",
            "nested/AGENTS.md": "exploration_triggered",
            ".opencode/AGENTS.md": "exploration_triggered",
            "SKILL.md": "conditional",
            ".claude/skills/demo/SKILL.md": "conditional",
            ".cursor/rules/example.mdc": "conditional",
            ".cursorrules": "conditional",
            "README.md": "on_demand",
            "Reference/architecture.md": "on_demand",
            "specs/interface.md": "on_demand",
        }
        for path in expected:
            self.put(path, "Fixture body.\n")
        report = audit.catalog(self.root)
        records = {source["path"]: source for source in report["sources"]}
        self.assertEqual({path: record["semantic_role_default"] for path, record in records.items()}, expected)
        for path in ("AGENTS.md", "nested/AGENTS.md"):
            self.assertIn("loader expectation", records[path]["classification_basis"])
            self.assertIn("not captured transport", records[path]["classification_basis"])
        self.assertIn("configuration", records[".cursor/rules/example.mdc"]["classification_basis"])
        self.assertTrue(all(record["classification_basis"] for record in records.values()))

    def test_inherited_discovery_submodules_and_excluded_document_hashes(self) -> None:
        self.put("AGENTS.md", "Current instructions.\n")
        self.put("Reference/设计.md", "保留文档。\n")
        self.put("LICENSE", "Keep as an unreviewed document.\n")
        self.put(".slim/clonedeps/repos/library/README.md", "Excluded dependency.\n")
        self.put(".gitignore", ".cursor/\n.slim/\n")
        self.put(".cursor/rules/local.mdc", "Ignored local rule.\n", tracked=False)
        self.put(".claude/skills/demo/SKILL.md", "Untracked hidden skill.\n", tracked=False)
        self.put(".slim/deepwork/old/handoff.txt", "Archived source.\n", tracked=False)
        scratch = self.put("scratch.md", "Excluded untracked document.\n", tracked=False)
        self.put("build/README.md", "Excluded build tree.\n")
        child = self.base / "child"
        self.init_repo(child)
        self.put("AGENTS.md", "Child instructions.\n", root=child)
        self.git(child, "commit", "--quiet", "-m", "fixture")
        self.git(self.root, "-c", "protocol.file.allow=always", "submodule", "add", "--quiet", str(child), "Client")

        original = audit.inventory(self.root)
        report = audit.catalog(self.root)
        self.assertEqual(report["repositories"], original["repositories"])
        self.assertEqual(
            [{key: record[key] for key in ("path", "byte_size", "sha256", "provenance")} for record in report["sources"]],
            [{key: record[key] for key in ("path", "byte_size", "sha256", "provenance")} for record in original["sources"]],
        )
        self.assertEqual(
            [{key: value for key, value in record.items() if key not in {"semantic_role_default", "classification_basis", "delivery_evidence"}} for record in report["exclusions"]],
            original["exclusions"],
        )
        records = {record["path"]: record for record in report["sources"]}
        self.assertEqual(records["Client/AGENTS.md"]["semantic_role_default"], "exploration_triggered")
        self.assertEqual(records["Client/AGENTS.md"]["provenance"]["repository"], "Client")
        excluded = {record["path"]: record for record in report["exclusions"]}
        self.assertEqual(excluded["scratch.md"]["reason"], "untracked_outside_hidden_instructions")
        self.assertEqual(excluded["scratch.md"]["sha256"], audit.sha256(scratch.read_bytes()))
        self.assertEqual(excluded["scratch.md"]["byte_size"], len(scratch.read_bytes()))
        self.assertIn("build", excluded)
        self.assertIn(".slim/clonedeps", excluded)
        self.assertTrue(all("text" in source and "blocks" in source for source in original["sources"]))

    def test_discovery_and_filenames_never_invent_delivery_evidence(self) -> None:
        for path in ("AGENTS.md", "nested/AGENTS.md", "actual_sent.md", "tool_read.md", "path_reference.md"):
            self.put(path, "This fixture filename is not transport evidence.\n")
        self.put(".gitignore", ".slim/\n")
        self.put(".slim/deepwork/session/actually-sent.md", "Historical assertion is not captured delivery.\n", tracked=False)
        self.put("excluded-tool-read.md", "Excluded file.\n", tracked=False)
        extra = self.external()
        report = audit.catalog(self.root, extra_sources=(extra,))
        self.assertEqual(report["delivery_evidence_policy"]["allowed_values"], ["actual_sent", "tool_read", "path_reference", "unobserved"])
        for record in report["sources"] + report["exclusions"]:
            if "sha256" in record:
                self.assertEqual(record["delivery_evidence"], "unobserved")

    def test_explicit_external_sources_are_absolute_metadata_records_only(self) -> None:
        paths = (
            self.external(text="GLOBAL_SKILL_SECRET_SENTINEL\n"),
            self.external("global/AGENTS.md", "GLOBAL_AGENTS_SECRET_SENTINEL\n"),
            self.external("global/.cursor/rules/match.mdc", "GLOBAL_RULE_SECRET_SENTINEL\n"),
        )
        unselected = self.external("global/unselected/SKILL.md", "UNSELECTED_SECRET_SENTINEL\n")
        report = audit.catalog(self.root, extra_sources=paths)
        self.assertEqual({record["path"] for record in report["sources"]}, {path.as_posix() for path in paths})
        self.assertNotIn(unselected.as_posix(), audit.json_bytes(report).decode("utf-8"))
        self.assertNotIn(b"SECRET_SENTINEL", audit.json_bytes(report))
        for record in report["sources"]:
            path = Path(record["path"])
            self.assertTrue(path.is_absolute())
            self.assertEqual(record["kind"], "external_source")
            self.assertEqual(record["provenance"]["tracking"], "external_source")
            self.assertEqual(record["provenance"]["discovery"], "explicit_extra_source")
            self.assertEqual(record["sha256"], audit.sha256(path.read_bytes()))
            self.assertEqual(record["byte_size"], len(path.read_bytes()))
            self.assertEqual(record["semantic_role_default"], "conditional")
            self.assertEqual(record["delivery_evidence"], "unobserved")

    def test_duplicate_external_paths_and_hardlinks_fail_closed(self) -> None:
        source = self.external()
        alias = self.base / "global/AGENTS.md"
        alias.hardlink_to(source)
        for paths in ((source, source), (source, source.parent / ".." / "global/SKILL.md"), (source, alias)):
            with self.subTest(paths=paths), self.assertRaisesRegex(audit.AuditError, "distinct files"):
                audit.catalog(self.root, extra_sources=paths)

    def test_external_file_and_directory_symlinks_fail_closed(self) -> None:
        source = self.external()
        alias = self.base / "global/AGENTS.md"
        alias.symlink_to(source)
        directory = self.base / "linked-global"
        directory.symlink_to(source.parent, target_is_directory=True)
        for path in (alias, directory / "SKILL.md"):
            with self.subTest(path=path), self.assertRaisesRegex(audit.AuditError, "must not traverse symlinks"):
                audit.catalog(self.root, extra_sources=(path,))

    def test_missing_directory_and_noninstruction_extras_fail_closed(self) -> None:
        missing = self.base / "missing/AGENTS.md"
        directory = self.base / "directory/SKILL.md"
        directory.mkdir(parents=True)
        config = self.external("global/.config/opencode/config.json", "CONFIG_DUMP_SENTINEL\n")
        for path, message in ((missing, "not a regular file"), (directory, "not a regular file"), (config, "selected instruction")):
            with self.subTest(path=path), self.assertRaisesRegex(audit.AuditError, message):
                audit.catalog(self.root, extra_sources=(path,))

    def test_external_inputs_cannot_duplicate_repository_or_generated_output(self) -> None:
        local = self.put("AGENTS.md", "Repo source.\n")
        with self.assertRaisesRegex(audit.AuditError, "external to the audit root"):
            audit.catalog(self.root, extra_sources=(local,))
        alias = self.base / "global/SKILL.md"
        alias.parent.mkdir()
        alias.hardlink_to(local)
        with self.assertRaisesRegex(audit.AuditError, "duplicates a repository file"):
            audit.catalog(self.root, extra_sources=(alias,))
        output = self.external("delivery/SKILL.md")
        with self.assertRaisesRegex(audit.AuditError, "differ from every generated output"):
            audit.catalog(self.root, omit=(output,), extra_sources=(output,))

    def test_cli_generated_outputs_never_catalog_their_own_content(self) -> None:
        self.put("AGENTS.md", "Repo instruction.\n")
        self.put(".gitignore", "ignored-catalog.md\n.cursor/\n")
        self.put(".cursor/rules/original.mdc", "Original rule.\n", tracked=False)
        cases = (
            ("catalog.md", True),
            ("ignored-catalog.md", False),
            (".cursor/rules/catalog.json", False),
            ("reports/instruction-audit/catalog.json", False),
            ("reports/instruction-audit/catalog.md", True),
        )
        for relative, tracked in cases:
            with self.subTest(output=relative):
                output = self.put(relative, "OUTPUT_CONTENT_MUST_NOT_BE_COUNTED\n", tracked=tracked)
                for run in range(2):
                    invocation = self.cli("catalog", str(self.root), str(output))
                    self.assertEqual(invocation.returncode, 0, invocation.stderr)
                    current = output.read_bytes()
                    report = json.loads(current)
                    self.assertNotIn(relative, {record["path"] for record in report["sources"]})
                    exclusions = [record for record in report["exclusions"] if record["path"] == relative]
                    self.assertEqual(len(exclusions), 1)
                    self.assertEqual(exclusions[0]["reason"], "generated_output")
                    self.assertNotIn("byte_size", exclusions[0])
                    self.assertNotIn("sha256", exclusions[0])
                    if relative.startswith("reports/instruction-audit/"):
                        self.assertEqual(exclusions[0]["semantic_role_default"], "generated_artifact")
                    self.assertNotIn(b"OUTPUT_CONTENT_MUST_NOT_BE_COUNTED", current)
                    if run == 0:
                        first = current
                    else:
                        self.assertEqual(current, first)
                output.unlink()
                if tracked:
                    self.git(self.root, "rm", "--cached", "--", relative)

    def test_cli_extras_repeat_and_invalid_inputs_leave_output_untouched(self) -> None:
        source = self.external()
        rule = self.external("global/rules/example.mdc")
        output = self.base / "catalog.json"
        invocation = self.cli("catalog", str(self.root), str(output), "--extra-source", str(source), "--extra-source", str(rule))
        self.assertEqual(invocation.returncode, 0, invocation.stderr)
        original = output.read_bytes()
        self.assertEqual({record["path"] for record in json.loads(original)["sources"]}, {source.as_posix(), rule.as_posix()})
        for paths in ((source, source), (self.base / "missing/SKILL.md",)):
            arguments = [argument for path in paths for argument in ("--extra-source", str(path))]
            invocation = self.cli("catalog", str(self.root), str(output), *arguments)
            self.assertEqual(invocation.returncode, 2)
            self.assertEqual(json.loads(invocation.stderr)["status"], "error")
            self.assertEqual(output.read_bytes(), original)

    def test_cli_rejects_symlink_output_and_extra_output_overlap(self) -> None:
        source = self.external()
        output = self.base / "catalog.json"
        output.symlink_to(source)
        invocation = self.cli("catalog", str(self.root), str(output))
        self.assertEqual(invocation.returncode, 2)
        self.assertIn("must not traverse symlinks", json.loads(invocation.stderr)["error"])
        original = source.read_bytes()
        invocation = self.cli("catalog", str(self.root), str(source), "--extra-source", str(source))
        self.assertEqual(invocation.returncode, 2)
        self.assertEqual(source.read_bytes(), original)

    def test_cli_rejects_hardlink_output_alias_without_modifying_source(self) -> None:
        source = self.put("AGENTS.md", "Source must survive an output alias.\n")
        output = self.root / "catalog.json"
        output.hardlink_to(source)
        original = source.read_bytes()
        invocation = self.cli("catalog", str(self.root), str(output))
        self.assertEqual(invocation.returncode, 2)
        self.assertIn("hardlink aliases", json.loads(invocation.stderr)["error"])
        self.assertEqual(source.read_bytes(), original)


if __name__ == "__main__":
    unittest.main()
