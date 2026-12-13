"""Explicit positive/negative structural oracles over disposable source trees."""

from __future__ import annotations

from contextlib import redirect_stderr, redirect_stdout
import importlib.util
import io
from pathlib import Path
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "check_structure.py"
SPEC = importlib.util.spec_from_file_location("check_structure", SCRIPT)
assert SPEC is not None and SPEC.loader is not None
structure = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = structure
SPEC.loader.exec_module(structure)

SIM = "AxmolFighter-Client/Source/mugen/sim/"
CONFIG = "AxmolFighter-Client/Source/mugen/conf/ConfigTables.h"
SYSTEM = SIM + "domain/AlphaSystem.cpp"
COMPONENTS = SIM + "Components.h"
SINGLETONS = SIM + "Singletons.h"
HEADER = "// [4.3a] Any name\n// 读：state\n// 写：state\n// 消费：requests\n// 产生：events\n"


def registry(name: str, *rows: str) -> str:
    return "\n".join((
        "// clang-format off",
        f"#define {name}(X) \\",
        *("    " + row + (" \\" if index + 1 < len(rows) else "") for index, row in enumerate(rows)),
        "// clang-format on",
        "",
    ))


class Fixture(unittest.TestCase):
    def setUp(self) -> None:
        parent = Path(tempfile.gettempdir())
        opencode = parent / "opencode"
        self.temporary = tempfile.TemporaryDirectory(prefix="structure-fixture-", dir=opencode if opencode.is_dir() else parent)
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.rows = {
            "MG_COMPONENT_LIST": ("X(Position)",),
            "MG_SINGLETON_LIST": ("X(EventQueue<SpawnEvent>)",),
            "MG_CONFIG_TABLES": ("X(base, BaseRow, Key)", "X(derived, DerivedRow, Key)"),
            "MG_DERIVED_TABLES": ("X(derived, DerivedRow, Key)",),
        }
        self.put(SIM + "Systems.h", "void runAlpha(World&);\n")
        self.put(SYSTEM, HEADER + "void runAlpha(World& world) {}\n")
        self.write_registries()

    def put(self, path: str, text: str) -> None:
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(text.encode("utf-8"))

    def write_registries(self) -> None:
        self.put(COMPONENTS, registry("MG_COMPONENT_LIST", *self.rows["MG_COMPONENT_LIST"]))
        self.put(SINGLETONS, registry("MG_SINGLETON_LIST", *self.rows["MG_SINGLETON_LIST"]))
        self.put(CONFIG, registry("MG_CONFIG_TABLES", *self.rows["MG_CONFIG_TABLES"]) + "\n" + registry("MG_DERIVED_TABLES", *self.rows["MG_DERIVED_TABLES"]))

    def assert_findings(self, *expected: tuple[str, int, str]) -> None:
        actual = [(item.path, item.line, item.rule) for item in structure.check(self.root)]
        self.assertEqual(actual, list(expected))


class HeaderTests(Fixture):
    def test_small_complete_tree_has_no_content_count_requirement(self) -> None:
        self.assert_findings()

    def test_header_ending_exactly_on_line_eight_is_valid(self) -> None:
        self.put(SYSTEM, "\n\n\n" + HEADER + "void runAlpha(World&) {}\n")
        self.assert_findings()

    def test_marker_on_line_nine_is_too_late(self) -> None:
        self.put(SYSTEM, "\n\n\n\n" + HEADER + "void runAlpha(World&) {}\n")
        self.assert_findings((SYSTEM, 1, "system-header: missing produces marker in first 8 lines"))

    def test_each_header_marker_is_required(self) -> None:
        for text, label in (
            ("[4.3a]", "schedule"), ("读：", "reads"), ("写：", "writes"),
            ("消费：", "consumes"), ("产生：", "produces"),
        ):
            with self.subTest(marker=label):
                self.put(SYSTEM, HEADER.replace(text, "omitted") + "void runAlpha(World&) {}\n")
                self.assert_findings((SYSTEM, 1, f"system-header: missing {label} marker in first 8 lines"))

    def test_mixed_whitespace_block_comments_and_non_numeric_labels(self) -> None:
        self.put(SYSTEM, "\n".join((
            " /* [4.3s] An arbitrary system", "  * 读 : state", "  * 写：state",
            "  * 消费 : requests", "  * 产生：events */", "void runAlpha(World&) {}", "",
        )))
        self.assert_findings()

    def test_literal_markers_cannot_satisfy_comment_header(self) -> None:
        self.put(SYSTEM, 'const auto text = "[4.3a] 读： 写： 消费： 产生：";\nvoid runAlpha(World&) {}\n')
        self.assert_findings(
            (SYSTEM, 1, "system-header: missing consumes marker in first 8 lines"),
            (SYSTEM, 1, "system-header: missing produces marker in first 8 lines"),
            (SYSTEM, 1, "system-header: missing reads marker in first 8 lines"),
            (SYSTEM, 1, "system-header: missing schedule marker in first 8 lines"),
            (SYSTEM, 1, "system-header: missing writes marker in first 8 lines"),
        )


