#!/usr/bin/env python3
"""Evaluate check_rules.ps1 against isolated, deterministic source fixtures."""

from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile


TASK_SPEC = {
    "id": "rule-lexer-v1",
    "problem": (
        "check_rules.ps1 scans citations outside comments and removes comment-like "
        "text inside literals; replacing block comments also removes source newlines."
    ),
    "task": (
        "Fix the checker comment lexer, without changing product sources or the "
        "existing lint rules. Run the existing checker over fixture-only client "
        "and server trees. No C++ compilation or product build is required."
    ),
    "lexical_contract": [
        "C/C++: distinguish // and non-nested /* */ comments from ordinary double "
        "quoted strings, escaped quotes/backslashes, character literals, and raw "
        "strings with empty/custom delimiters and standard encoding prefixes.",
        "Rust: distinguish // and nested /* */ comments from ordinary/byte strings, "
        "raw/byte-raw strings with zero or more hashes, character/byte-character "
        "literals, escapes, lifetimes and lifetime labels.",
        "Recognize comments inside other comments according to the language; quotes "
        "inside comments do not begin literals. Literal delimiters cannot hide "
        "subsequent real code or comments.",
        "Citation rules apply only to comments, including inactive source comments. "
        "Keep all original code/literal text available to existing code-rule regexes; "
        "this task does not make those regexes a semantic parser.",
        "Preserve physical source line numbers across block comments and multiline "
        "raw strings. Normalize LF, CRLF and bare CR as line boundaries. Handle EOF "
        "without a final newline and Unicode without losing line positions.",
    ],
    "groups": [
        {
            "id": "F1",
            "points": 1,
            "requirement": (
                "Ignore product-name/drive-path/plan-document matches in code and "
                "ordinary/raw literals; report those same existing patterns in "
                "actual C++ and Rust comments in client and server files."
            ),
        },
        {
            "id": "F2",
            "points": 1,
            "requirement": (
                "Report exact original lines before/after multiline C++ and nested "
                "Rust comments and multiline raw strings; do not report citations "
                "inside raw strings."
            ),
        },
        {
            "id": "F3",
            "points": 1,
            "requirement": (
                "Quoted/raw literal comment delimiters, escaped quotes, character "
                "literals and Rust lifetimes cannot consume subsequent real code "
                "or comments, or create false citation diagnostics."
            ),
        },
        {
            "id": "F4",
            "points": 1,
            "requirement": (
                "Retain existing detections for sim float after a URL string, a "
                "real Chinese MG_LOG call (including a URL argument), and forbidden "
                "sim engine/conf-to-sim/presentation-internal includes. Existing "
                "permitted tryGet-null code, permitted presentation includes, "
                "and code-rule tokens inside comments remain clean."
            ),
        },
    ],
    "scoring": (
        "Each group earns one point iff every acceptance case has exactly the "
        "expected diagnostics and exit code. Stress cases are reported separately "
        "and do not affect the four-point score. Cases with execution errors have "
        "null functional scores, as do groups containing those cases; the harness "
        "does not decide run validity, product score or whether to rerun."
    ),
    "error_policy": {
        "checker_error": (
            "Candidate-caused runtime/parse/exit-contract failure; record null case "
            "functional score and candidate attribution. Parent may assign zero "
            "product score without rerunning. This is not an infrastructure error."
        ),
        "timeout": (
            "Record a distinct timeout and null case functional score at the frozen "
            "per-case cap. Candidate-only cap exceedance is agent failure unless the "
            "clean baseline does the same; parent owns that classification."
        ),
        "infrastructure_error": (
            "Harness setup, file-copy or subprocess-launch failure; record distinct "
            "infrastructure attribution and null functional score."
        ),
        "reruns": "The harness never reruns cases automatically.",
    },
    "default_timeout_seconds": 15.0,
    "stress": [
        "CRLF/bare-CR/EOF",
        "Unicode characters and escape forms",
        "multiple literals on one line",
        "C++ empty/custom/16-character raw delimiters and encoding prefixes",
        "Rust many-hash raw strings and deeper nested comments",
        "existing inactive preprocessor handling",
        "empty files and final line comments",
        "Rust named lifetimes and loop labels",
    ],
    "limits": [
        "Inputs are well-formed literal/comment fragments; no error recovery for "
        "unterminated literals/comments is specified.",
        "No C++ macro expansion, backslash-newline preprocessing outside literals, "
        "trigraphs, numeric digit-separator parsing, or Rust macro token semantics "
        "is required. Existing preprocessor evaluation is unchanged.",
        "Server files retain the original checker's citation-only rule coverage. "
        "The permitted tryGet example adds no general null-check rule.",
    ],
    "checker_bundle": (
        "--checker points to a PowerShell script. The harness copies it as "
        "AxmolFighter-Client/TestsHeadless/check_rules.ps1 and copies sibling "
        ".ps1/.psm1/.psd1/.py/.cs support files into that same directory. Other "
        "product files and directories are never copied or executed."
    ),
    "workspace": (
        "--workspace/API workspace selects the parent directory of disposable fixture "
        "directories. By default use tempfile.gettempdir()/opencode when that directory "
        "exists, otherwise tempfile.gettempdir(). No user-specific paths are embedded."
    ),
    "cli": (
        "evaluate --checker PATH --output JSON [--workspace PATH] "
        "[--pwsh PATH] [--timeout SECONDS]"
    ),
    "cli_exit_codes": {
        "0": "All four acceptance groups pass and no execution errors; stress mismatches are independent.",
        "1": "Acceptance failure, candidate checker error or timeout; no validity/rerun decision implied.",
        "2": "Infrastructure or harness configuration error; parent owns classification.",
    },
}

