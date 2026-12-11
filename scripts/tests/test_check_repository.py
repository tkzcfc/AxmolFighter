"""Production gate oracles with synthetic reports and mocked child processes."""

from __future__ import annotations

from contextlib import redirect_stderr, redirect_stdout
from dataclasses import asdict
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock


ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("check_repository", ROOT / "scripts/check_repository.py")
assert SPEC is not None and SPEC.loader is not None
repository = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(repository)
benchmark = repository.load_benchmark(ROOT)


class Fixture(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory(prefix="repository-gate-", dir=repository.temporary_parent())
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name).resolve()
        self.root = self.base / "checkout"
        self.root.mkdir()
        self.make_group("lexer")
        self.checker = self.root / repository.CHECKER

    def put(self, relative: str, text: str = "// fixture input\n") -> Path:
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def make_group(self, group: str) -> None:
        for relative in repository.GROUP_FILES[group]:
            self.put(relative)
        for relative, patterns, _ in repository.GROUP_SCOPES[group]:
            name = patterns[0].replace("*", "Fixture")
            self.put(f"{relative}/{name}")

    def report(self, outcomes: dict[str, str] | None = None) -> dict:
        def measured(case, *_args) -> dict:
            expected = sorted(case.expected)
            actual = expected
            status = (outcomes or {}).get(case.id, "passed")
            if status == "failed":
                actual = [benchmark.Diagnostic("Source/Unexpected.cpp", 1, "unexpected diagnostic")]
            result = {
                "id": case.id, "group": case.group,
                "category": "acceptance" if case.group else "stress",
                "expected_exit_code": int(bool(expected)),
                "expected_diagnostics": [asdict(item) for item in expected],
                "actual_diagnostics": [asdict(item) for item in actual],
                "exit_code": int(bool(actual)),
                "stdout": "\n".join(f"{item.file}:{item.line}: {item.rule}" for item in actual),
                "stderr": "", "status": status, "error_origin": None,
                "functional_score": int(status == "passed"), "passed": status == "passed",
            }
            if status in ("infrastructure_error", "checker_error", "timeout"):
                result.update(
                    actual_diagnostics=[], exit_code=2 if status == "checker_error" else None,
                    stdout="", functional_score=None, passed=None, error="Synthetic execution error.",
                    error_origin={
                        "infrastructure_error": "infrastructure", "checker_error": "candidate",
                        "timeout": "parent_classifies_timeout",
                    }[status],
                )
            return result

        # Exercise the current evaluator's metadata and summary construction only.
        # run_case is replaced, so no PowerShell or fixture-suite subprocess runs.
        with mock.patch.object(benchmark, "run_case", side_effect=measured), mock.patch.object(
            benchmark.shutil, "which", return_value="/synthetic/pwsh",
        ):
            return benchmark.evaluate(self.checker, workspace=self.base / "workspace")

    def invoke(
        self, *groups: str, report: dict | None = None, raw: str | None = None,
        child: int = 0, missing_report: bool = False, after_report=None,
    ) -> tuple[int, str, str, list]:
        def execute(command: list[str], _root: Path) -> int:
            if "evaluate" in command:
                path = Path(command[command.index("--output") + 1])
                self.assertEqual(path.parent, self.base)
                if missing_report:
                    path.unlink()
                elif raw is not None:
                    path.write_text(raw, encoding="utf-8")
                elif report is not None:
                    path.write_text(json.dumps(report), encoding="utf-8")
                if after_report is not None:
                    after_report()
            return child

        stdout, stderr = io.StringIO(), io.StringIO()
        with mock.patch.object(repository, "run", side_effect=execute) as run, mock.patch.object(
            repository, "temporary_parent", return_value=self.base,
        ), mock.patch.object(repository, "load_benchmark", return_value=benchmark), redirect_stdout(stdout), redirect_stderr(stderr):
            code = repository.main(["--root", str(self.root), *groups])
        return code, stdout.getvalue(), stderr.getvalue(), run.call_args_list


