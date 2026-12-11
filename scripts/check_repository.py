#!/usr/bin/env python3
"""Run repository checks; static checks are the default and require Python/pwsh.

Build checks are explicit opt-ins. Exit codes: 0 passed, 1 check failed,
2 a required executable/input could not be used (or invalid invocation).
"""

from __future__ import annotations

import argparse
from dataclasses import asdict
import fnmatch
import importlib.util
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile


CLIENT = "AxmolFighter-Client"
SERVER = "AxmolFighter-Server"
CHECKER = f"{CLIENT}/TestsHeadless/check_rules.ps1"
LEXER = f"{CLIENT}/TestsHeadless/RuleLexer.ps1"
BENCHMARK = "scripts/benchmarks/rule_lexer_benchmark.py"
CPP_PATTERNS = ("*.h", "*.hpp", "*.cpp", "*.c", "*.cc")
GROUP_FILES = {
    "static": (
        CHECKER, LEXER, "scripts/check_structure.py", "scripts/instruction_audit.py",
        f"{CLIENT}/Source/mugen/sim/Systems.h", f"{CLIENT}/Source/mugen/sim/Components.h",
        f"{CLIENT}/Source/mugen/sim/Singletons.h", f"{CLIENT}/Source/mugen/conf/ConfigTables.h",
    ),
    "lexer": (CHECKER, LEXER, BENCHMARK),
    "headless": (f"{CLIENT}/TestsHeadless/run_headless_tests.ps1", f"{CLIENT}/TestsHeadless/CMakeLists.txt"),
    "battle": (f"{SERVER}/battle/CMakeLists.txt",),
    "converter": ("AxmolFighter-Tools/config_converter/run_config_converter.ps1", "AxmolFighter-Tools/config_converter/CMakeLists.txt"),
}
# Match the checker's file types/exclusions so vendor/generated files cannot fill
# an otherwise empty production scope. Lexer fixtures supply their own sources.
CLIENT_SCOPE = (f"{CLIENT}/Source", CPP_PATTERNS, ("3rd",))
SYSTEM_SCOPE = (f"{CLIENT}/Source/mugen/sim", ("*System.cpp",), ("3rd",))
BATTLE_SCOPES = (
    (f"{SERVER}/battle/src", CPP_PATTERNS, ("3rd", "build", "target", "protocol")),
    (f"{SERVER}/battle/tests", CPP_PATTERNS, ("3rd", "build", "target", "protocol")),
)
GROUP_SCOPES = {
    "static": (
        CLIENT_SCOPE, SYSTEM_SCOPE, *BATTLE_SCOPES,
        (f"{SERVER}/game", ("*.rs",), ("3rd", "build", "target")),
        ("scripts/tests", ("test_*.py",), ("__pycache__",)),
    ),
    "lexer": (),
    "headless": (SYSTEM_SCOPE, (f"{CLIENT}/TestsHeadless/sim_tests", ("*.cpp",), ())),
    "battle": (SYSTEM_SCOPE, *BATTLE_SCOPES),
    "converter": (("AxmolFighter-Tools/config_converter", ("*.cpp",), ("build", "3rd")),),
}


class CheckInputError(ValueError):
    """A required input or report cannot substantiate a repository check."""


def require_scope(root: Path, relative: str, patterns: tuple[str, ...], excluded: tuple[str, ...]) -> None:
    scope = root / relative
    if not scope.is_dir():
        raise CheckInputError(f"required source scope is missing: {relative}")

    def walk_error(error: OSError) -> None:
        raise error

    excluded_names = {name.casefold() for name in excluded}
    filename_patterns = tuple(pattern.casefold() for pattern in patterns)
    for directory, children, files in os.walk(scope, onerror=walk_error):
        children[:] = [name for name in children if name.casefold() not in excluded_names]
        for name in files:
            if any(fnmatch.fnmatchcase(name.casefold(), pattern) for pattern in filename_patterns):
                path = Path(directory) / name
                if path.is_file() and path.read_bytes().strip():
                    return
    raise CheckInputError(f"required source scope has no nonempty matching inputs: {relative}")