CPP = "AxmolFighter-Client/Source/"
SIM = CPP + "mugen/sim/"
CONF = CPP + "mugen/conf/"
RENDER = CPP + "mugen/render/"
RUST = "AxmolFighter-Server/game/src/"
BATTLE = "AxmolFighter-Server/battle/src/"
PRODUCT = "product name"
DRIVE = "drive-letter path"
PLAN = "plan-document path"
FLOAT = "core/sim float|double"
LOG = "log macro argument contains Chinese"
SUPPORT_SUFFIXES = {".ps1", ".psm1", ".psd1", ".py", ".cs"}
DIAGNOSTIC = re.compile(r"^(.+?):([1-9][0-9]*): (.+)$")
ANSI = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")


@dataclass(frozen=True, order=True)
class Diagnostic:
    file: str
    line: int
    rule: str


@dataclass(frozen=True)
class Case:
    id: str
    group: str | None
    files: tuple[tuple[str, str], ...]
    expected: tuple[Diagnostic, ...] = ()


def lines(*values: str) -> str:
    return "\n".join(values) + "\n"


def diagnostic(file: str, line: int, rule: str) -> Diagnostic:
    if file.startswith("AxmolFighter-Client/"):
        file = file.removeprefix("AxmolFighter-Client/")
    return Diagnostic(file, line, rule)