class PreflightTests(Fixture):
    def test_default_static_needs_only_client_server_and_root_tools(self) -> None:
        self.make_group("static")
        code, _, stderr, calls = self.invoke()
        self.assertEqual((code, stderr, len(calls)), (0, "", 3))
        self.assertIn("check_structure.py", calls[0].args[0][2])
        self.assertIn("discover", calls[1].args[0])
        self.assertEqual(calls[2].args[0][-1], str(self.checker))
        self.assertFalse((self.root / "AxmolFighter-Tools").exists())
        self.assertFalse((self.root / "AxmolFighter-Config").exists())

    def test_static_rejects_missing_server_instead_of_silent_pass(self) -> None:
        self.make_group("static")
        (self.root / repository.SERVER).rename(self.base / "server")
        code, _, stderr, calls = self.invoke("--static")
        self.assertEqual((code, calls), (2, []))
        self.assertIn("AxmolFighter-Server/battle/src", stderr)

    def test_mixed_case_excluded_directories_cannot_fill_static_scope(self) -> None:
        self.make_group("static")
        relative, patterns, _ = repository.BATTLE_SCOPES[0]
        (self.root / relative / patterns[0].replace("*", "Fixture")).unlink()
        for directory in ("Protocol", "bUiLd", "3Rd", "TaRgEt"):
            with self.subTest(directory=directory):
                path = self.put(f"{relative}/nested/{directory}/Generated.CpP")
                try:
                    code, _, stderr, calls = self.invoke("--static")
                    self.assertEqual((code, calls), (2, []))
                    self.assertIn(f"no nonempty matching inputs: {relative}", stderr)
                finally:
                    path.unlink()

    def test_mixed_case_cpp_and_rust_extensions_fill_selected_scopes(self) -> None:
        rust_scope = next(scope for scope in repository.GROUP_SCOPES["static"] if scope[1] == ("*.rs",))
        cases = (
            *((repository.BATTLE_SCOPES[0], f"Checked{extension}") for extension in (".H", ".HpP", ".CpP", ".C", ".cC")),
            (rust_scope, "Checked.Rs"),
        )
        for index, ((relative, patterns, excluded), filename) in enumerate(cases):
            with self.subTest(filename=filename):
                self.put(f"{index}/{relative}/nested/{filename}")
                repository.require_scope(self.root / str(index), relative, patterns, excluded)

    def test_exclusions_match_whole_directory_names_in_their_existing_scopes(self) -> None:
        rust_scope = next(scope for scope in repository.GROUP_SCOPES["static"] if scope[1] == ("*.rs",))
        cases = (
            *((repository.BATTLE_SCOPES[0], f"{directory}/Checked.CpP") for directory in ("ProtocolHelpers", "build_cache", "3rd_party", "retarget")),
            (repository.BATTLE_SCOPES[0], "Protocol.CpP"),
            (repository.CLIENT_SCOPE, "Protocol/Checked.CpP"),
            (rust_scope, "Protocol/Checked.Rs"),
        )
        for index, ((relative, patterns, excluded), filename) in enumerate(cases):
            with self.subTest(filename=filename, scope=relative):
                self.put(f"{index}/{relative}/{filename}")
                repository.require_scope(self.root / str(index), relative, patterns, excluded)

    def test_scope_matching_casefolds_pattern_and_exclusion_arguments(self) -> None:
        self.put("scope/pRoToCoL/Generated.CpP")
        with self.assertRaises(repository.CheckInputError):
            repository.require_scope(self.root, "scope", ("*.CPP",), ("PROTOCOL",))
        self.put("scope/Checked.cPp")
        repository.require_scope(self.root, "scope", ("*.CPP",), ("PROTOCOL",))

    def test_each_static_scope_must_exist_and_contain_nonempty_selected_files(self) -> None:
        self.make_group("static")
        for relative, patterns, excluded in repository.GROUP_SCOPES["static"]:
            for mode in ("missing", "empty", "blank", "unselected", "excluded"):
                with self.subTest(scope=relative, mode=mode):
                    scope = self.root / relative
                    saved = self.base / "saved-scope"
                    scope.rename(saved)
                    try:
                        if mode != "missing":
                            scope.mkdir(parents=True)
                        if mode == "blank":
                            (scope / patterns[0].replace("*", "Blank")).write_text(" \n\t", encoding="utf-8")
                        elif mode == "unselected":
                            (scope / "notes.txt").write_text("Not a selected source.", encoding="utf-8")
                        elif mode == "excluded" and excluded:
                            (scope / excluded[0]).mkdir()
                            (scope / excluded[0] / patterns[0].replace("*", "Vendor")).write_text("Generated input.", encoding="utf-8")
                        code, _, stderr, calls = self.invoke("--static")
                        self.assertEqual((code, calls), (2, []))
                        self.assertIn("preflight", stderr)
                    finally:
                        # Only this disposable fixture scope is replaced.
                        if scope.exists():
                            import shutil
                            shutil.rmtree(scope)
                        saved.rename(scope)

    def test_required_checker_helper_and_group_inputs_cannot_be_missing_or_blank(self) -> None:
        self.make_group("static")
        for group in ("static", "lexer"):
            for relative in repository.GROUP_FILES[group]:
                path = self.root / relative
                original = path.read_bytes()
                for missing in (False, True):
                    with self.subTest(group=group, path=relative, missing=missing):
                        if missing:
                            path.unlink()
                        else:
                            path.write_bytes(b" \n\t")
                        try:
                            code, _, stderr, calls = self.invoke(f"--{group}")
                            self.assertEqual((code, calls), (2, []))
                            self.assertIn(relative, stderr)
                        finally:
                            path.write_bytes(original)

    def test_lexer_has_no_live_server_or_product_source_requirement(self) -> None:
        code, _, stderr, calls = self.invoke("--lexer", report=self.report())
        self.assertEqual((code, stderr, len(calls)), (0, "", 1))
        self.assertFalse((self.root / repository.SERVER).exists())
        self.assertFalse((self.root / repository.CLIENT / "Source").exists())

    def test_failed_static_preflight_still_runs_independent_lexer_group(self) -> None:
        code, _, stderr, calls = self.invoke("--static", "--lexer", report=self.report())
        self.assertEqual((code, len(calls)), (2, 1))
        self.assertIn("static preflight", stderr)
        self.assertIn("evaluate", calls[0].args[0])

    def test_build_groups_preflight_their_own_inputs_only(self) -> None:
        (self.root / repository.LEXER).unlink()
        for group in ("headless", "battle", "converter"):
            with self.subTest(group=group):
                code, _, _, calls = self.invoke(f"--{group}")
                self.assertEqual((code, calls), (2, []))
                self.make_group(group)
                if group == "battle":
                    name = "battle_tests.exe" if repository.os.name == "nt" else "battle_tests"
                    self.put(f"{repository.SERVER}/battle/bin/{name}")
                code, _, stderr, calls = self.invoke(f"--{group}")
                self.assertEqual((code, stderr), (0, ""))
                self.assertEqual(len(calls), 3 if group == "battle" else 1)

    def test_existing_zero_one_two_aggregation_is_preserved(self) -> None:
        self.make_group("static")
        for child in (0, 1, 2):
            with self.subTest(child=child):
                code, _, _, calls = self.invoke("--static", child=child)
                self.assertEqual((code, len(calls)), (child, 3))