def preflight(root: Path, group: str) -> bool:
    try:
        for relative in GROUP_FILES[group]:
            path = root / relative
            if not path.is_file() or not path.read_bytes().strip():
                raise CheckInputError(f"required file is missing or empty: {relative}")
        for scope in GROUP_SCOPES[group]:
            require_scope(root, *scope)
    except (OSError, CheckInputError) as error:
        print(f"check-repository: {group} preflight: {error}", file=sys.stderr)
        return False
    return True


def run(command: list[str], root: Path) -> int:
    print("+ " + shlex.join(command), flush=True)
    try:
        result = subprocess.run(command, cwd=root, check=False)
    except OSError as error:
        print(f"check-repository: cannot run {command[0]}: {error}", file=sys.stderr)
        return 2
    return result.returncode if result.returncode in (0, 1, 2) else 1


def powershell(script: Path, *arguments: str) -> list[str]:
    return ["pwsh", "-NoLogo", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-File", str(script), *arguments]


def temporary_parent() -> Path:
    parent = Path(tempfile.gettempdir())
    opencode = parent / "opencode"
    return opencode if opencode.is_dir() else parent


def load_benchmark(root: Path):
    spec = importlib.util.spec_from_file_location("repository_rule_lexer_benchmark", root / BENCHMARK)
    if spec is None or spec.loader is None:
        raise CheckInputError("cannot load lexer benchmark")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def unique_object(pairs: list[tuple[str, object]]) -> dict:
    result = {}
    for key, value in pairs:
        if key in result:
            raise CheckInputError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def reject_constant(value: str) -> None:
    raise CheckInputError(f"nonfinite JSON number: {value}")


def require_fields(value: object, fields: tuple[str, ...], label: str) -> None:
    if not isinstance(value, dict) or any(field not in value for field in fields):
        raise CheckInputError(f"missing or malformed {label}")


def require_equal(value: object, expected: object, label: str) -> None:
    # JSON equality also distinguishes booleans from numeric scores and counts.
    if json.dumps(value, sort_keys=True) != json.dumps(expected, sort_keys=True):
        raise CheckInputError(f"inconsistent {label}")


def validate_lexer_report(path: Path, checker: Path, benchmark, bundle: list[dict]) -> int:
    """The production gate requires every current acceptance AND stress case.

    The frozen evaluator intentionally scores stress separately. Reconstruct its
    measurements and summaries here instead of trusting an exit code or totals.
    """
    report = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object, parse_constant=reject_constant)
    require_fields(report, (
        "schema_version", "task_id", "task_spec_sha256", "suite_sha256", "checker",
        "checker_sha256", "checker_bundle", "checker_bundle_sha256", "status",
        "score", "max_score", "groups", "cases", "stress_ids", "stress", "errors",
    ), "lexer report")
    identity = {
        "schema_version": 1, "task_id": benchmark.TASK_SPEC["id"],
        "task_spec_sha256": benchmark.canonical_hash(benchmark.TASK_SPEC),
        "suite_sha256": benchmark.canonical_hash(benchmark.fixture_manifest()),
        "checker": str(checker.resolve()),
        "checker_sha256": next(item["sha256"] for item in bundle if item["name"] == "check_rules.ps1"),
        "checker_bundle": bundle, "checker_bundle_sha256": benchmark.canonical_hash(bundle),
    }
    for field, expected in identity.items():
        require_equal(report[field], expected, f"lexer {field}")
    fixtures = benchmark.fixtures()
    cases = report["cases"]
    if not isinstance(cases, list) or any(not isinstance(case, dict) for case in cases):
        raise CheckInputError("malformed lexer cases")
    require_equal([case.get("id") for case in cases], [case.id for case in fixtures], "lexer case identities")
    error_origins = {
        "infrastructure_error": "infrastructure", "checker_error": "candidate",
        "timeout": "parent_classifies_timeout",
    }
    for case, fixture in zip(cases, fixtures):
        label = f"lexer case {fixture.id}"
        require_fields(case, (
            "group", "category", "expected_exit_code", "expected_diagnostics", "actual_diagnostics",
            "exit_code", "stdout", "stderr", "status", "error_origin", "functional_score", "passed",
        ), label)
        expected = [asdict(item) for item in sorted(fixture.expected)]
        expected_exit = int(bool(expected))
        for field, value in (
            ("group", fixture.group), ("category", "acceptance" if fixture.group else "stress"),
            ("expected_exit_code", expected_exit), ("expected_diagnostics", expected),
        ):
            require_equal(case[field], value, f"{label} {field}")
        if not isinstance(case["stdout"], str) or not isinstance(case["stderr"], str):
            raise CheckInputError(f"malformed {label} output")
        actual = case["actual_diagnostics"]
        if not isinstance(actual, list):
            raise CheckInputError(f"malformed {label} diagnostics")
        for diagnostic in actual:
            require_fields(diagnostic, ("file", "line", "rule"), f"{label} diagnostic")
            if (
                set(diagnostic) != {"file", "line", "rule"}
                or not isinstance(diagnostic["file"], str) or not diagnostic["file"]
                or type(diagnostic["line"]) is not int or diagnostic["line"] < 1
                or not isinstance(diagnostic["rule"], str) or not diagnostic["rule"]
            ):
                raise CheckInputError(f"malformed {label} diagnostic")
        if case["status"] in ("passed", "failed"):
            if type(case["exit_code"]) is not int or case["exit_code"] not in (0, 1):
                raise CheckInputError(f"unmeasured {label} exit code")
            parsed = [asdict(item) for item in benchmark.parse_diagnostics(case["stdout"])]
            require_equal(actual, parsed, f"{label} recorded diagnostics")
            passed = actual == expected and case["exit_code"] == expected_exit
            require_equal(case["passed"], passed, f"{label} passed")
            require_equal(case["functional_score"], int(passed), f"{label} score")
            require_equal(case["status"], "passed" if passed else "failed", f"{label} status")
            require_equal(case["error_origin"], None, f"{label} error origin")
            if "error" in case:
                raise CheckInputError(f"unexpected {label} error")
        elif case["status"] in error_origins:
            require_equal(case["functional_score"], None, f"{label} unmeasured score")
            require_equal(case["passed"], None, f"{label} unmeasured result")
            require_equal(case["error_origin"], error_origins[case["status"]], f"{label} error origin")
            if not isinstance(case.get("error"), str):
                raise CheckInputError(f"missing {label} error")
        else:
            raise CheckInputError(f"unknown {label} status")
    groups = []
    for group in benchmark.TASK_SPEC["groups"]:
        members = [case for case in cases if case["group"] == group["id"]]
        measured = bool(members) and all(case["functional_score"] is not None for case in members)
        passed = all(case["passed"] for case in members) if measured else None
        groups.append({
            "id": group["id"], "requirement": group["requirement"],
            "case_ids": [case.id for case in fixtures if case.group == group["id"]],
            "passed": passed, "points": int(passed) if measured else None, "max_points": group["points"],
        })
    require_equal(report["groups"], groups, "lexer group summaries")
    stress = [case for case in cases if case["category"] == "stress"]
    require_equal(report["stress_ids"], [case.id for case in fixtures if case.group is None], "lexer stress identities")
    require_equal(report["stress"], {
        "passed": sum(case["passed"] is True for case in stress),
        "measured": sum(case["functional_score"] is not None for case in stress), "total": len(stress),
        "failed_ids": [case["id"] for case in stress if case["passed"] is False],
        "error_ids": [case["id"] for case in stress if case["functional_score"] is None],
    }, "lexer stress summary")
    errors = [
        {"id": case["id"], "status": case["status"], "error_origin": case["error_origin"], "error": case["error"]}
        for case in cases if case["status"] in error_origins
    ]
    require_equal(report["errors"], errors, "lexer execution errors")
    score = sum(group["points"] for group in groups) if all(group["points"] is not None for group in groups) else None
    require_equal(report["score"], score, "lexer total score")
    require_equal(report["max_score"], sum(group["points"] for group in benchmark.TASK_SPEC["groups"]), "lexer maximum score")
    status = next((name for name in ("infrastructure_error", "timeout", "checker_error") if any(error["status"] == name for error in errors)), "completed")
    require_equal(report["status"], status, "lexer completion status")
    if "error" in report:
        raise CheckInputError("lexer report contains a harness error")
    if status == "infrastructure_error":
        return 2
    return int(status != "completed" or any(case["passed"] is not True for case in cases))