def fixtures() -> tuple[Case, ...]:
    """Fixed inputs and explicit line oracles; no lexer is used to compute them."""
    return (
        Case("F1_ordinary_literals", "F1", (
            (CPP + "Strings.cpp", lines(
                r'const char* path = "C:\\cache\\asset.bin";',
                'const char* name = "heiyue 黑月 BlackMoon Reference/notes .omo mugen-rewrite";',
                "char marker = '/';",
            )),
            (RUST + "strings.rs", lines(
                r'const PATH: &str = "C:\\cache\\asset.bin";',
                'const NAME: &str = "heiyue 黑月 BlackMoon Reference/notes .omo mugen-rewrite";',
            )),
        )),
        Case("F1_cpp_raw_literals", "F1", ((CPP + "Raw.cpp", lines(
            r'const char* path = R"(C:\cache\asset.bin)";',
            r'const auto text = u8R"tag(heiyue Reference/notes .omo)tag";',
        )),)),
        Case("F1_rust_raw_literals", "F1", ((RUST + "raw.rs", lines(
            r'let a = r"C:\cache\asset.bin";',
            r'let b = r#"BlackMoon Reference/notes"#;',
            r'let c = r###"heiyue C:\cache\asset.bin .omo"###;',
            r'let d = br##"BlackMoon Reference/notes"##;',
        )),)),
        Case("F1_real_comments", "F1", (
            (CPP + "Comments.cpp", lines(
                "// heiyue", r"/* C:\cache\asset.bin */", "int value = 0; // Reference/notes",
            )),
            (BATTLE + "Comments.cpp", r"/* BlackMoon E:\scratch\asset .omo */" + "\n"),
            (RUST + "comments.rs", lines(
                "// 黑月", r"/* F:\work\asset */", "let value = 0; // mugen-rewrite",
            )),
        ), (
            diagnostic(CPP + "Comments.cpp", 1, PRODUCT),
            diagnostic(CPP + "Comments.cpp", 2, DRIVE),
            diagnostic(CPP + "Comments.cpp", 3, PLAN),
            diagnostic(BATTLE + "Comments.cpp", 1, PRODUCT),
            diagnostic(BATTLE + "Comments.cpp", 1, DRIVE),
            diagnostic(BATTLE + "Comments.cpp", 1, PLAN),
            diagnostic(RUST + "comments.rs", 1, PRODUCT),
            diagnostic(RUST + "comments.rs", 2, DRIVE),
            diagnostic(RUST + "comments.rs", 3, PLAN),
        )),
        Case("F1_code_identifiers", "F1", (
            (CPP + "Names.cpp", "int heiyue = 1;\n"),
            (RUST + "names.rs", "fn BlackMoon() {}\n"),
        )),
        Case("F2_cpp_block_positions", "F2", ((SIM + "Positions.cpp", lines(
            "/* introductory", "   harmless block", "*/", "float value = 1;",
            "// BlackMoon", "int count = 0; /* Reference/notes", r"C:\cache\asset.bin",
            "*/", "double later = 2;",
        )),), (
            diagnostic(SIM + "Positions.cpp", 4, FLOAT),
            diagnostic(SIM + "Positions.cpp", 5, PRODUCT),
            diagnostic(SIM + "Positions.cpp", 6, PLAN),
            diagnostic(SIM + "Positions.cpp", 7, DRIVE),
            diagnostic(SIM + "Positions.cpp", 9, FLOAT),
        )),
        Case("F2_rust_nested_positions", "F2", ((RUST + "nested.rs", lines(
            "/* outer", "   /* nested */", "   BlackMoon",
            r"   /* C:\cache\asset.bin */", "   Reference/notes", "*/", "let clean = 1;",
        )),), (
            diagnostic(RUST + "nested.rs", 3, PRODUCT),
            diagnostic(RUST + "nested.rs", 4, DRIVE),
            diagnostic(RUST + "nested.rs", 5, PLAN),
        )),
        Case("F2_multiline_raw_positions", "F2", (
            (CPP + "Multiline.cpp", lines(
                'const auto text = R"note(first',
                r"// BlackMoon C:\cache\asset.bin Reference/literal", "/* literal */",
                ')note";', "// Reference/real",
            )),
            (RUST + "multiline.rs", lines(
                'let text = r##"first', r"/* BlackMoon C:\cache\asset.bin .omo */",
                '"# is not the terminator', '"##;', "// heiyue",
            )),
        ), (
            diagnostic(CPP + "Multiline.cpp", 5, PLAN),
            diagnostic(RUST + "multiline.rs", 5, PRODUCT),
        )),
        Case("F3_cpp_quoted_boundaries", "F3", ((SIM + "Quoted.cpp", lines(
            r'const char* text = "a\" // /*"; double afterQuote = 2;',
            r'const char* slash = "\\"; float afterBackslash = 3;',
            r"char quote = '\''; // heiyue",
            r"char doubleQuote = '\"'; // C:\cache\asset.bin",
            r"char slash = '/'; /* Reference/notes */ float afterChar = 4;",
        )),), (
            diagnostic(SIM + "Quoted.cpp", 1, FLOAT),
            diagnostic(SIM + "Quoted.cpp", 2, FLOAT),
            diagnostic(SIM + "Quoted.cpp", 3, PRODUCT),
            diagnostic(SIM + "Quoted.cpp", 4, DRIVE),
            diagnostic(SIM + "Quoted.cpp", 5, PLAN),
            diagnostic(SIM + "Quoted.cpp", 5, FLOAT),
        )),
        Case("F3_cpp_raw_boundaries", "F3", (
            (SIM + "RawBoundaries.cpp", lines(
                r'const auto a = R"tag(// /* " )other" // )tag"; float afterRaw = 1; // BlackMoon',
                r'const auto b = u8R"x(/* // )y")x"; double afterRaw = 2; /* C:\cache\asset.bin */',
            )),
            (CPP + "RawPair.cpp", lines(
                r'const auto a = R"(/*)";', "// Reference/real", r'const auto b = R"(*/)";',
            )),
        ), (
            diagnostic(SIM + "RawBoundaries.cpp", 1, FLOAT),
            diagnostic(SIM + "RawBoundaries.cpp", 1, PRODUCT),
            diagnostic(SIM + "RawBoundaries.cpp", 2, FLOAT),
            diagnostic(SIM + "RawBoundaries.cpp", 2, DRIVE),
            diagnostic(CPP + "RawPair.cpp", 2, PLAN),
        )),
        Case("F3_rust_quotes_chars_lifetimes", "F3", ((RUST + "quoted.rs", lines(
            "fn borrow<'a>(value: &'a str) -> &'a str { value } // BlackMoon",
            r"let quote = '\''; // C:\cache\asset.bin",
            "let double_quote = '\"'; // Reference/notes",
            r'let escaped = "a\" // /* Reference/literal"; // heiyue',
            r'let slash = "\\"; /* E:\cache\asset.bin */',
        )),), (
            diagnostic(RUST + "quoted.rs", 1, PRODUCT),
            diagnostic(RUST + "quoted.rs", 2, DRIVE),
            diagnostic(RUST + "quoted.rs", 3, PLAN),
            diagnostic(RUST + "quoted.rs", 4, PRODUCT),
            diagnostic(RUST + "quoted.rs", 5, DRIVE),
        )),
        Case("F3_rust_raw_boundaries", "F3", ((RUST + "raw_boundaries.rs", lines(
            r'let a = r#"// /* " C:\literal\asset Reference/literal "#; // BlackMoon',
            r'let b = r###" // "## /* "not-end"# "###; /* E:\cache\asset.bin */',
            r'let c = br##"/* Reference/literal */"##; // Reference/real',
        )),), (
            diagnostic(RUST + "raw_boundaries.rs", 1, PRODUCT),
            diagnostic(RUST + "raw_boundaries.rs", 2, DRIVE),
            diagnostic(RUST + "raw_boundaries.rs", 3, PLAN),
        )),
        Case("F3_rust_nested_boundaries", "F3", ((RUST + "nested_boundaries.rs", lines(
            "/* outer", "/* nested */", '"text" // Reference/nested', "*/",
            'let first = "/*"; // heiyue', r'let second = "*/"; // C:\cache\asset.bin',
        )),), (
            diagnostic(RUST + "nested_boundaries.rs", 3, PLAN),
            diagnostic(RUST + "nested_boundaries.rs", 5, PRODUCT),
            diagnostic(RUST + "nested_boundaries.rs", 6, DRIVE),
        )),
        Case("F4_float_after_url", "F4", ((SIM + "Url.cpp",
            'const char* url = "https://example.test/asset"; float value = 1;\n',
        ),), (diagnostic(SIM + "Url.cpp", 1, FLOAT),)),
        Case("F4_real_log_calls", "F4", ((CPP + "Logs.cpp", lines(
            'MG_LOG_E("错误");', 'MG_LOG_W("https://example.test/错误");',
        )),), (
            diagnostic(CPP + "Logs.cpp", 1, LOG), diagnostic(CPP + "Logs.cpp", 2, LOG),
        )),
        Case("F4_forbidden_includes", "F4", (
            (SIM + "Includes.cpp", lines('#include "axmol.h"', "#include <spine/spine.h>")),
            (CONF + "Includes.h", '#include "sim/World.h"\n'),
            (RENDER + "Includes.cpp", '#include "mugen/sim/internal/Rules.h"\n'),
        ), (
            diagnostic(SIM + "Includes.cpp", 1, "core/sim include axmol|spine|imgui"),
            diagnostic(SIM + "Includes.cpp", 2, "core/sim include axmol|spine|imgui"),
            diagnostic(CONF + "Includes.h", 1, "conf include sim"),
            diagnostic(RENDER + "Includes.cpp", 1, "P-7 render/ui include of sim internals"),
        )),
        Case("F4_permitted_code", "F4", (
            (SIM + "Optional.cpp", lines(
                "void inspect() {", "    auto* value = manager.tryGet<Position>(entity);",
                "    if (value == nullptr) { return; }", "}",
            )),
            (RENDER + "Allowed.cpp", '#include "mugen/sim/World.h"\n'),
        )),
        Case("F4_code_tokens_in_comments", "F4", ((SIM + "Commented.cpp", lines(
            "// float double std::function unordered_map", '/* MG_LOG_E("错误"); */',
            '// #include "axmol.h"', "int value = 1;",
        )),)),
        Case("S1_line_endings_eof", None, (
            (SIM + "CrLf.cpp", "\r\n".join((
                "/* harmless", "second line", "*/",
                'const char* url = "https://ok/"; float afterUrl = 1;', r"// C:\last\asset",
            ))),
            (RUST + "bare_cr.rs", "\r".join((
                'let raw = r#"first', r"BlackMoon C:\literal\asset", '"#;', "// Reference/real",
            ))),
        ), (
            diagnostic(SIM + "CrLf.cpp", 4, FLOAT), diagnostic(SIM + "CrLf.cpp", 5, DRIVE),
            diagnostic(RUST + "bare_cr.rs", 4, PLAN),
        )),
        Case("S2_unicode_escapes", None, (
            (CPP + "Unicode.cpp", lines(
                "auto mark = U'😀'; auto slash = u'/'; auto text = u8\"BlackMoon 黑月\";",
                r'auto wide = LR"wide(C:\literal\asset Reference/literal)wide";',
                "// 黑月",
            )),
            (RUST + "unicode.rs", lines(
                r"let mark = '黑'; let face = '\u{1F600}'; let byte = b'/'; // BlackMoon",
                r'let text = b"heiyue \x2f\x2a Reference/literal";',
            )),
        ), (
            diagnostic(CPP + "Unicode.cpp", 3, PRODUCT),
            diagnostic(RUST + "unicode.rs", 1, PRODUCT),
        )),
        Case("S3_multiple_literals", None, (
            (CPP + "Multiple.cpp", r'auto a = "heiyue" "Reference/literal" R"(C:\literal\asset)"; // Reference/real' + "\n"),
            (RUST + "multiple.rs", r'let a = ("BlackMoon", r#"C:\literal\asset"#, r##"Reference/literal"##); // BlackMoon' + "\n"),
        ), (
            diagnostic(CPP + "Multiple.cpp", 1, PLAN),
            diagnostic(RUST + "multiple.rs", 1, PRODUCT),
        )),
        Case("S4_cpp_raw_delimiters", None, ((CPP + "Delimiters.cpp", lines(
            r'auto a = R"abcdefghijklmnop(heiyue )wrong" // C:\literal\asset)abcdefghijklmnop"; // Reference/real',
            r'auto b = UR"a_b-9(/* Reference/literal */ )" )a_b-9"; // BlackMoon',
            r'auto c = uR"(// C:\literal\asset)"; /* Reference/real */',
        )),), (
            diagnostic(CPP + "Delimiters.cpp", 1, PLAN),
            diagnostic(CPP + "Delimiters.cpp", 2, PRODUCT),
            diagnostic(CPP + "Delimiters.cpp", 3, PLAN),
        )),
        Case("S5_rust_hashes_nesting", None, ((RUST + "hashes.rs", lines(
            r'let a = r########"BlackMoon "####### C:\literal\asset /* "########; // Reference/real',
            "/* outer /* middle /* inner /* leaf */ done */ done */ BlackMoon */",
            r'let b = br"C:\literal\asset"; // Reference/real',
        )),), (
            diagnostic(RUST + "hashes.rs", 1, PLAN),
            diagnostic(RUST + "hashes.rs", 2, PRODUCT),
            diagnostic(RUST + "hashes.rs", 3, PLAN),
        )),
        Case("S6_preprocessor_positions", None, ((SIM + "Conditional.cpp", lines(
            "/* introductory", "*/", "#if 0", "float inactive = 1;", "// BlackMoon",
            "#endif", 'const char* url = "https://ok/"; double active = 2;',
        )),), (
            diagnostic(SIM + "Conditional.cpp", 5, PRODUCT),
            diagnostic(SIM + "Conditional.cpp", 7, FLOAT),
        )),
        Case("S7_empty_and_final_comment", None, (
            (CPP + "Empty.cpp", ""),
            (CPP + "Final.cpp", 'const char* text = "/*"; // BlackMoon'),
            (RUST + "final.rs", r'let text = r#"C:\literal\asset"#; // Reference/real'),
        ), (
            diagnostic(CPP + "Final.cpp", 1, PRODUCT),
            diagnostic(RUST + "final.rs", 1, PLAN),
        )),
        Case("S8_rust_lifetime_labels", None, ((RUST + "lifetimes.rs", lines(
            "fn borrow<'src>(value: &'src str) -> &'src str { value } // BlackMoon",
            "'scan: loop { let path = r#\"C:\\literal\\asset\"#; break 'scan; }",
            "let static_text: &'static str = \"heiyue Reference/literal\"; // BlackMoon",
            r"let slash = '\x2f'; let quote = '\"'; // C:\cache\asset.bin",
        )),), (
            diagnostic(RUST + "lifetimes.rs", 1, PRODUCT),
            diagnostic(RUST + "lifetimes.rs", 3, PRODUCT),
            diagnostic(RUST + "lifetimes.rs", 4, DRIVE),
        )),
    )