class LexerGateTests(Fixture):
    def test_completed_current_report_passes_and_keeps_child_failures(self) -> None:
        report = self.report()
        for child in (0, 1, 2):
            with self.subTest(child=child):
                self.assertEqual(self.invoke("--lexer", report=report, child=child)[0], child)

    def test_acceptance_and_stress_failures_reject_even_child_exit_zero(self) -> None:
        for fixture in (benchmark.fixtures()[0], next(case for case in benchmark.fixtures() if case.group is None)):
            with self.subTest(case=fixture.id):
                report = self.report({fixture.id: "failed"})
                self.assertEqual(report["status"], "completed")
                if fixture.group is None:
                    self.assertEqual(report["score"], report["max_score"])
                self.assertEqual(self.invoke("--lexer", report=report)[0], 1)

    def test_candidate_errors_timeouts_and_infrastructure_never_pass(self) -> None:
        for case_id in (benchmark.fixtures()[0].id, next(case.id for case in benchmark.fixtures() if case.group is None)):
            for status, expected in (("checker_error", 1), ("timeout", 1), ("infrastructure_error", 2)):
                with self.subTest(case=case_id, status=status):
                    report = self.report({case_id: status})
                    self.assertEqual(self.invoke("--lexer", report=report)[0], expected)

    def test_missing_empty_malformed_and_ambiguous_reports_are_input_errors(self) -> None:
        self.assertEqual(self.invoke("--lexer", missing_report=True)[0], 2)
        for raw in ("", "{", "[]", "null", '{"status":"completed","status":"completed"}', '{"score":NaN}', '{"score":Infinity}'):
            with self.subTest(raw=raw):
                self.assertEqual(self.invoke("--lexer", raw=raw)[0], 2)

    def test_every_required_top_level_field_is_required(self) -> None:
        for field in self.report():
            if field in ("pwsh", "timeout_seconds", "workspace"):
                continue
            with self.subTest(field=field):
                report = self.report()
                del report[field]
                self.assertEqual(self.invoke("--lexer", report=report)[0], 2)

    def test_incomplete_duplicate_unknown_and_reclassified_cases_are_rejected(self) -> None:
        mutations = (
            lambda report: report["cases"].pop(),
            lambda report: report["cases"].clear(),
            lambda report: report["cases"].append(report["cases"][0]),
            lambda report: report["cases"][0].update(id="unknown"),
            lambda report: report["cases"][0].update(group=None),
            lambda report: report["cases"][0].update(category="stress"),
            lambda report: report["cases"][0].pop("passed"),
            lambda report: report["cases"][0].update(functional_score=None, passed=None),
            lambda report: report["cases"][0].update(status="not_measured"),
        )
        for index, mutate in enumerate(mutations):
            with self.subTest(mutation=index):
                report = self.report()
                mutate(report)
                self.assertEqual(self.invoke("--lexer", report=report)[0], 2)

    def test_inconsistent_totals_groups_errors_and_completion_are_rejected(self) -> None:
        mutations = (
            lambda report: report.update(status="timeout"),
            lambda report: report.update(status="partial"),
            lambda report: report.update(error="Harness did not complete."),
            lambda report: report.update(score=999, max_score=999),
            lambda report: report.update(score=True),
            lambda report: report["groups"][0].update(points=0),
            lambda report: report["groups"][0]["case_ids"].pop(),
            lambda report: report["stress"].update(passed=0, measured=0, total=0),
            lambda report: report["stress"]["failed_ids"].append(report["stress_ids"][0]),
            lambda report: report["stress"]["error_ids"].append(report["stress_ids"][0]),
            lambda report: report["stress_ids"].clear(),
            lambda report: report["errors"].append({"id": "invented", "status": "checker_error"}),
        )
        for index, mutate in enumerate(mutations):
            with self.subTest(mutation=index):
                report = self.report()
                mutate(report)
                self.assertEqual(self.invoke("--lexer", report=report)[0], 2)

    def test_forged_success_summaries_cannot_hide_failed_or_unmeasured_stress(self) -> None:
        case_id = next(case.id for case in benchmark.fixtures() if case.group is None)
        for status in ("failed", "timeout"):
            with self.subTest(status=status):
                report = self.report({case_id: status})
                report["status"] = "completed"
                report["stress"].update(
                    passed=len(report["stress_ids"]), measured=len(report["stress_ids"]), failed_ids=[], error_ids=[],
                )
                report["errors"] = []
                self.assertEqual(self.invoke("--lexer", report=report)[0], 2)

    def test_per_case_measurement_and_stdout_must_support_claimed_success(self) -> None:
        index = next(index for index, case in enumerate(benchmark.fixtures()) if case.expected)
        mutations = (
            lambda case: case.update(stdout=""),
            lambda case: case.update(actual_diagnostics=[]),
            lambda case: case.update(expected_diagnostics=[]),
            lambda case: case.update(expected_exit_code=0),
            lambda case: case.update(exit_code=None),
            lambda case: case.update(exit_code=True),
            lambda case: case.update(functional_score=True),
            lambda case: case.update(passed=1),
            lambda case: case.update(error="Candidate error."),
            lambda case: case["actual_diagnostics"][0].update(line=True),
            lambda case: case["actual_diagnostics"][0].update(extra="invented"),
        )
        for number, mutate in enumerate(mutations):
            with self.subTest(mutation=number):
                report = self.report()
                mutate(report["cases"][index])
                self.assertEqual(self.invoke("--lexer", report=report)[0], 2)

    def test_task_suite_checker_and_support_bundle_identities_are_required(self) -> None:
        for field in ("schema_version", "task_id", "task_spec_sha256", "suite_sha256", "checker", "checker_sha256", "checker_bundle_sha256"):
            with self.subTest(field=field):
                report = self.report()
                report[field] = "wrong identity"
                self.assertEqual(self.invoke("--lexer", report=report)[0], 2)
        report = self.report()
        report["checker_bundle"] = [item for item in report["checker_bundle"] if item["name"] != "RuleLexer.ps1"]
        report["checker_bundle_sha256"] = benchmark.canonical_hash(report["checker_bundle"])
        self.assertEqual(self.invoke("--lexer", report=report)[0], 2)

    def test_helper_changing_during_evaluation_invalidates_the_report(self) -> None:
        report = self.report()
        result = self.invoke("--lexer", report=report, after_report=lambda: self.put(repository.LEXER, "Changed helper.\n"))
        self.assertEqual(result[0], 2)
        self.assertIn("bundle after evaluation", result[2])

    def test_report_creation_failure_is_infrastructure_exit_two(self) -> None:
        with mock.patch.object(repository.tempfile, "mkstemp", side_effect=OSError("Unavailable report directory.")):
            code, _, stderr, calls = self.invoke("--lexer")
        self.assertEqual((code, calls), (2, []))
        self.assertIn("Unavailable report directory", stderr)