def run_lexer(root: Path, checker: Path) -> int:
    try:
        benchmark = load_benchmark(root)
        bundle = benchmark.checker_bundle_manifest(checker)
        # Retain the report outside the checkout for failed-case inspection.
        descriptor, filename = tempfile.mkstemp(prefix="repository-rule-lexer-", suffix=".json", dir=temporary_parent())
        os.close(descriptor)
        print(f"Lexer report: {filename}", flush=True)
        child = run([
            sys.executable, "-B", str(root / BENCHMARK), "evaluate",
            "--checker", str(checker), "--output", filename,
        ], root)
        status = validate_lexer_report(Path(filename), checker, benchmark, bundle)
        require_equal(benchmark.checker_bundle_manifest(checker), bundle, "lexer bundle after evaluation")
        if status:
            print("check-repository: lexer acceptance/stress gate failed; inspect the report", file=sys.stderr)
        return max(child, status)
    except (OSError, UnicodeError, ValueError, ImportError, SyntaxError, AttributeError, TypeError) as error:
        print(f"check-repository: unusable lexer report/input: {error}", file=sys.stderr)
        return 2


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--static", action="store_true", help="Structure, Python audit-tool tests, and existing PowerShell rules (default when no group is selected).")
    parser.add_argument("--lexer", action="store_true", help="Require all lexer acceptance and stress fixtures to pass; print the temporary JSON report path.")
    parser.add_argument("--headless", action="store_true", help="Build and run the canonical headless test script (requires AX_ROOT).")
    parser.add_argument("--battle", action="store_true", help="Configure/build battle_server and battle_tests, then run battle_tests.")
    parser.add_argument("--converter", action="store_true", help="Build the converter and run its selftest through the canonical script.")
    args = parser.parse_args(argv)
    root = args.root.expanduser().resolve()
    if not root.is_dir():
        parser.error("root must be a directory")
    if not any((args.static, args.lexer, args.headless, args.battle, args.converter)):
        args.static = True
    scripts = root / "scripts"
    client = root / "AxmolFighter-Client"
    checker = root / CHECKER
    result = 0

    def perform(command: list[str]) -> bool:
        nonlocal result
        status = run(command, root)
        result = max(result, status)
        return status == 0

    def ready(group: str) -> bool:
        nonlocal result
        if not preflight(root, group):
            result = max(result, 2)
            return False
        return True

    if args.static and ready("static"):
        perform([sys.executable, "-B", str(scripts / "check_structure.py"), "--root", str(root)])
        perform([sys.executable, "-B", "-m", "unittest", "discover", "-s", str(scripts / "tests"), "-p", "test_*.py"])
        perform(powershell(checker))
    if args.lexer and ready("lexer"):
        result = max(result, run_lexer(root, checker))
    if args.headless and ready("headless"):
        perform(powershell(client / "TestsHeadless/run_headless_tests.ps1"))
    if args.battle and ready("battle"):
        battle = root / "AxmolFighter-Server/battle"
        build = battle / "build"
        if perform(["cmake", "-S", str(battle), "-B", str(build), "-DCMAKE_BUILD_TYPE=Release"]):
            if perform(["cmake", "--build", str(build), "--config", "Release", "--target", "battle_server", "battle_tests"]):
                candidates = (
                    [battle / "bin/Release/battle_tests.exe", battle / "bin/battle_tests.exe"]
                    if os.name == "nt" else [battle / "bin/battle_tests"]
                )
                executable = next((path for path in candidates if path.is_file()), None)
                if executable is None:
                    print("check-repository: battle_tests executable was not produced", file=sys.stderr)
                    result = max(result, 2)
                else:
                    perform([str(executable)])
    if args.converter and ready("converter"):
        perform(powershell(root / "AxmolFighter-Tools/config_converter/run_config_converter.ps1", "selftest"))
    return result


if __name__ == "__main__":
    sys.exit(main())