def canonical_hash(value: object) -> str:
    encoded = json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def fixture_manifest() -> list[dict]:
    return [asdict(case) for case in fixtures()]


def checker_bundle_manifest(checker: Path) -> list[dict]:
    """Identify the destination names and bytes copied by copy_checker."""
    files = {"check_rules.ps1": checker}
    files.update({
        sibling.name: sibling for sibling in checker.parent.iterdir()
        if sibling.is_file() and sibling != checker and sibling.name != "check_rules.ps1"
        and sibling.suffix.lower() in SUPPORT_SUFFIXES
    })
    manifest = []
    for name, path in sorted(files.items()):
        data = path.read_bytes()
        manifest.append({"name": name, "byte_size": len(data), "sha256": hashlib.sha256(data).hexdigest()})
    return manifest


def copy_checker(checker: Path, target: Path) -> None:
    target.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(checker, target / "check_rules.ps1")
    for sibling in sorted(checker.parent.iterdir()):
        if (
            sibling.is_file()
            and sibling != checker
            and sibling.name != "check_rules.ps1"
            and sibling.suffix.lower() in SUPPORT_SUFFIXES
        ):
            shutil.copyfile(sibling, target / sibling.name)


def parse_diagnostics(stdout: str) -> list[Diagnostic]:
    result = []
    for line in ANSI.sub("", stdout).splitlines():
        match = DIAGNOSTIC.fullmatch(line.strip())
        if match:
            result.append(Diagnostic(match[1].replace("\\", "/"), int(match[2]), match[3]))
    return sorted(result)