class EntryTests(Fixture):
    def test_multiline_signatures_and_multiple_entries_per_file(self) -> None:
        self.put(SIM + "Systems.h", "void /* declaration */ runAlpha ( World & named );\nvoid runBeta(\nWorld&\n);\n")
        self.put(SYSTEM, HEADER + "void /* definition */ runAlpha(\nWorld & world\n) /* body */\n{}\nvoid runBeta(World&) {}\n")
        self.assert_findings()

    def test_comments_literals_calls_and_forward_declarations_are_not_definitions(self) -> None:
        self.put(SIM + "Systems.h", "\n".join((
            "// void runComment(World&);", 'auto text = "void runString(World&);";',
            'auto raw = u8R"note(void runRaw(World&);)note";', "void runAlpha(World&);", "",
        )))
        self.put(SYSTEM, HEADER + "\n".join((
            "/* void runComment(World&) {} */",
            'auto text = "void runString(World&) { // /*";',
            'auto raw = LR"note(first', "void runRaw(World&) {}", ')note";',
            "char quote = '\\'';", "auto mask = 1'000;",
            "void runForward(World&);", "void helper(World& world) { runOnlyCall(world); }",
            "void runExtraArgument(World&, int) {}", "void runConst(const World&) {}",
            "void runAlpha(World& world) {}", "",
        )))
        self.assert_findings()

    def test_preprocessor_definition_cannot_impersonate_an_entry(self) -> None:
        self.put(SYSTEM, HEADER + "#define DEFINE_RUN void runMacro(World&) { }\nvoid runAlpha(World&) {}\n")
        self.assert_findings()

    def test_forward_declaration_and_call_do_not_fill_missing_definition(self) -> None:
        self.put(SYSTEM, HEADER + "void runAlpha(World&);\nvoid helper(World& world) { runAlpha(world); }\n")
        self.assert_findings((SIM + "Systems.h", 1, "system-entry: missing definition of runAlpha(World&)"))

    def test_orphan_definition(self) -> None:
        self.put(SIM + "Systems.h", "class World;\n")
        self.assert_findings((SYSTEM, 6, "system-entry: orphan definition of runAlpha(World&)"))

    def test_duplicate_declaration(self) -> None:
        self.put(SIM + "Systems.h", "void runAlpha(World&);\nvoid runAlpha(World & world);\n")
        self.assert_findings((SIM + "Systems.h", 2, "system-entry: duplicate declaration of runAlpha(World&)"))

    def test_repeated_definition_in_one_file(self) -> None:
        self.put(SYSTEM, HEADER + "void runAlpha(World&) {}\nvoid runAlpha(World & world) {}\n")
        self.assert_findings((SYSTEM, 7, "system-entry: duplicate definition of runAlpha(World&)"))

    def test_repeated_definition_across_nested_system_files(self) -> None:
        other = SIM + "nested/deeper/BetaSystem.cpp"
        self.put(other, HEADER + "void runAlpha(World&) {}\n")
        self.assert_findings((other, 6, "system-entry: duplicate definition of runAlpha(World&)"))

    def test_equal_duplicate_multisets_still_reject_duplicates(self) -> None:
        self.put(SIM + "Systems.h", "void runAlpha(World&);\nvoid runAlpha(World&);\n")
        self.put(SYSTEM, HEADER + "void runAlpha(World&) {}\nvoid runAlpha(World&) {}\n")
        self.assert_findings(
            (SIM + "Systems.h", 2, "system-entry: duplicate declaration of runAlpha(World&)"),
            (SYSTEM, 7, "system-entry: duplicate definition of runAlpha(World&)"),
        )


