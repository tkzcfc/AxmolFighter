"""Tool correctness tests; no model calls, network calls, or repository experiments."""

from __future__ import annotations

import copy
import datetime as dt
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "instruction_audit.py"
SPEC = importlib.util.spec_from_file_location("instruction_audit", SCRIPT)
assert SPEC is not None and SPEC.loader is not None
audit = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(audit)


class GitFixture(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory(prefix="instruction-audit-")
        self.addCleanup(self.temporary.cleanup)
        self.base = Path(self.temporary.name)
        self.root = self.base / "root"
        self.init_repo(self.root)

    def git(self, root: Path, *args: str) -> bytes:
        result = subprocess.run(["git", "-C", str(root), *args], stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
        return result.stdout

    def init_repo(self, root: Path) -> None:
        root.mkdir(parents=True)
        self.git(root, "init", "--quiet")
        self.git(root, "config", "user.name", "Audit Test")
        self.git(root, "config", "user.email", "audit-test@example.invalid")

    def put(self, name: str, text: str, *, root: Path | None = None, tracked: bool = True) -> Path:
        repo = root or self.root
        path = repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode("utf-8"))
        if tracked:
            self.git(repo, "add", "--", name)
        return path

    def labeled(self) -> dict:
        manifest = audit.inventory(self.root)
        for source in manifest["sources"]:
            for block in source["blocks"]:
                block["category"] = "judgment"
                block["evidence"] = [{"type": "rationale", "text": "Reviewed fixture guidance."}]
        return manifest


class InventoryTests(GitFixture):
    def test_named_candidates_require_text_extensions_and_markdown_is_general(self) -> None:
        positives = ("AGENTS", "CLAUDE.txt", "SKILL.md", "RULES", "CURSOR.mdc", "rule.markdown", "LICENSE", "history.txt", "README.markdown", "Reference/design.MARKDOWN", ".cursorrules")
        negatives = ("skill.lua", "Skill.box", "rules.rs", "history.cpp", "license.bin", "AGENTS.md.lua", "claude.py", "rules.sh")
        for name in positives:
            with self.subTest(path=name):
                self.assertTrue(audit.instruction_candidate(name))
                self.put(name, "Retained document.\n")
        for name in negatives:
            with self.subTest(path=name):
                self.assertFalse(audit.instruction_candidate(name))
                path = self.put(name, "Runtime asset or executable helper.\n")
                path.write_bytes(b"\xff")
        manifest = audit.inventory(self.root)
        self.assertEqual({source["path"] for source in manifest["sources"]}, set(positives))

    def test_hidden_skill_helpers_are_excluded_for_all_tracking_states(self) -> None:
        self.put(".gitignore", ".opencode/\n")
        expected: set[str] = set()
        for prefix, tracked in ((".claude/skills/tracked", True), (".cursor/skills/local", False), (".opencode/skills/ignored", False)):
            for name in ("SKILL.md", "notes.txt", "resource.yaml", "reference.markdown", "RULES"):
                relative = f"{prefix}/{name}"
                self.put(relative, "Retain instruction or text resource.\n", tracked=tracked)
                expected.add(relative)
            for name in ("helpers/run.py", "skill.lua", "Skill.box", "rules.rs", "history.cpp", "license.bin", "helper.sh", "helper"):
                relative = f"{prefix}/{name}"
                path = self.put(relative, "Executable helper or runtime asset.\n", tracked=tracked)
                path.write_bytes(b"\xff")
                self.assertFalse(audit.hidden_instruction(relative))
        self.assertEqual({source["path"] for source in audit.inventory(self.root)["sources"]}, expected)

    def test_first_party_submodules_vendor_exclusions_and_hidden_untracked(self) -> None:
        self.put("AGENTS.md", "Root guidance.\n")
        self.put("README.md", "Architecture for human review.\n")
        self.put("Reference/设计.md", "保留参考文档。\n")
        self.put("specs/contract.mdc", "Keep this specification.\n")
        self.put("RULES", "Named rules.\n")
        self.put("CLAUDE.txt", "Named instructions.\n")
        for name in ("LICENSE.md", "LICENSE", "CHANGELOG.md", "docs/third_party_notices.md", "docs/vendor.md", "Reference/vendor-guidance.md"):
            self.put(name, "Retain for evidence-backed review.\n")
        for name in ("heiyue/AGENTS.md", ".slim/clonedeps/repos/library/README.md", "src/3rd/AGENTS.md", "nested/third_party/README.md", "pkg/vendor/README.md", "node_modules/AGENTS.md", "build/README.md"):
            self.put(name, "Excluded source.\n")
        self.put(".gitignore", "ignored/\n")
        self.put("ignored/.claude/skills/demo/SKILL.md", "Ignored.\n", tracked=False)
        self.put(".claude/skills/demo/SKILL.md", "Untracked skill.\n", tracked=False)
        self.put(".cursor/rules/local.mdc", "Untracked rule.\n", tracked=False)
        self.put(".cursor/rules/extra.txt", "Retain text rule.\n", tracked=False)
        self.put(".cursorrules", "Legacy named rule.\n", tracked=False)
        self.put("scratch.md", "Untracked ordinary document.\n", tracked=False)
        self.put(".unrelated/notes.md", "Untracked unrelated document.\n", tracked=False)

        child = self.base / "child"
        grandchild = self.base / "grandchild"
        self.init_repo(child)
        self.init_repo(grandchild)
        self.put("AGENTS.md", "Nested first-party module.\n", root=grandchild)
        self.git(grandchild, "commit", "--quiet", "-m", "fixture")
        self.put("SKILL.md", "First-party module.\n", root=child)
        self.git(child, "-c", "protocol.file.allow=always", "submodule", "add", "--quiet", str(grandchild), "nested")
        self.git(child, "commit", "--quiet", "-m", "fixture")
        self.git(self.root, "-c", "protocol.file.allow=always", "submodule", "add", "--quiet", str(child), "Client")
        self.git(self.root, "-c", "protocol.file.allow=always", "submodule", "update", "--init", "--recursive")
        self.git(self.root, "-c", "protocol.file.allow=always", "submodule", "add", "--quiet", str(child), "third_party/library")
        self.put(".claude/rules/local.md", "Child local rule.\n", root=self.root / "Client", tracked=False)

        manifest = audit.inventory(self.root)
        paths = {source["path"] for source in manifest["sources"]}
        self.assertEqual(paths, {"AGENTS.md", "README.md", "Reference/设计.md", "specs/contract.mdc", "RULES", "CLAUDE.txt", "LICENSE.md", "LICENSE", "CHANGELOG.md", "docs/third_party_notices.md", "docs/vendor.md", "Reference/vendor-guidance.md", ".claude/skills/demo/SKILL.md", ".cursor/rules/local.mdc", ".cursor/rules/extra.txt", ".cursorrules", "Client/SKILL.md", "Client/nested/AGENTS.md", "Client/.claude/rules/local.md"})
        self.assertEqual([repo["path"] for repo in manifest["repositories"]], [".", "Client", "Client/nested"])
        excluded = {entry["path"]: entry for entry in manifest["exclusions"]}
        for name in ("heiyue", ".slim/clonedeps", "src/3rd", "nested/third_party", "pkg/vendor", "node_modules", "build", "third_party", "ignored", "scratch.md"):
            self.assertIn(name, excluded)
        self.assertEqual(excluded["ignored"]["provenance"]["tracking"], "ignored")
        self.assertNotIn("LICENSE.md", excluded)
        for source in manifest["sources"]:
            self.assertTrue(all(block["category"] == "unclassified" for block in source["blocks"]))
        module_source = next(source for source in manifest["sources"] if source["path"] == "Client/SKILL.md")
        self.assertEqual(module_source["provenance"]["repository"], "Client")
        self.assertEqual(module_source["provenance"]["git_mode"], "100644")

    def test_utf8_byte_size_segmentation_and_deterministic_json(self) -> None:
        text = "# 规则\r\n\r\n保留每句话。\r\n- 第一项\r\n- 第二项\r\n\r\n| 名称 | 值 |\r\n| --- | --- |\r\n| 字段 | 一 |\r\n```python\r\n# 围栏内也保留\r\n\r\nprint('好')\r\n```\r\n末行"
        self.put("AGENTS.md", text)
        first = audit.inventory(self.root)
        second = audit.inventory(self.root)
        self.assertEqual(audit.json_bytes(first), audit.json_bytes(second))
        self.assertIn("规则".encode("utf-8"), audit.json_bytes(first))
        source = first["sources"][0]
        self.assertEqual(source["text"], text)
        self.assertEqual(source["byte_size"], len(text.encode("utf-8")))
        self.assertGreater(source["byte_size"], len(text))
        self.assertEqual(source["sha256"], audit.sha256(text.encode("utf-8")))
        self.assertEqual([(block["start_line"], block["end_line"]) for block in source["blocks"]], [(1, 1), (3, 5), (7, 9), (10, 14), (15, 15)])
        for block in source["blocks"]:
            self.assertEqual(block["category"], "unclassified")
            self.assertEqual(block["sha256"], audit.sha256(block["text"].encode("utf-8")))

    def test_unclosed_fence_retains_blank_lines_and_all_text(self) -> None:
        text = "Intro\n~~~text\n\nretained\n"
        blocks = audit.segment_source("AGENTS.md", text)
        self.assertEqual([(block["start_line"], block["end_line"]) for block in blocks], [(1, 1), (2, 4)])
        self.assertEqual("".join(block["text"] for block in blocks), text)

    def test_uninitialized_submodule_fails_instead_of_silently_omitting(self) -> None:
        child = self.base / "child"
        self.init_repo(child)
        self.put("AGENTS.md", "Child.\n", root=child)
        self.git(child, "commit", "--quiet", "-m", "fixture")
        self.git(self.root, "-c", "protocol.file.allow=always", "submodule", "add", "--quiet", str(child), "Client")
        self.git(self.root, "submodule", "deinit", "--force", "Client")
        with self.assertRaises(audit.AuditError):
            audit.inventory(self.root)

    def test_non_utf8_instruction_fails_explicitly(self) -> None:
        path = self.put("AGENTS.md", "Original.\n")
        path.write_bytes(b"\xff")
        with self.assertRaisesRegex(audit.AuditError, "not valid UTF-8"):
            audit.inventory(self.root)

    def test_ignored_known_instruction_locations_are_inventoried_and_pruned(self) -> None:
        self.put(".gitignore", "AGENTS.md\n.cursor/\n.opencode/\n.claude/\nheiyue/\nvendor/\nbuild/\n.slim/\n")
        expected = {"AGENTS.md", ".cursor/rules/local.mdc", ".cursor/rules/text.txt", ".opencode/skills/demo/SKILL.md", ".opencode/AGENTS.md", ".claude/CLAUDE.md"}
        for name in expected:
            self.put(name, "Ignored but locally loaded instructions.\n", tracked=False)
        for name in ("heiyue/.cursor/rules/SKILL.md", "vendor/.opencode/skills/demo/SKILL.md", "build/.claude/skills/demo/SKILL.md", ".slim/clonedeps/.cursor/rules/local.md", ".opencode/skills/demo/vendor/SKILL.md", ".cursor/rules/build/README.md", ".opencode/cache/log.md"):
            path = self.put(name, "Never read excluded text.\n", tracked=False)
            path.write_bytes(b"\xff")
        manifest = audit.inventory(self.root)
        self.assertEqual({source["path"] for source in manifest["sources"]}, expected)
        for source in manifest["sources"]:
            self.assertEqual(source["provenance"]["tracking"], "ignored")
            self.assertEqual(source["blocks"][0]["category"], "unclassified")
        excluded = {record["path"]: record for record in manifest["exclusions"]}
        self.assertNotIn("AGENTS.md", excluded)
        self.assertEqual(excluded[".cursor"]["included_instruction_sources"], [".cursor/rules/local.mdc", ".cursor/rules/text.txt"])
        self.assertIn(".opencode/skills/demo/SKILL.md", excluded[".opencode"]["included_instruction_sources"])
        self.assertIn("manual semantic review required", manifest["segmentation"])
        self.assertEqual(audit.json_bytes(manifest), audit.json_bytes(audit.inventory(self.root)))
        self.assertTrue(audit.check_inventory(self.root, self.labeled())["ok"])

    def test_ignored_instruction_byte_tamper_is_detected(self) -> None:
        self.put(".gitignore", ".cursor/\n")
        path = self.put(".cursor/rules/local.mdc", "First rule.\n", tracked=False)
        manifest = self.labeled()
        path.write_bytes(b"Worst rule.\n")
        report = audit.check_inventory(self.root, manifest)
        self.assertFalse(report["ok"])
        self.assertIn("Source sha256 mismatch or missing: .cursor/rules/local.mdc", report["errors"])


    def test_root_ignored_workflow_text_preserves_original_bytes_and_mode(self) -> None:
        self.put(".gitignore", ".slim/\n")
        self.put("AGENTS.md", "Current root instruction.\n")
        expected = {f".slim/deepwork/old/{name}" for name in ("HANDOFF.md", "NEXT_SESSION_PROMPT.txt", "runner-audit.mdc", "notes.markdown", "notes.text")}
        for name in expected:
            self.put(name, "Archived data.\r\n原文\n", tracked=False)
        executable = self.root / ".slim/deepwork/old/runner-audit.mdc"
        executable.chmod(0o755)
        for name in (".slim/deepwork/old/input.json", ".slim/deepwork/old/input.zip", ".slim/deepwork/env/private.md", ".slim/deepwork/.env/private.txt", ".slim/deepwork/clonedeps/private.md", ".slim/deepwork/worktrees/private.md", ".slim/deepwork/build/private.md", ".slim/other/notes.md", ".slim/clonedeps/notes.md"):
            path = self.put(name, "Never read.\n", tracked=False)
            path.write_bytes(b"\xff")
        manifest = audit.inventory(self.root)
        self.assertEqual(expected | {"AGENTS.md"}, {source["path"] for source in manifest["sources"]})
        for source in manifest["sources"]:
            if source["path"] not in expected:
                continue
            self.assertEqual((self.root / source["path"]).read_bytes(), source["text"].encode("utf-8"))
            self.assertEqual("ignored_workflow_archive", source["provenance"]["tracking"])
            self.assertEqual(".", source["provenance"]["repository"])
            self.assertEqual("100755" if source["path"] == executable.relative_to(self.root).as_posix() else "100644", source["provenance"]["git_mode"])
        self.assertTrue(audit.check_inventory(self.root, self.labeled())["ok"])
        labeled = self.labeled()
        executable.write_bytes(b"Replaced archive bytes.\n")
        self.assertIn(f"Source sha256 mismatch or missing: {executable.relative_to(self.root).as_posix()}", audit.check_inventory(self.root, labeled)["errors"])

    def test_workflow_archive_does_not_admit_unignored_files_or_symlink_escapes(self) -> None:
        self.put(".gitignore", ".slim/deepwork/ignored/\n")
        self.put(".slim/deepwork/unignored/notes.text", "Unignored text.\n", tracked=False)
        outside = self.base / "outside"
        outside.mkdir()
        (outside / "notes.md").write_bytes(b"\xff")
        archive = self.root / ".slim/deepwork/ignored"
        archive.mkdir()
        (archive / "file.md").symlink_to(outside / "notes.md")
        (archive / "escape").symlink_to(outside, target_is_directory=True)
        self.assertEqual([], audit.inventory(self.root)["sources"])
        (self.root / ".slim/deepwork").rename(self.root / ".slim/retained")
        (self.root / ".slim/deepwork").symlink_to(outside, target_is_directory=True)
        with self.assertRaisesRegex(audit.AuditError, "must not traverse symlinks"):
            audit.inventory(self.root)


class CoverageTests(GitFixture):
    def setUp(self) -> None:
        super().setUp()
        self.put("AGENTS.md", "First rule.\n\nSecond rule.\n")

    def test_unclassified_default_and_complete_reviewed_coverage(self) -> None:
        report = audit.check_inventory(self.root, audit.inventory(self.root))
        self.assertFalse(report["ok"])
        self.assertTrue(any("unclassified" in error for error in report["errors"]))
        self.assertTrue(audit.check_inventory(self.root, self.labeled())["ok"])

    def test_uncovered_and_overlapping_claims(self) -> None:
        manifest = self.labeled()
        manifest["sources"][0]["blocks"].pop()
        report = audit.check_inventory(self.root, manifest)
        self.assertFalse(report["ok"])
        self.assertIn("Uncovered claim coverage: AGENTS.md: lines 3", report["errors"])
        manifest = self.labeled()
        manifest["sources"][0]["blocks"].append(copy.deepcopy(manifest["sources"][0]["blocks"][0]))
        report = audit.check_inventory(self.root, manifest)
        self.assertTrue(any("Overlapping claim coverage" in error for error in report["errors"]))

    def test_claim_override_for_statement_level_reconciliation(self) -> None:
        manifest = self.labeled()
        source = manifest["sources"][0]
        text = source["text"]
        source["claims"] = [{"start_line": 1, "end_line": 3, "sha256": audit.sha256(text.encode("utf-8")), "category": "human", "evidence": [{"type": "rationale", "text": "Human guidance retained for review."}]}]
        self.assertTrue(audit.check_inventory(self.root, manifest)["ok"])

    def test_missing_unexpected_sources_and_byte_tamper(self) -> None:
        manifest = self.labeled()
        original = (self.root / "AGENTS.md").read_bytes()
        (self.root / "AGENTS.md").write_bytes(original.replace(b"First", b"Worst"))
        report = audit.check_inventory(self.root, manifest)
        self.assertTrue(any("Source sha256 mismatch" in error for error in report["errors"]))
        self.put("new.md", "New source.\n")
        self.git(self.root, "rm", "--force", "AGENTS.md")
        report = audit.check_inventory(self.root, manifest)
        self.assertIn("Missing source/hash in manifest: new.md", report["errors"])
        self.assertIn("Unexpected source/hash in manifest: AGENTS.md", report["errors"])

    def test_missing_tracked_source_fails_with_explicit_hash_error(self) -> None:
        manifest = self.labeled()
        (self.root / "AGENTS.md").unlink()
        report = audit.check_inventory(self.root, manifest)
        self.assertFalse(report["ok"])
        self.assertTrue(any("Cannot verify source hashes" in error and "AGENTS.md" in error for error in report["errors"]))

    def test_claim_hash_text_category_and_unsupported_evidence(self) -> None:
        mutations = [
            ("category", "guessed", "Unsupported or unclassified"),
            ("evidence", [{"type": "guess", "text": "Looks likely"}], "unsupported evidence type"),
            ("evidence", [], "nonempty list"),
            ("sha256", "0" * 64, "Claim hash mismatch"),
            ("text", "fabricated", "Claim text mismatch"),
            ("start_line", True, "Invalid claim line range"),
        ]
        for field, value, message in mutations:
            with self.subTest(field=field, value=value):
                manifest = self.labeled()
                manifest["sources"][0]["blocks"][0][field] = value
                report = audit.check_inventory(self.root, manifest)
                self.assertFalse(report["ok"])
                self.assertTrue(any(message in error for error in report["errors"]), report)

    def test_supported_categories_evidence_and_evidence_tamper(self) -> None:
        script = self.put("check.py", "print('checked')\n")
        manifest = self.labeled()
        blocks = manifest["sources"][0]["blocks"]
        blocks[0]["category"] = "duplicate"
        blocks[0]["evidence"] = [{"type": "source", "path": "AGENTS.md", "start_line": 3, "end_line": 3, "sha256": blocks[1]["sha256"]}]
        blocks[1]["category"] = "mechanizable"
        blocks[1]["evidence"] = [{"type": "file", "path": "check.py", "sha256": audit.sha256(script.read_bytes())}]
        self.assertTrue(audit.check_inventory(self.root, manifest)["ok"])
        script.write_bytes(b"print('tampered')\n")
        report = audit.check_inventory(self.root, manifest)
        self.assertTrue(any("file evidence hash mismatch" in error for error in report["errors"]))
        blocks[1]["evidence"] = [{"type": "command", "command": "python3 check.py"}]
        report = audit.check_inventory(self.root, manifest)
        self.assertFalse(report["ok"])
        self.assertTrue(any("mechanizable requires evidence type: file" in error for error in report["errors"]))
        blocks[1]["evidence"].append({"type": "file", "path": "check.py", "sha256": audit.sha256(script.read_bytes())})
        self.assertTrue(audit.check_inventory(self.root, manifest)["ok"])
        blocks[0]["evidence"][0].update(start_line=1, end_line=1, sha256=blocks[0]["sha256"])
        report = audit.check_inventory(self.root, manifest)
        self.assertTrue(any("overlaps its own claim" in error for error in report["errors"]))
        for category in ("human", "legal", "judgment"):
            blocks[0]["category"] = category
            blocks[0]["evidence"] = [{"type": "rationale", "text": "Reviewed exclusion or judgment."}]
            self.assertTrue(audit.check_inventory(self.root, manifest)["ok"])

    def test_legal_filename_remains_a_reviewed_source_and_tamper_is_detected(self) -> None:
        path = self.put("LICENSE.md", "License source.\n")
        manifest = self.labeled()
        self.assertIn("LICENSE.md", {source["path"] for source in manifest["sources"]})
        path.write_bytes(b"Different license source.\n")
        report = audit.check_inventory(self.root, manifest)
        self.assertIn("Source sha256 mismatch or missing: LICENSE.md", report["errors"])

    def test_exclusion_file_hash_tamper_is_detected(self) -> None:
        path = self.put("scratch.md", "Not tracked outside hidden instructions.\n", tracked=False)
        manifest = self.labeled()
        path.write_bytes(b"Changed excluded file.\n")
        report = audit.check_inventory(self.root, manifest)
        self.assertIn("Exclusion records/hash/provenance mismatch", report["errors"])

    def test_duplicate_and_mechanizable_cannot_be_supported_by_guesses(self) -> None:
        for category in ("duplicate", "mechanizable"):
            with self.subTest(category=category):
                manifest = self.labeled()
                manifest["sources"][0]["blocks"][0].update(category=category, evidence=[{"type": "rationale", "text": "Might be redundant or enforceable."}])
                report = audit.check_inventory(self.root, manifest)
                self.assertFalse(report["ok"])
                self.assertTrue(any(f"{category} requires evidence type" in error for error in report["errors"]))

    def test_duplicate_code_and_types_accept_whole_file_hash_evidence(self) -> None:
        fixtures = {
            "src/Types.h": "using RoleId = unsigned;\nstruct State { RoleId role; };\n",
            "src/Rule.cpp": "bool valid(int value) {\n    return value >= 0;\n}\n",
            "src/types.rs": "pub struct RoleId(pub u32);\npub struct State { pub role: RoleId }\n",
            "CMakeLists.txt": "set(CMAKE_CXX_STANDARD 20)\nset(CMAKE_CXX_STANDARD_REQUIRED ON)\n",
        }
        for name, text in fixtures.items():
            self.put(name, text)
        for name in fixtures:
            for ranged in (False, True):
                with self.subTest(path=name, ranged=ranged):
                    manifest = self.labeled()
                    evidence = {"type": "file", "path": name, "sha256": audit.sha256((self.root / name).read_bytes())}
                    if ranged:
                        evidence.update(start_line=1, end_line=1)
                    manifest["sources"][0]["blocks"][0].update(category="duplicate", evidence=[evidence])
                    report = audit.check_inventory(self.root, manifest)
                    self.assertTrue(report["ok"], report)

    def test_duplicate_file_evidence_rejects_own_source_and_aliases(self) -> None:
        (self.root / "alias.cpp").symlink_to("AGENTS.md")
        (self.root / "hardlink.h").hardlink_to(self.root / "AGENTS.md")
        for name in ("AGENTS.md", "alias.cpp", "hardlink.h"):
            for mode in ("current", "baseline"):
                with self.subTest(path=name, mode=mode):
                    manifest = self.labeled()
                    manifest["sources"][0]["blocks"][0].update(category="duplicate", evidence=[{"type": "file", "path": name, "sha256": audit.sha256((self.root / name).read_bytes())}])
                    report = audit.check_inventory(self.root, manifest, mode=mode)
                    self.assertFalse(report["ok"])
                    self.assertTrue(any("duplicate file evidence points to its own source" in error for error in report["errors"]), report)

    def test_optional_file_evidence_ranges_are_validated(self) -> None:
        path = self.put("types.h", "using Id = unsigned;\nusing Count = unsigned;\n")
        invalid_ranges = ({"start_line": 1}, {"end_line": 1}, {"start_line": 0, "end_line": 1}, {"start_line": 1, "end_line": 3}, {"start_line": 2, "end_line": 1}, {"start_line": True, "end_line": 1}, {"start_line": 1.0, "end_line": 1})
        for line_range in invalid_ranges:
            with self.subTest(line_range=line_range):
                manifest = self.labeled()
                manifest["sources"][0]["blocks"][0].update(category="duplicate", evidence=[{"type": "file", "path": "types.h", "sha256": audit.sha256(path.read_bytes()), **line_range}])
                report = audit.check_inventory(self.root, manifest)
                self.assertFalse(report["ok"])
                self.assertTrue(any("invalid file evidence line range" in error for error in report["errors"]), report)

    def test_file_evidence_hash_covers_bytes_outside_referenced_lines(self) -> None:
        path = self.put("types.h", "using Id = unsigned;\nusing Count = unsigned;\n")
        manifest = self.labeled()
        manifest["sources"][0]["blocks"][0].update(category="duplicate", evidence=[{"type": "file", "path": "types.h", "start_line": 1, "end_line": 1, "sha256": audit.sha256(path.read_bytes())}])
        self.assertTrue(audit.check_inventory(self.root, manifest)["ok"])
        path.write_bytes(b"using Id = unsigned;\nusing Count = int;\n")
        report = audit.check_inventory(self.root, manifest)
        self.assertFalse(report["ok"])
        self.assertTrue(any("file evidence hash mismatch" in error for error in report["errors"]))


class BaselineTests(GitFixture):
    def setUp(self) -> None:
        super().setUp()
        self.put("AGENTS.md", "Retain the reviewed rule.\n")
        self.put("Reference/original.md", "Original statement.\n")
        self.git(self.root, "commit", "--quiet", "-m", "baseline fixture")

    def test_deleted_historical_sources_validate_only_as_baseline_and_report_drift(self) -> None:
        manifest = self.labeled()
        self.git(self.root, "rm", "Reference/original.md")
        self.put("specs/replacement.md", "Replacement statement.\n")
        self.put("AGENTS.md", "Modified rule.\n")
        baseline = audit.check_inventory(self.root, manifest, mode="baseline")
        self.assertTrue(baseline["ok"], baseline)
        self.assertEqual(baseline["validation_scope"], "stored_source_text_and_claims")
        self.assertFalse(baseline["current_tree_matches_manifest"])
        self.assertEqual(baseline["current_tree"]["removed_sources"], ["Reference/original.md"])
        self.assertEqual(baseline["current_tree"]["added_sources"], ["specs/replacement.md"])
        self.assertEqual(baseline["current_tree"]["modified_sources"], ["AGENTS.md"])
        self.assertTrue(baseline["current_tree"]["errors"])
        for kwargs in ({}, {"mode": "current"}):
            current = audit.check_inventory(self.root, manifest, **kwargs)
            self.assertFalse(current["ok"])
            self.assertEqual(current["mode"], "current")

    def test_unstaged_deletion_is_visible_in_baseline(self) -> None:
        manifest = self.labeled()
        (self.root / "Reference/original.md").unlink()
        baseline = audit.check_inventory(self.root, manifest, mode="baseline")
        self.assertTrue(baseline["ok"], baseline)
        self.assertFalse(baseline["current_tree_matches_manifest"])
        self.assertEqual(baseline["current_tree"]["removed_sources"], ["Reference/original.md"])
        self.assertEqual(baseline["current_tree"]["unavailable_sources"], ["Reference/original.md"])
        self.assertFalse(audit.check_inventory(self.root, manifest, mode="current")["ok"])

    def test_baseline_uses_stored_duplicate_evidence_after_removal(self) -> None:
        manifest = self.labeled()
        sources = {source["path"]: source for source in manifest["sources"]}
        target = sources["Reference/original.md"]["blocks"][0]
        sources["AGENTS.md"]["blocks"][0].update(category="duplicate", evidence=[{"type": "source", "path": "Reference/original.md", "start_line": 1, "end_line": 1, "sha256": target["sha256"]}])
        self.git(self.root, "rm", "Reference/original.md")
        self.assertTrue(audit.check_inventory(self.root, manifest, mode="baseline")["ok"])
        self.assertFalse(audit.check_inventory(self.root, manifest, mode="current")["ok"])

    def test_baseline_never_bypasses_stored_hash_or_claim_coverage(self) -> None:
        manifest = self.labeled()
        self.git(self.root, "rm", "Reference/original.md")
        for field, value, expected in (("sha256", "0" * 64, "Stored source sha256 mismatch"), ("blocks", [], "Uncovered claim coverage"), ("text", "Changed stored text.\n", "Stored source sha256 mismatch")):
            with self.subTest(field=field):
                tampered = copy.deepcopy(manifest)
                target = next(source for source in tampered["sources"] if source["path"] == "Reference/original.md")
                target[field] = value
                report = audit.check_inventory(self.root, tampered, mode="baseline")
                self.assertFalse(report["ok"])
                self.assertTrue(any(expected in error for error in report["errors"]), report)

    def test_baseline_rejects_unproven_semantic_file_exclusions(self) -> None:
        manifest = self.labeled()
        manifest["exclusions"].append({"path": "Reference/original.md", "reason": "legal_or_changelog_document"})
        report = audit.check_inventory(self.root, manifest, mode="baseline")
        self.assertFalse(report["ok"])
        self.assertTrue(any("filenames do not prove" in error for error in report["errors"]))


def run(total: int, stress: int = 0) -> dict:
    return {"automated_score": min(total, 7), "judge_score": max(total - 7, 0), "stress_failures": stress}


def results(c: list[dict], b: list[dict], a: list[dict]) -> dict:
    return {"schema_version": 1, "configurations": {"C": {"runs": c}, "B": {"runs": b}, "A": {"runs": a}}}


class DecisionTests(unittest.TestCase):
    def test_exact_plus_two_boundary_and_comparison_against_chosen(self) -> None:
        report = audit.decide_results(results([run(4)] * 3, [run(6)] * 3, [run(7)] * 3))
        self.assertEqual(report["status"], "resolved")
        self.assertEqual(report["chosen"], "B")
        self.assertTrue(report["comparisons"][0]["accepted"])
        self.assertFalse(report["comparisons"][1]["accepted"])
        report = audit.decide_results(results([run(4)] * 3, [run(6)] * 3, [run(8)] * 3))
        self.assertEqual(report["chosen"], "A")

    def test_ties_and_insufficient_improvement_keep_smallest(self) -> None:
        for scores in ((5, 5, 5), (5, 6, 6)):
            with self.subTest(scores=scores):
                report = audit.decide_results(results(*[[run(total)] * 3 for total in scores]))
                self.assertEqual(report["chosen"], "C")

    def test_stress_nondegradation_and_sum_not_median(self) -> None:
        report = audit.decide_results(results([run(4, 1)] * 3, [run(6, 0), run(6, 0), run(6, 4)], [run(8, 1)] * 3))
        self.assertFalse(report["comparisons"][0]["stress_pass"])
        self.assertEqual(report["comparisons"][1]["chosen_before"], "C")
        self.assertEqual(report["chosen"], "A")
        report = audit.decide_results(results([run(2, 2)] * 3, [run(4, 0)] * 3, [run(6, 1)] * 3))
        self.assertEqual(report["chosen"], "B")

    def test_median_of_three_combined_scores_not_mean(self) -> None:
        report = audit.decide_results(results([run(1), run(4), run(10)], [run(6), run(0), run(6)], [run(7)] * 3))
        self.assertEqual(report["configurations"]["C"]["median"], 4)
        self.assertEqual(report["configurations"]["B"]["median"], 6)
        self.assertEqual(report["chosen"], "B")

    def test_missing_extra_and_invalid_runs_are_unresolved_without_medians(self) -> None:
        invalid_runs = [
            [], [run(4)], [run(4)] * 2, [run(4)] * 4,
            [run(4), run(4), {"automated_score": 4, "stress_failures": 0}],
            [run(4), run(4), {**run(4), "automated_score": 8}],
            [run(4), run(4), {**run(4), "judge_score": 4}],
            [run(4), run(4), {**run(4), "automated_score": -1}],
            [run(4), run(4), {**run(4), "judge_score": 1.0}],
            [run(4), run(4), {**run(4), "automated_score": True}],
            [run(4), run(4), {**run(4), "stress_failures": -1}],
            [run(4), run(4), {**run(4), "stress_failures": False}],
            [run(4), run(4), {**run(4), "valid": False}],
            [run(4), run(4), {**run(4), "status": "partial"}],
            [run(4), run(4), {**run(4), "error": "incomplete"}],
            [run(4), run(4), None],
        ]
        for runs in invalid_runs:
            with self.subTest(runs=runs):
                report = audit.decide_results(results([run(4)] * 3, runs, [run(8)] * 3))
                self.assertEqual(report["status"], "unresolved")
                self.assertEqual(report["chosen"], "A")
                self.assertIsNone(report["configurations"]["B"]["median"])
                self.assertIsNone(report["configurations"]["B"]["stress_failures_total"])
                self.assertEqual(report["comparisons"], [])
        missing = results([run(4)] * 3, [run(6)] * 3, [run(8)] * 3)
        del missing["configurations"]["A"]
        self.assertEqual(audit.decide_results(missing)["status"], "unresolved")

    def test_direct_run_lists_and_schema_validation(self) -> None:
        data = {"schema_version": 1, "configurations": {name: [run(5)] * 3 for name in audit.LADDER}}
        self.assertEqual(audit.decide_results(data)["chosen"], "C")
        for value in (None, [], {"schema_version": True}, {"schema_version": 2}, {"schema_version": 1, "configurations": []}):
            self.assertEqual(audit.decide_results(value)["status"], "unresolved")

    def test_every_configuration_requires_exactly_three_valid_repetitions(self) -> None:
        for name in audit.LADDER:
            for runs in (None, [], [run(5)] * 2, [run(5)] * 4, [run(5), run(5), {**run(5), "valid": False}]):
                with self.subTest(configuration=name, runs=runs):
                    data = results([run(5)] * 3, [run(5)] * 3, [run(5)] * 3)
                    if runs is None:
                        del data["configurations"][name]
                    else:
                        data["configurations"][name] = {"runs": runs}
                    report = audit.decide_results(data)
                    self.assertEqual(report["required_runs"], 3)
                    self.assertEqual(report["status"], "unresolved")
                    self.assertEqual(report["chosen"], "A")
                    self.assertEqual(report["comparisons"], [])
                    self.assertIsNone(report["configurations"][name]["median"])


class SealAndCliTests(GitFixture):
    def cli(self, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, str(SCRIPT), *args], stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    def test_seal_bytes_utc_and_tamper(self) -> None:
        path = self.put("AGENTS.md", "原始字节。\r\n")
        now = dt.datetime(2026, 12, 10, 12, tzinfo=dt.timezone(dt.timedelta(hours=8)))
        sealed = audit.seal_files([path], timestamp=now)
        self.assertEqual(sealed["created_at_utc"], "2026-12-10T04:00:00.000000Z")
        self.assertFalse(sealed["external_timestamp"])
        self.assertEqual(sealed["timestamp_authority"], "local_clock")
        self.assertEqual(sealed["files"][0]["byte_size"], len(path.read_bytes()))
        original_hash = sealed["files"][0]["sha256"]
        path.write_bytes(path.read_bytes() + b" ")
        self.assertNotEqual(audit.seal_files([path], timestamp=now)["files"][0]["sha256"], original_hash)

    def test_cli_all_subcommands_and_unresolved_exit_status(self) -> None:
        self.put("AGENTS.md", "指导。\n")
        manifest_path = self.base / "inventory.json"
        invocation = self.cli("inventory", str(self.root), str(manifest_path))
        self.assertEqual(invocation.returncode, 0, invocation.stderr)
        first = manifest_path.read_bytes()
        self.assertEqual(self.cli("inventory", str(self.root), str(manifest_path)).returncode, 0)
        self.assertEqual(manifest_path.read_bytes(), first)
        check = self.cli("check-inventory", str(self.root), str(manifest_path))
        self.assertEqual(check.returncode, 1)
        self.assertFalse(json.loads(check.stdout)["ok"])
        audit.write_json(manifest_path, self.labeled())
        self.assertEqual(self.cli("check-inventory", str(self.root), str(manifest_path)).returncode, 0)

        result_path, output = self.base / "results.json", self.base / "decision.json"
        audit.write_json(result_path, results([run(4)] * 3, [run(6)] * 3, [run(8)] * 3))
        self.assertEqual(self.cli("decide", str(result_path), str(output)).returncode, 0)
        self.assertEqual(audit.load_json(output)["chosen"], "A")
        result_path.write_bytes(b"{invalid JSON}")
        self.assertEqual(self.cli("decide", str(result_path), str(output)).returncode, 1)
        self.assertEqual(audit.load_json(output)["status"], "unresolved")
        sealed_path = self.base / "registration.json"
        self.assertEqual(self.cli("seal", str(manifest_path), str(output), str(sealed_path)).returncode, 0)
        self.assertEqual(len(audit.load_json(sealed_path)["files"]), 2)
        self.assertEqual(self.cli("seal", str(manifest_path), str(manifest_path)).returncode, 2)

    def test_in_repo_output_does_not_self_inventory_or_change_bytes(self) -> None:
        self.put("AGENTS.md", "Guidance.\n")
        output = self.root / "inventory.json"
        self.assertEqual(self.cli("inventory", str(self.root), str(output)).returncode, 0)
        first = output.read_bytes()
        self.assertEqual(self.cli("inventory", str(self.root), str(output)).returncode, 0)
        self.assertEqual(output.read_bytes(), first)
        manifest = audit.load_json(output)
        for block in manifest["sources"][0]["blocks"]:
            block.update(category="judgment", evidence=[{"type": "rationale", "text": "Reviewed."}])
        audit.write_json(output, manifest)
        self.assertEqual(self.cli("check-inventory", str(self.root), str(output)).returncode, 0)

    def test_cli_baseline_and_current_flags_have_distinct_scope(self) -> None:
        self.put("AGENTS.md", "Archived guidance.\n")
        self.git(self.root, "commit", "--quiet", "-m", "baseline fixture")
        path = self.base / "baseline.json"
        audit.write_json(path, self.labeled())
        self.git(self.root, "rm", "AGENTS.md")
        baseline = self.cli("check-inventory", str(self.root), str(path), "--baseline")
        self.assertEqual(baseline.returncode, 0, baseline.stderr)
        report = json.loads(baseline.stdout)
        self.assertEqual(report["mode"], "baseline")
        self.assertFalse(report["current_tree_matches_manifest"])
        self.assertEqual(report["current_tree"]["removed_sources"], ["AGENTS.md"])
        current = self.cli("check-inventory", str(self.root), str(path), "--current")
        self.assertEqual(current.returncode, 1)
        self.assertFalse(json.loads(current.stdout)["ok"])
        both = self.cli("check-inventory", str(self.root), str(path), "--baseline", "--current")
        self.assertEqual(both.returncode, 2)

    def test_json_duplicate_keys_and_nonfinite_numbers_rejected(self) -> None:
        path = self.base / "bad.json"
        for value in ('{"schema_version":1,"schema_version":2}', '{"score":NaN}', '{"score":Infinity}'):
            path.write_bytes(value.encode("utf-8"))
            with self.assertRaises(audit.AuditError):
                audit.load_json(path)


if __name__ == "__main__":
    unittest.main()