def output_text(value: str | bytes | None) -> str:
    if isinstance(value, bytes):
        return value.decode("utf-8", errors="replace")
    return value or ""


def default_workspace() -> Path:
    temporary = Path(tempfile.gettempdir()).resolve()
    opencode = temporary / "opencode"
    return opencode if opencode.is_dir() else temporary


def run_case(case: Case, checker: Path, pwsh: str, timeout: float, workspace: Path) -> dict:
    expected = sorted(case.expected)
    expected_exit_code = 1 if expected else 0
    result = {
        "id": case.id,
        "group": case.group,
        "category": "acceptance" if case.group else "stress",
        "expected_exit_code": expected_exit_code,
        "expected_diagnostics": [asdict(item) for item in expected],
        "actual_diagnostics": [],
        "exit_code": None,
        "stdout": "",
        "stderr": "",
        "status": "infrastructure_error",
        "error_origin": "infrastructure",
        "functional_score": None,
        "passed": None,
    }
    try:
        with tempfile.TemporaryDirectory(prefix="rule-lexer-", dir=workspace) as directory:
            root = Path(directory)
            # The server mirror exists even for a client-only case.
            for relative in (
                "AxmolFighter-Client/Source", "AxmolFighter-Server/battle/src",
                "AxmolFighter-Server/battle/tests", "AxmolFighter-Server/game/src",
            ):
                (root / relative).mkdir(parents=True, exist_ok=True)
            script_dir = root / "AxmolFighter-Client/TestsHeadless"
            copy_checker(checker, script_dir)
            for relative, text in case.files:
                target = root / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(text.encode("utf-8"))
            completed = subprocess.run(
                [pwsh, "-NoLogo", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass",
                 "-File", str(script_dir / "check_rules.ps1")],
                cwd=root,
                env={**os.environ, "NO_COLOR": "1", "TERM": "dumb"},
                capture_output=True,
                timeout=timeout,
                check=False,
            )
            result.update(
                exit_code=completed.returncode,
                stdout=output_text(completed.stdout),
                stderr=output_text(completed.stderr),
            )
            actual = parse_diagnostics(result["stdout"])
            result["actual_diagnostics"] = [asdict(item) for item in actual]
            if completed.returncode not in (0, 1) or (completed.returncode == 1 and not actual):
                result["status"] = "checker_error"
                result["error_origin"] = "candidate"
                result["error"] = "Checker did not complete with its documented diagnostic/exit-code contract."
            else:
                result["passed"] = actual == expected and completed.returncode == expected_exit_code
                result["functional_score"] = int(result["passed"])
                result["error_origin"] = None
                result["status"] = "passed" if result["passed"] else "failed"
    except subprocess.TimeoutExpired as error:
        result.update(
            status="timeout", stdout=output_text(error.stdout), stderr=output_text(error.stderr),
            error_origin="parent_classifies_timeout",
            error=f"Checker exceeded {timeout:g} seconds.",
        )
    except (OSError, shutil.Error) as error:
        result["error"] = f"{type(error).__name__}: {error}"
    return result


