```json
{
  "schema": "instruction-audit-domain-v1",
  "status": "bounded_partial_semantic_audit",
  "evidence_owner": "Lane 4 / Oracle",
  "verification_owner": "parent review and verification",
  "root": "/Users/fangcheng/work/AxmolFighter",
  "files_written": [],
  "tests_or_builds_run": [],
  "config_regenerated": false,
  "heiyue_sources_read": false,
  "deletions_recommended": [],
  "normalization": {
    "source": "[file key, inclusive first line, inclusive last line]",
    "evidence": "References resolve to actual repository paths and inclusive lines in evidence_catalog.",
    "profile": "Supplies the rule's scope, runnable check command, check limitations and false-positive risks.",
    "coverage": "Coverage describes the constraint, not whether an existing test passed historically.",
    "expressed_complete": "A narrow property is directly enforced by the inspected compiler/type or conversion boundary.",
    "mechanizable": "Amenable to a mechanical check; existing checker coverage is not assumed.",
    "judgment": "Requires semantic, architectural or workflow review.",
    "unresolved": "Conflicting scope or insufficient review prevents a final classification.",
    "default_rule_decision": "Retain. No deletion follows from a source example, lexical match, finite scenario test or historical success count."
  },
  "files": {
    "C": "AxmolFighter-Client/AGENTS.md",
    "M": "AxmolFighter-Client/Source/mugen/AGENTS.md",
    "G": "AxmolFighter-Config/AGENTS.md",
    "T": "AxmolFighter-Tools/AGENTS.md",
    "D": "AxmolFighter-Client/Source/mugen/DESIGN.md",
    "R": "AxmolFighter-Tools/config_converter/README.md",
    "K": "AxmolFighter-Tools/config_converter/docs/table-kind-mapping.md"
  },
  "source_coverage": {
    "contract": "Every nonblank AGENTS line is accounted for by this default: unresolved unless an exact quoted constraint is classified below or the material is identified separately as non-rule context. Classifying one quote does not classify the rest of its line. All unquoted remainder of mixed paragraphs remains unresolved. Reading a document is not counted as completing its semantic audit.",
    "sources": [
      {
        "file": "C",
        "total_lines": 60,
        "nonblank_lines": 43,
        "read_spans": [[1, 60]],
        "semantic_default": "unresolved",
        "unresolved_remainder": [[1, 60]],
        "priority_unresolved_regions": [[11, 12], [23, 28], [32, 48], [59, 60]]
      },
      {
        "file": "M",
        "total_lines": 158,
        "nonblank_lines": 123,
        "read_spans": [[1, 158]],
        "semantic_default": "unresolved",
        "unresolved_remainder": [[1, 158]],
        "priority_unresolved_regions": [[9, 24], [35, 61], [79, 84], [96, 108], [116, 132], [146, 158]]
      },
      {
        "file": "G",
        "total_lines": 64,
        "nonblank_lines": 40,
        "read_spans": [[1, 64]],
        "semantic_default": "unresolved",
        "unresolved_remainder": [[1, 64]],
        "priority_unresolved_regions": [[3, 9], [19, 25], [31, 43], [57, 64]]
      },
      {
        "file": "T",
        "total_lines": 40,
        "nonblank_lines": 25,
        "read_spans": [[1, 40]],
        "semantic_default": "unresolved",
        "unresolved_remainder": [[1, 40]],
        "priority_unresolved_regions": [[9, 13], [19, 21], [30, 40]]
      },
      {
        "file": "D",
        "total_lines": 1420,
        "nonblank_lines": 1140,
        "read_spans": [[1, 159], [1113, 1232], [1348, 1369]],
        "semantic_default": "unresolved",
        "explicitly_unreviewed_long_specification_regions": [[160, 1112], [1233, 1347], [1370, 1420]],
        "note": "Selected principles and conflicting assertions were examined. Tables, lifecycle specifications, dependency claims and historical conclusions outside the exact classified quotes are not certified."
      },
      {
        "file": "R",
        "total_lines": 208,
        "nonblank_lines": 141,
        "read_spans": [[1, 208]],
        "semantic_default": "unresolved",
        "explicitly_unreviewed_specification_regions": [[26, 74], [106, 128], [153, 190], [197, 208]],
        "note": "Reading these regions supplied an inventory, not verification of exporter, asset-generation or attribute semantics."
      },
      {
        "file": "K",
        "total_lines": 127,
        "nonblank_lines": 104,
        "read_spans": [[1, 127]],
        "semantic_default": "unresolved",
        "unresolved_remainder": [[1, 127]],
        "note": "Several stale matrix assertions were checked. The complete matrix and all nested-type mappings were not reconciled."
      }
    ],
    "non_rule_context": [
      {
        "source": ["C", 1, 30],
        "description": "Title, headings, command inventory and layout descriptions. Embedded prohibitions and IO requirements are constraints; the rest is operational or factual context.",
        "validation": "partial"
      },
      {
        "source": ["M", 1, 24],
        "description": "Layer inventory, target inventory, historical migration and validation records.",
        "validation": "partial"
      },
      {
        "source": ["M", 137, 158],
        "description": "Command examples, historical counts and deployment topology descriptions mixed with retained IO constraints.",
        "validation": "partial"
      },
      {
        "source": ["G", 11, 17],
        "description": "Config build command and output location.",
        "validation": "inventory only; command not run"
      },
      {
        "source": ["T", 3, 13],
        "description": "Tool inventory. Incremental-generation, orphan-deletion and protocol exclusion behavior remains unverified.",
        "validation": "inventory only"
      },
      {
        "source": ["D", 3, 4],
        "description": "Migration history, phase acceptance statements, counts, hashes and delivery conclusions.",
        "validation": "Historical conclusions retained; current constants checked separately."
      }
    ]
  },
  "review_profiles": {
    "client_configure": {
      "scope": "Client CMake source discovery and changes adding source files.",
      "cwd": "AxmolFighter-Client",
      "check_command": "rg -n 'GLOB_RECURSE|CONFIGURE_DEPENDS' CMakeLists.txt",
      "check_kind": "inspection",
      "risks": "Shows discovery configuration; does not prove configure was rerun or validate every target."
    },
    "generated_client": {
      "scope": "Client generated protobuf files under Source/net.",
      "cwd": ".",
      "check_command": "git -C AxmolFighter-Client diff -- Source/net",
      "check_kind": "review aid",
      "risks": "Generated output changes can be legitimate. A diff cannot establish whether generation or hand editing produced them."
    },
    "vendor_client": {
      "scope": "AxmolFighter-Client/Source/3rd.",
      "cwd": ".",
      "check_command": "git -C AxmolFighter-Client diff -- Source/3rd",
      "check_kind": "review aid",
      "risks": "Does not prove authorization or inspect untracked files."
    },
    "vendor_tools": {
      "scope": "AxmolFighter-Tools/3rd.",
      "cwd": ".",
      "check_command": "git -C AxmolFighter-Tools diff -- 3rd",
      "check_kind": "review aid",
      "risks": "An explicitly authorized dependency change is allowed by this Tools rule; a changed file alone is not a violation."
    },
    "core_lexical": {
      "scope": "Source/mugen/core and Source/mugen/sim, with any additional scopes stated by the individual quote.",
      "cwd": "AxmolFighter-Client",
      "check_command": "pwsh TestsHeadless/check_rules.ps1 -Paths core,conf,avatar,sim",
      "check_kind": "existing checker; mechanism review delegated",
      "risks": "Checker implementation and lexer coverage were not audited in this lane. Macros, aliases, raw strings, comments and semantic uses require separate assessment. No enforcement coverage is credited merely because this command exists."
    },
    "architecture": {
      "scope": "Shared mugen simulation architecture.",
      "cwd": ".",
      "check_command": "rg -n -e '^#include' -e '::rules::' AxmolFighter-Client/Source/mugen/sim/buff",
      "check_kind": "inspection",
      "risks": "Include and symbol inventories do not prove call ordering, exclusive ownership, purity, absence of indirect calls or complete dependency direction."
    },
    "ecs": {
      "scope": "Registered components, singleton types and ECS lifecycle.",
      "cwd": "AxmolFighter-Client",
      "check_command": "pwsh TestsHeadless/run_headless_tests.ps1 -Filter 'Ecs*' -Config Debug",
      "check_kind": "future build/test command; not executed",
      "risks": "Finite tests support sampled lifecycle histories. Only the identified static assertions provide complete coverage of their narrow type properties."
    },
    "world": {
      "scope": "World state, queries, snapshots, hashes and rollback continuation.",
      "cwd": "AxmolFighter-Client",
      "check_command": "pwsh TestsHeadless/run_headless_tests.ps1 -Filter '*snapshot*,*query*,*clone*' -Config Debug",
      "check_kind": "future build/test command; not executed",
      "risks": "Hash preservation cannot detect mutations to excluded state. Finite scenarios do not prove reflection completeness, all future timers, global query purity or cross-instance isolation."
    },
    "ai": {
      "scope": "Monster AI rule table and decision/cast preparation architecture.",
      "cwd": ".",
      "check_command": "rg -n 'kMonsterRules|ChancePercent|testCount|pickRule' AxmolFighter-Client/Source/mugen/sim/ai",
      "check_kind": "inspection",
      "risks": "Current rows do not prove future row validity. A constexpr container does not itself validate ChancePercent position or preparation side effects."
    },
    "golden": {
      "scope": "Scenario baselines and proposed behavior differences.",
      "cwd": "AxmolFighter-Client/TestsHeadless",
      "check_command": "mugen_sim_cli compare-scenario --all",
      "check_kind": "finite regression comparison; not executed",
      "risks": "Does not establish permission to edit goldens, natural reachability or a full invariant proof. A comparator success is not independently certified here as byte identity."
    },
    "naming": {
      "scope": "Binding conventions in mugen C++ declarations.",
      "cwd": "AxmolFighter-Client",
      "check_command": "pwsh TestsHeadless/check_rules.ps1 -Paths core,conf,avatar,sim",
      "check_kind": "existing checker; mechanism review delegated",
      "risks": "Prefix and formatting syntax can be checked mechanically. Aggregate suitability, invariant ownership and useful comments require judgment; no checker completeness is credited here."
    },
    "converter": {
      "scope": "Config converter reading and lowering boundaries.",
      "cwd": ".",
      "check_command": "AxmolFighter-Tools/build/config_converter selftest",
      "check_kind": "existing test command; not executed",
      "risks": "Selftests are finite fixtures. Complete coverage below refers only to the inspected generic reader or explicit rejection branch, not all runtime behavior or prebuilt-binary provenance."
    },
    "archive": {
      "scope": "Runtime ConfigArchive structure and loading boundary.",
      "cwd": ".",
      "check_command": "AxmolFighter-Tools/build/config_converter verify AxmolFighter-Client/Content",
      "check_kind": "existing verification command; not executed",
      "risks": "verify includes content-specific smoke assertions. It does not certify historical archive hashes, current binary provenance, every reference or every runtime rule."
    },
    "import": {
      "scope": "Generic Import registry, project annotations and redirected output.",
      "cwd": ".",
      "check_command": "rg -n 'applyAnnotations|spec.defaults|spec.overrides|spec.rows|spec.addRows|spec.removeRows|outputDir' AxmolFighter-Tools/config_converter/script/migrate/import/TableConvert.lua",
      "check_kind": "read-only inspection",
      "risks": "Does not reproduce imported outputs or prove byte identity. Explicit annotation IDs are authored data, not inferred gameplay relationships."
    },
    "vfs": {
      "scope": "Client VFS installation and shared IO initialization.",
      "cwd": ".",
      "check_command": "rg -n 'mountNative|AndroidAssetBackend|setVfs|toVfsPath|res_zhcn' AxmolFighter-Client/Source/io AxmolFighter-Client/Source/mugen/core/io",
      "check_kind": "inspection",
      "risks": "Literal paths in documentation or comments are not runtime references. Correct path spelling alone does not prove mount lifetime or all call-site initialization order."
    },
    "geometry": {
      "scope": "Combat box placement and overlap.",
      "cwd": "AxmolFighter-Client",
      "check_command": "pwsh TestsHeadless/run_headless_tests.ps1 -Filter '*placeCombatBox*,*collision hits*' -Config Debug",
      "check_kind": "future build/test command; not executed",
      "risks": "Helper implementation and finite examples do not prove that every collision caller obeys the same contract."
    },
    "workflow": {
      "scope": "Cross-target validation and content publication procedure.",
      "cwd": ".",
      "check_command": "git -C AxmolFighter-Config diff -- table",
      "check_kind": "review aid",
      "risks": "Source diffs cannot establish completed builds, successful regeneration, historical approvals or phase authorization."
    }
  },
  "evidence_catalog": {
    "E01": {
      "kind": "tool configuration",
      "refs": [["AxmolFighter-Client/CMakeLists.txt", 48, 54]],
      "finding": "Client source discovery uses GLOB_RECURSE CONFIGURE_DEPENDS."
    },
    "E02": {
      "kind": "implementation",
      "refs": [
        ["AxmolFighter-Client/Source/mugen/sim/World.cpp", 39, 51],
        ["AxmolFighter-Client/Source/mugen/sim/Schedule.cpp", 9, 50],
        ["AxmolFighter-Client/Source/mugen/sim/Systems.h", 9, 21]
      ],
      "finding": "World::tick invokes kSchedule; schedule rows hold function pointers; public system declarations use World&."
    },
    "E03": {
      "kind": "type and serialization mechanism",
      "refs": [
        ["AxmolFighter-Client/Source/mugen/sim/Components.h", 81, 130],
        ["AxmolFighter-Client/Source/mugen/sim/Singletons.h", 191, 231],
        ["AxmolFighter-Client/Source/mugen/core/ecs/ECSManager.h", 42, 60],
        ["AxmolFighter-Client/Source/mugen/core/ecs/ECSManager.h", 182, 187]
      ],
      "finding": "World registry tuples are macro expansions; tuple order determines IDs and serialization order."
    },
    "E04": {
      "kind": "type and implementation",
      "refs": [
        ["AxmolFighter-Client/Source/mugen/core/ecs/EventQueue.h", 9, 25],
        ["AxmolFighter-Client/Source/mugen/sim/frame/FlushSystem.cpp", 14, 47],
        ["AxmolFighter-Client/Source/mugen/sim/World.h", 48, 49]
      ],
      "finding": "Queues are reflected vectors. Flush clears listed queues, but items and ECS access are mutable; ownership/read-only access is not type enforced. Flush asserts only SpawnRequest emptiness."
    },
    "E05": {
      "kind": "implementation counterexample",
      "refs": [
        ["AxmolFighter-Client/Source/mugen/sim/buff/BuffOps.cpp", 1, 8],
        ["AxmolFighter-Client/Source/mugen/sim/buff/BuffOps.cpp", 22, 36],
        ["AxmolFighter-Client/Source/mugen/sim/buff/BuffOps.cpp", 617, 651],
        ["AxmolFighter-Client/Source/mugen/sim/buff/BuffOps.cpp", 735, 780]
      ],
      "finding": "BuffOps includes combat and skill rule headers and writes Stats, SkillBook and Health data. This conflicts with literal own-domain-write and one-way dependency assertions."
    },
    "E06": {
      "kind": "compiler enforcement",
      "refs": [
        ["AxmolFighter-Client/Source/mugen/core/ecs/ComponentPool.h", 14, 16],
        ["AxmolFighter-Client/Source/mugen/core/ecs/ECSManager.h", 50, 54]
      ],
      "finding": "Static assertions require reflected, copy-constructible, copy-assignable and non-polymorphic registered values. They do not independently prove absence of owning pointers."
    },
    "E07": {
      "kind": "implementation and finite tests",
      "refs": [
        ["AxmolFighter-Client/Source/mugen/core/ecs/ECSManager.h", 150, 178],
        ["AxmolFighter-Client/Source/mugen/core/ecs/EntityStore.h", 25, 28],
        ["AxmolFighter-Client/TestsHeadless/sim_tests/EcsLifecycleTest.cpp", 38, 61],
        ["AxmolFighter-Client/TestsHeadless/sim_tests/EcsLifecycleTest.cpp", 122, 138]
      ],
      "finding": "each captures its end bound and traverses entity order. Existing tests cover FIFO, traversal and nested-bound scenarios."
    },
    "E08": {
      "kind": "implementation and finite tests",
      "refs": [
        ["AxmolFighter-Client/Source/mugen/core/ecs/ECSManager.h", 64, 77],
        ["AxmolFighter-Client/Source/mugen/core/ecs/ECSManager.h", 182, 230],
        ["AxmolFighter-Client/TestsHeadless/sim_tests/EcsSnapshotTest.cpp", 9, 126]
      ],
      "finding": "Destruction marking and recycling are separate; ECS snapshot, clone and canonical-byte hash implementations have finite regression coverage."
    },
    "E09": {
      "kind": "type",
      "refs": [["AxmolFighter-Client/Source/mugen/core/ecs/Entity.h", 7, 26]],
      "finding": "Entity stores a 32-bit generational handle with a 20-bit index, 12-bit generation and zero default value."
    },
    "E10": {
      "kind": "implementation",
      "refs": [
        ["AxmolFighter-Client/Source/mugen/sim/World.cpp", 55, 119],
        ["AxmolFighter-Client/Source/mugen/sim/World.h", 73, 87]
      ],
      "finding": "Snapshot serialization includes version, setup, initialization and ECS. Hash is xxh64 of those bytes. Input pointer, DrawPolicy, trace, diagnostics and dispatch scratch are excluded."
    },
    "E11": {
      "kind": "implementation and finite test",
      "refs": [
        ["AxmolFighter-Client/Source/mugen/sim/skill/SkillRules.h", 88, 96],
        ["AxmolFighter-Client/TestsHeadless/sim_tests/CastApiTest.cpp", 134, 147],
        ["AxmolFighter-Client/TestsHeadless/sim_tests/CastApiTest.cpp", 225, 229]
      ],
      "finding": "Cast query takes const World&, and sampled rejection cases preserve hash and CastEvent emptiness. This is partial purity evidence."
    },
    "E12": {
      "kind": "implementation",
      "refs": [
        ["AxmolFighter-Client/Source/mugen/sim/Singletons.h", 32, 37],
        ["AxmolFighter-Client/Source/mugen/sim/base/Rng.cpp", 33, 54],
        ["AxmolFighter-Client/Source/mugen/sim/World.h", 52, 55]
      ],
      "finding": "Normal draws use World RngState; nonserialized DrawPolicy overrides draw results. This instrumentation exception prevents an unqualified claim that every influence on a draw is represented in snapshot bytes."
    },
    "E13": {
      "kind": "type and implementation",
      "refs": [["AxmolFighter-Client/Source/mugen/sim/ai/AiRules.h", 17, 82]],
      "finding": "AI rows have a three-element test array and constexpr default table. No inspected compile-time validation enforces ChancePercent-last."
    },
    "E14": {
      "kind": "registry and schema mechanism",
      "refs": [
        ["AxmolFighter-Client/Source/mugen/conf/ConfigTables.h", 161, 230],
        ["AxmolFighter-Client/Source/mugen/conf/ConfigFormat.h", 24, 57]
      ],
      "finding": "Runtime registry contains 39 shared and 12 derived entries. ConfigArchive and schemaHash expand the runtime registry."
    },
    "E15": {
      "kind": "registry and pack implementation",
      "refs": [
        ["AxmolFighter-Tools/config_converter/source/SourceTables.h", 791, 810],
        ["AxmolFighter-Tools/config_converter/main.cpp", 106, 120],
        ["AxmolFighter-Tools/config_converter/main.cpp", 150, 157]
      ],
      "finding": "Seventeen source tables are read separately. Derived Lua reads are skipped. Serialized output is ConfigArchive, not SourceArchive."
    },
    "E16": {
      "kind": "reader boundary",
      "refs": [
        ["AxmolFighter-Tools/config_converter/LuaReader.h", 65, 100],
        ["AxmolFighter-Tools/config_converter/LuaReader.h", 109, 151],
        ["AxmolFighter-Tools/config_converter/LuaReader.cpp", 53, 74],
        ["AxmolFighter-Tools/config_converter/LuaNumeric.h", 6, 34]
      ],
      "finding": "Reader rejects extra/missing reflected fields, wrong types, fractional/nonfinite integer values and duplicate registered keys. Out-of-range numeric values can saturate and be reported; do not expand this into an unsupported universal rejection claim."
    },
    "E17": {
      "kind": "format and load boundary",
      "refs": [
        ["AxmolFighter-Client/Source/mugen/conf/ConfigFormat.h", 19, 22],
        ["AxmolFighter-Client/Source/mugen/conf/ReflectedConfig.cpp", 38, 58],
        ["AxmolFighter-Tools/config_converter/main.cpp", 150, 157]
      ],
      "finding": "MGCF/version/schemaHash are written and checked; incompatible schemaHash is rejected."
    },
    "E18": {
      "kind": "authored data and import mechanism",
      "refs": [
        ["AxmolFighter-Tools/config_converter/script/migrate/import/TableAnnotations.lua", 1, 2],
        ["AxmolFighter-Tools/config_converter/script/migrate/import/TableAnnotations.lua", 42, 52],
        ["AxmolFighter-Tools/config_converter/script/migrate/import/TableAnnotations.lua", 130, 145],
        ["AxmolFighter-Tools/config_converter/script/migrate/import/TableConvert.lua", 725, 776]
      ],
      "finding": "Explicit ID-keyed annotations are project data. Import applies nil-only defaults, uniform overrides and row overrides in that order, rejecting stale full-import targets and colliding additions."
    },
    "E19": {
      "kind": "import boundary",
      "refs": [
        ["AxmolFighter-Tools/config_converter/script/migrate/import/TableConvert.lua", 1029, 1080],
        ["AxmolFighter-Tools/config_converter/script/migrate/import/run_table_convert.lua", 32, 84],
        ["AxmolFighter-Tools/config_converter/script/migrate/import/run_table_convert.lua", 174, 174]
      ],
      "finding": "Only registered kinds are converted. Output and deleteAfter cleanup use outputDir; Content resource reads still use axmolRoot. output-dir plus delete-legacy-maps is rejected. The runner lists 42 import kinds."
    },
    "E20": {
      "kind": "implementation and current data",
      "refs": [
        ["AxmolFighter-Tools/config_converter/script/migrate/import/TableConvert.lua", 707, 710],
        ["AxmolFighter-Config/table/res_sound.lua", 9, 21]
      ],
      "finding": "Import deliberately preserves res_sound paths beginning mugen/ without a slash; current rows contain that spelling."
    },
    "E21": {
      "kind": "lowering boundary",
      "refs": [
        ["AxmolFighter-Tools/config_converter/lower/SkillLower.cpp", 24, 53],
        ["AxmolFighter-Tools/config_converter/lower/SkillLower.cpp", 78, 79],
        ["AxmolFighter-Tools/config_converter/ConfigFoundationLowerTest.cpp", 146, 183]
      ],
      "finding": "Crazy variants come from an explicit map; positive IDs, existing skills and duplicate/conflicting mappings are checked. Tests are finite."
    },
    "E22": {
      "kind": "lowering boundary and finite tests",
      "refs": [
        ["AxmolFighter-Tools/config_converter/source/SourceTables.h", 440, 440],
        ["AxmolFighter-Tools/config_converter/lower/RoleLower.cpp", 75, 87],
        ["AxmolFighter-Tools/config_converter/ConfigFoundationLowerTest.cpp", 94, 138],
        ["AxmolFighter-Tools/config_converter/lower/HitLower.cpp", 28, 34]
      ],
      "finding": "vertexPos is a vector of integers and must have exactly two offsets; depth derives from radius. hitMust is restricted to 0/1."
    },
    "E23": {
      "kind": "command compiler boundary",
      "refs": [
        ["AxmolFighter-Client/Source/mugen/conf/CommandRules.cpp", 21, 42],
        ["AxmolFighter-Client/Source/mugen/conf/CommandRules.cpp", 45, 95],
        ["AxmolFighter-Client/Source/mugen/conf/CommandRules.cpp", 101, 165],
        ["AxmolFighter-Tools/config_converter/lower/Lower.cpp", 1047, 1047]
      ],
      "finding": "Compiler accepts only declared tokens, enforces step count and terminal key, rejects passive/basicAction commands, lineage duplicates and lower-priority longer commands shadowed by suffixes."
    },
    "E24": {
      "kind": "loadout/input boundary",
      "refs": [
        ["AxmolFighter-Tools/config_converter/lower/Lower.cpp", 775, 810],
        ["AxmolFighter-Tools/config_converter/LowerValidateTest.cpp", 192, 227]
      ],
      "finding": "Checks nonempty hotbar, at most kHotbarKeyCount rows, unique IDs in range, positive pages, page cap and one id=1 positive-timing input row. This does not check that every ID 1..12 is present."
    },
    "E25": {
      "kind": "ability lowering boundary",
      "refs": [["AxmolFighter-Tools/config_converter/lower/AbilityLower.cpp", 122, 168]],
      "finding": "Only condition -1/1/2/3 is accepted; positive intervals with conditions 1..3 fail."
    },
    "E26": {
      "kind": "lowering boundary",
      "refs": [["AxmolFighter-Tools/config_converter/lower/BuffLower.cpp", 1551, 1556]],
      "finding": "BuffCrazy rejects maxStacks other than 1 and nonempty persistent ops."
    },
    "E27": {
      "kind": "lowering boundary and finite tests",
      "refs": [
        ["AxmolFighter-Tools/config_converter/lower/LowerBuffShared.cpp", 368, 380],
        ["AxmolFighter-Tools/config_converter/SkillSlotCodeLowerTest.cpp", 76, 89]
      ],
      "finding": "JudgeTable accepts only nonempty 1/2/3 parameters and lowers to Command wildcard. Tests explicitly reject -1."
    },
    "E28": {
      "kind": "lowering implementation",
      "refs": [["AxmolFighter-Tools/config_converter/lower/BuffLower.cpp", 1236, 1266]],
      "finding": "SummonLink.summonRoleId is populated through the bound ability's first action_effect and its summonId."
    },
    "E29": {
      "kind": "resource validation boundary",
      "refs": [
        ["AxmolFighter-Tools/config_converter/lower/BuffLower.cpp", 1537, 1548],
        ["AxmolFighter-Tools/config_converter/main.cpp", 84, 103],
        ["AxmolFighter-Tools/config_converter/main.cpp", 141, 148]
      ],
      "finding": "BuffSuperBlind requires positive inkSpineId; listed battle_buff op collections with a positive inkSpineId must reference res_spine."
    },
    "E30": {
      "kind": "API contract",
      "refs": [
        ["AxmolFighter-Client/Source/mugen/conf/ReflectedConfig.h", 47, 77],
        ["AxmolFighter-Client/Source/mugen/core/ecs/ECSManager.h", 100, 127]
      ],
      "finding": "find/tryGet are nullable pointer APIs; get returns a reference and asserts, with Config::get also logging missing rows."
    },
    "E31": {
      "kind": "VFS implementation",
      "refs": [
        ["AxmolFighter-Client/Source/io/VfsFileUtils.cpp", 88, 168],
        ["AxmolFighter-Client/Source/io/VfsFileUtils.cpp", 181, 192],
        ["AxmolFighter-Client/Source/io/VfsFileUtils.cpp", 233, 238],
        ["AxmolFighter-Client/Source/mugen/core/io/ContentMount.h", 49, 91],
        ["AxmolFighter-Client/Source/mugen/core/io/FileUtils.h", 18, 22]
      ],
      "finding": "Android uses archive or AssetManager; desktop helper currently mounts native Content. Writable mount uses /user. setVfs occurs during installation; relative paths are normalized for VFS."
    },
    "E32": {
      "kind": "current constants and strict readers",
      "refs": [
        ["AxmolFighter-Client/Source/mugen/sim/World.h", 25, 25],
        ["AxmolFighter-Client/Source/mugen/sim/replay/Replay.h", 10, 10],
        ["AxmolFighter-Client/Source/mugen/sim/net/NetCodec.h", 10, 10],
        ["AxmolFighter-Client/Source/mugen/sim/World.cpp", 70, 73],
        ["AxmolFighter-Client/Source/mugen/sim/replay/Replay.cpp", 38, 38],
        ["AxmolFighter-Client/Source/mugen/sim/net/NetCodec.cpp", 63, 64]
      ],
      "finding": "Current versions are snapshot 29, replay 23 and setup codec 3. Readers require exact versions."
    },
    "E33": {
      "kind": "geometry implementation and finite tests",
      "refs": [
        ["AxmolFighter-Client/Source/mugen/sim/anim/HitboxRules.h", 10, 51],
        ["AxmolFighter-Client/TestsHeadless/sim_tests/HitboxDepthTest.cpp", 37, 78]
      ],
      "finding": "Placement separates height/depth, mirrors X, applies unscaled positive depth override, and computes strictly positive three-axis overlap."
    },
    "E34": {
      "kind": "tool smoke assertions",
      "refs": [["AxmolFighter-Tools/config_converter/main.cpp", 169, 188]],
      "finding": "verify explicitly checks skill 920000 and an effect ID range. These are content-specific verification fixtures, not proof of runtime content-ID dispatch."
    },
    "E35": {
      "kind": "current worktree inventory",
      "refs": [
        ["AxmolFighter-Tools/config_converter/script/migrate/import/TableConvert.lua", 28, 262],
        ["AxmolFighter-Tools/config_converter/script/migrate/import/run_table_convert.lua", 32, 84],
        ["AxmolFighter-Config/table/artifact.lua", 1, 3],
        ["AxmolFighter-Client/Source/mugen/conf/ConfigTables.h", 197, 200]
      ],
      "finding": "Read-only inventory counted 56 Config Lua files and 42 generic Import kinds, leaving 14 outside that importer. This is not a claim that all 14 are handwritten or lack another generating pipeline."
    }
  },
  "atomic_rules": [
    {"id":"L4-C01","source":["C",16,16],"quote":"re-run configure after adding files","category":"judgment","coverage":"partial","evidence":["E01"],"profile":"client_configure","why":"Source discovery supports the reason, but cannot establish completion of the workflow.","retain":"Configure the client after adding source files."},
    {"id":"L4-C02","source":["C",22,22],"quote":"don't hand-edit; regenerate with Tools/protoc","category":"judgment","coverage":"none","evidence":[],"profile":"generated_client","why":"Generated ownership is a workflow policy, not a type property.","retain":"Regenerate protobuf outputs through Tools/protoc."},
    {"id":"L4-C03","source":["C",27,27],"quote":"不要改 3rd 源码","category":"judgment","coverage":"none","evidence":[],"profile":"vendor_client","why":"Vendored-source ownership requires review of the authorized task.","retain":"Do not modify Client/Source/3rd."},
    {"id":"L4-C04","source":["C",56,56],"quote":"**Never** `mountNative(\"/\", \"assets/\")`","category":"mechanizable","coverage":"partial","evidence":["E31"],"profile":"vfs","why":"Current Android installation follows the rule; other and future call sites are not certified.","retain":"On Android, mount Content through the archive or AssetManager backend."},
    {"id":"L4-C05","source":["C",59,59],"quote":"The deleted `res_zhcn` tree must not be re-added as a search path.","category":"mechanizable","coverage":"none","evidence":[],"profile":"vfs","why":"A runtime path inventory is possible, but a complete inventory was not performed.","retain":"Do not restore res_zhcn as a runtime search path."},

    {"id":"L4-M01","source":["M",26,26],"quote":"`render/` and `Source/ui/` are the only places that may include the engine.","category":"mechanizable","coverage":"none","evidence":[],"profile":"core_lexical","why":"The intended shared-core boundary needs explicit scope; this cannot literally prohibit normal client entry-point engine includes.","retain":"Keep engine dependencies out of mugen core, conf, avatar and sim."},
    {"id":"L4-M02","source":["M",26,26],"quote":"`avatar/` must not include engine or spine headers.","category":"mechanizable","coverage":"none","evidence":[],"profile":"core_lexical","why":"Include-closure enforcement belongs to the checker/build review.","retain":"Keep avatar independent of engine and Spine headers."},
    {"id":"L4-M03","source":["M",30,30],"quote":"`kSchedule` in `sim/Schedule.cpp` is the only frame order","category":"judgment","coverage":"partial","evidence":["E02"],"profile":"architecture","why":"The main tick follows the table; unique scheduling authority remains architectural.","retain":"Define frame order only in kSchedule."},
    {"id":"L4-M04","source":["M",30,30],"quote":"Each system is `void runXxx(World&)`","category":"mechanizable","coverage":"partial","evidence":["E02"],"profile":"architecture","why":"Inspected declarations follow this shape; no complete declaration inventory was performed.","retain":"Expose each system as a void runXxx(World&) function."},
    {"id":"L4-M05","source":["M",31,31],"quote":"Every system file starts with a four-line header: `// [row] Name`, `// 读：…`, `// 写：…`, `// 消费：…`, `// 产生：…`","category":"mechanizable","coverage":"partial","evidence":["E04"],"profile":"naming","why":"The specification enumerates five lines, matching the inspected FlushSystem header.","retain":"Start each system file with row/name, reads, writes, consumes and produces header lines."},
    {"id":"L4-M06","source":["M",32,32],"quote":"Systems never include or call each other.","constraint":"no system-to-system includes","category":"mechanizable","coverage":"none","evidence":[],"profile":"core_lexical","why":"Existing checker implementation is delegated; include closure was not certified.","retain":"Systems must not include other systems."},
    {"id":"L4-M07","source":["M",32,32],"quote":"Systems never include or call each other.","constraint":"no system-to-system calls","category":"judgment","coverage":"none","evidence":[],"profile":"architecture","why":"A lexical include check cannot prove absence of direct or indirect calls.","retain":"Systems must not invoke other systems."},
    {"id":"L4-M08","source":["M",32,32],"quote":"Requests (`XxxRequest`) have one draining owner system","category":"judgment","coverage":"partial","evidence":["E04"],"profile":"architecture","why":"Mutable queues do not encode an exclusive consumer. Flush checks only one request queue.","retain":"Assign exactly one draining owner to each request queue."},
    {"id":"L4-M09","source":["M",32,32],"quote":"facts (`XxxEvent`) are read-only","category":"judgment","coverage":"partial","evidence":["E04"],"profile":"architecture","why":"EventQueue exposes mutable items, so read-only fact consumption is a convention.","retain":"Consumers must treat fact events as immutable."},
    {"id":"L4-M10","source":["M",32,32],"quote":"cleared by `FlushSystem`","category":"judgment","coverage":"partial","evidence":["E04"],"profile":"architecture","why":"Listed queues are cleared there; exclusivity and future additions are not enforced by the queue type.","retain":"FlushSystem owns fact-queue clearing."},
    {"id":"L4-M11","source":["M",32,32],"quote":"All event structs live in `Events.h`.","category":"mechanizable","coverage":"none","evidence":[],"profile":"core_lexical","why":"No full event-definition inventory was performed; PresentationEvent also needs an explicit scope distinction.","retain":"Keep simulation request and fact structs in Events.h; presentation payloads retain their documented home."},
    {"id":"L4-M12","source":["M",33,33],"quote":"Stateless rule libraries","category":"judgment","coverage":"none","evidence":[],"profile":"architecture","why":"A namespace or file suffix does not prove absence of hidden mutable state.","retain":"Rule libraries must not own mutable battle state."},
    {"id":"L4-M13","source":["M",33,33],"quote":"They write only their own domain's components","category":"unresolved","coverage":"partial","evidence":["E05"],"profile":"architecture","why":"BuffOps directly modifies components from several domains; the literal constraint and implementation conflict.","retain":"Retain the domain-write constraint pending an explicit architecture decision; document any accepted synchronous write authority."},
    {"id":"L4-M14","source":["M",33,33],"quote":"they are the only sanctioned synchronous chain (DESIGN P-1).","category":"judgment","coverage":"partial","evidence":["E05"],"profile":"architecture","why":"Observed synchronous rule calls do not prove all callers and timing conform to P-1.","retain":"Limit synchronous cross-domain work to the documented P-1 rule chains."},
    {"id":"L4-M15","source":["M",90,90],"quote":"`MG_COMPONENT_LIST` in `sim/Components.h` is the only component registry.","category":"judgment","coverage":"partial","evidence":["E03"],"profile":"architecture","why":"World's current component tuple comes from this macro; future architectural exclusivity is not compiler enforced.","retain":"Register simulation components only through MG_COMPONENT_LIST."},
    {"id":"L4-M16","source":["M",90,90],"quote":"`MG_SINGLETON_LIST` in `sim/Singletons.h` is the only singleton registry.","category":"judgment","coverage":"partial","evidence":["E03"],"profile":"architecture","why":"World's current singleton tuple comes from this macro; exclusive ownership remains a design requirement.","retain":"Register simulation singletons only through MG_SINGLETON_LIST."},
    {"id":"L4-M17","source":["M",34,34],"quote":"their order fixes snapshot type ids.","category":"judgment","coverage":"partial","evidence":["E03"],"profile":"world","why":"Ordering controls IDs and archive layout, but no mechanism prevents an incompatible reorder.","retain":"Treat registry ordering as part of the snapshot format."},
    {"id":"L4-M18","source":["M",34,34],"quote":"Summary / trace bookkeeping (trace lines, pending `disp-` endpoints) lives on `World` as non-serialized, non-hashed members.","category":"judgment","coverage":"partial","evidence":["E10"],"profile":"world","why":"Trace and diagnostics are excluded in inspected code; complete classification of all bookkeeping was not performed.","retain":"Keep summary and trace bookkeeping outside serialized gameplay state."},
    {"id":"L4-M19","source":["M",39,39],"quote":"Never edit a golden to make a scenario pass","category":"judgment","coverage":"none","evidence":[],"profile":"golden","why":"A passing test cannot establish approval to change its baseline.","retain":"Do not change golden baselines merely to obtain a passing comparison."},
    {"id":"L4-M20","source":["M",39,39],"quote":"list differences as proposals in a report.","category":"judgment","coverage":"none","evidence":[],"profile":"golden","why":"Difference reporting and acceptance are review obligations.","retain":"Report proposed golden differences before baseline changes."},
    {"id":"L4-M21","source":["M",98,98],"quote":"pure, no Buff/RNG/counter effects","category":"judgment","coverage":"partial","evidence":["E11"],"profile":"world","why":"const access and finite hash tests support selected cases; they do not prove transitive purity or excluded-state immutability.","retain":"queryCastAvailability must not trigger Buff, RNG or counter effects."},
    {"id":"L4-M22","source":["M",67,67],"quote":"Do not include engine, spine, imgui, or rapidjson headers.","category":"mechanizable","coverage":"none","evidence":[],"profile":"core_lexical","why":"This is one forbidden-dependency set; checker completeness is delegated.","retain":"Keep engine, Spine, ImGui and RapidJSON headers out of core and sim."},
    {"id":"L4-M23","source":["M",68,68],"quote":"Do not use `float` or `double`. The exception is a function whose name says it converts for rendering.","category":"mechanizable","coverage":"none","evidence":[],"profile":"core_lexical","why":"The named rendering-conversion exception needs semantic scoping and must not become a blanket filename waiver.","retain":"Use fixed-point simulation values; confine floating conversion to explicitly named rendering conversions."},
    {"id":"L4-M24","source":["M",69,69],"quote":"Do not call `rand()`","category":"mechanizable","coverage":"none","evidence":[],"profile":"core_lexical","why":"No complete call inventory or checker validation was performed.","retain":"Do not use rand() in core or sim."},
    {"id":"L4-M25","source":["M",69,69],"quote":"read the system clock","category":"judgment","coverage":"none","evidence":[],"profile":"core_lexical","why":"Clock access can be hidden behind helpers or dependencies; a token search is insufficient.","retain":"Simulation must not depend on wall-clock time."},
    {"id":"L4-M26","source":["M",69,69],"quote":"order by pointer address.","category":"judgment","coverage":"none","evidence":[],"profile":"core_lexical","why":"The semantic ordering key matters, not merely the presence of pointers or comparisons.","retain":"Do not derive simulation ordering from pointer addresses."},
    {"id":"L4-M27","source":["M",70,70],"quote":"Do not put `std::unordered_map` or `std::unordered_set` in state that is serialized","category":"judgment","coverage":"none","evidence":[],"profile":"core_lexical","why":"Serialized-state reachability is semantic; banning all unordered use would incorrectly include converter-local scratch data.","retain":"Do not use unordered containers in serialized simulation state."},
    {"id":"L4-M28","source":["M",70,70],"quote":"or that controls traversal order.","category":"judgment","coverage":"none","evidence":[],"profile":"core_lexical","why":"An unordered lookup can be harmless when its iteration does not control behavior; data flow must be reviewed.","retain":"Do not let unordered iteration determine simulation order."},
    {"id":"L4-M29","source":["M",71,71],"quote":"Do not use `std::function`.","category":"mechanizable","coverage":"none","evidence":[],"profile":"core_lexical","why":"Syntax is checkable, but this lane did not verify aliases, scope or lexer exclusions.","retain":"Do not use std::function in core or sim."},
    {"id":"L4-M30","source":["M",71,71],"quote":"Callbacks are function-pointer tables or `enum` plus `switch`.","category":"judgment","coverage":"none","evidence":[],"profile":"architecture","why":"Alternative callback representations are architectural choices, not certified by the ban on one library type.","retain":"Represent callbacks with function-pointer tables or typed enum dispatch."},
    {"id":"L4-M31","source":["M",73,73],"quote":"Log, error, and assert strings are English.","constraint":"log strings","category":"judgment","coverage":"none","evidence":[],"profile":"core_lexical","why":"English-language correctness is broader than rejecting non-ASCII characters.","retain":"Write log strings in English."},
    {"id":"L4-M32","source":["M",73,73],"quote":"Log, error, and assert strings are English.","constraint":"error strings","category":"judgment","coverage":"none","evidence":[],"profile":"core_lexical","why":"Identifiers and data interpolated into a message must not be confused with the message language.","retain":"Write error strings in English."},
    {"id":"L4-M33","source":["M",73,73],"quote":"Log, error, and assert strings are English.","constraint":"assert strings","category":"judgment","coverage":"none","evidence":[],"profile":"core_lexical","why":"A lexer can locate assertion literals but cannot fully certify their language.","retain":"Write assertion messages in English."},
    {"id":"L4-M34","source":["M",73,73],"quote":"Comments must not name the reference product","category":"mechanizable","coverage":"none","evidence":[],"profile":"core_lexical","why":"Known names and transliterations can be matched, but the naming inventory and lexer were not reviewed here.","retain":"Do not name the reference product in protected source comments."},
    {"id":"L4-M35","source":["M",73,73],"quote":"must not contain a drive-letter path or a plan-document path.","constraint":"drive-letter paths","category":"mechanizable","coverage":"none","evidence":[],"profile":"core_lexical","why":"Runtime path examples and comments require different treatment; protected comment scope matters.","retain":"Do not put drive-letter paths in protected source comments."},
    {"id":"L4-M36","source":["M",73,73],"quote":"must not contain a drive-letter path or a plan-document path.","constraint":"planning-document paths","category":"mechanizable","coverage":"none","evidence":[],"profile":"core_lexical","why":"The set of planning-document names and paths is not inherently closed.","retain":"Do not cite planning-document paths in protected source comments."},
    {"id":"L4-M37","source":["M",77,77],"quote":"C++ `class` non-public data members use the `m_` prefix","category":"mechanizable","coverage":"none","evidence":[],"profile":"naming","why":"Member visibility and AST identity should determine applicability.","retain":"Prefix non-public class data members with m_."},
    {"id":"L4-M38","source":["M",77,77],"quote":"`struct` fields use bare `camelCase` names without `m_`.","category":"mechanizable","coverage":"none","evidence":[],"profile":"naming","why":"A text match cannot reliably distinguish fields from methods, macros or static constants.","retain":"Use bare camelCase names for struct fields."},
    {"id":"L4-M39","source":["M",77,77],"quote":"Restrict `struct` to public data aggregates","category":"judgment","coverage":"none","evidence":[],"profile":"naming","why":"Public fields alone do not prove that a type has no invariants or resource lifecycle.","retain":"Use struct for public data aggregates with only lightweight helpers."},
    {"id":"L4-M40","source":["M",77,77],"quote":"types encapsulating private state, invariants, or resource lifecycles must be `class`.","category":"judgment","coverage":"none","evidence":[],"profile":"naming","why":"Encapsulation suitability needs semantic review.","retain":"Use class for encapsulated invariants, private state and resource lifecycles."},
    {"id":"L4-M41","source":["M",78,78],"quote":"`MG_COMPONENT_LIST`, `MG_SINGLETON_LIST`, `MG_CONFIG_TABLES`, and `MG_DERIVED_TABLES` keep one entry per line inside `// clang-format off`.","constraint":"one entry per line","category":"mechanizable","coverage":"partial","evidence":["E03","E14"],"profile":"naming","why":"Inspected registries follow this presentation; future enforcement was not verified.","retain":"Keep registry macro entries one per line."},
    {"id":"L4-M42","source":["M",78,78],"quote":"inside `// clang-format off`.","category":"mechanizable","coverage":"partial","evidence":["E03","E14"],"profile":"naming","why":"The existing formatter guards are observable; complete matching of guard pairs was not audited.","retain":"Protect registry macro layout with clang-format off/on guards."},
    {"id":"L4-M43","source":["M",80,80],"quote":"do not use runtime exceptions for error handling.","category":"mechanizable","coverage":"none","evidence":[],"profile":"core_lexical","why":"The inspected headless compile settings are not evidence of a global exception prohibition.","retain":"Do not use runtime exceptions for core or sim error handling."},
    {"id":"L4-M44","source":["M",81,81],"quote":"Put readability first: use plain, explicit constructs","category":"judgment","coverage":"none","evidence":[],"profile":"naming","why":"Readability cannot be certified by syntax bans or test success.","retain":"Prefer plain, explicit code that makes the rule easy to read."},
    {"id":"L4-M45","source":["M",82,82],"quote":"only process-wide read-only data may be singleton or static","category":"judgment","coverage":"partial","evidence":["E10","E12"],"profile":"world","why":"Current World ownership is supporting evidence, not a complete mutable-global or shared-cache audit.","retain":"Restrict process-wide shared data to read-only data."},
    {"id":"L4-M46","source":["M",82,82],"quote":"per-battle mutable state must be owned by an instance.","category":"judgment","coverage":"partial","evidence":["E03","E10"],"profile":"world","why":"Types organize current state per World; complete ownership and aliasing were not proven.","retain":"Own all mutable battle state in the battle instance."},
    {"id":"L4-M47","source":["M",84,84],"quote":"No compatibility shim.","category":"judgment","coverage":"none","evidence":[],"profile":"architecture","why":"Interface-change policy cannot be inferred from a successful build.","retain":"Change interfaces directly; do not add compatibility shims."},
    {"id":"L4-M48","source":["M",84,84],"quote":"Do not null-check a value the type system already proves.","category":"judgment","coverage":"partial","evidence":["E30"],"profile":"naming","why":"Reference-returning get APIs support the rule; individual nullable APIs still require contract review.","retain":"Do not add null checks to values guaranteed by their API contract."},
    {"id":"L4-M49","source":["M",89,89],"quote":"Components are copyable reflected structs.","constraint":"copyability","category":"expressed_complete","coverage":"complete","evidence":["E06"],"profile":"ecs","why":"ComponentPool requires copy construction and assignment for each instantiated component type.","retain":"Registered component types must remain copyable."},
    {"id":"L4-M50","source":["M",89,89],"quote":"Components are copyable reflected structs.","constraint":"reflection","category":"expressed_complete","coverage":"complete","evidence":["E06"],"profile":"ecs","why":"ComponentPool statically requires the reflection trait. This does not prove every intended field is reflected.","retain":"Registered component types must satisfy the reflection contract."},
    {"id":"L4-M51","source":["M",89,89],"quote":"No virtual functions","category":"expressed_complete","coverage":"complete","evidence":["E06"],"profile":"ecs","why":"The non-polymorphic static assertion enforces this narrow property for registered component types.","retain":"Registered component types must be non-polymorphic."},
    {"id":"L4-M52","source":["M",89,89],"quote":"no owning pointers.","category":"judgment","coverage":"partial","evidence":["E06"],"profile":"ecs","why":"Copyability and reflection checks are not a general proof of nonownership; copyable ownership wrappers or concealed lifecycle state require review.","retain":"Components must not own resources through pointers."},
    {"id":"L4-M53","source":["M",91,91],"quote":"`each<Ts...>()` walks in creation order.","category":"judgment","coverage":"partial","evidence":["E07"],"profile":"ecs","why":"The traversal implementation uses entity order and finite tests exercise ordering histories.","retain":"Preserve creation-order ECS traversal."},
    {"id":"L4-M54","source":["M",91,91],"quote":"The upper bound is fixed when the walk starts","category":"expressed_complete","coverage":"complete","evidence":["E07"],"profile":"ecs","why":"Both inspected each overloads capture end before the loop. This covers this traversal bound, not arbitrary reentrant callback semantics.","retain":"Capture each traversal's upper bound at entry."},
    {"id":"L4-M55","source":["M",92,92],"quote":"`destroy()` marks. `flushDestroyed()` recycles.","category":"judgment","coverage":"partial","evidence":["E08"],"profile":"ecs","why":"Current APIs separate these operations; correct lifecycle usage by every caller is not certified.","retain":"Defer entity recycling until flushDestroyed."},
    {"id":"L4-M56","source":["M",54,54],"quote":"These fields enter snapshot/hash.","category":"judgment","coverage":"partial","evidence":["E03","E10"],"profile":"world","why":"Generic serialization covers reflected registered state, but this lane did not prove that every pending input field or future timer is included.","retain":"Include all pending input state and its timing in reflection, snapshot and hash."},
    {"id":"L4-M57","source":["M",96,96],"quote":"Add behaviour by adding a row, an `AiCondition` or an `AiAction`; do not add a tree.","category":"judgment","coverage":"partial","evidence":["E13"],"profile":"ai","why":"The current table implements this architecture; it does not prevent a future parallel decision path.","retain":"Extend monster decisions through the existing rule table and typed conditions/actions."},
    {"id":"L4-M58","source":["M",100,100],"quote":"`ChancePercent` must be the last test of its row","category":"mechanizable","coverage":"none","evidence":["E13"],"profile":"ai","why":"A constexpr table does not validate this invariant. Current default rows do not establish a future-row check.","retain":"Validate that ChancePercent is the final active test in every AI row."},
    {"id":"L4-M59","source":["M",110,110],"quote":"A hash mismatch refuses to load.","category":"expressed_complete","coverage":"complete","evidence":["E17"],"profile":"archive","why":"The loader explicitly compares schemaHash and returns false on mismatch.","retain":"Reject config archives whose schemaHash differs from the compiled schema."},
    {"id":"L4-M60","source":["M",115,115],"quote":"`sim::World::tick(const FrameInput&)` is the only frame step.","category":"judgment","coverage":"partial","evidence":["E02"],"profile":"architecture","why":"The intended frame API exists, but exclusive use is not proved by the current implementation alone.","retain":"Advance simulation frames through World::tick."},
    {"id":"L4-M61","source":["M",133,133],"quote":"Cross-entity references are `Entity` handles.","category":"judgment","coverage":"partial","evidence":["E09"],"profile":"ecs","why":"The handle type provides generation identity; complete cross-reference storage was not audited.","retain":"Store cross-entity identity as generation-bearing Entity handles."},
    {"id":"L4-M62","source":["M",134,134],"quote":"It never calls rendering or audio.","constraint":"rendering calls","category":"judgment","coverage":"none","evidence":[],"profile":"architecture","why":"Include restrictions alone do not prove absence of indirect rendering calls.","retain":"Simulation must communicate rendering facts through presentation events."},
    {"id":"L4-M63","source":["M",134,134],"quote":"It never calls rendering or audio.","constraint":"audio calls","category":"judgment","coverage":"none","evidence":[],"profile":"architecture","why":"A complete call graph and bridge inventory was not reviewed.","retain":"Simulation must emit audio facts without invoking audio playback."},
    {"id":"L4-M64","source":["M",134,134],"quote":"The presentation layer never writes sim state.","category":"judgment","coverage":"partial","evidence":["E04","E11"],"profile":"world","why":"Allowed facade includes and finite view tests cannot prove all presentation code is read-only.","retain":"Presentation reads simulation facts and must not mutate simulation state."},
    {"id":"L4-M65","source":["M",135,135],"quote":"One `Random` lives in the `RngState` singleton.","category":"judgment","coverage":"partial","evidence":["E12"],"profile":"world","why":"The intended RNG owner exists; no universal constructor/call-site inventory was performed.","retain":"Use the World-owned RngState for simulation randomness."},
    {"id":"L4-M66","source":["M",135,135],"quote":"Logic code does not construct another one.","category":"mechanizable","coverage":"none","evidence":["E12"],"profile":"core_lexical","why":"No complete Random construction inventory or alias-aware enforcement was checked.","retain":"Do not construct additional simulation RNGs."},
    {"id":"L4-M67","source":["M",157,157],"quote":"`io::setVfs` must run before `Config::load` / `AvatarAssetCache::load`.","category":"judgment","coverage":"partial","evidence":["E31"],"profile":"vfs","why":"Client installation sets the pointer, but every client/headless/server startup sequence was not reviewed.","retain":"Install the VFS before loading config or avatar assets."},
    {"id":"L4-M68","source":["M",150,150],"quote":"Shared code uses `io::vfs()`.","category":"judgment","coverage":"partial","evidence":["E31"],"profile":"vfs","why":"The shared entry point exists; complete IO call-site ownership was not audited.","retain":"Route shared runtime asset IO through io::vfs()."},
    {"id":"L4-M69","source":["M",38,38],"quote":"derived tables lowered by the converter; do not edit by hand","category":"judgment","coverage":"partial","evidence":["E15"],"profile":"converter","why":"Generated rows are converter outputs. This must not prohibit intentional edits to the C++ schema definitions themselves.","retain":"Change source data or lowering and regenerate derived rows; edit schema definitions when intentionally changing the schema."},

    {"id":"L4-G01","source":["G",3,3],"quote":"maintain them there and regenerate instead of only editing these outputs.","category":"judgment","coverage":"partial","evidence":["E18"],"profile":"import","why":"The annotation mechanism exists, but source/output ownership is a workflow obligation.","retain":"Maintain imported project fields in TableAnnotations.lua and regenerate their Config outputs."},
    {"id":"L4-G02","source":["G",3,3],"quote":"Compare imported output byte-for-byte in a temporary directory before writing Config.","category":"judgment","coverage":"none","evidence":[],"profile":"import","why":"No temporary import or byte comparison was run in this audit.","retain":"Preview imports in a temporary output directory and compare before replacing Config tables."},
    {"id":"L4-G03","source":["G",5,5],"quote":"do not infer animation names from ids or prefixes.","category":"judgment","coverage":"none","evidence":[],"profile":"import","why":"Animation binding semantics and all importer paths were not audited.","retain":"Author phantom animation names explicitly."},
    {"id":"L4-G04","source":["G",7,7],"quote":"keep their field names stable or update `game/src/tables.rs` too.","category":"unresolved","coverage":"none","evidence":[],"profile":"workflow","why":"The server reader contract belongs to the server lane and was not independently verified here.","retain":"Coordinate shared loadout-table field changes with the game service reader."},
    {"id":"L4-G05","source":["G",27,27],"quote":"Do not write engine-relative `mugen/...` without the leading slash.","category":"unresolved","coverage":"partial","evidence":["E20"],"profile":"vfs","why":"The importer deliberately preserves slashless res_sound paths. The existing exception must be reconciled before treating this as a complete prohibition.","retain":"Define canonical asset paths explicitly and preserve the documented res_sound spelling until its separate migration is approved."},
    {"id":"L4-G06","source":["G",31,31],"quote":"`input_rule` must have exactly one row, id=1","category":"expressed_complete","coverage":"complete","evidence":["E24"],"profile":"converter","why":"The lowering validation explicitly rejects any other row count or key.","retain":"Require exactly one input_rule row with id=1."},
    {"id":"L4-G07","source":["G",31,31],"quote":"`attackRepeatFrames=6` and `commandStepFrames=9` are positive frame counts.","constraint":"attackRepeatFrames positivity","category":"expressed_complete","coverage":"complete","evidence":["E24"],"profile":"converter","why":"The converter checks positivity; 6 is current data, not the full allowed domain.","retain":"Require attackRepeatFrames > 0; document its current value separately."},
    {"id":"L4-G08","source":["G",31,31],"quote":"`attackRepeatFrames=6` and `commandStepFrames=9` are positive frame counts.","constraint":"commandStepFrames positivity","category":"expressed_complete","coverage":"complete","evidence":["E24"],"profile":"converter","why":"The converter checks positivity; 9 is current data, not a hardcoded upper or exact bound.","retain":"Require commandStepFrames > 0; document its current value separately."},
    {"id":"L4-G09","source":["G",31,31],"quote":"`hotbar_slot` is nonempty","category":"expressed_complete","coverage":"complete","evidence":["E24"],"profile":"converter","why":"The boundary explicitly rejects an empty table.","retain":"Require a nonempty hotbar_slot table."},
    {"id":"L4-G10","source":["G",31,31],"quote":"ids exactly 1..12 unique","constraint":"complete ID set","category":"unresolved","coverage":"partial","evidence":["E24"],"profile":"converter","why":"The implementation validates a range and uniqueness, not the presence of all twelve IDs.","retain":"Decide whether IDs must form the full set or merely lie in 1..kHotbarKeyCount; retain the stricter assertion until that decision."},
    {"id":"L4-G11","source":["G",31,31],"quote":"ids exactly 1..12 unique","constraint":"uniqueness","category":"expressed_complete","coverage":"complete","evidence":["E24"],"profile":"converter","why":"The converter rejects duplicate slot IDs.","retain":"Require unique hotbar slot IDs."},
    {"id":"L4-G12","source":["G",31,31],"quote":"at most 12 rows","category":"expressed_complete","coverage":"complete","evidence":["E24"],"profile":"converter","why":"The boundary caps row count at kHotbarKeyCount.","retain":"Do not exceed kHotbarKeyCount hotbar rows."},
    {"id":"L4-G13","source":["G",31,31],"quote":"no page exceeds 12 HUD skill nodes","category":"expressed_complete","coverage":"complete","evidence":["E24"],"profile":"converter","why":"The converter counts each positive page and rejects excess entries.","retain":"Do not exceed kHotbarPageNodeCount rows on a page."},
    {"id":"L4-G14","source":["G",32,32],"quote":"use only `↑↓←→↖↗↙↘` and `<Attack>`/`<Jump>`/`<Skill>`","category":"expressed_complete","coverage":"complete","evidence":["E23"],"profile":"converter","why":"The command compiler accepts only its declared token tables.","retain":"Use only the supported direction and action tokens in commands."},
    {"id":"L4-G15","source":["G",32,32],"quote":"without whitespace","category":"expressed_complete","coverage":"complete","evidence":["E23"],"profile":"converter","why":"Whitespace matches no supported token and fails compilation.","retain":"Do not put whitespace in command strings."},
    {"id":"L4-G16","source":["G",32,32],"quote":"at most 8 steps","category":"expressed_complete","coverage":"complete","evidence":["E23"],"profile":"converter","why":"Compilation rejects step counts above the typed command limit.","retain":"Limit commands to kMaxCommandSteps."},
    {"id":"L4-G17","source":["G",32,32],"quote":"ending in a key.","category":"expressed_complete","coverage":"complete","evidence":["E23"],"profile":"converter","why":"The compiler explicitly checks the last step kind.","retain":"End every nonempty command with a key token."},
    {"id":"L4-G18","source":["G",33,33],"quote":"commands on passive/basicAction leaves","constraint":"passive leaves","category":"expressed_complete","coverage":"complete","evidence":["E23"],"profile":"converter","why":"Command building explicitly rejects non-Active leaves with a command.","retain":"Passive leaves must not declare commands."},
    {"id":"L4-G19","source":["G",33,33],"quote":"commands on passive/basicAction leaves","constraint":"basicAction leaves","category":"expressed_complete","coverage":"complete","evidence":["E23"],"profile":"converter","why":"Command building explicitly rejects basicAction leaves with a command.","retain":"Basic-action leaves must not declare commands."},
    {"id":"L4-G20","source":["G",33,33],"quote":"identical steps in one base-class lineage (including sibling professions, even with different priorities)","category":"expressed_complete","coverage":"complete","evidence":["E23"],"profile":"converter","why":"The builder compares commands in the learned lineage set regardless of priority.","retain":"Reject duplicate command steps within a base-class lineage."},
    {"id":"L4-G21","source":["G",33,33],"quote":"a shorter suffix that shadows a longer lower-priority command with the same terminal key","category":"expressed_complete","coverage":"complete","evidence":["E23"],"profile":"converter","why":"The explicit suffix and priority checks reject this condition.","retain":"Reject a higher-priority short suffix that makes a longer command unreachable."},
    {"id":"L4-G22","source":["G",33,33],"quote":"sim never parses the strings.","category":"judgment","coverage":"partial","evidence":["E23","E15"],"profile":"architecture","why":"The converter compiles commands and packs CommandDef; absence of all runtime string parsing is not proved by that mechanism alone.","retain":"Compile command syntax in the converter; simulation consumes typed steps."},
    {"id":"L4-G23","source":["G",40,40],"quote":"Condition-243 JudgeTable has its own namespace: 1/2/3 (−1 is rejected).","category":"expressed_complete","coverage":"complete","evidence":["E27"],"profile":"converter","why":"The lowering branch accepts only 1/2/3, and explicit finite negative tests include -1.","retain":"Decode JudgeTable independently and reject values outside 1/2/3."},
    {"id":"L4-G24","source":["G",49,49],"quote":"Every Lua field must appear in the C++ struct.","category":"expressed_complete","coverage":"complete","evidence":["E16"],"profile":"converter","why":"For reflected Lua records, unexpected explicit fields are rejected by the generic reader. This does not prove C++ reflection declaration completeness.","retain":"Reject Lua fields absent from the reflected schema."},
    {"id":"L4-G25","source":["G",50,50],"quote":"Every struct field must have a corresponding Lua field (or a registered default).","category":"judgment","coverage":"partial","evidence":["E16","E18"],"profile":"converter","why":"The reader requires every reflected field after default expansion; it cannot detect a C++ member accidentally omitted from reflection.","retain":"Supply every reflected source field after default expansion, and review that reflection includes every intended schema member."},
    {"id":"L4-G26","source":["G",51,51],"quote":"Type mismatches, non-integer values in integer fields, and duplicate ids are reported in one pass.","constraint":"type mismatch rejection","category":"expressed_complete","coverage":"complete","evidence":["E16"],"profile":"converter","why":"Generic type-specific reads add path-qualified errors and fail the read.","retain":"Reject source values with the wrong schema type."},
    {"id":"L4-G27","source":["G",51,51],"quote":"Type mismatches, non-integer values in integer fields, and duplicate ids are reported in one pass.","constraint":"nonintegral integer values","category":"expressed_complete","coverage":"complete","evidence":["E16"],"profile":"converter","why":"Fractional and nonfinite values fail readInteger. Integral floating values and reported saturation are separate documented behavior.","retain":"Reject fractional or nonfinite values for integer fields."},
    {"id":"L4-G28","source":["G",51,51],"quote":"Type mismatches, non-integer values in integer fields, and duplicate ids are reported in one pass.","constraint":"duplicate keys","category":"expressed_complete","coverage":"complete","evidence":["E16"],"profile":"converter","why":"The reader detects duplicate ById, compound or profile/level keys according to the registered strategy.","retain":"Reject duplicate keys according to each table's registered key strategy."},
    {"id":"L4-G29","source":["G",53,53],"quote":"if derived data is needed, compute it in the converter.","category":"judgment","coverage":"partial","evidence":["E15"],"profile":"converter","why":"The architecture supplies a lowering stage; it does not prevent adding ad hoc runtime derivation.","retain":"Compute derived configuration data in the converter."},
    {"id":"L4-G30","source":["G",62,62],"quote":"only lowered runtime data contributes to `config.bin` and its schema hash.","category":"expressed_complete","coverage":"complete","evidence":["E14","E15"],"profile":"archive","why":"ConfigArchive reflection expands only the runtime registry; SourceArchive is read separately.","retain":"Keep converter-only records out of ConfigArchive and its schema hash."},
    {"id":"L4-G31","source":["G",21,21],"quote":"Ability conditions use only −1/1/2/3","category":"expressed_complete","coverage":"complete","evidence":["E25"],"profile":"converter","why":"The converter has explicit accepted branches and reports unsupported conditions.","retain":"Accept only the separate Ability condition namespace -1/1/2/3."},
    {"id":"L4-G32","source":["G",21,21],"quote":"unsupported codes and conditional positive periods are converter errors","constraint":"conditional positive periods","category":"expressed_complete","coverage":"complete","evidence":["E25"],"profile":"converter","why":"Positive interval plus condition 1..3 explicitly fails lowering.","retain":"Reject positive Ability periods combined with conditional modes 1..3."},
    {"id":"L4-G33","source":["G",23,23],"quote":"`HitDef.hitMust` source values must be 0 or 1.","category":"expressed_complete","coverage":"complete","evidence":["E22"],"profile":"converter","why":"The lowering branch explicitly rejects all other integer values.","retain":"Require hitMust to be 0 or 1."},
    {"id":"L4-G34","source":["G",23,23],"quote":"from exactly two authored numeric offsets, with no empty/short fallback","category":"expressed_complete","coverage":"complete","evidence":["E22"],"profile":"converter","why":"The source type is an integer vector and lowering requires size 2; finite tests exercise malformed shape and type.","retain":"Require exactly two integer vertexPos offsets; do not supply fallback offsets."},

    {"id":"L4-T01","source":["T",15,15],"quote":"don't edit it unless a task explicitly authorizes a third-party change.","category":"judgment","coverage":"none","evidence":[],"profile":"vendor_tools","why":"Authorization is a task-level condition and cannot be established by scanning file changes.","retain":"Modify Tools/3rd only when the task explicitly authorizes the dependency change."},
    {"id":"L4-T02","source":["T",19,19],"quote":"No profession or skill relationship is inferred from id digits.","category":"judgment","coverage":"partial","evidence":["E18","E21"],"profile":"import","why":"Inspected mappings use explicit authored IDs. This is not a complete negative audit of every tool.","retain":"Express profession and skill relationships as data; do not decode them from ID digits."},
    {"id":"L4-T03","source":["T",19,19],"quote":"Full imports reject annotation ids missing from the source","category":"expressed_complete","coverage":"complete","evidence":["E18"],"profile":"import","why":"applyAnnotations checks row/removal annotation targets when no partial ID selection is present.","retain":"Reject stale annotation targets during full imports."},
    {"id":"L4-T04","source":["T",19,19],"quote":"additions that now collide with source rows.","category":"expressed_complete","coverage":"complete","evidence":["E18"],"profile":"import","why":"The addition path asserts that each selected addition ID is absent from seen source rows.","retain":"Reject project additions whose IDs collide with source rows."},
    {"id":"L4-T05","source":["T",21,21],"quote":"Only registered import kinds are written.","category":"expressed_complete","coverage":"complete","evidence":["E19"],"profile":"import","why":"convertKind rejects unknown kinds and derives the destination from a registered kind. This covers the generic Import path only.","retain":"The generic importer may write only registered kinds."},
    {"id":"L4-T06","source":["T",21,21],"quote":"`--output-dir` redirects output and obsolete split-table cleanup only","category":"expressed_complete","coverage":"complete","evidence":["E19"],"profile":"import","why":"The inspected conversion function uses outputDir for output and deleteAfter cleanup, while resource reads use axmolRoot.","retain":"Keep redirected table output and split-table cleanup within outputDir."},
    {"id":"L4-T07","source":["T",21,21],"quote":"it cannot be combined with `--delete-legacy-maps`.","category":"expressed_complete","coverage":"complete","evidence":["E19"],"profile":"import","why":"The CLI explicitly asserts that these options are not combined.","retain":"Reject output-dir together with delete-legacy-maps."},
    {"id":"L4-T08","source":["T",30,30],"quote":"`BuffLower` validates maxStacks=1 and empty persistent ops for the manually acquired Crazy latch.","constraint":"stack bound","category":"expressed_complete","coverage":"complete","evidence":["E26"],"profile":"converter","why":"The BuffCrazy lowering branch explicitly rejects any other stack bound.","retain":"Require maxStacks=1 for the manual Crazy latch."},
    {"id":"L4-T09","source":["T",30,30],"quote":"`BuffLower` validates maxStacks=1 and empty persistent ops for the manually acquired Crazy latch.","constraint":"persistent-op exclusion","category":"expressed_complete","coverage":"complete","evidence":["E26"],"profile":"converter","why":"The same boundary rejects nonempty persistent ops independently of the stack condition.","retain":"Require no persistent ops for the manual Crazy latch."},

    {"id":"L4-D01","source":["D",153,153],"quote":"`core/` 不依赖 `sim/`。","category":"mechanizable","coverage":"none","evidence":[],"profile":"core_lexical","why":"A complete include and link dependency audit was not performed.","retain":"Keep core independent of sim."},
    {"id":"L4-D02","source":["D",155,155],"quote":"`buff::rules` 不依赖 combat/skill","category":"unresolved","coverage":"partial","evidence":["E05"],"profile":"architecture","why":"BuffOps directly includes combat and skill rule headers, contradicting the literal dependency direction.","retain":"Retain this dependency constraint pending review of explicit synchronous exceptions or a deliberate architecture change."},
    {"id":"L4-D03","source":["D",1124,1124],"quote":"xxh64（快照字节）","category":"expressed_complete","coverage":"complete","evidence":["E10"],"profile":"world","why":"World::hash serializes the world then hashes exactly that buffer. This does not prove that every simulation influence is serialized.","retain":"Compute World hash from canonical snapshot bytes."},
    {"id":"L4-D04","source":["D",1139,1139],"quote":"每场战斗的全部可变状态都在 `World` 内（组件、单例）；无静态可变量。","category":"judgment","coverage":"partial","evidence":["E03","E10","E12"],"profile":"world","why":"World owns registered state, but global caches, aliasing and the nonserialized DrawPolicy instrumentation exception require semantic scope review.","retain":"Keep mutable production battle state within each World; keep test instrumentation explicitly outside the production replay contract."}
  ],
  "conflicts_and_current_facts": [
    {
      "id": "L4-F01",
      "kind": "conflicting current version assertions",
      "sources": [
        {"source":["C",11,11],"quote":"Current snapshot28/replay21/setup2"},
        {"source":["G",19,19],"quote":"Current constants are snapshot28/replay21/setup2"},
        {"source":["T",30,30],"quote":"Current constants are snapshot28/replay21/setup2"},
        {"source":["D",1126,1126],"quote":"当前 `kWorldSnapshotVersion` 为 **28**"}
      ],
      "evidence": ["E32"],
      "current_fact": "Snapshot=29, replay=23, setup codec=3.",
      "proposal": "Replace present-tense version assertions with links to source constants. Preserve older values as dated historical records; do not reinterpret old validation results as current."
    },
    {
      "id": "L4-F02",
      "kind": "stale runtime table count",
      "sources": [
        {"source":["M",16,17],"quote":"config.bin packs 38 shared tables"},
        {"source":["T",28,28],"quote":"38 shared tables"},
        {"source":["R",100,100],"quote":"38 张共享表"},
        {"source":["D",1227,1227],"quote":"38 张共享表"}
      ],
      "evidence": ["E14"],
      "current_fact": "MG_CONFIG_TABLES contains 39 shared entries plus 12 derived entries, 51 total.",
      "proposal": "Use registry links as authority. If retaining counts, update the current count without deleting earlier historical measurements."
    },
    {
      "id": "L4-F03",
      "kind": "stale source registry count",
      "sources": [
        {"source":["K",18,18],"quote":"`MG_SOURCE_TABLES` 的 12 张战斗源表 + 2 张编码表 + `boss_warning` 共 15 张"}
      ],
      "evidence": ["E15"],
      "current_fact": "MG_SOURCE_TABLES contains 17 entries, including ghost_color and crazy_attack.",
      "proposal": "Reconcile the mapping document with the source registry; preserve any historical count only with an explicit historical label."
    },
    {
      "id": "L4-F04",
      "kind": "stale count outside generic Import",
      "sources": [
        {"source":["G",3,3],"quote":"the other 13 tables remain independently maintained"},
        {"source":["T",21,21],"quote":"the other 13 Config tables stay independently maintained"},
        {"source":["R",77,77],"quote":"其余 13 张独立维护的表完全不参与导入"}
      ],
      "evidence": ["E35"],
      "current_fact": "Current worktree has 56 Config Lua files and 42 registered generic Import kinds, leaving 14 files outside that importer.",
      "scope_limit": "This does not establish manual ownership of every excluded file or audit a separate artifact-generating pipeline.",
      "proposal": "Describe generic Import ownership by registry rather than a stale independent-table count."
    },
    {
      "id": "L4-F05",
      "kind": "JudgeTable namespace conflict",
      "sources": [
        {"source":["M",108,108],"quote":"condition-243 JudgeTable (its own namespace, 1/2/3 or -1)"},
        {"source":["G",40,40],"quote":"Condition-243 JudgeTable has its own namespace: 1/2/3 (−1 is rejected)."}
      ],
      "evidence": ["E27"],
      "current_fact": "The converter rejects -1 and accepts only nonempty 1/2/3 parameters.",
      "proposal": "Correct the current mugen assertion to reject -1. Do not generalize rules from the separate operation or condition-175 namespaces."
    },
    {
      "id": "L4-F06",
      "kind": "path policy conflicts with deliberate importer behavior",
      "sources": [
        {"source":["G",27,27],"quote":"Do not write engine-relative `mugen/...` without the leading slash."},
        {"source":["R",91,91],"quote":"res_sound 维持已提交的 `mugen/sound/...` 拼写"}
      ],
      "evidence": ["E20"],
      "current_fact": "The importer deliberately strips the slash for res_sound, and current source rows retain that spelling.",
      "proposal": "State the existing data exception and separate migration requirement. Do not silently normalize data during an instruction cleanup."
    },
    {
      "id": "L4-F07",
      "kind": "hotbar full-set assertion exceeds inspected validation",
      "sources": [
        {"source":["G",31,31],"quote":"ids exactly 1..12 unique"},
        {"source":["R",136,136],"quote":"id 恰为 1..12 且不重复"}
      ],
      "evidence": ["E24"],
      "current_fact": "The inspected validator requires nonempty, at most 12, unique IDs within 1..12 and valid page counts. It does not require every ID to occur.",
      "proposal": "Resolve whether the intended contract is a complete set or a bounded subset. Do not claim the stronger invariant is already enforced."
    },
    {
      "id": "L4-F08",
      "kind": "domain ownership conflict",
      "sources": [
        {"source":["M",33,33],"quote":"They write only their own domain's components"}
      ],
      "evidence": ["E05"],
      "current_fact": "BuffOps writes Stats, SkillBook and Health state.",
      "proposal": "Keep the constraint pending parent architecture review. Resolve the intended write authority explicitly; do not delete the rule merely because implementation violates its literal wording."
    },
    {
      "id": "L4-F09",
      "kind": "rule dependency conflict",
      "sources": [
        {"source":["D",155,155],"quote":"`buff::rules` 不依赖 combat/skill"}
      ],
      "evidence": ["E05"],
      "current_fact": "BuffOps includes combat/DamageRules.h and skill/SkillRules.h and invokes skill rule helpers.",
      "proposal": "Review the accepted synchronous dependency graph. Source presence is a counterexample, not authorization to weaken the documented architecture."
    },
    {
      "id": "L4-F10",
      "kind": "stale inert SummonLink assertion",
      "sources": [
        {"source":["R",104,104],"quote":"`BuffOp.summonRoleId` 现已声明默认 0 并反射，Buff 降级与执行暂不填写。"}
      ],
      "evidence": ["E28"],
      "current_fact": "lowerSummonRole fills SummonLink.summonRoleId from the bound ability's first action_effect summon reference.",
      "proposal": "Mark the inert statement as historical and link the current lowering chain. This audit does not certify the complete runtime summon lifecycle."
    },
    {
      "id": "L4-F11",
      "kind": "stale mapping matrix wiring assertions",
      "sources": [
        {"source":["K",47,47],"quote":"Pack 尚未接线"},
        {"source":["K",58,59],"quote":"Pack 尚未接线"}
      ],
      "evidence": ["E14","E15"],
      "current_fact": "special_ability is a registered source table, battle_ability is a runtime derived table, and obstacle/goods are runtime registry entries.",
      "proposal": "Reconcile these rows and their old Config-map/type names before using the matrix as an authority. The rest of the matrix remains unresolved."
    },
    {
      "id": "L4-F12",
      "kind": "header line-count inconsistency",
      "sources": [
        {"source":["M",31,31],"quote":"four-line header"}
      ],
      "evidence": ["E04"],
      "current_fact": "The specified row/name plus four IO fields form five comment lines; inspected FlushSystem uses five.",
      "proposal": "Name the five required fields instead of retaining the incorrect line count."
    },
    {
      "id": "L4-F13",
      "kind": "explicit annotation IDs are data",
      "sources": [
        {"source":["T",19,19],"quote":"field defaults and id-keyed overrides"},
        {"source":["G",43,43],"quote":"C++ contains no content-id rules."}
      ],
      "evidence": ["E18","E21","E34"],
      "current_fact": "TableAnnotations row 55 ink binding and row 24 portal-key binding are explicit authored data. SkillLower uses a generic mapping. verify separately contains content-specific smoke assertions.",
      "proposal": "Distinguish authored bindings, source-code comments, rule-kind/condition codes, runtime content-ID dispatch and verification fixtures. Do not flag explicit data annotations as forbidden product-ID special cases, and do not claim a complete negative audit of Tools C++."
    },
    {
      "id": "L4-F14",
      "kind": "snapshot proof boundary",
      "sources": [
        {"source":["D",1122,1122],"quote":"`DrawPolicy`"},
        {"source":["D",1139,1139],"quote":"每场战斗的全部可变状态都在 `World` 内"}
      ],
      "evidence": ["E10","E12"],
      "current_fact": "DrawPolicy affects RNG results while remaining outside serialized bytes and clone state.",
      "proposal": "Keep the production-state completeness invariant and document the test/summary instrumentation exception explicitly. Snapshot/hash success alone cannot certify all behavior-affecting state."
    }
  ],
  "unresolved_sections": [
    {
      "id": "L4-U01",
      "sources": [["C",11,11],["C",32,32],["M",43,43],["G",19,19],["T",30,30],["D",4,4],["D",1126,1126]],
      "anchor_quote": "Finish S4e review/handoff",
      "status": "unresolved",
      "reason": "Gigantic mixed paragraphs contain phase barriers, approval conclusions, schema/archive history, counts, semantic claims and deferred work. Only the separately listed constants and narrow conflicts were checked.",
      "retain": "Preserve historical conclusions, acceptance limits and phase barriers until parent review establishes their current scope."
    },
    {
      "id": "L4-U02",
      "sources": [["C",34,48],["M",43,61],["D",1148,1180]],
      "anchor_quote": "real-game appearance and comfort remain pending visual acceptance",
      "status": "unresolved",
      "reason": "Hit flashes, event batching, Ghost and outline ownership, NPC/dialogue/features, dungeon entry, click-run persistence, hotbar paging and complete input/network behavior were not semantically audited.",
      "retain": "Preserve the behavior specifications and visual-acceptance limitations."
    },
    {
      "id": "L4-U03",
      "sources": [["M",35,37],["G",19,25],["T",30,40],["D",160,1112]],
      "anchor_quote": "bounded runtime rules in DESIGN §5.10",
      "status": "unresolved",
      "reason": "Buff lifecycle, Watch/StateTimer, removal pulses, cooldown aliases, summon/rattle ownership, Ability binding/root history and combat/death ordering require dedicated source and scenario analysis. Narrow converter checks do not certify these systems.",
      "retain": "Keep the current normative specifications and their bounded-equivalence caveats."
    },
    {
      "id": "L4-U04",
      "sources": [["M",79,84]],
      "anchor_quote": "Comment every type, member variable, and function with a concise Chinese comment.",
      "status": "unresolved remainder",
      "reason": "Chinese-comment completeness, trivial-accessor exception, graceful-failure return policy, clever templates, implicit conversion suitability and the exhaustive nullable-lookup assertion were not fully reviewed. Classified quotes elsewhere do not consume this remainder.",
      "retain": "Retain these conventions pending separate style and API-contract review."
    },
    {
      "id": "L4-U05",
      "sources": [["M",121,132],["R",163,182]],
      "anchor_quote": ".box export writes a preview of that override",
      "status": "unresolved remainder",
      "reason": "Runtime placement helper was inspected. Export depth selection, radius consumers, hit spark and hurt-number placement, obstacle/goods volumes, debug projection and interpolation were not fully traced.",
      "retain": "Do not delete the geometry specification based solely on helper tests."
    },
    {
      "id": "L4-U06",
      "sources": [["G",57,64],["T",36,36],["R",93,104]],
      "anchor_quote": "After changing tables, rebuild config.bin",
      "status": "unresolved workflow verification",
      "reason": "New-table scaffold procedure, complete derived-family CMake wiring, regeneration identity and both-target build acceptance were not executed or exhaustively traced.",
      "retain": "Keep coordinated schema, regeneration and client/server validation requirements."
    },
    {
      "id": "L4-U07",
      "sources": [["R",26,74]],
      "anchor_quote": "所有校验与序列化须在打开或截断任何请求的最终输出前完成",
      "status": "unresolved",
      "reason": "Exporter transactional ordering, numeric/UTF-8 preservation, staging-path requirements, source blockers and the claimed 115 checks were inventoried but not independently reviewed.",
      "retain": "Keep exporter safety and publication instructions; no approval flow is introduced by this audit."
    },
    {
      "id": "L4-U08",
      "sources": [["R",106,128],["R",153,190],["R",197,208]],
      "anchor_quote": "这些是存储/传输边界",
      "status": "unresolved",
      "reason": "Complete Ghost reachability, Boss-warning resource compilation, avatar packing, generation fingerprints/orphan cleanup and hero attribute expansion are separate long specifications.",
      "retain": "Keep their explicit coverage limits and current source-ownership rules."
    },
    {
      "id": "L4-U09",
      "sources": [["D",1233,1420]],
      "anchor_quote": "效果摘要（golden）格式契约",
      "status": "unresolved remainder",
      "reason": "Migration acceptance tables, prior decisions, comparator tolerances, known-deviation suppression and script contracts were not reconciled with their complete current implementations. Selected appendix lines were read only to identify scope.",
      "retain": "Do not substitute tolerant scenario comparison for byte-identical refactor evidence."
    },
    {
      "id": "L4-U10",
      "sources": [["K",1,127]],
      "anchor_quote": "权威源码",
      "status": "unresolved remainder",
      "reason": "The matrix has confirmed stale counts and wiring claims. Other type names, nested records, BehaviorTemplate descriptions, source mappings and runtime attribute descriptions remain unverified.",
      "retain": "Use the cited source registries as authority while retaining historical matrix conclusions until reviewed."
    },
    {
      "id": "L4-U11",
      "sources": [["C",60,60],["M",158,158],["T",9,13]],
      "anchor_quote": "CONTENT_VFS_PACK",
      "status": "unresolved",
      "reason": "Android packaging, generated asset retention/deletion, Spine export defaults, protocol exclusions and bundled-tool download selection were not validated.",
      "retain": "Keep the operational instructions until the relevant pipeline owner verifies them."
    },
    {
      "id": "L4-U12",
      "sources": [["C",1,60],["M",1,158],["G",1,64],["T",1,40]],
      "anchor_quote": "all unclassified nonblank remainder",
      "status": "explicit coverage backstop",
      "reason": "Any effective constraint not represented by an exact atomic-rule quote above remains unresolved. No percentage or universal semantic-audit completion is claimed.",
      "retain": "No unresolved constraint is eligible for deletion."
    }
  ],
  "proposal_wording": [
    "Treat source registries, format constants and conversion boundaries as authority for current layout. Keep historical versions, hashes, counts and acceptance conclusions in dated records.",
    "Keep frame scheduling in kSchedule, battle state in each World, and cross-entity identity in Entity handles. Include all production state that affects continuation in reflection, snapshots and hashes.",
    "Keep queries and presentation read-only. Assign request consumers and synchronous rule authority explicitly; lexical scans and finite scenarios do not replace ownership or purity review.",
    "Maintain imported project data in TableAnnotations.lua. Preview generic imports before replacing Config output. Explicit ID-keyed data bindings are allowed; inferring relationships from ID digits is prohibited.",
    "Compile source syntax and validate data at conversion boundaries. Keep source-only records outside ConfigArchive; regenerate derived rows from source data and lowering.",
    "Retain the unresolved Buff write/dependency constraints until a deliberate architecture decision reconciles their wording with implementation. Do not resolve a violation by silently deleting its constraint.",
    "Do not remove historical phase limits, acceptance caveats or behavior specifications during instruction cleanup without reviewing their conclusions."
  ],
  "audit_domain_markdown": "Bounded read-only audit of Client, mugen, Config and Tools instructions. No files, archives, goldens or old ablation results changed. No builds, tests, imports or packing ran. All four AGENTS files were read; unclassified nonblank text and the listed long specifications remain explicitly unresolved.\n\nConfirmed current facts: snapshot 29, replay 23, setup codec 3; 39 shared runtime tables plus 12 derived tables; 17 source-only tables; 42 generic Import kinds and 14 current Config files outside that importer. Several present-tense document assertions still report older values. JudgeTable rejects -1. The importer deliberately preserves slashless res_sound paths. SummonLink lowering now populates summonRoleId.\n\nTwo architecture conflicts require parent review: BuffOps writes components across domains despite the own-domain-write assertion, and it depends on combat/skill despite the documented dependency prohibition. Neither conflict justifies automatically deleting the constraint. The hotbar validator also enforces a unique bounded set, not the documented complete 1..12 set.\n\nCompiler assertions completely cover narrow registered-component properties: reflection, copyability and non-polymorphism. They do not prove absence of ownership, complete reflection of intended state or query purity. Existing scenario tests provide finite evidence. World hashing covers canonical serialized bytes; nonserialized DrawPolicy instrumentation illustrates why hash preservation alone cannot certify all behavior-affecting state.\n\nNo deletions are recommended from this bounded review. Preserve historical conclusions and all unresolved constraints. The accompanying JSON records exact source quotes, evidence locations, check commands, scope, risks, retained wording and explicit coverage gaps. Parent review and verification remain outstanding."
}
```