class BundleIdentityTests(Fixture):
    def test_manifest_identifies_exact_copied_names_and_bytes_including_alias(self) -> None:
        self.put(str(Path(repository.CHECKER).with_name("Candidate.ps1")), "Candidate bytes.\n")
        self.put(str(Path(repository.CHECKER).with_name("Support.PSM1")), "Module bytes.\n")
        self.put(str(Path(repository.CHECKER).with_name("Ignored.cpp")), "Not copied.\n")
        (self.checker.parent / "Directory.ps1").mkdir()
        candidate = self.checker.with_name("Candidate.ps1")
        copied = self.base / "copied"
        benchmark.copy_checker(candidate, copied)
        manifest = benchmark.checker_bundle_manifest(candidate)
        expected = [
            {"name": path.name, "byte_size": len(path.read_bytes()), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
            for path in sorted(copied.iterdir())
        ]
        self.assertEqual(manifest, expected)
        self.assertEqual({item["name"] for item in manifest}, {"check_rules.ps1", "RuleLexer.ps1", "Support.PSM1"})
        self.assertEqual((copied / "check_rules.ps1").read_bytes(), candidate.read_bytes())

    def test_helper_only_change_updates_bundle_identity_without_changing_frozen_scoring(self) -> None:
        before = self.report()
        self.put(repository.LEXER, "Changed helper bytes.\n")
        after = self.report()
        self.assertEqual(before["checker_sha256"], after["checker_sha256"])
        self.assertNotEqual(before["checker_bundle_sha256"], after["checker_bundle_sha256"])
        for field in ("task_spec_sha256", "suite_sha256", "score", "max_score", "status", "groups", "cases", "stress"):
            self.assertEqual(before[field], after[field], field)


class FrozenIdentityTests(unittest.TestCase):
    def test_frozen_task_and_fixture_identities(self) -> None:
        self.assertEqual(
            benchmark.canonical_hash(benchmark.TASK_SPEC),
            "1f4f46fff6d8b1ce2fa3976f3bb6ceec82beadaeb9b6c818915ce15245410bae",
        )
        self.assertEqual(
            benchmark.canonical_hash(benchmark.fixture_manifest()),
            "aed94b9b9c6edd5b262eed5727c790939e3a9a628e1ce5e8f3b977b9e4e5e74d",
        )
        self.assertEqual(len(benchmark.fixtures()), 26)


class ChildExitTests(unittest.TestCase):
    def test_child_exit_contract_and_launch_failure(self) -> None:
        for child, expected in ((0, 0), (1, 1), (2, 2), (17, 1), (-9, 1)):
            with self.subTest(child=child), mock.patch.object(repository.subprocess, "run", return_value=subprocess.CompletedProcess([], child)), redirect_stdout(io.StringIO()):
                self.assertEqual(repository.run(["synthetic"], ROOT), expected)
        with mock.patch.object(repository.subprocess, "run", side_effect=FileNotFoundError("Missing executable.")), redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            self.assertEqual(repository.run(["synthetic"], ROOT), 2)


if __name__ == "__main__":
    unittest.main()
