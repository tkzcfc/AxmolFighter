#!/usr/bin/env python3
"""Check bounded system/registry structure without compiling C++.

This is a lexical check of the documented, unqualified void runXxx(World&)
signatures and four named X-macros, not a C++ parser or preprocessor. It does
not infer header accuracy, rule ownership, purity, or snapshot completeness.
Exit codes: 0 clean, 1 rule violations, 2 invalid input or invocation.
"""

from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
import re
import sys


MUGEN = Path("AxmolFighter-Client/Source/mugen")
SYSTEMS = MUGEN / "sim/Systems.h"
REGISTRIES = {
    "MG_COMPONENT_LIST": MUGEN / "sim/Components.h",
    "MG_SINGLETON_LIST": MUGEN / "sim/Singletons.h",
    "MG_CONFIG_TABLES": MUGEN / "conf/ConfigTables.h",
    "MG_DERIVED_TABLES": MUGEN / "conf/ConfigTables.h",
}
IDENTIFIER = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
RUN_NAME = re.compile(r"run[A-Za-z_][A-Za-z0-9_]*")
RAW_START = re.compile(r'(?:u8|u|U|L)?R"([^ ()\\\t\r\n]{0,16})\(')
QUOTE_START = re.compile(r"(?:u8|u|U|L)?([\"'])")
NUMBER = re.compile(r"[0-9][A-Za-z0-9_'.]*")
FORMAT_GUARD = re.compile(r"//\s*clang-format\s+(off|on)\s*")
HEADER_MARKERS = (
    ("schedule", re.compile(r"\[[^\]\r\n]+\]")),
    ("reads", re.compile(r"读\s*[:：]")),
    ("writes", re.compile(r"写\s*[:：]")),
    ("consumes", re.compile(r"消费\s*[:：]")),
    ("produces", re.compile(r"产生\s*[:：]")),
)


@dataclass(frozen=True, order=True)
class Diagnostic:
    path: str
    line: int
    rule: str

    def __str__(self) -> str:
        return f"{self.path}:{self.line}: {self.rule}"


class InputError(Exception):
    """A source tree cannot be checked, rather than violating a source rule."""


@dataclass(frozen=True)
class Token:
    value: str
    line: int
    kind: str = "code"
    offset: int = 0


def tokenize(text: str) -> list[Token]:
    """Keep literals atomic and comments separate, retaining physical lines."""
    tokens = []
    index = 0
    line = 1
    while index < len(text):
        char = text[index]
        if char.isspace():
            line += char == "\n"
            index += 1
            continue
        start = index
        kind = "code"
        if text.startswith("//", index):
            end = text.find("\n", index + 2)
            index = len(text) if end < 0 else end
            kind = "comment"
        elif text.startswith("/*", index):
            end = text.find("*/", index + 2)
            index = len(text) if end < 0 else end + 2
            kind = "comment"
        elif match := RAW_START.match(text, index):
            terminator = ")" + match[1] + '"'
            end = text.find(terminator, match.end())
            index = len(text) if end < 0 else end + len(terminator)
            kind = "literal"
        elif match := QUOTE_START.match(text, index):
            index = match.end()
            while index < len(text):
                if text[index] == "\\":
                    index += 2
                elif text[index] == match[1]:
                    index += 1
                    break
                else:
                    index += 1
            kind = "literal"
        elif match := NUMBER.match(text, index):
            # Digit separators must not be mistaken for character literals.
            index = match.end()
        elif match := IDENTIFIER.match(text, index):
            index = match.end()
        else:
            index += 1
        value = text[start:index]
        tokens.append(Token(value, line, kind, start))
        line += value.count("\n")
    return tokens


@dataclass(frozen=True)
class Source:
    path: str
    lines: tuple[str, ...]
    tokens: tuple[Token, ...]

    @property
    def code(self) -> list[Token]:
        return [token for token in self.tokens if token.kind != "comment"]


def load_source(root: Path, relative: Path) -> Source:
    try:
        text = (root / relative).read_text(encoding="utf-8-sig")
    except FileNotFoundError as error:
        raise InputError(f"{relative.as_posix()}:1: input-error: required source is missing") from error
    except (OSError, UnicodeError) as error:
        raise InputError(f"{relative.as_posix()}:1: input-error: cannot read UTF-8 source") from error
    return Source(relative.as_posix(), tuple(text.splitlines()), tuple(tokenize(text)))