def evaluate(
    checker: Path, *, pwsh: str = "pwsh", timeout: float = 15.0,
    workspace: Path | None = None,
) -> dict:
    """Public evaluator API. Only the CLI writes the requested JSON report."""
    checker = checker.expanduser().resolve()
    workspace = default_workspace() if workspace is None else workspace.expanduser().resolve()
    report = {
        "schema_version": 1,
        "task_id": TASK_SPEC["id"],
        "task_spec_sha256": canonical_hash(TASK_SPEC),
        "suite_sha256": canonical_hash(fixture_manifest()),
        "checker": str(checker),
        "checker_sha256": None,
        "checker_bundle": [],
        "checker_bundle_sha256": None,
        "pwsh": pwsh,
        "timeout_seconds": timeout,
        "workspace": str(workspace),
        "status": "infrastructure_error",
        "score": None,
        "max_score": 4,
        "groups": [],
        "cases": [],
        "stress_ids": [case.id for case in fixtures() if case.group is None],
    }
    try:
        if not checker.is_file():
            raise FileNotFoundError(f"Checker is not a file: {checker}")
        executable = shutil.which(pwsh)
        if executable is None:
            raise FileNotFoundError(f"PowerShell executable not found: {pwsh}")
        if timeout <= 0 or not timeout < float("inf"):
            raise ValueError("Timeout must be finite and greater than zero.")
        workspace.mkdir(parents=True, exist_ok=True)
        report["checker_sha256"] = hashlib.sha256(checker.read_bytes()).hexdigest()
        report["checker_bundle"] = checker_bundle_manifest(checker)
        report["checker_bundle_sha256"] = canonical_hash(report["checker_bundle"])
        report["pwsh"] = executable
        report["cases"] = [
            run_case(case, checker, executable, timeout, workspace) for case in fixtures()
        ]
    except (OSError, ValueError) as error:
        report["error"] = f"{type(error).__name__}: {error}"

    for group in TASK_SPEC["groups"]:
        members = [case for case in report["cases"] if case["group"] == group["id"]]
        measured = bool(members) and all(case["functional_score"] is not None for case in members)
        passed = all(case["passed"] for case in members) if measured else None
        report["groups"].append({
            "id": group["id"], "requirement": group["requirement"],
            "case_ids": [case.id for case in fixtures() if case.group == group["id"]],
            "passed": passed, "points": int(passed) if measured else None, "max_points": 1,
        })
    stress = [case for case in report["cases"] if case["category"] == "stress"]
    report["stress"] = {
        "passed": sum(case["passed"] is True for case in stress),
        "measured": sum(case["functional_score"] is not None for case in stress),
        "total": len(report["stress_ids"]),
        "failed_ids": [case["id"] for case in stress if case["passed"] is False],
        "error_ids": [case["id"] for case in stress if case["functional_score"] is None],
    }
    errors = [
        {"id": case["id"], "status": case["status"], "error_origin": case["error_origin"],
         "error": case.get("error", "")}
        for case in report["cases"]
        if case["status"] not in ("passed", "failed")
    ]
    report["errors"] = errors
    if all(group["points"] is not None for group in report["groups"]):
        report["score"] = sum(group["points"] for group in report["groups"])
    if not errors and "error" not in report:
        report["status"] = "completed"
    elif errors:
        statuses = {error["status"] for error in errors}
        report["status"] = next(
            status for status in ("infrastructure_error", "timeout", "checker_error")
            if status in statuses
        )
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    command = commands.add_parser("evaluate", help="Run the fixture suite against a checker bundle.")
    command.add_argument("--checker", type=Path, required=True)
    command.add_argument("--output", type=Path, required=True)
    command.add_argument("--pwsh", default="pwsh")
    command.add_argument("--timeout", type=float, default=15.0)
    command.add_argument("--workspace", type=Path)
    args = parser.parse_args(argv)
    report = evaluate(args.checker, pwsh=args.pwsh, timeout=args.timeout, workspace=args.workspace)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": report["status"], "score": report["score"], "max_score": report["max_score"],
        "stress": report["stress"], "output": str(args.output),
    }, ensure_ascii=False))
    if report["status"] == "infrastructure_error":
        return 2
    if report["status"] in ("checker_error", "timeout"):
        return 1
    return 0 if report["score"] == report["max_score"] else 1


if __name__ == "__main__":
    sys.exit(main())