class RegistryTests(Fixture):
    def test_repeated_family_and_different_complete_arguments_are_valid(self) -> None:
        self.rows["MG_SINGLETON_LIST"] = ("X(EventQueue<SpawnEvent>)", "X(EventQueue<DeathEvent>)")
        self.rows["MG_CONFIG_TABLES"] = ("X(derived, DerivedRow, Key)", "X(derived, OtherRow, Key)")
        self.write_registries()
        self.assert_findings()

    def test_nested_template_commas_braces_parentheses_and_comments(self) -> None:
        self.rows["MG_COMPONENT_LIST"] = ("X(Wrapper<std::pair<Left, Right>>)",)
        self.rows["MG_SINGLETON_LIST"] = ("X(EventQueue<std::pair<SpawnEvent, DeathEvent>>)",)
        self.rows["MG_CONFIG_TABLES"] = ('X(derived, Row<std::pair<Left, Right>>, Key{(1), Values[2], "a,b"})',)
        self.rows["MG_DERIVED_TABLES"] = ('X( derived /* type */, Row < std::pair < Left,Right > >, Key { (1), Values [2], "a,b" } )',)
        self.write_registries()
        self.assert_findings()

    def test_literal_argument_whitespace_is_significant(self) -> None:
        self.rows["MG_CONFIG_TABLES"] = ('X(derived, DerivedRow, Key{"a b"})', 'X(derived, DerivedRow, Key{"ab"})')
        self.rows["MG_DERIVED_TABLES"] = ('X(derived, DerivedRow, Key{"a b"})',)
        self.write_registries()
        self.assert_findings()

    def test_complete_argument_duplicates_in_each_registry(self) -> None:
        cases = (
            ("MG_COMPONENT_LIST", COMPONENTS, "X(Position)", "X( Position /* same */ )"),
            ("MG_SINGLETON_LIST", SINGLETONS, "X(EventQueue<SpawnEvent>)", "X( EventQueue < SpawnEvent > )"),
            ("MG_CONFIG_TABLES", CONFIG, "X(derived, DerivedRow, Key)", "X( derived, DerivedRow /* same */, Key )"),
            ("MG_DERIVED_TABLES", CONFIG, "X(derived, DerivedRow, Key)", "X( derived , DerivedRow, Key )"),
        )
        original = self.rows.copy()
        for name, path, first, second in cases:
            with self.subTest(registry=name):
                self.rows = original.copy()
                self.rows[name] = (first, second)
                self.write_registries()
                if name == "MG_DERIVED_TABLES":
                    self.assert_findings((path, 10, "registry-duplicate: duplicate complete entry in MG_DERIVED_TABLES (first at line 9)"))
                else:
                    self.assert_findings((path, 4, f"registry-duplicate: duplicate complete entry in {name} (first at line 3)"))

    def test_comment_only_rows_and_fake_definitions_are_ignored(self) -> None:
        self.put(COMPONENTS, "\n".join((
            'auto literal = R"tag(#define MG_COMPONENT_LIST(X) X(Fake))tag";',
            "/* #define MG_COMPONENT_LIST(X) X(Fake) */",
            "// clang-format off", "#define MG_COMPONENT_LIST(X) \\",
            "    /* X(Ignored) */ \\", "    X( Position /* real */ )", "// clang-format on", "",
        )))
        self.assert_findings()

    def test_format_guard_requires_both_off_and_on_comments(self) -> None:
        cases = (
            ("#define MG_COMPONENT_LIST(X) \\\n    X(Position)\n// clang-format on\n", 1),
            ("// clang-format off\n#define MG_COMPONENT_LIST(X) \\\n    X(Position)\n", 2),
            ('auto off = "// clang-format off";\n#define MG_COMPONENT_LIST(X) \\\n    X(Position)\nauto on = "// clang-format on";\n', 2),
        )
        for text, line in cases:
            with self.subTest(text=text):
                self.put(COMPONENTS, text)
                self.assert_findings((COMPONENTS, line, "registry-format: MG_COMPONENT_LIST must be inside clang-format off/on"))

    def test_format_guards_tolerate_spacing(self) -> None:
        self.put(COMPONENTS, " //\tclang-format   off\n#  define MG_COMPONENT_LIST( X ) \\\n\tX ( Position )\n // clang-format\ton\n")
        self.assert_findings()

    def test_macro_name_must_be_adjacent_to_opening_parenthesis(self) -> None:
        for separator in (" ", "\t", "\n", "\\\n", "/**/", "/* comment */", "// comment\n"):
            with self.subTest(separator=separator):
                self.put(COMPONENTS, registry("MG_COMPONENT_LIST", "X(Position)").replace(
                    "MG_COMPONENT_LIST(X)", f"MG_COMPONENT_LIST{separator}(X)",
                ))
                self.assert_findings((COMPONENTS, 2, "registry-definition: expected MG_COMPONENT_LIST(X)"))

    def test_comments_elsewhere_in_macro_signature_are_allowed(self) -> None:
        self.put(COMPONENTS, registry("MG_COMPONENT_LIST", "X ( Position )").replace(
            "#define MG_COMPONENT_LIST(X)", "# /* directive */ define /* name */ MG_COMPONENT_LIST( /* parameter */ X )",
        ))
        self.assert_findings()

    def test_two_complete_entries_on_one_line_are_rejected(self) -> None:
        self.put(COMPONENTS, registry("MG_COMPONENT_LIST", "X(Position) X(Velocity)"))
        self.assert_findings((COMPONENTS, 3, "registry-entry: MG_COMPONENT_LIST requires one complete X(...) per physical line"))

    def test_entry_split_across_physical_lines_is_rejected(self) -> None:
        self.put(COMPONENTS, "// clang-format off\n#define MG_COMPONENT_LIST(X) \\\n    X( \\\n      Position)\n// clang-format on\n")
        self.assert_findings(
            (COMPONENTS, 3, "registry-entry: MG_COMPONENT_LIST requires one complete X(...) per physical line"),
            (COMPONENTS, 4, "registry-entry: MG_COMPONENT_LIST requires one complete X(...) per physical line"),
        )

    def test_malformed_macro_rows(self) -> None:
        for row in ("Y(Position)", "X()", "X(Position", "X(Position))", "X(EventQueue<SpawnEvent)", "X(Key{one, two])", "X(one,,two)", "X(one,)", "X(Position) trailing"):
            with self.subTest(row=row):
                self.put(COMPONENTS, registry("MG_COMPONENT_LIST", row))
                self.assert_findings((COMPONENTS, 3, "registry-entry: MG_COMPONENT_LIST requires one complete X(...) per physical line"))

    def test_missing_macro_and_invalid_callback_signature(self) -> None:
        self.put(COMPONENTS, "// MG_COMPONENT_LIST is mentioned but not defined.\n")
        self.assert_findings((COMPONENTS, 1, "registry-definition: missing MG_COMPONENT_LIST"))
        self.put(COMPONENTS, registry("MG_COMPONENT_LIST", "X(Position)").replace("MG_COMPONENT_LIST(X)", "MG_COMPONENT_LIST(Y)"))
        self.assert_findings((COMPONENTS, 2, "registry-definition: expected MG_COMPONENT_LIST(X)"))

    def test_duplicate_macro_definition(self) -> None:
        block = registry("MG_COMPONENT_LIST", "X(Position)")
        self.put(COMPONENTS, block + "\n" + block)
        self.assert_findings((COMPONENTS, 7, "registry-definition: duplicate definition of MG_COMPONENT_LIST"))

    def test_unterminated_continuation(self) -> None:
        self.put(COMPONENTS, "// clang-format off\n#define MG_COMPONENT_LIST(X) \\\n    X(Position) \\\n")
        self.assert_findings(
            (COMPONENTS, 2, "registry-definition: unterminated continuation in MG_COMPONENT_LIST"),
            (COMPONENTS, 2, "registry-format: MG_COMPONENT_LIST must be inside clang-format off/on"),
        )

    def test_derived_subset_compares_all_arguments(self) -> None:
        for entry in ("X(absent, DerivedRow, Key)", "X(derived, OtherRow, Key)", "X(derived, DerivedRow, OtherKey)"):
            with self.subTest(entry=entry):
                self.rows["MG_DERIVED_TABLES"] = (entry,)
                self.write_registries()
                self.assert_findings((CONFIG, 9, "registry-subset: MG_DERIVED_TABLES entry is absent from MG_CONFIG_TABLES"))