def check_header(source: Source) -> list[Diagnostic]:
    header = []
    for token in source.tokens:
        if token.kind != "comment" or token.line > 8:
            continue
        for offset, text in enumerate(token.value.splitlines()):
            if token.line + offset <= 8:
                # Accept both line comments and the equivalent block header.
                header.append(re.sub(r"^\s*(?://|/\*|\*)\s*", "", text).strip())
    return [
        Diagnostic(source.path, 1, f"system-header: missing {label} marker in first 8 lines")
        for label, pattern in HEADER_MARKERS
        if not any(pattern.match(text) for text in header)
    ]


def entries(source: Source, terminator: str) -> list[tuple[str, int]]:
    """Recognize only the documented one-World-reference signature and ending."""
    code = source.code
    directive_lines = set()
    continued = False
    for number, text in enumerate(source.lines, 1):
        if continued or text.lstrip().startswith("#"):
            directive_lines.add(number)
            continued = text.rstrip().endswith("\\")
        else:
            continued = False
    result = []
    for index, token in enumerate(code):
        if token.value != "void" or token.line in directive_lines:
            continue
        tail = code[index + 1:index + 9]
        if len(tail) < 6 or not RUN_NAME.fullmatch(tail[0].value):
            continue
        if [part.value for part in tail[1:4]] != ["(", "World", "&"]:
            continue
        end = 4
        if IDENTIFIER.fullmatch(tail[end].value):
            end += 1
        if [part.value for part in tail[end:end + 2]] == [")", terminator]:
            result.append((tail[0].value, token.line))
    return result


def check_system_entries(declarations: Source, systems: list[Source]) -> list[Diagnostic]:
    declared = defaultdict(list)
    defined = defaultdict(list)
    for name, line in entries(declarations, ";"):
        declared[name].append((declarations.path, line))
    for source in systems:
        for name, line in entries(source, "{"):
            defined[name].append((source.path, line))
    diagnostics = []
    for name in sorted(declared.keys() | defined.keys()):
        for path, line in declared[name][1:]:
            diagnostics.append(Diagnostic(path, line, f"system-entry: duplicate declaration of {name}(World&)"))
        for path, line in defined[name][1:]:
            diagnostics.append(Diagnostic(path, line, f"system-entry: duplicate definition of {name}(World&)"))
        if not defined[name]:
            path, line = declared[name][0]
            diagnostics.append(Diagnostic(path, line, f"system-entry: missing definition of {name}(World&)"))
        if not declared[name]:
            path, line = defined[name][0]
            diagnostics.append(Diagnostic(path, line, f"system-entry: orphan definition of {name}(World&)"))
    return diagnostics


def format_regions(source: Source) -> list[tuple[int, int]]:
    regions = []
    start = None
    for token in source.tokens:
        if token.kind != "comment" or not (match := FORMAT_GUARD.fullmatch(token.value)):
            continue
        if match[1] == "off":
            if start is None:
                start = token.line
        elif start is not None:
            regions.append((start, token.line))
            start = None
    return regions


def complete_arguments(tokens: list[Token]) -> tuple[str, ...] | None:
    """Balance the registry's parentheses, template angles, braces and brackets.

    Compare the entire argument token sequence, never just a type family or a
    table name. Literals retain their contents; comments/spacing are ignored.
    Angle brackets here denote templates, not arbitrary C++ expressions.
    """
    if len(tokens) < 4 or [token.value for token in tokens[:2]] != ["X", "("]:
        return None
    closing = {"(": ")", "[": "]", "{": "}", "<": ">"}
    stack = [")"]
    argument_start = 2
    for index in range(2, len(tokens)):
        token = tokens[index]
        value = token.value
        if token.kind == "literal":
            continue
        if value in closing:
            stack.append(closing[value])
        elif value in closing.values():
            if not stack or value != stack.pop():
                return None
            if not stack:
                if index != len(tokens) - 1 or index == argument_start:
                    return None
                return tuple(token.value for token in tokens[2:-1])
        elif value == "," and len(stack) == 1:
            if index == argument_start:
                return None
            argument_start = index + 1
    return None