class TokenPolicyTests(Fixture):
    """Finite lexical contracts, with independent accepted and rejected snippets."""

    def policies(self, path: str, text: str) -> list[tuple[int, str]]:
        source = structure.Source(path, tuple(text.splitlines()), tuple(structure.tokenize(text)))
        return [(item.line, item.rule) for item in structure.check_token_policies(source)]

    def test_root_registration_recovery_and_history_read_sites(self) -> None:
        for file, function, body in (
            ("buff/AbilityRules.cpp", "registerRoot", "ability->rootEffects.push_back(entity);"),
            ("buff/BuffOps.cpp", "recoverAbilityRoots", "ability->rootEffects.clear();"),
            ("buff/BuffOps.cpp", "finishAbility", "roots = ability->rootEffects;"),
            ("buff/AbilityRules.cpp", "containsRoot", "return ability->rootEffects.end();"),
        ):
            with self.subTest(file=file, function=function):
                self.assertEqual(self.policies(SIM + file, f"void {function}(World& world) {{ {body} }}"), [])
        self.assertEqual(self.policies(SIM + "buff/BuffComponents.h",
                                     "std::vector<Entity> rootEffects{}; MG_REFLECT(A, rootEffects)"), [])
        self.assertEqual(self.policies(SIM + "buff/AbilityRules.cpp",
                                     "void registerRoot() { a->rootEffects\n . push_back\n (entity); }"), [])

    def test_root_same_mutations_wrong_file_or_function_fail(self) -> None:
        for file, function, body in (
            ("buff/Other.cpp", "registerRoot", "a.rootEffects.push_back(e);"),
            ("buff/AbilityRules.cpp", "other", "a.rootEffects.push_back(e);"),
            ("buff/BuffOps.cpp", "other", "a.rootEffects.clear();"),
            ("buff/Other.cpp", "recoverAbilityRoots", "a.rootEffects.clear();"),
            ("buff/BuffOps.cpp", "recoverAbilityRoots", "a.rootEffects.erase(it);"),
        ):
            with self.subTest(file=file, body=body):
                self.assertEqual(self.policies(SIM + file, f"void {function}() {{ {body} }}"), [
                    (1, "ability-owner: rootEffects mutation outside exact owner")])
        self.assertEqual(self.policies(SIM + "other.cpp", "auto roots = a.rootEffects;"), [
            (1, "ability-owner: rootEffects occurrence outside named owners")])
        self.assertEqual(self.policies(SIM + "buff/BuffOps.cpp", "void f() { a.rootEffects = {}; }"), [
            (1, "ability-owner: rootEffects assignment is not an authorized mutation")])

    def test_root_owner_name_in_declaration_or_call_does_not_authorize(self) -> None:
        text = "void registerRoot(); void other() { registerRoot(); a.rootEffects.push_back(e); }"
        self.assertEqual(self.policies(SIM + "buff/AbilityRules.cpp", text), [
            (1, "ability-owner: rootEffects mutation outside exact owner")])

    def test_spawn_authorized_drain_cancel_and_frame_reset(self) -> None:
        queue = "world.ecs().singleton<EventQueue<SpawnRequest>>()"
        cases = (
            ("life/EntityFactory.cpp", "spawnFlush", f"auto& items = {queue}.items; request = std::move(items.front()); items.erase(items.begin());"),
            ("buff/BuffOps.cpp", "cancelAbilityRoots", f"std::erase_if({queue}.items, [](const SpawnRequest& r) {{ return true; }});"),
            ("frame/FlushSystem.cpp", "clearEventQueues", f"{queue}.clear();"),
        )
        for file, function, body in cases:
            with self.subTest(file=file):
                self.assertEqual(self.policies(SIM + file, f"void {function}() {{ {body} }}"), [])
        self.assertEqual(self.policies(SIM + "life/EntityFactory.cpp",
                                     "void spawnFlush() { auto & items = world.ecs().singleton<\nEventQueue < SpawnRequest > >\n().items; items.front(); items.erase(items.begin()); }"), [])
        self.assertEqual(self.policies(SIM + "life/EntityFactory.cpp",
                                     f"void spawnFlush() {{ auto& items = {queue}.items; items.clear(); }}"), [
            (1, "spawn-owner: borrowed queue drain outside spawnFlush")])

    def test_spawn_wrong_function_and_file_fail_independently(self) -> None:
        queue = "world.ecs().singleton<EventQueue<SpawnRequest>>()"
        for file, function in (("life/EntityFactory.cpp", "other"), ("other.cpp", "spawnFlush")):
            with self.subTest(file=file):
                text = f"void {function}() {{ auto& items = {queue}.items; items.front(); items.erase(items.begin()); }}"
                self.assertEqual(self.policies(SIM + file, text), [
                    (1, "spawn-owner: mutable items borrow outside spawnFlush"),
                    (1, "spawn-owner: borrowed queue drain outside spawnFlush"),
                    (1, "spawn-owner: borrowed queue drain outside spawnFlush"),
                ])
        for file, function, body, rule in (
            ("buff/BuffOps.cpp", "other", f"std::erase_if({queue}.items, pred);", "pending-root cancellation outside cancelAbilityRoots"),
            ("other.cpp", "cancelAbilityRoots", f"std::erase_if({queue}.items, pred);", "pending-root cancellation outside cancelAbilityRoots"),
            ("frame/FlushSystem.cpp", "other", f"{queue}.clear();", "direct queue drain/reset outside exact owner"),
            ("other.cpp", "clearEventQueues", f"{queue}.clear();", "direct queue drain/reset outside exact owner"),
            ("other.cpp", "f", f"{queue}.items.front();", "direct queue drain/reset outside exact owner"),
        ):
            with self.subTest(body=body, file=file):
                self.assertEqual(self.policies(SIM + file, f"void {function}() {{ {body} }}"), [(1, "spawn-owner: " + rule)])

    def test_spawn_producers_queries_calls_and_materialize_pass(self) -> None:
        queue = "world.ecs().singleton<EventQueue<SpawnRequest>>()"
        body = f"{queue}.push(request); {queue}.empty(); {queue}.size(); {queue}.items.empty(); const auto& items = {queue}.items;"
        for file in ("effect/EffectRules.cpp", "role/RoleSpawn.cpp", "skill/TimelineRules.cpp", "room/RoomRules.cpp",
                     "room/RoomTransferSystem.cpp", "frame/FlushSystem.cpp", "life/EntityFactory.cpp"):
            with self.subTest(file=file):
                self.assertEqual(self.policies(SIM + file, "void f() { " + body + " }"), [])
        self.assertEqual(self.policies(SIM + "town/TownCommands.cpp",
                                     "void spawnFlush(World&, SpawnStage); void f() { spawnFlush(world, stage); materialize(world, request, stage); }"), [])

    def test_direct_random_time_platform_and_chrono_calls_fail(self) -> None:
        for api in sorted(structure.DIRECT_APIS):
            for qualification in ("", "::", "std::"):
                with self.subTest(api=api, qualification=qualification):
                    self.assertEqual(self.policies(SIM + "other.cpp", f"void f() {{ {qualification}{api}\n (0); }}"), [
                        (1, "determinism-api: direct random/system-clock call")])
        for clock in ("system_clock", "steady_clock", "high_resolution_clock"):
            self.assertEqual(self.policies((structure.MUGEN / "core/clock.cpp").as_posix(),
                                         f"auto t = std :: chrono :: {clock} :: now\n ();"), [
                (1, "determinism-api: named chrono clock now call")])

    def test_comments_literals_unrelated_members_namespaces_and_nonproduction_pass(self) -> None:
        text = '\n'.join((
            '// rand(); rootEffects.clear(); static int state;',
            'auto s = "clock(); \\" rand();";',
            'auto r = u8R"tag(time(); rootEffects.clear(); static int state;)tag";',
            'void f() { object.rand(); object->clock(); custom::rand(); my_rand(); }',
        ))
        self.assertEqual(self.policies(SIM + "other.cpp", text), [])
        self.assertEqual(self.policies(SIM + "other.h", "int rand(); void srand(unsigned seed); time_t time(time_t*);"), [])
        for folder in ("conf", "avatar", "render"):
            self.assertEqual(self.policies((structure.MUGEN / folder / "cache.cpp").as_posix(),
                                         "static Cache cache; void f() { rand(); std::chrono::steady_clock::now(); }"), [])

    def test_mutable_scalar_pointer_and_thread_local_fail(self) -> None:
        for declaration in ("static int count;", "static int count = 0;", "static Cache cache{};",
                            "thread_local Cache cache;", "static const T* pointer;", "static T const* pointer = nullptr;",
                            "static T* const* pointer;", "static int values[3];"):
            with self.subTest(declaration=declaration):
                self.assertEqual(self.policies(SIM + "other.cpp", declaration), [
                    (1, "determinism-static: recognized mutable static/thread_local object")])

    def test_static_functions_const_objects_and_constexpr_tables_pass(self) -> None:
        for declaration in ("static void helper();", "static T* helper(int x) { return nullptr; }",
                            "static constexpr int table[] = {1, 2};", "static const T value{};",
                            "static T const value = {};", "static T* const pointer = nullptr;",
                            "static const T* const pointer = nullptr;", "thread_local const int value = 1;"):
            with self.subTest(declaration=declaration):
                self.assertEqual(self.policies(SIM + "other.cpp", declaration), [])

    def test_selected_dispatch_own_default_fails_nested_default_passes(self) -> None:
        for file, kind in (("BuffEval.cpp", "ValueKind"), ("BuffOps.cpp", "BuffOpKind"),
                           ("BuffOps.cpp", "CdTarget"), ("BuffOps.cpp", "CdMode")):
            path = SIM + "buff/" + file
            with self.subTest(kind=kind):
                valid = f"switch (x) {{ case {kind}::A: {{ switch (y) {{ default: break; }} }} break; }}"
                self.assertEqual(self.policies(path, valid), [])
                self.assertEqual(self.policies(path, valid[:-1] + "default: break; }"), [
                    (1, "rule-switch: selected dispatch has own default label")])
                self.assertEqual(self.policies(path, f"switch(x) {{ default: switch(y) {{ case {kind}::A: break; }} }}"), [])
        self.assertEqual(self.policies(SIM + "buff/BuffEval.cpp",
                                     "switch (x) { case PredKind::A: default: break; }"), [])
        self.assertEqual(self.policies(SIM + "other.cpp",
                                     "switch (x) { case ValueKind::A: default: break; }"), [])

    def test_sparse_selected_count_only_and_real_count_operation_passes(self) -> None:
        path = (structure.MUGEN / "conf/battle/BuffDef.h").as_posix()
        for name in ("SkillCheck", "MiscCheck"):
            for member in ("Count", "kCount"):
                self.assertEqual(self.policies(path, f"enum class {name} {{ A = 1, {member} = 99 }};"), [
                    (1, "sparse-enum: selected enum has count sentinel")])
            self.assertEqual(self.policies(path, f"enum class {name} {{ A = 1, B = 99 }};"), [])
        self.assertEqual(self.policies(path, "enum class BuffOpKind { Apply, Count = 99 }; void f() { op = BuffOpKind::Count; }"), [])
        self.assertEqual(self.policies((structure.MUGEN / "conf/GameDef.h").as_posix(),
                                     "enum class FashionPosition { kBody, kCount };"), [])
        self.assertEqual(self.policies(SIM + "other.h", "enum class SkillCheck { Count };"), [])

    def test_selected_flags_unsigned_comments_macros_zero_and_named_masks_pass(self) -> None:
        for file, name in (("sim/input/InputTypes.h", "InputKey"), ("conf/GameDef.h", "EntityRoleStatus"),
                           ("conf/GameDef.h", "RoleTag"), ("conf/GameDef.h", "EntityCamp")):
            with self.subTest(name=name):
                text = f"enum class {name} : uint32_t {{\n None = 0, // empty\n A = 1u << 0, // first\n B = 1U << 1, // second\n Both = A | B, // combined\n}};\nMG_ENUM_FLAGS({name})"
                self.assertEqual(self.policies((structure.MUGEN / file).as_posix(), text), [])
        path = SIM + "input/InputTypes.h"
        text = "enum class InputKey {\n HotbarAll = 0x000FFF00u, // hotbar\n Any = 0x000FFFFFu, // all\n}; MG_ENUM_FLAGS(InputKey)"
        self.assertEqual(self.policies(path, text), [])
        self.assertEqual(self.policies(path, "enum class InputKey {\n // first bit\n A = 1u << 0,\n}; MG_ENUM_FLAGS(InputKey)"), [])

    def test_selected_flags_invalid_bits_missing_comments_and_macro_fail(self) -> None:
        path = SIM + "input/InputTypes.h"
        for expression in ("1", "2u", "1 << 0", "1u << x", "0x80u", "1 | 2"):
            self.assertEqual(self.policies(path, f"enum class InputKey {{\n A = {expression}, // bit\n}}; MG_ENUM_FLAGS(InputKey)"), [
                (2, "flag-enum: member requires unsigned single-bit shift or named combination")])
        self.assertEqual(self.policies(path, "enum class InputKey {\n A = 1u << 0,\n}; MG_ENUM_FLAGS(InputKey)"), [
            (2, "flag-enum: member is missing comment")])
        self.assertEqual(self.policies(path, "enum class InputKey {\n A = 1u << 0, // bit\n};"), [
            (1, "flag-enum: missing MG_ENUM_FLAGS for InputKey")])
        self.assertEqual(self.policies(path, "enum class OtherFlags { A = 1 };"), [])
        self.assertEqual(self.policies(path, '// enum class InputKey { A = 1 };\nauto text = R"(enum class InputKey { A = 1 };)";'), [])

    def test_new_policies_are_wired_into_synthetic_tree_check(self) -> None:
        path = SIM + "other.cpp"
        self.put(path, "void f() { rand(); }\n")
        self.assert_findings((path, 1, "determinism-api: direct random/system-clock call"))