def check_registry(source: Source, name: str) -> tuple[list[tuple[tuple[str, ...], int]], list[Diagnostic]]:
    code = source.code
    definitions = [
        index for index in range(len(code) - 2)
        if [token.value for token in code[index:index + 3]] == ["#", "define", name]
    ]
    if not definitions:
        return [], [Diagnostic(source.path, 1, f"registry-definition: missing {name}")]
    diagnostics = [
        Diagnostic(source.path, code[index].line, f"registry-definition: duplicate definition of {name}")
        for index in definitions[1:]
    ]
    index = definitions[0]
    start = code[index].line
    end = start
    while end <= len(source.lines) and source.lines[end - 1].rstrip().endswith("\\"):
        end += 1
    if end > len(source.lines):
        diagnostics.append(Diagnostic(source.path, start, f"registry-definition: unterminated continuation in {name}"))
        end = len(source.lines)
    if not any(off < start and end < on for off, on in format_regions(source)):
        diagnostics.append(Diagnostic(source.path, start, f"registry-format: {name} must be inside clang-format off/on"))
    signature = code[index:index + 6]
    if (
        [token.value for token in signature] != ["#", "define", name, "(", "X", ")"]
        or any(token.line != start for token in signature)
        # Whitespace/comments here define an object-like macro, not a callback macro.
        or signature[2].offset + len(name) != signature[3].offset
    ):
        diagnostics.append(Diagnostic(source.path, start, f"registry-definition: expected {name}(X)"))
        return [], diagnostics
    rows = defaultdict(list)
    for token in code[index + 6:]:
        if token.line > end:
            break
        rows[token.line].append(token)
    result = []
    seen = {}
    for line, tokens in sorted(rows.items()):
        if tokens[-1].value == "\\" and source.lines[line - 1].rstrip().endswith("\\"):
            tokens = tokens[:-1]
        if not tokens:
            continue
        arguments = complete_arguments(tokens)
        if arguments is None:
            diagnostics.append(Diagnostic(source.path, line, f"registry-entry: {name} requires one complete X(...) per physical line"))
            continue
        result.append((arguments, line))
        if arguments in seen:
            diagnostics.append(Diagnostic(source.path, line, f"registry-duplicate: duplicate complete entry in {name} (first at line {seen[arguments]})"))
        else:
            seen[arguments] = line
    if not result and not any(item.rule.startswith("registry-entry:") for item in diagnostics):
        diagnostics.append(Diagnostic(source.path, start, f"registry-entry: {name} has no complete X(...) entry"))
    return result, diagnostics


def check(root: Path) -> list[Diagnostic]:
    if not root.is_dir():
        raise InputError(".:1: input-error: root is not a directory")
    required = sorted({SYSTEMS, *REGISTRIES.values()})
    sources = {relative: load_source(root, relative) for relative in required}
    try:
        paths = sorted((root / MUGEN / "sim").rglob("*System.cpp"))
    except OSError as error:
        raise InputError(f"{MUGEN.as_posix()}/sim:1: input-error: cannot enumerate systems") from error
    systems = [load_source(root, path.relative_to(root)) for path in paths if path.is_file()]
    diagnostics = [item for source in systems for item in check_header(source)]
    diagnostics.extend(check_system_entries(sources[SYSTEMS], systems))
    registries = {}
    for name, relative in REGISTRIES.items():
        registries[name], findings = check_registry(sources[relative], name)
        diagnostics.extend(findings)
    config = {arguments for arguments, _ in registries["MG_CONFIG_TABLES"]}
    for arguments, line in registries["MG_DERIVED_TABLES"]:
        if arguments not in config:
            diagnostics.append(Diagnostic(
                REGISTRIES["MG_DERIVED_TABLES"].as_posix(), line,
                "registry-subset: MG_DERIVED_TABLES entry is absent from MG_CONFIG_TABLES",
            ))
    return sorted(diagnostics)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1], help="Repository or synthetic fixture root.")
    args = parser.parse_args(argv)
    try:
        diagnostics = check(args.root.expanduser().resolve())
    except InputError as error:
        print(error, file=sys.stderr)
        return 2
    for diagnostic in diagnostics:
        print(diagnostic)
    return int(bool(diagnostics))


if __name__ == "__main__":
    sys.exit(main())