class CliTests(Fixture):
    def invoke(self, *arguments: str) -> tuple[int, str, str]:
        stdout = io.StringIO()
        stderr = io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            code = structure.main(["--root", str(self.root), *arguments])
        return code, stdout.getvalue(), stderr.getvalue()

    def test_clean_cli_exit_zero(self) -> None:
        self.assertEqual(self.invoke(), (0, "", ""))

    def test_violations_have_english_relative_path_line_and_exit_one(self) -> None:
        self.put(SYSTEM, HEADER + "// No entry definition.\n")
        self.assertEqual(self.invoke(), (1, SIM + "Systems.h:1: system-entry: missing definition of runAlpha(World&)\n", ""))

    def test_missing_required_file_has_input_exit_two(self) -> None:
        (self.root / (SIM + "Systems.h")).unlink()
        self.assertEqual(self.invoke(), (2, "", SIM + "Systems.h:1: input-error: required source is missing\n"))

    def test_non_utf8_input_has_exit_two(self) -> None:
        (self.root / SYSTEM).write_bytes(b"\xff")
        self.assertEqual(self.invoke(), (2, "", SYSTEM + ":1: input-error: cannot read UTF-8 source\n"))

    def test_missing_root_has_exit_two(self) -> None:
        code, stdout, stderr = self.invoke("--root", str(self.root / "missing"))
        self.assertEqual((code, stdout, stderr), (2, "", ".:1: input-error: root is not a directory\n"))

    def test_crlf_bare_cr_bom_and_eof_preserve_physical_lines(self) -> None:
        self.put(SYSTEM, "\ufeff" + (HEADER + "void runAlpha(World&) {}\nvoid runAlpha(World&) {}").replace("\n", "\r\n"))
        self.put(SIM + "Systems.h", "/* introduction\rsecond line */\rvoid runAlpha(World&);\rvoid runAlpha(World&);")
        self.assertEqual(self.invoke(), (1, "\n".join((
            SIM + "Systems.h:4: system-entry: duplicate declaration of runAlpha(World&)",
            SYSTEM + ":7: system-entry: duplicate definition of runAlpha(World&)", "",
        )), ""))


if __name__ == "__main__":
    unittest.main()
