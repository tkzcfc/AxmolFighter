```json
{
  "schema_version": 1,
  "lane": "platform",
  "status": "final_partial_semantic_audit",
  "root": "/Users/fangcheng/work/AxmolFighter",
  "delivery": {
    "files_written": [],
    "source_changes": [],
    "tests_builds_generators_or_experiments_run": [],
    "approval_prompts": false,
    "deletion_proposals": [],
    "persistence_owner": "Parent session",
    "freshness": "Evidence records the worktree when inspected. Subsequent fixer changes were not re-read; observed findings require parent verification before being described as still present.",
    "scope_closed": true
  },
  "schema": {
    "paths": "Exact repository-relative paths, resolved against root.",
    "lines": "Inclusive physical line ranges.",
    "rule_row": [
      "stable_id",
      "source_lines",
      "exact_source_quote",
      "category",
      "actual_coverage",
      "evidence_ids",
      "check_ids",
      "applicability_and_limits",
      "proposed_retained_wording"
    ],
    "source_path": "Inherited from the containing guide.",
    "quotes": "Exact substrings; not necessarily whole physical lines.",
    "categories": {
      "expressed_complete": "The identified implementation expresses the isolated atom at the stated boundary. This does not imply universal compliance, successful test execution or complete paragraph review.",
      "mechanizable": "A bounded mechanical expression is possible, but existing enforcement is incomplete or absent.",
      "judgment": "Application requires semantic, architectural, ownership, intent or change-history judgment.",
      "unresolved": "Inspection is insufficient, the scope is ambiguous, or evidence conflicts."
    },
    "coverage": {
      "complete": "Complete only for the isolated atom and stated boundary.",
      "partial": "Relevant code or checking exists but does not express the entire effective constraint.",
      "none": "No enforcement expression was established within inspected scope; not proof of repository-wide absence."
    },
    "null_check_ids": "No executable check establishing the semantic obligation was identified; manual review remains necessary.",
    "retention_default": "Retain all source text. No deletion is justified.",
    "unresolved_ranges": "Cover all residual text in their stated ranges except individually identified reviewed atoms. Segmentation is not semantic completion."
  },
  "checks": {
    "rules": {
      "entry": "AxmolFighter-Client/TestsHeadless/check_rules.ps1:1",
      "command": "pwsh -NoProfile -File AxmolFighter-Client/TestsHeadless/check_rules.ps1 -RepoRoot .",
      "limits": "Server pass at lines472-477 invokes comment checks only. Does not establish universal English output, purity, sole ownership, complete snapshots/hashes or Editor registry adoption."
    },
    "structure": {
      "entry": "scripts/check_structure.py:331",
      "command": "python3 scripts/check_structure.py --root .",
      "limits": "Lines2-6 explicitly exclude header semantic accuracy, rule ownership, purity and snapshot completeness. Checks four mugen macros, not Editor registries."
    },
    "auth": {
      "entry": "AxmolFighter-Server/game/backend-framework/src/internal_auth.rs:37",
      "command": "cargo test --manifest-path AxmolFighter-Server/game/Cargo.toml -p backend-framework internal_auth"
    },
    "gateway": {
      "entry": "AxmolFighter-Server/game/gateway/src/main.rs:214",
      "command": "cargo test --manifest-path AxmolFighter-Server/game/Cargo.toml -p gateway",
      "limits": "Does not prove deployment topology or every OS failure."
    },
    "tcp": {
      "entry": "AxmolFighter-Server/game/base/src/net/tcp_server.rs:226",
      "command": "cargo test --manifest-path AxmolFighter-Server/game/Cargo.toml -p base tcp_server::tests",
      "limits": "Inspected assertions cover normal shutdown and bind failure; no direct accept-failure injection assertion found."
    },
    "game_disconnect": {
      "entry": "AxmolFighter-Server/game/game/src/game_shared/mod.rs:1842",
      "command": "cargo test --manifest-path AxmolFighter-Server/game/Cargo.toml -p game gateway_disconnect_preserves_battles_and_accepts_late_result_once"
    },
    "town": {
      "entry": "AxmolFighter-Server/game/town/src/scene.rs:2515",
      "command": "cargo test --manifest-path AxmolFighter-Server/game/Cargo.toml -p town"
    },
    "account": {
      "entry": "AxmolFighter-Server/game/game/src/player/account.rs:240",
      "command": "cargo test --manifest-path AxmolFighter-Server/game/Cargo.toml -p game player::account::tests",
      "limits": "Helper tests do not exercise complete database login/registration."
    },
    "upgrade": {
      "entry": "AxmolFighter-Server/game/game/src/tables.rs:710",
      "command": "cargo test --manifest-path AxmolFighter-Server/game/Cargo.toml -p game skill_upgrade",
      "limits": "PostgreSQL integration test remains ignored."
    },
    "levels": {
      "entry": "AxmolFighter-Server/game/game/src/tables.rs:812",
      "command": "cargo test --manifest-path AxmolFighter-Server/game/Cargo.toml -p game confirmed_skill_levels_default_chain_to_one_and_preserve_other_professions"
    },
    "upgrade_pg": {
      "entry": "AxmolFighter-Server/game/game/src/player/skill_upgrade.rs:315",
      "command": "cargo test --manifest-path AxmolFighter-Server/game/Cargo.toml -p game skill_upgrade_postgres -- --ignored",
      "prerequisite": "AXMOL_TEST_DATABASE_URL identifies a test database with CREATE SCHEMA permission.",
      "limits": "Creates an isolated schema. Not executed."
    },
    "battle": {
      "entry": "AxmolFighter-Server/battle/CMakeLists.txt:174",
      "command": "AxmolFighter-Server/battle/bin/battle_tests",
      "prerequisite": "Appropriately rebuilt binary and Client Content.",
      "limits": "Room/config/queue test target does not compile BattleServer.cpp or BackendClient.cpp."
    },
    "battle_build": {
      "entry": "AxmolFighter-Server/battle/CMakeLists.txt:139",
      "command": "cmake --build AxmolFighter-Server/battle/build --config Release --target battle_server battle_tests",
      "kind": "Build entry; not executed."
    },
    "client_build": {
      "entry": "AGENTS.md:51",
      "command": "pwsh -NoProfile -File AxmolFighter-Client/build.ps1 -Config Release",
      "limits": "Build entry only; script internals belong to another lane."
    },
    "pack": {
      "entry": "AxmolFighter-Tools/config_converter/run_config_converter.ps1:75",
      "command": "pwsh -NoProfile -File AxmolFighter-Tools/config_converter/run_config_converter.ps1",
      "limits": "Authoring/build command, not executed. Existence does not enforce repacking after edits."
    },
    "proto": {
      "entry": "AxmolFighter-Tools/protoc/run_proto_gen.ps1:7",
      "command": "pwsh -NoProfile -File AxmolFighter-Tools/protoc/run_proto_gen.ps1",
      "limits": "Generation entry, not executed. No freshness gate established; game_town.proto excluded."
    },
    "editor_format": {
      "entry": "AxmolFighter-Editor/.clang-format:5",
      "command": "clang-format --dry-run --Werror --style=file AxmolFighter-Editor/Source/app/EditorRuntime.cpp",
      "limits": "Named file's formatting only."
    },
    "editor_tests": {
      "entry": "AxmolFighter-Editor/CMakeLists.txt:106",
      "cwd": "AxmolFighter-Editor",
      "command": "axmol build -p linux -xc -D_AX_TESTS=ON -DAX_WITH_VPX=OFF",
      "limits": "Build entry only. Linux graphics initialization, executable output path and Xvfb execution unverified."
    }
  },
  "evidence": {
    "E-check-comments": {
      "at": [
        "AxmolFighter-Client/TestsHeadless/check_rules.ps1:24-29",
        "AxmolFighter-Client/TestsHeadless/check_rules.ps1:264-281",
        "AxmolFighter-Client/TestsHeadless/check_rules.ps1:105-125",
        "AxmolFighter-Client/TestsHeadless/check_rules.ps1:472-477"
      ],
      "property": "Known product spellings, drive paths and planning paths are checked within bounded file selection and lexical recognition."
    },
    "E-check-logs": {
      "at": [
        "AxmolFighter-Client/TestsHeadless/check_rules.ps1:338-344",
        "AxmolFighter-Client/TestsHeadless/check_rules.ps1:472-477"
      ],
      "property": "Inspected log check recognizes MG_LOG and CJK on the same line. Server pass invokes only comment checking."
    },
    "E-check-limits": {
      "at": [
        "scripts/check_structure.py:2-6",
        "AxmolFighter-Client/TestsHeadless/check_rules.ps1:333-344",
        "AxmolFighter-Client/TestsHeadless/check_rules.ps1:410-439"
      ],
      "property": "Removed API names, command spellings and include allowlists are lexical restrictions, not semantic proofs."
    },
    "E-types": {
      "at": [
        "AxmolFighter-Client/Source/mugen/conf/SkillLeafId.h:8",
        "AxmolFighter-Client/Source/mugen/conf/tables/LoadoutTables.h:13",
        "AxmolFighter-Client/Source/mugen/conf/SkillEntryKey.h:16",
        "AxmolFighter-Client/Source/mugen/conf/GameDef.h:11",
        "AxmolFighter-Client/Source/mugen/conf/GameDef.h:76"
      ],
      "property": "Typed ID/key/flags examples exist; universal adherence not established."
    },
    "E-nullable": {
      "at": [
        "AxmolFighter-Client/Source/mugen/core/ecs/ECSManager.h:100-111",
        "AxmolFighter-Editor/Source/core/ServiceRegistry.h:22-29"
      ],
      "property": "ECS tryGet and Editor service lookup can return null. A blanket null-check ban would be incorrect."
    },
    "E-pipelines": {
      "at": [
        "AxmolFighter-Tools/config_converter/run_config_converter.ps1:75-84",
        "AxmolFighter-Tools/protoc/run_proto_gen.ps1:7-22"
      ],
      "property": "Actual Config/Content and C++ output roots are explicit; game_town.proto excluded."
    },
    "E-shared-build": {
      "at": [
        "AxmolFighter-Server/battle/CMakeLists.txt:4-5",
        "AxmolFighter-Server/battle/CMakeLists.txt:10-13",
        "AxmolFighter-Server/battle/CMakeLists.txt:79-107",
        "AxmolFighter-Server/battle/CMakeLists.txt:174-193"
      ],
      "property": "C++20, shared mugen collection, render exclusion, RUNTIME_IN_AXMOL=0 and bounded test target."
    },
    "E-topology": {
      "at": [
        "AxmolFighter-Server/game/gateway/src/server_registry.rs:70-105",
        "AxmolFighter-Server/game/gateway/src/server_registry.rs:115-119",
        "AxmolFighter-Server/battle/tests/battle_result_queue_test.cpp:40-60",
        "AxmolFighter-Server/start-stack.ps1:53-75"
      ],
      "property": "Registry keys on service/instance, not one instance per service. Queue tests use multiple game instances; startup scripts launch one of each Rust service."
    },
    "E-routing": {
      "at": [
        "AxmolFighter-Server/game/gateway/gateway.toml:1-25",
        "AxmolFighter-Server/game/backend-framework/src/service_id.rs:12-14",
        "AxmolFighter-Server/battle/src/framework/Protocol.h:16-18",
        "AxmolFighter-Server/game/gateway/src/router.rs:47-67"
      ],
      "property": "Listener defaults, public ranges, service IDs and binding decisions."
    },
    "E-auth-resolve": {
      "at": [
        "AxmolFighter-Server/game/backend-framework/src/internal_auth.rs:3-34",
        "AxmolFighter-Server/game/backend-framework/src/internal_auth.rs:42-82",
        "AxmolFighter-Server/game/gateway/src/config.rs:36-47",
        "AxmolFighter-Server/game/game/src/config.rs:69",
        "AxmolFighter-Server/game/town/src/config.rs:155-166",
        "AxmolFighter-Server/battle/src/BattleConfigLoader.cpp:32-56",
        "AxmolFighter-Server/battle/tests/battle_config_loader_test.cpp:29-92",
        "AxmolFighter-Server/battle/src/BattleServer.h:15-20"
      ],
      "property": "Rust/C++ override and empty-token rejection helpers, loader call sites and bounded assertions."
    },
    "E-auth-register": {
      "at": [
        "AxmolFighter-Server/game/gateway/src/internal_listener.rs:400-416",
        "AxmolFighter-Server/game/gateway/src/internal_listener.rs:802-803",
        "AxmolFighter-Server/game/gateway/src/internal_listener.rs:959-960",
        "AxmolFighter-Server/battle/src/framework/BackendClient.cpp:290-307",
        "AxmolFighter-Server/game/backend-framework/src/gateway_client.rs:170-176"
      ],
      "property": "ct_eq, failure plus Close on mismatch, configured-token propagation."
    },
    "E-listeners": {
      "at": [
        "AxmolFighter-Server/game/base/src/net/tcp_server.rs:25-36",
        "AxmolFighter-Server/game/base/src/net/tcp_server.rs:138-177",
        "AxmolFighter-Server/game/base/src/net/tcp_server.rs:180-186",
        "AxmolFighter-Server/game/base/src/net/tcp_server.rs:226-249",
        "AxmolFighter-Server/game/gateway/src/main.rs:72-139",
        "AxmolFighter-Server/game/gateway/src/main.rs:169-211",
        "AxmolFighter-Server/game/gateway/src/main.rs:223-260"
      ],
      "property": "Bind/accept failures propagate to main. Clean signal shutdown succeeds; cleanup errors remain errors."
    },
    "E-frames": {
      "at": [
        "AxmolFighter-Server/game/gateway/src/codec.rs:3",
        "AxmolFighter-Server/game/gateway/src/codec.rs:19-61",
        "AxmolFighter-Server/game/backend-framework/src/codec.rs:3-4",
        "AxmolFighter-Server/game/backend-framework/src/codec.rs:22-38",
        "AxmolFighter-Server/game/backend-framework/src/codec.rs:50-68",
        "AxmolFighter-Server/game/backend-framework/src/codec.rs:76-82",
        "AxmolFighter-Server/battle/src/framework/Protocol.h:9-18"
      ],
      "property": "Inspected Rust codecs express 11/15-byte big-endian headers. Response negation rejects i32::MIN. Cross-language byte equivalence not tested."
    },
    "E-internal-ids": {
      "at": [
        "AxmolFighter-Server/game/protocol/pb/game_battle.proto:30",
        "AxmolFighter-Server/game/protocol/pb/game_battle.proto:52",
        "AxmolFighter-Server/game/protocol/pb/game_battle.proto:69",
        "AxmolFighter-Server/game/protocol/pb/game_battle.proto:98",
        "AxmolFighter-Server/game/protocol/pb/game_battle.proto:110",
        "AxmolFighter-Server/game/protocol/pb/game_battle.proto:123",
        "AxmolFighter-Server/game/protocol/pb/game_battle.proto:129"
      ],
      "property": "Source internal IDs60000-60006 match the guide."
    },
    "E-queue": {
      "at": [
        "AxmolFighter-Server/battle/src/battle/BattleResultQueue.h:18",
        "AxmolFighter-Server/battle/src/battle/BattleResultQueue.cpp:14-50",
        "AxmolFighter-Server/battle/tests/battle_result_queue_test.cpp:18-37",
        "AxmolFighter-Server/battle/tests/battle_result_queue_test.cpp:63-97",
        "AxmolFighter-Server/battle/src/BattleServer.cpp:10-13",
        "AxmolFighter-Server/battle/src/BattleServer.cpp:122-140"
      ],
      "property": "Capacity1024, drop-oldest, FIFO, flush and failed-head retention. Sender success is local acceptance, not durable delivery."
    },
    "E-battle-lifecycle": {
      "at": [
        "AxmolFighter-Server/battle/src/main.cpp:48-69",
        "AxmolFighter-Server/battle/src/framework/BackendClient.cpp:319-343",
        "AxmolFighter-Server/battle/src/BattleServer.cpp:82-88",
        "AxmolFighter-Server/battle/src/BattleServer.cpp:132-140",
        "AxmolFighter-Server/battle-common.ps1:18-26",
        "AxmolFighter-Server/battle-common.ps1:77-97"
      ],
      "property": "Unexpected stop exits1; game-offline changes queue membership without stopping rooms; watchdog stops on0 and retries nonzero."
    },
    "E-game-disconnect": {
      "at": [
        "AxmolFighter-Server/game/backend-framework/src/gateway_client.rs:60-100",
        "AxmolFighter-Server/game/game/src/game_shared/mod.rs:1000-1027",
        "AxmolFighter-Server/game/game/src/game_shared/mod.rs:1102-1134",
        "AxmolFighter-Server/game/game/src/game_shared/mod.rs:1680-1681",
        "AxmolFighter-Server/game/game/src/game_shared/mod.rs:1842-1904"
      ],
      "property": "Reconnect loop, named transient clearing, retained battle records and late-result deduplication."
    },
    "E-town-reconnect": {
      "at": [
        "AxmolFighter-Server/game/town/src/main.rs:32-66",
        "AxmolFighter-Server/game/backend-framework/src/bootstrap.rs:50-83",
        "AxmolFighter-Server/game/backend-framework/src/gateway_client.rs:23-47",
        "AxmolFighter-Server/game/backend-framework/src/gateway_client.rs:51-105",
        "AxmolFighter-Server/game/backend-framework/src/gateway_client.rs:170-176",
        "AxmolFighter-Server/game/town/src/delegate.rs:78-92",
        "AxmolFighter-Server/game/town/src/delegate.rs:103-120",
        "AxmolFighter-Server/game/town/src/delegate.rs:156-157",
        "AxmolFighter-Server/game/town/src/scene.rs:1047-1052",
        "AxmolFighter-Server/game/town/src/delegate.rs:228-249"
      ],
      "property": "Configured identity persists across reconnect; transient maps clear; entry requires concrete Game source; normal signal path returns Ok."
    },
    "E-town-removal": {
      "at": [
        "AxmolFighter-Server/game/town/src/scene.rs:550-665",
        "AxmolFighter-Server/game/town/src/scene.rs:845-859",
        "AxmolFighter-Server/game/town/src/scene.rs:1075-1123",
        "AxmolFighter-Server/game/town/src/scene.rs:1127-1162",
        "AxmolFighter-Server/game/town/src/scene.rs:1268-1271",
        "AxmolFighter-Server/game/town/src/scene.rs:1313-1315",
        "AxmolFighter-Server/game/town/src/scene.rs:2515-2565"
      ],
      "property": "Entry/re-entry source ownership, selective removal, maintained-neighbor leave emission and empty-scene/key deletion."
    },
    "E-lua": {
      "at": [
        "AxmolFighter-Server/game/game/src/tables.rs:76-147",
        "AxmolFighter-Server/game/game/src/main.rs:37-45",
        "AxmolFighter-Server/game/town/src/tables.rs:22-46",
        "AxmolFighter-Server/game/town/src/tables.rs:58-67",
        "AxmolFighter-Server/game/game/src/config.rs:7-12",
        "AxmolFighter-Server/game/game/src/config.rs:53-70",
        "AxmolFighter-Server/game/game/game.toml:14-16",
        "AxmolFighter-Server/game/town/src/config.rs:9-27",
        "AxmolFighter-Server/game/town/src/config.rs:155-166"
      ],
      "property": "Required config-relative table directories, startup source loading and Town ID validation."
    },
    "E-schema": {
      "at": [
        "AxmolFighter-Client/Source/mugen/conf/ConfigFormat.h:19-22",
        "AxmolFighter-Client/Source/mugen/conf/ConfigFormat.h:54-57",
        "AxmolFighter-Client/Source/mugen/conf/ReflectedConfig.cpp:27-60"
      ],
      "property": "Shared loader rejects wrong magic/version/schema/trailing bytes. No fresh compiled schemaHash."
    },
    "E-account": {
      "at": [
        "AxmolFighter-Server/game/game/src/player/account.rs:18-47",
        "AxmolFighter-Server/game/game/src/player/account.rs:119-155",
        "AxmolFighter-Server/game/game/src/player/account.rs:200-219",
        "AxmolFighter-Server/game/game/src/player/account.rs:244-255",
        "AxmolFighter-Server/game/game/migrations/20260616000001_create_accounts.sql:2-8",
        "AxmolFighter-Server/game/game/migrations/20261217000009_accounts_password_hash.sql:1-7",
        "AxmolFighter-Server/game/game/src/main.rs:56-59"
      ],
      "property": "Argon2id settings/random salt, SQL hash insertion, common credential error, non-null column chronology and startup migrations."
    },
    "E-upgrade": {
      "at": [
        "AxmolFighter-Server/game/game/src/player/skill_upgrade.rs:9-54",
        "AxmolFighter-Server/game/game/src/player/skill_upgrade.rs:96-157",
        "AxmolFighter-Server/game/game/src/tables.rs:350-386",
        "AxmolFighter-Server/game/game/src/tables.rs:710-784"
      ],
      "property": "Owned-row lock, expected-level/cap/gate checks, signed formula, +1 persistence and principal assertions."
    },
    "E-upgrade-schema": {
      "at": [
        "AxmolFighter-Server/game/game/migrations/20261219000011_character_skill_levels.sql:1-6",
        "AxmolFighter-Server/game/game/src/player/skill_upgrade.rs:315-350",
        "AxmolFighter-Server/game/game/src/player/skill_upgrade.rs:508-537"
      ],
      "property": "Cascading FK, positive leaf ID, level>=1, composite PK; ignored isolated-schema test asserts constraints/cascade."
    },
    "E-upgrade-defaults": {
      "at": [
        "AxmolFighter-Server/game/game/src/tables.rs:252-303",
        "AxmolFighter-Server/game/game/src/tables.rs:328-346",
        "AxmolFighter-Server/game/game/src/tables.rs:812-845",
        "AxmolFighter-Server/game/game/src/player/skill_upgrade.rs:440-505"
      ],
      "property": "Current ancestor-chain Lv1 defaults merge with all saved levels; foreign-profession data retained."
    },
    "E-upgrade-cost": {
      "at": [
        "AxmolFighter-Server/game/game/src/tables.rs:39-45",
        "AxmolFighter-Server/game/game/src/tables.rs:127-138",
        "AxmolFighter-Server/game/game/src/tables.rs:350-386",
        "AxmolFighter-Server/game/game/src/player/skill_upgrade.rs:96-149",
        "AxmolFighter-Server/game/game/src/player/skill_upgrade.rs:352-426"
      ],
      "property": "Bounded path carries cap/gate/step and has no charge operation; test asserts unchanged gold. No whole-economy/damage proof."
    },
    "E-upgrade-locks": {
      "at": [
        "AxmolFighter-Server/game/game/src/player/skill_upgrade.rs:9-18",
        "AxmolFighter-Server/game/game/src/player/skill_upgrade.rs:96-104",
        "AxmolFighter-Server/game/game/src/player/character.rs:192-215",
        "AxmolFighter-Server/game/game/src/player/profession.rs:12-24",
        "AxmolFighter-Server/game/game/src/player/profession.rs:59-74",
        "AxmolFighter-Server/game/game/src/game_shared/mod.rs:83-94",
        "AxmolFighter-Server/game/game/src/game_shared/mod.rs:297-307"
      ],
      "property": "Shared per-session transition guard, release-on-drop and same owned-row lock for upgrades/profession changes."
    },
    "E-upgrade-cache": {
      "at": [
        "AxmolFighter-Server/game/game/src/player/skill_upgrade.rs:59-83",
        "AxmolFighter-Server/game/game/src/player/skill_upgrade.rs:263-312",
        "AxmolFighter-Server/game/game/src/game_shared/mod.rs:310-315"
      ],
      "property": "Session/character/profession checks and monotonic cache update. Sequential tests and separate locks do not prove atomicity across rebinding."
    },
    "E-skill-wire": {
      "at": [
        "AxmolFighter-Server/game/protocol/pb/client_game.proto:723-747",
        "AxmolFighter-Server/game/protocol/pb/game_types.proto:129-132",
        "AxmolFighter-Server/game/protocol/pb/game_types.proto:159-163",
        "AxmolFighter-Server/game/game/src/player/mod.rs:93-96",
        "AxmolFighter-Server/game/game/src/player/skill_upgrade.rs:160-175"
      ],
      "property": "Source IDs/tags/types, dispatch and response construction match. Generated/client consumers unreviewed."
    },
    "E-skill-restore": {
      "at": [
        "AxmolFighter-Server/game/game/src/player/character.rs:160-181",
        "AxmolFighter-Server/game/game/src/player/character.rs:12-28",
        "AxmolFighter-Server/game/game/src/player/character.rs:254-268",
        "AxmolFighter-Server/game/game/src/player/character.rs:312-317",
        "AxmolFighter-Server/game/game/src/game_shared/data.rs:119-150",
        "AxmolFighter-Server/game/game/src/game_shared/data.rs:199-207",
        "AxmolFighter-Server/game/game/src/game_shared/data.rs:267-335",
        "AxmolFighter-Server/game/game/src/player/skill_upgrade.rs:440-491"
      ],
      "property": "Creation/list/selection server paths populate merged levels; restoration/list/foreign-profession assertions."
    },
    "E-skill-errors": {
      "at": [
        "AxmolFighter-Server/game/game/src/tables.rs:458-488",
        "AxmolFighter-Server/game/game/src/player/skill_upgrade.rs:9-54",
        "AxmolFighter-Server/game/game/src/player/skill_upgrade.rs:96-157",
        "AxmolFighter-Server/game/game/src/player/skill_upgrade.rs:228-260",
        "AxmolFighter-Server/game/game/src/player/skill_upgrade.rs:358-417"
      ],
      "property": "Finite error mapping, English upgrade producers and rejection/concurrent-replay assertions."
    },
    "E-party-claim": {
      "at": [
        "AxmolFighter-Server/game/game/src/game_shared/mod.rs:1102-1130",
        "AxmolFighter-Server/game/game/src/game_shared/mod.rs:1171-1183"
      ],
      "property": "Validation/claim before first await; set-deduplicated task scheduling with Arc. Whole recovery lifecycle unreviewed."
    },
    "E-yasio": {
      "at": [
        "AxmolFighter-Server/battle/src/framework/BackendClient.cpp:10-17",
        "AxmolFighter-Server/battle/src/framework/BackendClient.cpp:31-41",
        "AxmolFighter-Server/battle/src/framework/BackendClient.cpp:64-67",
        "AxmolFighter-Server/battle/src/BattleServer.cpp:50-67"
      ],
      "property": "Current no-new-thread option and timer-driven ticking."
    },
    "E-while": {
      "at": [
        "AxmolFighter-Server/battle/src/BattleConfigLoader.cpp:73-89",
        "AxmolFighter-Server/battle/src/battle/BattleRoom.cpp:535-550",
        "AxmolFighter-Server/battle/src/battle/BattleTypes.h:61-62"
      ],
      "property": "File-reading while and catch-up while capped at5 exist."
    },
    "E-room": {
      "at": [
        "AxmolFighter-Server/battle/src/battle/BattleRoom.cpp:103-173",
        "AxmolFighter-Server/battle/src/battle/BattleRoomManager.cpp:15-66",
        "AxmolFighter-Server/battle/tests/battle_room_test.cpp:545-567"
      ],
      "property": "Seating/camps/uniqueness, duplicate IDs, capacity and session-routing validation; sampled assertions."
    },
    "E-battle-auth": {
      "at": [
        "AxmolFighter-Server/battle/src/BattleServer.cpp:237-273",
        "AxmolFighter-Server/battle/src/BattleServer.cpp:276-286",
        "AxmolFighter-Server/battle/src/BattleServer.cpp:318-339",
        "AxmolFighter-Server/battle/src/battle/BattleRoomManager.cpp:69-86",
        "AxmolFighter-Server/battle/src/battle/BattleTypes.h:144-149",
        "AxmolFighter-Server/battle/tests/party_dungeon_test.cpp:354-372",
        "README.md:423"
      ],
      "property": "Game-source guards, create/rejoin rejection8/4, cancel0-4 mapping, WaitingReady erasure, no-result assertion and README create0-8 table."
    },
    "E-loadout": {
      "at": [
        "AxmolFighter-Server/battle/src/battle/BattleRoom.cpp:26-54",
        "AxmolFighter-Server/battle/src/battle/BattleRoom.cpp:217-240",
        "AxmolFighter-Server/battle/tests/battle_room_test.cpp:498-541",
        "AxmolFighter-Server/game/game/src/player/progress.rs:244-249",
        "AxmolFighter-Server/game/game/src/tables.rs:448-454",
        "AxmolFighter-Server/game/game/src/tables.rs:529-562"
      ],
      "property": "Battle expands/validates loadout. Game live request also returns incomplete-coverage code7."
    },
    "E-logger": {
      "at": [
        "AxmolFighter-Server/battle/src/framework/Logger.cpp:17-35",
        "AxmolFighter-Client/TestsHeadless/check_rules.ps1:472-477"
      ],
      "property": "Default console/rotating-file sinks; no inspected Server English-output gate."
    },
    "E-editor-registry": {
      "at": [
        "AxmolFighter-Editor/Source/core/ServiceRegistry.h:15-29",
        "AxmolFighter-Editor/Source/modules/ModuleHost.cpp:5-41",
        "AxmolFighter-Editor/Source/app/EditorRuntime.cpp:44-68",
        "AxmolFighter-Editor/Source/app/EditorRuntime.cpp:97-119",
        "AxmolFighter-Editor/Tests/DocumentRegistryTest.cpp:45-95"
      ],
      "property": "Registry APIs/adoption examples. Document-lifecycle tests do not enforce all new-feature registration."
    },
    "E-editor-box": {
      "at": [
        "AxmolFighter-Editor/Source/combat/CombatBoxTypes.h:100-108",
        "AxmolFighter-Editor/Source/documents/BoxDocument.cpp:121-165",
        "AxmolFighter-Editor/Source/documents/BoxDocument.cpp:189-194",
        "AxmolFighter-Editor/Source/documents/BoxDocument.cpp:535-581",
        "AxmolFighter-Tools/config_converter/AvatarPack.cpp:62-96",
        "AxmolFighter-Client/Source/mugen/avatar/data/CombatTimeline.h:23-27"
      ],
      "property": "Separate models cross conversion. parseBox omits version/events and rejects duration<=0; Editor permits0. No complete conformance verdict."
    },
    "E-editor-build": {
      "at": [
        "AxmolFighter-Editor/build.bat:1-2",
        "AxmolFighter-Editor/CMakeLists.txt:78-85",
        "AxmolFighter-Editor/CMakeLists.txt:106-142",
        "AxmolFighter-Editor/.clang-format:5-14",
        "AxmolFighter-Editor/cmake/modules/AXGameTargetSetup.cmake:20-29",
        "AxmolFighter-Editor/proj.linux/main.cpp:42-47",
        "AxmolFighter-Editor/Source/AppDelegate.cpp:128-155"
      ],
      "property": "Windows build, Spine3.4 collection, doctest target/main/result chain and format configuration."
    },
    "E-editor-launch": {
      "at": [
        "AxmolFighter-Editor/CMakeLists.txt:28-30",
        "AxmolFighter-Editor/CMakeLists.txt:175",
        "AxmolFighter-Editor/cmake/modules/AXGamePlatformSetup.cmake:19-24",
        "AxmolFighter-Editor/run.bat.in:13-25"
      ],
      "property": "Windows configure generates launcher with substituted app/build paths and Content working directory."
    },
    "E-versions": {
      "at": [
        "AxmolFighter-Client/Source/mugen/sim/World.h:25",
        "AxmolFighter-Client/Source/mugen/sim/replay/Replay.h:10",
        "AxmolFighter-Client/Source/mugen/sim/net/NetCodec.h:10",
        "AxmolFighter-Client/Source/mugen/sim/net/NetCodec.cpp:43-64"
      ],
      "property": "Inspected source constants snapshot29/replay23/setup3; setup decoding requires exact version."
    },
    "E-config-registry": {
      "at": [
        "AxmolFighter-Client/Source/mugen/conf/ConfigTables.h:162-200",
        "AxmolFighter-Client/Source/mugen/conf/ConfigTables.h:201-212",
        "AxmolFighter-Client/Source/mugen/conf/ConfigTables.h:218-230"
      ],
      "property": "39 shared entries followed by12 derived entries; artifact at197."
    },
    "E-archive": {
      "path": "AxmolFighter-Client/Content/mugen/config/config.bin",
      "kind": "Read-only binary inspection",
      "observed": {
        "magic": "MGCF",
        "version_big_endian": 1,
        "schema_hash_big_endian": "7073513250190217224",
        "bytes": 22133946,
        "sha256": "2a9926dc63a2dff14043b40f3264ecb69d51de301055e26c13fb24beb53dfa62"
      },
      "limits": "No pack/verify or fresh compiled schemaHash."
    },
    "E-scripts": {
      "at": [
        "AxmolFighter-Server/run-battle.ps1:3-11",
        "AxmolFighter-Server/watch-battle.ps1:3-10",
        "AxmolFighter-Server/battle-common.ps1:18-26",
        "AxmolFighter-Server/battle-common.ps1:51-97",
        "AxmolFighter-Server/start-stack.ps1:53-86",
        "AxmolFighter-Server/start-stack-bg.ps1:15-45",
        "AxmolFighter-Server/stop-stack.ps1:3-22"
      ],
      "property": "One-shot wrapper, separate watchdog, normal stack limited to gateway/game/town; stop also acts on stored PIDs/process names."
    },
    "E-rust": {
      "at": [
        "AxmolFighter-Server/game/Cargo.toml:1-10",
        "AxmolFighter-Server/game/backend-framework/Cargo.toml:1-4",
        "AxmolFighter-Server/game/game/Cargo.toml:1-4",
        "AxmolFighter-Server/game/base/Cargo.toml:1-4"
      ],
      "property": "Workspace and sampled edition2024; actual minimum supported Rust unverified."
    },
    "E-content": {
      "at": [
        "AxmolFighter-Server/battle/src/BattleServer.h:25-28",
        "AxmolFighter-Server/battle/src/BattleServer.cpp:22-29"
      ],
      "property": "Default Content root relative to battle working directory; failed mount rejects initialization."
    },
    "E-service-snapshot": {
      "at": [
        "AxmolFighter-Server/battle/src/framework/BackendClient.cpp:239-278",
        "AxmolFighter-Server/battle/src/framework/BackendClient.cpp:409-432",
        "AxmolFighter-Server/battle/src/BattleServer.cpp:122-140"
      ],
      "property": "Initial snapshot and subsequent service callbacks feed queue membership."
    },
    "E-observed-errors": {
      "at": [
        "AxmolFighter-Server/game/game/src/player/progress.rs:252-260",
        "AxmolFighter-Server/game/game/src/player/progress.rs:296-305",
        "AxmolFighter-Client/TestsHeadless/check_rules.ps1:472-477"
      ],
      "property": "At inspection, two database-error responses used message:\"服务器内部错误\"; server checker only checked comments."
    },
    "E-db-config": {
      "at": [
        "AxmolFighter-Server/game/game/game.toml:10-12",
        "AxmolFighter-Server/AGENTS.md:10"
      ],
      "property": "At inspection, guide127.0.0.1:5432 differed from checked-in config10.0.0.164:15432."
    }
  },
  "guides": [
    {
      "path": "AGENTS.md",
      "line_count": 68,
      "non_rule_context": [
        [[1, 3], "Title/project/shared-core description."],
        [[5, 5], "README identity/encoding description; operational rules below."],
        [[7, 15], "Layout/submodule ownership/links; UI restrictions below."],
        [[17, 17], "Local/ignored/non-submodule identity; read-only rule below."],
        [[21, 21], "Heading."],
        [[22, 23], "Unreleased status and permissions to change interfaces/use Chinese comments."],
        [[25, 25], "Nullable lookup clarification; ensure convention unresolved."],
        [[28, 28], "Heading."],
        [[42, 44], "Roadmap pointer and heading."],
        [[48, 48], "Heading."],
        [[53, 59], "Reference index; listed docs not semantically audited here."],
        [[61, 63], "Removed-document history, pointers and heading."],
        [[65, 66], "Clone location; read-only rule below."],
        [[68, 68], "Dependency identity; baseline-authority rule below."]
      ],
      "rules": [
        ["PL-R-001", [5, 5], "In PowerShell, read it with `Get-Content -Encoding utf8`.", "mechanizable", "none", [], null, "PowerShell reads only; other readers may decode UTF-8 directly.", "Decode README as UTF-8."],
        ["PL-R-002", [5, 5], "**Update README.md** when you change the directory layout, protocol constants, frame format, service_id, config pipeline or mugen architecture.", "judgment", "none", ["E-check-limits"], null, "Requires understanding change/document correctness; touching a file is insufficient.", "Update the relevant README architecture contract when it changes."],
        ["PL-R-003", [15, 15], "edited in the FairyGUI editor", "judgment", "none", [], null, "UI authoring; no project validator inspected.", "Edit UI source through FairyGUI."],
        ["PL-R-004", [15, 15], "no build", "mechanizable", "none", [], null, "UI repository workflow, not consumers of exports.", "The UI project has no code build step."],
        ["PL-R-005", [17, 17], "read-only", "judgment", "none", [], null, "heiyue reference files; no heiyue source scanned.", "Treat reference material as read-only."],
        ["PL-R-006", [22, 22], "**Do not add compatibility layers or shims**", "judgment", "none", ["E-check-limits"], null, "Intent/interface semantics required; not deletion authorization.", "Change interfaces without compatibility shims."],
        ["PL-R-007", [23, 23], "**Log and error strings must be in English.**", "judgment", "partial", ["E-check-logs"], ["rules"], "Log atom: selected MG_LOG lines only.", "Write operational logs in English."],
        ["PL-R-008", [23, 23], "**Log and error strings must be in English.**", "judgment", "none", ["E-check-logs", "E-observed-errors"], null, "Error atom: contrary producers observed; no universal language gate.", "Write error strings in English."],
        ["PL-R-009", [24, 24], "never name the reference product (Chinese name, pinyin or English name)", "mechanizable", "partial", ["E-check-comments"], ["rules"], "Named Client/Server comments; recognized spellings/file scopes only.", "Do not identify the reference product in Client/Server comments."],
        ["PL-R-010", [24, 24], "never cite `E:\\...` paths", "mechanizable", "partial", ["E-check-comments"], ["rules"], "Checker recognizes broader drive-letter backslash paths, not every path spelling.", "Omit machine-specific drive paths from comments."],
        ["PL-R-011", [24, 24], "or planning-doc paths", "mechanizable", "partial", ["E-check-comments"], ["rules"], "Known patterns only.", "Do not cite planning-document paths in code comments."],
        ["PL-R-012", [25, 25], "Don't add defensive null checks.", "judgment", "none", ["E-nullable"], null, "Requires proven non-null contracts; nullable lookups need checks.", "Omit checks when the API/type guarantees a value."],
        ["PL-R-014", [26, 26], "C++ `class` non-public data members use the `m_` prefix", "mechanizable", "none", ["E-editor-registry"], null, "Access-aware AST rule possible; examples do not enforce names.", "Prefix non-public class data with m_."],
        ["PL-R-015", [26, 26], "`struct` fields use bare `camelCase` names without `m_`", "mechanizable", "none", ["E-editor-box"], null, "Acronym/generated-code policy needed for a precise checker.", "Use bare camelCase struct fields."],
        ["PL-R-016", [26, 26], "Restrict `struct` to public data aggregates", "judgment", "none", ["E-check-limits"], null, "Public access detectable; aggregate purpose/lightweight helpers semantic.", "Use struct for public data aggregates."],
        ["PL-R-017", [26, 26], "types encapsulating private state, invariants, or resource lifecycles must be `class`", "judgment", "none", ["E-editor-registry"], null, "Ownership/invariant/lifecycle meaning requires review.", "Use class for encapsulation and resource ownership."],
        ["PL-R-018", [26, 26], "Rust uses `snake_case` / `CamelCase`.", "mechanizable", "partial", ["E-rust"], null, "Rust lints cover naming categories; denying gate unestablished.", "Follow Rust naming conventions."],
        ["PL-R-019", [29, 29], "Config ids, runtime indices, enum codes and bitsets use distinct types.", "judgment", "partial", ["E-types"], null, "Sample types do not identify every semantic domain/conversion.", "Use distinct domain types."],
        ["PL-R-020", [29, 29], "Sparse enums have no `Count` member.", "mechanizable", "none", ["E-types"], null, "Needs precise sparse-enum definition.", "Omit Count from sparse enums."],
        ["PL-R-021", [30, 30], "Never infer relations from decimal digits", "judgment", "none", ["E-check-limits"], null, "Legitimate formatting/index arithmetic differs from relationship inference.", "Do not decode relationships from ID digits."],
        ["PL-R-022", [30, 30], "string length", "judgment", "none", ["E-check-limits"], null, "Relationship inference, not legitimate length validation.", "Do not infer relationships from string length."],
        ["PL-R-023", [30, 30], "or prefixes", "judgment", "none", ["E-check-limits"], null, "Relationship inference, not parser/filesystem prefix handling.", "Do not infer domain relationships from prefixes."],
        ["PL-R-024", [31, 31], "No special cases keyed on content ids (buff/item/role numbers).", "judgment", "partial", ["E-check-limits"], ["rules"], "Selected names banned, not arbitrary numeric behavior; fixtures/annotations differ.", "Do not branch runtime rules on content IDs."],
        ["PL-R-025", [31, 31], "Put the rule in config fields instead.", "judgment", "none", ["E-check-limits"], null, "Appropriate reusable configuration requires design judgment.", "Represent content-dependent rules explicitly in configuration."],
        ["PL-R-026", [31, 31], "A `switch` over a rule-kind enum has no `default`", "mechanizable", "none", ["E-battle-auth"], null, "Rule-kind identification and enabled warning flags unverified.", "Keep rule-kind switches exhaustive without default."],
        ["PL-R-027", [32, 32], "Bit flags are `1u << n`", "mechanizable", "none", ["E-types"], null, "Must distinguish flag enums from ordinary numeric enums.", "Define bits as 1u << n."],
        ["PL-R-028", [32, 32], "use `MG_ENUM_FLAGS`", "mechanizable", "partial", ["E-types"], null, "Examples, no universal gate.", "Use MG_ENUM_FLAGS for flags."],
        ["PL-R-029", [32, 32], "with named combinations", "judgment", "none", ["E-types"], null, "Meaningful combinations depend on domain use.", "Name meaningful flag combinations."],
        ["PL-R-030", [32, 32], "a comment on every member", "mechanizable", "none", ["E-types"], null, "Presence check possible; explanatory quality semantic.", "Comment each flag member."],
        ["PL-R-031", [33, 33], "Validate input at boundaries (converter, server, room setup).", "judgment", "partial", ["E-room", "E-lua", "E-auth-resolve"], ["battle"], "Selected validators do not enumerate every input/invariant.", "Validate inputs at their owning boundaries."],
        ["PL-R-032", [33, 33], "Never silently fall back to a default.", "judgment", "partial", ["E-schema", "E-loadout"], ["battle"], "Inspected schemas/loadouts reject; authored defaults differ.", "Reject malformed input instead of silent substitution."],
        ["PL-R-033", [34, 34], "Query functions have no side effects.", "judgment", "none", ["E-check-limits"], null, "const/names do not exclude alias/global/RNG/cache effects.", "Keep queries free of observable side effects."],
        ["PL-R-034", [35, 35], "Each rule has exactly one entry point (HP change, buff admission, cast commit).", "judgment", "partial", ["E-check-limits"], ["rules"], "Banned API names do not prove sole semantic ownership.", "Give each rule one authoritative mutation entry."],
        ["PL-R-035", [35, 35], "UI reads facts", "judgment", "partial", ["E-check-limits"], ["rules"], "Includes alone do not prove read-only behavior.", "UI consumes read-only facts."],
        ["PL-R-036", [35, 35], "never recomputes rules", "judgment", "partial", ["E-check-limits"], ["rules"], "Duplicated calculations can use allowed views/config.", "Keep rule evaluation authoritative."],
        ["PL-R-037", [36, 36], "Every input or timer that affects the sim is in the snapshot", "judgment", "none", ["E-check-limits"], null, "Requires future-state/data-flow review; rendering/transport clocks differ.", "Snapshot all future-affecting sim state."],
        ["PL-R-038", [36, 36], "and the hash", "judgment", "none", ["E-check-limits"], null, "Reflection/version lists do not prove complete hash traversal.", "Hash all future-affecting sim state."],
        ["PL-R-039", [37, 37], "The config converter parses command/DSL strings.", "judgment", "partial", ["E-check-limits"], ["rules"], "Selected runtime parser spellings only; lowering audit belongs to another lane.", "Parse rule DSLs during conversion."],
        ["PL-R-040", [37, 37], "The sim never parses strings.", "judgment", "partial", ["E-check-limits"], ["rules"], "Current check targets selected rule APIs, not all parsing; DSL versus IO boundary matters.", "Sim consumes compiled rules rather than source DSL strings."],
        ["PL-R-041", [38, 38], "Behavior-preserving refactors and behavior fixes go in separate commits.", "judgment", "none", [], null, "Requires behavior/commit review, not labels.", "Separate refactors and behavior fixes."],
        ["PL-R-042", [38, 38], "Behavior-preserving ones must give byte-identical scenario summaries.", "mechanizable", "none", [], null, "Byte comparison possible; correct rebuilt binary/scenarios/baseline essential.", "Require identical accepted summaries for behavior-preserving changes."],
        ["PL-R-043", [38, 38], "Behavior fixes explain each summary diff.", "judgment", "none", [], null, "Enumerated diffs alone do not justify behavior.", "Explain every changed scenario summary."],
        ["PL-R-044", [39, 39], "Comments explain meaning and reasons, not what the code does.", "judgment", "none", ["E-check-limits"], null, "Comment quality not inferred from presence; also reflects line24's final sentence.", "Explain meaning, contracts and reasons."],
        ["PL-R-045", [40, 40], "Enforce the parts that can be checked mechanically in `AxmolFighter-Client/TestsHeadless/check_rules.ps1`.", "judgment", "partial", ["E-check-limits", "E-check-comments"], ["rules"], "Feasible check selection/correspondence needs review.", "Add bounded checks without claiming semantic completeness."],
        ["PL-R-046", [45, 45], "Before porting, read the `Reference/heiyue-*.md` docs first", "judgment", "none", [], null, "Before porting; this audit did not port behavior.", "Read reference guides first."],
        ["PL-R-047", [45, 45], "then only the specific `.lua` files they cite (`path:line`)", "judgment", "none", [], null, "Requires citation-to-source provenance.", "Read only cited Lua needed for the port."],
        ["PL-R-048", [45, 45], "**Don't bulk-scan `heiyue/src`.**", "mechanizable", "none", [], null, "Tool scope auditable; no repository gate found.", "Do not bulk-scan reference source."],
        ["PL-R-049", [45, 45], "Lua sources are UTF-8.", "mechanizable", "none", [], null, "Encoding contract; no reference Lua read.", "Decode reference Lua as UTF-8."],
        ["PL-R-050", [46, 46], "Only systems that are actually loaded are authoritative: `SkillPool`, `SkillBase`, `AttackRole`, AEBT for roles and behaviac for AI.", "judgment", "none", [], null, "Bootstrap/load paths unreviewed; file existence insufficient.", "Use actually loaded systems as porting authority."],
        ["PL-R-051", [49, 49], "edit `AxmolFighter-Config/table/*.lua`", "judgment", "partial", ["E-pipelines"], ["pack"], "Imported/project-owned source rules have lower-level constraints outside lane.", "Maintain authoritative Lua sources."],
        ["PL-R-052", [49, 49], "run `AxmolFighter-Tools/config_converter/run_config_converter.ps1`", "mechanizable", "none", ["E-pipelines"], ["pack"], "Existence does not enforce invocation.", "Repack after source changes."],
        ["PL-R-053", [49, 49], "the output is `Client/Content/mugen/config/config.bin`", "mechanizable", "partial", ["E-pipelines", "E-schema"], ["pack"], "Client abbreviates AxmolFighter-Client.", "Write the archive under AxmolFighter-Client/Content/mugen/config."],
        ["PL-R-054", [50, 50], "edit `Server/game/protocol/pb/*.proto`", "mechanizable", "partial", ["E-pipelines"], ["proto"], "Server abbreviates AxmolFighter-Server; generated files are consumers.", "Edit authoritative proto sources."],
        ["PL-R-055", [50, 50], "then run `Tools/protoc/run_proto_gen.ps1`", "mechanizable", "none", ["E-pipelines"], ["proto"], "No freshness gate; exclusions explicit.", "Regenerate relevant consumers."],
        ["PL-R-056", [50, 50], "It generates code into `Client/Source/net/`", "mechanizable", "partial", ["E-pipelines"], ["proto"], "C++ output directory, not all-language/all-proto coverage.", "Keep generated client C++ under Source/net."],
        ["PL-R-057", [50, 50], "and `Server/battle/src/protocol/`", "mechanizable", "partial", ["E-pipelines"], ["proto"], "Internal C++ output; game_town excluded.", "Keep generated battle internal C++ under src/protocol."],
        ["PL-R-058", [51, 51], "rebuild the client", "judgment", "none", ["E-shared-build"], ["client_build"], "Dependency expression is not proof workflow ran.", "Rebuild client after shared-core/protocol/config changes."],
        ["PL-R-059", [51, 51], "**and** the battle server", "judgment", "none", ["E-shared-build"], ["battle_build"], "One consumer's build does not establish the other's.", "Rebuild battle after shared changes."],
        ["PL-R-060", [51, 51], "then run `AxmolFighter-Server/battle/bin/battle_tests`", "mechanizable", "none", ["E-shared-build"], ["battle"], "Entry exists; no run or gate established.", "Run rebuilt battle_tests."],
        ["PL-R-061", [65, 66], "Do not edit these clones.", "judgment", "none", [], null, "Dependency clones; no files changed.", "Keep dependency clones read-only."],
        ["PL-R-062", [68, 68], "the official baseline for the local reference runtime audit", "judgment", "none", [], null, "Baseline provenance; clone revision/content not independently verified.", "Use the identified cocos2d-x revision as audit baseline."]
      ],
      "unresolved": [
        ["PL-R-U001", [19, 19], "It needs `AX_ROOT` and the `axmol` CLI from `tkzcfc/axmol@release_custom`", "unresolved", "none", ["E-editor-build"], null, "Entire external-engine prerequisite/setup instruction unverified.", "Retain engine/CLI/setup prerequisites."],
        ["PL-R-U002", [25, 25], "Results after ensureXxx are never null", "unresolved", "none", ["E-nullable"], null, "Universal ensureXxx postcondition unproved.", "Retain intended guarantees, tied to explicit API contracts."]
      ],
      "coverage_statement": "All nonblank lines accounted for; semantic enforcement is not complete."
    },
    {
      "path": "AxmolFighter-Server/AGENTS.md",
      "line_count": 75,
      "non_rule_context": [
        [[1, 1], "Title."],
        [[5, 5], "SPOF/durability assumptions; restrictions/unresolved durability below."],
        [[7, 12], "Service table headings/languages/path/config pointers except contract atoms below."],
        [[14, 19], "Build/run references; lifecycle/toolchain obligations separately classified."],
        [[21, 22], "Workspace/member/service-ID index."],
        [[24, 24], "Heading."],
        [[28, 28], "Migration chronology except recorded behavior."],
        [[32, 32], "Heading."],
        [[38, 42], "Protocol heading/table scaffolding."],
        [[61, 61], "Heading."],
        [[63, 63], "Framework/generated-code index; no freshness gate."]
      ],
      "rules": [
        ["PL-S-001", [3, 3], "Clients connect only to the gateway.", "judgment", "partial", ["E-routing", "E-frames"], ["gateway"], "All client/deployment paths unreviewed.", "Keep gateway as sole client endpoint."],
        ["PL-S-002", [5, 5], "exactly **1 gateway + 1 game + 1 town + N battle processes**", "judgment", "partial", ["E-topology"], null, "Scripts instantiate; registry permits distinct instances.", "Run one gateway/game/town; scale battle by process."],
        ["PL-S-003", [5, 5], "Do not load-balance across game or town instances.", "judgment", "none", ["E-topology"], null, "Deployment policy not enforced by registry.", "Do not actively balance across game/town instances."],
        ["PL-S-004", [9, 9], "Clients on `0.0.0.0:17000`", "mechanizable", "partial", ["E-routing"], ["gateway"], "Checked-in default, configurable.", "Default client listener is0.0.0.0:17000."],
        ["PL-S-005", [9, 9], "internal services on `127.0.0.1:17100` by default", "mechanizable", "partial", ["E-routing"], ["gateway"], "Checked-in default; explicit deployments can differ.", "Default internal listener is127.0.0.1:17100."],
        ["PL-S-006", [9, 9], "`ServerRegReq.auth_token` must match `gateway.auth_token`", "expressed_complete", "complete", ["E-auth-register"], ["gateway"], "Current registration authorization branch.", "Require shared registration-token equality."],
        ["PL-S-007", [9, 9], "constant-time compare", "expressed_complete", "complete", ["E-auth-register"], ["gateway"], "ct_eq use, not full timing/security audit.", "Use constant-time token comparison."],
        ["PL-S-008", [9, 9], "mismatch disconnects", "expressed_complete", "complete", ["E-auth-register"], ["gateway"], "Failure/Close enqueueing, not successful network delivery.", "Close registration on mismatch."],
        ["PL-S-009", [9, 9], "Game/town/battle send the same secret from their configs.", "judgment", "partial", ["E-auth-register", "E-auth-resolve"], ["auth"], "Propagation exists; deployment values require review.", "Configure all backends with gateway's secret."],
        ["PL-S-010", [9, 9], "A listener bind or accept failure is fatal", "expressed_complete", "complete", ["E-listeners"], ["tcp", "gateway"], "Actual propagation traced; no accept-failure injection assertion.", "Exit unsuccessfully on gateway listener failure."],
        ["PL-S-011", [9, 9], "normal signal shutdown is successful", "expressed_complete", "complete", ["E-listeners"], ["tcp", "gateway"], "Clean signal/cleanup; concurrent faults remain errors.", "Treat clean signal shutdown as success."],
        ["PL-S-012", [10, 10], "development only", "judgment", "none", ["E-db-config"], null, "Credential deployment policy, not a validator.", "Use checked-in database credentials only for development."],
        ["PL-S-013", [10, 10], "| game | Rust | 0 |", "expressed_complete", "complete", ["E-routing"], null, "Current constants; no parity gate.", "Game service ID is0."],
        ["PL-S-014", [11, 11], "| battle | C++20 | 1 |", "expressed_complete", "complete", ["E-routing"], null, "Service-ID atom.", "Battle service ID is1."],
        ["PL-S-015", [12, 12], "| town | Rust | 2 |", "expressed_complete", "complete", ["E-routing"], null, "Current constants.", "Town service ID is2."],
        ["PL-S-016", [11, 11], "C++20", "expressed_complete", "complete", ["E-shared-build"], ["battle_build"], "CMake language requirement, not compiler-version proof.", "Build battle as C++20."],
        ["PL-S-017", [11, 11], "with `RUNTIME_IN_AXMOL=0`", "expressed_complete", "complete", ["E-shared-build"], ["battle_build"], "Target definition/render exclusion; not total dependency audit.", "Compile battle mugen with RUNTIME_IN_AXMOL=0."],
        ["PL-S-018", [12, 12], "At startup town loads `town.lua` for valid town map ids", "expressed_complete", "complete", ["E-lua", "E-town-reconnect"], ["town"], "Startup load/ID validation, not every later use.", "Load and validate Town map IDs at startup."],
        ["PL-S-019", [12, 12], "relative table paths resolve from the config file's directory", "expressed_complete", "complete", ["E-lua"], ["town"], "TownConfig transformation.", "Resolve table paths against config directory."],
        ["PL-S-020", [14, 14], "start the gateway first", "judgment", "partial", ["E-scripts"], null, "Launch ordering/fixed delays do not prove readiness.", "Start gateway before backends."],
        ["PL-S-021", [16, 16], "**These don't include battle.**", "mechanizable", "partial", ["E-scripts"], null, "Normal membership excludes battle; PID corruption/identity races separate.", "Keep battle outside the Rust stack lifecycle."],
        ["PL-S-022", [17, 17], "builds once", "expressed_complete", "complete", ["E-scripts"], null, "Initialization outside watch loop; not executed.", "Build once before watching."],
        ["PL-S-023", [17, 17], "restarts only nonzero battle exits", "expressed_complete", "complete", ["E-battle-lifecycle"], null, "Current watch-loop decision.", "Restart only after nonzero battle exit."],
        ["PL-S-024", [25, 25], "`AXMOL_INTERNAL_AUTH_TOKEN` overrides the TOML internal token for gateway/game/town/battle when nonempty.", "expressed_complete", "complete", ["E-auth-resolve"], ["auth", "battle"], "Inspected helpers/call sites.", "Nonempty environment token overrides configuration."],
        ["PL-S-025", [25, 25], "An explicitly empty environment value", "expressed_complete", "complete", ["E-auth-resolve"], ["auth", "battle"], "Empty-env rejection; strength/rotation excluded.", "Reject explicitly empty token environment values."],
        ["PL-S-026", [25, 25], "or an effective empty token is a startup error", "expressed_complete", "complete", ["E-auth-resolve"], ["auth", "battle"], "Named loaders propagate failure.", "Reject empty effective tokens."],
        ["PL-S-027", [25, 25], "local-development-only", "judgment", "none", ["E-routing"], null, "No deployment enforcement established.", "Do not deploy the development token."],
        ["PL-S-028", [25, 25], "has no Rust/C++ code default", "mechanizable", "partial", ["E-auth-resolve"], ["auth", "battle"], "Inspected defaults empty; not exhaustive data-flow proof.", "Require an explicit token source."],
        ["PL-S-029", [26, 26], "Game and town read their required Lua source tables directly through mlua at startup.", "mechanizable", "partial", ["E-lua"], ["town"], "Loaders/startup traced; every schema requirement not audited.", "Load source tables during Game/Town startup."],
        ["PL-S-030", [26, 26], "Client and battle instead read packed `config.bin`", "judgment", "partial", ["E-schema", "E-shared-build"], ["battle"], "Shared loader/build identified; entire consumer startup chains unreviewed.", "Client/battle consume packed configuration."],
        ["PL-S-031", [26, 26], "validate its schema hash", "expressed_complete", "complete", ["E-schema"], null, "Config::loadBytes rejection, not all caller correctness.", "Reject incompatible archive schemas."],
        ["PL-S-032", [26, 26], "restart game/town to reload Lua", "judgment", "none", ["E-lua"], null, "No source-edit-to-restart gate.", "Restart Game/Town after source-table changes."],
        ["PL-S-033", [26, 26], "There is intentionally no runtime schema handshake at this stage.", "judgment", "none", ["E-lua", "E-schema"], null, "Architecture boundary; absence not exhaustively proved.", "Retain the explicit no-handshake stage boundary."],
        ["PL-S-034", [28, 28], "salted Argon2 hashes", "expressed_complete", "complete", ["E-account"], ["account"], "Current hash-to-registration-SQL path; external modifications excluded.", "Store salted Argon2id hashes."],
        ["PL-S-035", [28, 28], "`accounts.password_hash VARCHAR(255) NOT NULL`", "expressed_complete", "complete", ["E-account"], null, "Migration preserves original NOT NULL; applied database unqueried.", "Keep a non-null encoded-hash column."],
        ["PL-S-036", [28, 28], "deletes existing plaintext rows", "expressed_complete", "complete", ["E-account"], null, "Explicit migration, not authorization to run against arbitrary data.", "Retain the explicit plaintext-account migration."],
        ["PL-S-037", [28, 28], "apply this on the next game-service start", "expressed_complete", "complete", ["E-account"], null, "Startup migration invocation; database execution untested.", "Apply migrations during Game startup."],
        ["PL-S-038", [30, 30], "Each upgrade locks the owned character row", "expressed_complete", "complete", ["E-upgrade"], ["upgrade_pg"], "Owned SELECT FOR UPDATE.", "Serialize upgrades on the owned row."],
        ["PL-S-039", [30, 30], "compares `expected_level`", "expressed_complete", "complete", ["E-upgrade"], ["upgrade"], "Current predicate.", "Reject stale expected levels."],
        ["PL-S-040", [30, 30], "persists exactly +1", "expressed_complete", "complete", ["E-upgrade"], ["upgrade_pg"], "Validated +1 persisted before commit; no run claimed.", "Persist one level per accepted upgrade."],
        ["PL-S-041", [30, 30], "`upgradeLevelLimit` is the clickable cap", "expressed_complete", "complete", ["E-upgrade"], ["upgrade"], "Server predicate only; client click behavior unreviewed.", "Use upgradeLevelLimit as the server cap."],
        ["PL-S-042", [30, 30], "`unlockRoleLevel + currentLevel * upgradeLevelStep`", "expressed_complete", "complete", ["E-upgrade"], ["upgrade"], "Signed calculation widened to i64.", "Use the stated next-level role formula."],
        ["PL-S-043", [30, 30], "preserving signed config values", "expressed_complete", "complete", ["E-upgrade"], ["upgrade"], "No negative sentinel reinterpretation in predicate.", "Preserve signed authored values."],
        ["PL-S-044", [30, 30], "against an isolated schema", "mechanizable", "partial", ["E-upgrade-schema"], ["upgrade_pg"], "Unique schema created; all failure-cleanup behavior not established.", "Use the isolated PostgreSQL test schema."],
        ["PL-S-PROG-01", [30, 30], "Skill progression is server-authoritative", "expressed_complete", "complete", ["E-upgrade", "E-skill-wire"], ["upgrade"], "Server validates/computes final level; client consumers separate.", "Compute progression on server."],
        ["PL-S-PROG-02", [30, 30], "and free", "mechanizable", "partial", ["E-upgrade-cost"], ["upgrade_pg"], "No charge in inspected path; no whole-economy/trigger proof.", "Keep upgrades free."],
        ["PL-S-PROG-03", [30, 30], "adds `character_skill_levels(character_id, leaf_id, level)`", "expressed_complete", "complete", ["E-upgrade-schema"], ["upgrade_pg"], "Migration declaration only.", "Persist levels by character/leaf."],
        ["PL-S-PROG-04", [30, 30], "a cascading character FK", "expressed_complete", "complete", ["E-upgrade-schema"], ["upgrade_pg"], "Explicit FK and ignored cascade assertion.", "Cascade levels on character deletion."],
        ["PL-S-PROG-05", [30, 30], "composite primary key", "expressed_complete", "complete", ["E-upgrade-schema"], ["upgrade_pg"], "Key(character_id,leaf_id).", "Store one level per character/leaf."],
        ["PL-S-PROG-06", [30, 30], "`level >= 1`", "expressed_complete", "complete", ["E-upgrade-schema"], ["upgrade_pg"], "Schema CHECK/assertion.", "Reject saved levels below1."],
        ["PL-S-PROG-07", [30, 30], "Missing rows mean learned Lv1 only for leaves in the current profession's ancestor-chain skill trees", "expressed_complete", "complete", ["E-upgrade-defaults"], ["levels"], "Valid loaded tables/saved rows; chain/merge inspected.", "Default only current-chain leaves to Lv1."],
        ["PL-S-PROG-08", [30, 30], "saved levels from other professions are retained", "expressed_complete", "complete", ["E-upgrade-defaults"], ["levels"], "Merge retains saved rows; upgrade eligibility separate.", "Preserve foreign-profession saved levels."],
        ["PL-S-PROG-09", [30, 30], "also used by profession changes", "expressed_complete", "complete", ["E-upgrade-locks"], ["upgrade_pg"], "Same owned-row lock; mixed-operation database race test not found.", "Lock the character row for both operations."],
        ["PL-S-PROG-10", [30, 30], "Do not use `overflowLevelLimit`", "mechanizable", "partial", ["E-upgrade-cost"], ["upgrade"], "Excluded by current DTO/loader/predicate; future additions not gated.", "Do not use overflowLevelLimit here."],
        ["PL-S-PROG-11", [30, 30], "charge `upgradeConsumeFactor`", "mechanizable", "partial", ["E-upgrade-cost"], ["upgrade_pg"], "No current charge or field load.", "Do not charge upgradeConsumeFactor."],
        ["PL-S-PROG-12", [30, 30], "or alter battle damage", "judgment", "none", ["E-upgrade-cost"], null, "Change-scope restriction; whole-sim effects not audited.", "Keep this progression feature separate from damage changes."],
        ["PL-S-PROG-13", [30, 30], "Selection and progression share the session transition guard", "expressed_complete", "complete", ["E-upgrade-locks"], ["upgrade"], "Same guard mechanism; account-rebinding races separate.", "Serialize selection/progression through the shared guard."],
        ["PL-S-PROG-14", [30, 30], "cache confirmations must match the live account session, character and profession", "judgment", "partial", ["E-upgrade-cache"], ["upgrade"], "Checks exist; separate locks/sequential tests leave concurrent atomicity unresolved.", "Apply confirmations only to current identity."],
        ["PL-S-PROG-15", [30, 30], "Run the PostgreSQL integration test", "mechanizable", "none", ["E-upgrade-schema"], ["upgrade_pg"], "Entry exists; no execution or workflow gate established.", "Run the isolated PostgreSQL upgrade integration test."],
        ["PL-S-045", [33, 33], "Game reconnects to its gateway", "mechanizable", "partial", ["E-game-disconnect"], ["game_disconnect"], "Implementation exists; state test is not real TCP reconnect.", "Reconnect Game after transport loss."],
        ["PL-S-046", [33, 33], "clears account/session routes, battle/town session indices, pending duels, selected characters and scene transition locks", "expressed_complete", "complete", ["E-game-disconnect"], ["game_disconnect"], "Named current fields, not all future state.", "Clear gateway-scoped session state."],
        ["PL-S-047", [33, 33], "preserves `active_battles` and `player_battles`", "expressed_complete", "complete", ["E-game-disconnect"], ["game_disconnect"], "Gateway loss only, not process loss/shutdown.", "Preserve in-progress indices across gateway reconnect."],
        ["PL-S-048", [33, 33], "Accepted results remove the `battle_id` record for deduplication, including when no player session is live.", "expressed_complete", "complete", ["E-game-disconnect", "E-party-claim"], ["game_disconnect"], "Claim and offline-result assertion; party restoration separate.", "Claim results once, including offline participants."],
        ["PL-S-049", [34, 34], "Battle exits with code 1 on its own gateway disconnect/failure", "expressed_complete", "complete", ["E-battle-lifecycle"], null, "Stop-to-main path; no fault injection.", "Exit battle1 after unexpected gateway failure."],
        ["PL-S-050", [34, 34], "A game instance going offline leaves rooms running.", "expressed_complete", "complete", ["E-battle-lifecycle"], null, "Current handler only updates queue membership.", "Do not stop rooms on Game-offline."],
        ["PL-S-051", [35, 35], "Town clears all transient scene/player/AOI/session/enter state on gateway disconnect", "mechanizable", "partial", ["E-town-reconnect"], ["town"], "Known maps clear; future-state completeness not proved.", "Clear transient Town state before reconnect."],
        ["PL-S-TOWN-01", [35, 35], "It does not restore players or old session IDs", "expressed_complete", "complete", ["E-town-reconnect"], ["town"], "Current cleared maps not repopulated on reconnect; scene counter separate.", "Require fresh Town entry."],
        ["PL-S-TOWN-02", [35, 35], "players re-enter through game", "expressed_complete", "complete", ["E-town-reconnect"], ["town"], "Concrete Game source required; gateway forwarding authorization separate.", "Enter Town through authorized Game."],
        ["PL-S-TOWN-03", [35, 35], "Intentional shutdown still exits normally.", "expressed_complete", "complete", ["E-town-reconnect"], ["town"], "Ordinary clean signal path, not startup/forced-termination cases.", "Treat clean intentional shutdown as success."],
        ["PL-S-TOWN-04", [36, 36], "Town records the source game instance on each successful enter (including re-entry).", "expressed_complete", "complete", ["E-town-removal"], ["town"], "Insertion/re-entry assignment and assertions.", "Update ownership on every accepted entry."],
        ["PL-S-052", [36, 36], "removes only its players through normal scene removal", "expressed_complete", "complete", ["E-town-removal"], ["town"], "Source filter/remove_player path.", "Normally remove only the offline Game's players."],
        ["PL-S-TOWN-05", [36, 36], "broadcasts leave to AOI neighbors", "expressed_complete", "complete", ["E-town-removal"], ["town"], "Push generation/send invocation for maintained neighbors; graph correctness/delivery separate.", "Emit leave to current AOI neighbors."],
        ["PL-S-TOWN-06", [36, 36], "reclaims empty scenes", "expressed_complete", "complete", ["E-town-removal"], ["town"], "Scene/key removal and assertions.", "Remove empty scenes and key mappings."],
        ["PL-S-053", [43, 43], "| 1–19999 | game |", "mechanizable", "partial", ["E-routing"], ["gateway"], "Checked-in routing; all-message range/uniqueness gate absent.", "Reserve1–19999 for Game client messages."],
        ["PL-S-054", [44, 44], "| 20000–29999 | battle |", "mechanizable", "partial", ["E-routing"], ["gateway"], "Same global-check limitation.", "Reserve20000–29999 for Battle."],
        ["PL-S-055", [45, 45], "| 30000–39999 | town |", "mechanizable", "partial", ["E-routing"], ["gateway"], "Same global-check limitation.", "Reserve30000–39999 for Town."],
        ["PL-S-056", [46, 46], "| 60000–60999 | internal game↔battle |", "mechanizable", "partial", ["E-internal-ids"], null, "Current declarations sampled; no complete internal-range gate.", "Reserve60000–60999 for Game/Battle internal messages."],
        ["PL-S-057", [47, 47], "| 61000–61999 | internal game↔town |", "mechanizable", "partial", ["E-pipelines"], null, "All declarations/routing not audited.", "Reserve61000–61999 for Game/Town internal messages."],
        ["PL-S-058", [49, 49], "Client frame, 11 bytes: `len:u32 cmd:u8 msg_id:u16 serial:i32`.", "expressed_complete", "complete", ["E-frames"], null, "Rust codec layout; no cross-language test.", "Preserve11-byte client header."],
        ["PL-S-059", [49, 49], "Backend frames add `session_id:u32`, making 15 bytes.", "expressed_complete", "complete", ["E-frames"], null, "Rust codec and C++ constants.", "Preserve15-byte backend header."],
        ["PL-S-060", [50, 50], "0 means push, `-id` a request, `+id` a response.", "mechanizable", "partial", ["E-frames"], ["gateway"], "Response conversion checked; all sender semantics not enforced by integer codecs.", "Use documented serial signs and reject overflowing negation."],
        ["PL-S-061", [51, 51], "`BattleCreateReq/Resp` 60000/60001", "expressed_complete", "complete", ["E-internal-ids"], null, "Source declarations, not generated freshness.", "Keep create IDs60000/60001."],
        ["PL-S-062", [51, 51], "`BattleResultReq` 60002", "expressed_complete", "complete", ["E-internal-ids"], null, "Source declaration.", "Keep result ID60002."],
        ["PL-S-063", [51, 51], "`BattleRejoinReq/Resp` 60003/60004", "expressed_complete", "complete", ["E-internal-ids"], null, "Source declarations.", "Keep rejoin IDs60003/60004."],
        ["PL-S-064", [51, 51], "`BattleCancelReq/Resp` 60005/60006", "expressed_complete", "complete", ["E-internal-ids"], null, "Source declarations.", "Keep cancel IDs60005/60006."],
        ["PL-S-SKILL-WIRE-01", [52, 52], "`SkillUpgradeReq/Resp` 1510/1511", "expressed_complete", "complete", ["E-skill-wire"], ["proto"], "Source ID mapping only.", "Keep upgrade IDs1510/1511."],
        ["PL-S-SKILL-WIRE-02", [52, 52], "`leaf_id=1`", "expressed_complete", "complete", ["E-skill-wire"], ["proto"], "Request int32 field1.", "Keep request leaf_id1."],
        ["PL-S-SKILL-WIRE-03", [52, 52], "`profession_id=2`", "expressed_complete", "complete", ["E-skill-wire"], ["proto"], "Request int32 field2.", "Keep request profession_id2."],
        ["PL-S-SKILL-WIRE-04", [52, 52], "`expected_level=3`", "expressed_complete", "complete", ["E-skill-wire"], ["proto"], "Request int32 field3; no chosen final-level field.", "Submit expected current level at3."],
        ["PL-S-SKILL-WIRE-05", [52, 52], "`code=1`", "expressed_complete", "complete", ["E-skill-wire"], ["proto"], "Response source field1.", "Keep response code1."],
        ["PL-S-SKILL-WIRE-06", [52, 52], "`message=2`", "expressed_complete", "complete", ["E-skill-wire"], ["proto"], "Response source field2.", "Keep response message2."],
        ["PL-S-SKILL-WIRE-07", [52, 52], "`leaf_id=3`", "expressed_complete", "complete", ["E-skill-wire"], ["proto"], "Response source field3.", "Keep response leaf_id3."],
        ["PL-S-SKILL-WIRE-08", [52, 52], "`level=4`", "expressed_complete", "complete", ["E-skill-wire", "E-skill-errors"], ["upgrade"], "Server-derived when known; early errors can use0 per proto.", "Keep confirmed response level4."],
        ["PL-S-SKILL-WIRE-09", [52, 52], "`profession_id=5`", "expressed_complete", "complete", ["E-skill-wire", "E-skill-errors"], ["upgrade"], "Loaded identity when available; early failures can use0.", "Keep server-derived response profession5."],
        ["PL-S-SKILL-WIRE-10", [52, 52], "`character_id:int64=6`", "expressed_complete", "complete", ["E-skill-wire"], ["proto"], "Source int64 field6.", "Keep response character int64 field6."],
        ["PL-S-SKILL-WIRE-11", [52, 52], "`CharacterInfo.skill_levels=17`", "expressed_complete", "complete", ["E-skill-wire"], ["proto"], "Repeated source field17.", "Keep CharacterInfo skill_levels17."],
        ["PL-S-SKILL-WIRE-12", [52, 52], "`SkillLevelInfo{leaf_id=1, level=2}`", "expressed_complete", "complete", ["E-skill-wire"], ["proto"], "Finite pure-value schema mapping.", "Preserve SkillLevelInfo tags1/2."],
        ["PL-S-SKILL-WIRE-13", [52, 52], "on creation/list/selection", "mechanizable", "partial", ["E-skill-restore"], ["upgrade_pg"], "Server paths traced; client/generated freshness unreviewed.", "Populate confirmed levels in all three responses."],
        ["PL-S-SKILL-WIRE-14", [52, 52], "it includes current-chain Lv1 defaults plus all saved levels", "expressed_complete", "complete", ["E-upgrade-defaults", "E-skill-restore"], ["levels"], "Valid tables/rows/current merge paths.", "Return defaults plus all saved levels."],
        ["PL-S-SKILL-WIRE-15", [52, 52], "Codes: 0 success, 2 missing/unowned character, 3 unknown leaf, 4 outside current chain, 5 cap, 6 role-level gate, 7 stale expected level, 8 profession mismatch, 401 invalid login/session, 405 battle, 409 transition, -1 internal error.", "expressed_complete", "complete", ["E-skill-errors"], ["upgrade", "upgrade_pg"], "One finite code mapping; assertions inspected, not executed.", "Preserve documented upgrade code mapping."],
        ["PL-S-SKILL-WIRE-16", [52, 52], "Messages are English.", "judgment", "partial", ["E-skill-errors"], ["upgrade"], "Finite upgrade producers inspected; no language gate or other-endpoint claim.", "Keep upgrade messages English."],
        ["PL-S-065", [58, 58], "validates and claims the battle before any await", "expressed_complete", "complete", ["E-party-claim"], ["game_disconnect"], "Synchronous handler prefix only.", "Claim results before async recovery."],
        ["PL-S-066", [58, 58], "one Arc-owned recovery task per battle", "mechanizable", "partial", ["E-party-claim"], null, "Scheduling dedupe/Arc capture; lifecycle/handoff/races unresolved.", "Deduplicate scheduling and retain task-owned state."],
        ["PL-S-067", [59, 59], "After editing `.proto` files, run `AxmolFighter-Tools/protoc/run_proto_gen.ps1`", "mechanizable", "none", ["E-pipelines"], ["proto"], "Same workflow as root; exclusions remain.", "Regenerate after proto edits."],
        ["PL-S-068", [62, 62], "It runs on a single yasio thread.", "mechanizable", "partial", ["E-yasio"], ["battle_build"], "Current construction; all future/library threading not gated.", "Keep network/RPC/tick work on the yasio thread."],
        ["PL-S-069", [62, 62], "No coroutines", "mechanizable", "none", ["E-check-comments", "E-yasio"], null, "Battle C++; Rust async/vendor/generated scopes differ.", "Do not introduce C++ coroutines."],
        ["PL-S-070", [62, 62], "or concurrencpp", "mechanizable", "none", ["E-check-comments"], null, "No dependency/symbol gate found.", "Do not introduce concurrencpp."],
        ["PL-S-071", [62, 62], "sleep loops", "mechanizable", "none", ["E-yasio"], null, "C++ scheduling, not watchdog restart delay.", "Do not schedule battle with blocking sleep loops."],
        ["PL-S-072", [62, 62], "use yasio timers", "mechanizable", "partial", ["E-yasio"], ["battle_build"], "Current tick, not universal future scheduler enforcement.", "Use yasio timers for periodic work."],
        ["PL-S-073", [64, 64], "Do not add reconnect logic.", "judgment", "partial", ["E-battle-lifecycle"], null, "Current restart behavior exists; future changes not gated.", "Retain restart-based battle recovery."],
        ["PL-S-074", [65, 65], "FIFO capped at 1024", "expressed_complete", "complete", ["E-queue"], ["battle"], "Isolated queue, not durable delivery.", "Bound result FIFO to1024."],
        ["PL-S-075", [65, 65], "overflow logs and drops the oldest result", "expressed_complete", "complete", ["E-queue"], ["battle"], "Current log/pop branch/assertion.", "Log overflow and discard oldest."],
        ["PL-S-076", [65, 65], "Game online flushes the queue", "expressed_complete", "complete", ["E-queue", "E-service-snapshot"], ["battle"], "Current callbacks plus queue behavior.", "Flush on known Game online."],
        ["PL-S-077", [65, 65], "a failed send retains the head for the next online event or result send", "expressed_complete", "complete", ["E-queue"], ["battle"], "Boolean Sender contract; local success has no ACK guarantee.", "Retain failed head until next flush trigger."],
        ["PL-S-078", [66, 66], "are the room-creation validation boundary", "judgment", "partial", ["E-room"], ["battle"], "Named validators exist; sole ownership/all invariants unproved.", "Validate setup at room creation."],
        ["PL-S-079", [67, 67], "`BattleCreateReq`, `BattleRejoinReq` and `BattleCancelReq` are accepted only from game", "expressed_complete", "complete", ["E-battle-auth"], null, "Each current handler guards source; transport handlers outside room tests.", "Require Game source for these requests."],
        ["PL-S-080", [67, 67], "Cancel additionally requires a `WaitingReady` room", "expressed_complete", "complete", ["E-battle-auth"], ["battle"], "Current manager gate.", "Cancel only WaitingReady rooms."],
        ["PL-S-081", [67, 67], "removes the room and its session routes without a `BattleResultReq`", "expressed_complete", "complete", ["E-battle-auth"], ["battle"], "Manager erasure and sampled no-result assertion.", "Cancel room/routes without result publication."],
        ["PL-S-082", [67, 67], "Create uses `BattleCreateResp.code` 8 for a non-game source; rejoin uses code 4.", "expressed_complete", "complete", ["E-battle-auth"], null, "Finite source-rejection mapping.", "Keep create8/rejoin4 for non-Game source."],
        ["PL-S-083", [68, 68], "Logs go through spdlog to `logs/battle_server.log`", "mechanizable", "partial", ["E-logger"], null, "Default sinks, not exclusion of all alternate output.", "Use configured spdlog sinks."],
        ["PL-S-084", [68, 68], "in English", "judgment", "none", ["E-logger", "E-check-logs"], null, "Server checker only checks comments.", "Write battle logs in English."],
        ["PL-S-085", [69, 69], "expands `BattlePlayerSpec.hotbar` into `PlayerSetup.hotbarLeafIds`", "expressed_complete", "complete", ["E-loadout"], ["battle"], "Slot-ID-to-dense setup path.", "Expand hotbar IDs in configured order."],
        ["PL-S-086", [69, 69], "rejects the room if `mugen::loadout::validate` fails", "expressed_complete", "complete", ["E-loadout"], ["battle"], "Rejection branch; shared predicate correctness outside lane.", "Reject invalid authoritative loadouts."],
        ["PL-S-087", [75, 75], "the Client submodule must be present", "mechanizable", "partial", ["E-shared-build", "E-content"], ["battle_build"], "Source/Content dependencies; launch/config path context matters.", "Provide required Client sources and Content."],
        ["PL-S-088", [69, 69], "Battle server is the authority for loadouts", "judgment", "partial", ["E-loadout"], ["battle"], "Validation boundary exists; all possible alternate rule owners not audited.", "Keep semantic loadout authority in Battle."],
        ["PL-S-U002", [10, 10], "`[tables] dir` points at `AxmolFighter-Config/table`", "expressed_complete", "complete", ["E-lua"], null, "Checked-in directory plus config-relative resolution; external config may differ.", "Configure required Game tables.dir."],
        ["PL-S-U003", [12, 12], "required `[tables] dir`", "expressed_complete", "complete", ["E-lua"], ["town"], "Required serde fields/startup errors; dedicated missing-field assertion not found.", "Require Town table directory."],
        ["PL-S-U004", [17, 17], "`run-battle.ps1` remains the one-shot debugging path.", "expressed_complete", "complete", ["E-scripts"], null, "Single invocation/exit; no script run.", "Keep run-battle one-shot."],
        ["PL-S-U010", [35, 35], "then retries and re-registers the same instance", "expressed_complete", "complete", ["E-town-reconnect"], ["town"], "Immutable configured identity; real outage not exercised.", "Reconnect using configured instance ID."],
        ["PL-S-U020", [65, 65], "registration response's service snapshot and subsequent online/offline pushes", "expressed_complete", "complete", ["E-service-snapshot"], null, "Current C++ callback wiring.", "Use initial snapshot and service pushes."],
        ["PL-S-U022", [66, 66], "`BattleCreateResp.code` values are listed in the root `README.md`.", "expressed_complete", "complete", ["E-battle-auth"], null, "README423 matches0-8 mapping; no parity gate.", "Synchronize README create-code table."],
        ["PL-S-U023", [67, 67], "Cancel codes: 0 cancelled, 1 room missing, 2 running/ended, 3 malformed request, 4 non-game source.", "expressed_complete", "complete", ["E-battle-auth"], ["battle"], "Enum0-2 and handler3-4 verified; transport branches outside room target.", "Preserve cancel mapping0-4."]
      ],
      "unresolved": [
        ["PL-S-U001", [5, 5], "Postgres account/character data is durable; in-progress battle/rejoin indices and battle results are volatile.", "unresolved", "partial", ["E-game-disconnect", "E-queue", "E-account"], null, "Complete crash boundaries/persistence/reconstruction not audited.", "Retain durability assumptions."],
        ["PL-S-U005", [18, 18], "edition 2024, Rust 1.85 or newer", "unresolved", "partial", ["E-rust"], null, "Edition sampled; actual language/dependency MSRV unverified.", "Retain toolchain requirement pending MSRV assessment."],
        ["PL-S-U006", [26, 26], "After editing source tables", "unresolved", "partial", ["E-pipelines", "E-shared-build"], null, "Refresh atoms reviewed; sufficiency for every consumer/table unreviewed.", "Retain complete split-consumer refresh workflow."],
        ["PL-S-U007", [30, 30], "cache confirmations must match the live account session, character and profession", "unresolved", "partial", ["E-upgrade-cache"], ["upgrade"], "Account-rebinding/disconnect versus cache mutation atomicity unresolved; no whole-paragraph concurrency/damage-isolation claim.", "Retain all line30 restrictions."],
        ["PL-S-U008", [33, 33], "A game process restart loses those in-progress indices.", "unresolved", "partial", ["E-game-disconnect"], null, "All startup/reconstruction paths not audited.", "Retain restart-loss assumption."],
        ["PL-S-U009", [34, 34], "has no ACK or restart durability", "unresolved", "partial", ["E-queue"], null, "Queue has no ACK; all transport/persistence paths not traced.", "Retain no-ACK/no-durability limitation."],
        ["PL-S-U011", [36, 36], "broadcasts leave to AOI neighbors and reclaims empty scenes", "unresolved", "partial", ["E-town-removal"], ["town"], "Local removal/emission atoms reviewed. Full neighbor-graph correctness and successful delivery remain unreviewed.", "Retain removal semantics without equating emission with delivery."],
        ["PL-S-U012", [52, 52], "Free skill upgrade uses `SkillUpgradeReq/Resp` 1510/1511.", "unresolved", "partial", ["E-skill-wire", "E-skill-restore", "E-skill-errors"], ["upgrade"], "Source/server atoms reviewed; generated/client consumers and concurrent-session races unreviewed.", "Retain whole protocol paragraph."],
        ["PL-S-U013", [53, 53], "Party protocol uses game ids 1320–1343 and pushes 1420–1425.", "unresolved", "none", [], null, "Entire remaining paragraph: ownership/order/revision/authorization/expiry/dispatch/presence/removal unreviewed.", "Retain full party protocol contract."],
        ["PL-S-U014", [54, 54], "Party dungeon entry accepts 1–4 members", "unresolved", "partial", ["E-room"], null, "Entire orchestration paragraph: guards/reservation, selection, Create cardinality, cancellation, cleanup, return order, failure notification/handoff unreviewed. Validators are insufficient.", "Retain complete entry/recovery contract."],
        ["PL-S-U015", [55, 55], "`PartyActionResultPush` 1425", "unresolved", "none", [], null, "Entire fields/actors/consume-once/expiry/replay/locks/roster/accepted-return-ID paragraph unreviewed.", "Retain complete action-result contract."],
        ["PL-S-U016", [56, 56], "`TownScenePlayersResp.enter_ids[i]` reports the session's latest consumed attempt", "unresolved", "none", [], null, "Entire high-water/accepted-ID/successor/persistence/retry/rollback/no-wrap contract unreviewed.", "Retain complete monotonic entry-ID contract."],
        ["PL-S-U017", [57, 57], "Duel startup creates a room, binds both sessions, leaves town, then sends `DuelStartPush`.", "unresolved", "none", [], null, "Entire orchestration/cancel-order/result/rollback contract unreviewed.", "Retain duel startup/rollback contract."],
        ["PL-S-U018", [58, 58], "The task owns transition guards, Battle-unbind retries and Town restoration", "unresolved", "partial", ["E-party-claim"], null, "All line58 except identified claim/scheduling atoms unresolved: dispatcher, handoff, lifetime, completion and all stated transport-test coverage.", "Retain whole recovery/transport paragraph."],
        ["PL-S-U019", [62, 62], "no while/sleep loops", "unresolved", "partial", ["E-while", "E-yasio"], null, "Literal while ban conflicts with bounded parser/catch-up work; README327 is narrower.", "Clarify prohibited scheduling behavior before a lexical ban."],
        ["PL-S-U021", [65, 65], "The queue does not survive process restart.", "unresolved", "partial", ["E-queue"], null, "Local ownership visible; full reconstruction/persistence absence not established.", "Retain process-local durability limitation."],
        ["PL-S-U024", [69, 69], "The game service only checks slot ids and duplicates (`SkillSlotsSyncReq` error codes 3–6).", "unresolved", "partial", ["E-loadout"], null, "Live handler also returns incomplete-coverage code7; only/3-6 scope incomplete.", "Describe all shape checks while retaining Battle semantic authority."],
        ["PL-S-U025", [70, 70], "Shared sim uses snapshot28/replay21", "unresolved", "partial", ["E-versions", "E-config-registry", "E-archive"], null, "ENTIRE mixed line70 semantically unresolved: S4c/d/e behaviors, chronology, readers, pause/input, archive, phase stops/approvals/limits. Current29/23/setup3 conflicts with28/21/setup2 text. Constants do not complete paragraph.", "Retain behavior/review limits; reconcile current constants and label history."],
        ["PL-S-U026", [71, 71], "`LockstepAuthority` accepts only strictly increasing source frames per slot.", "unresolved", "none", [], ["battle"], "ENTIRE authority/input/statistics/test-coverage paragraph unreviewed here; named tests are not semantic coverage proof.", "Retain complete input contract."],
        ["PL-S-U027", [72, 72], "On player disconnect, `releaseSlot` clears queued input", "unresolved", "none", [], ["battle"], "ENTIRE disconnect/readiness/rejoin/rebase/resync/prediction paragraph unreviewed here.", "Retain complete reconnect/resync contract."],
        ["PL-S-U028", [73, 73], "Shared casting is pure `queryCastAvailability` → `prepareCast` → `commitCast`", "unresolved", "none", [], null, "ENTIRE casting/history paragraph unresolved: purity/ownership/order/AI/cardinality/types/permissions/counts/golden/phase/visual claims. Not harmless non-rule history.", "Retain casting rules and validation limitations."],
        ["PL-S-U029", [74, 74], "Current packed schemaHash is `4170948001678182558`, with 17 source-only tables and 38 shared + 12 derived runtime tables.", "unresolved", "partial", ["E-config-registry", "E-archive", "E-versions"], null, "ENTIRE remaining Ghost/latch/lowering/reachability/history paragraph unresolved, including17-source/3-recipient counts. Live schema/count conflicts observed.", "Retain Ghost/coverage limits; reconcile live facts and label history."]
      ],
      "coverage_statement": "All nonblank lines accounted for. Mixed paragraphs remain explicitly unresolved; locating symbols or segmenting text is not semantic completion."
    },
    {
      "path": "AxmolFighter-Editor/AGENTS.md",
      "line_count": 17,
      "non_rule_context": [
        [[1, 3], "Title/capability description; all features/export functionality not tested."],
        [[5, 5], "Heading."],
        [[10, 15], "Architecture/entry/file-ownership/feature index; listing does not validate modules."]
      ],
      "rules": [
        ["PL-E-001", [6, 6], "`build.bat` (runs `axmol build -p win32`)", "mechanizable", "partial", ["E-editor-build"], null, "Wrapper matches; Windows environment/run unverified.", "Use build.bat for Windows builds."],
        ["PL-E-002", [7, 7], "`axmol build -p linux -xc -DAX_WITH_VPX=OFF`", "mechanizable", "none", ["E-editor-build"], null, "Documented invocation only; Linux/VPX build unvalidated.", "Disable VPX in documented Linux build."],
        ["PL-E-003", [8, 8], "`-D_AX_TESTS=ON` (doctest, in `Tests/`)", "mechanizable", "partial", ["E-editor-build"], ["editor_tests"], "Target/main/context/result chain established; graphics/output/Xvfb unverified.", "Enable _AX_TESTS for doctest builds."],
        ["PL-E-004", [8, 8], "Format: `.clang-format`.", "mechanizable", "partial", ["E-editor-build"], ["editor_format"], "Configuration/per-file command; no whole-project gate.", "Use Editor clang-format configuration."],
        ["PL-E-005", [16, 16], "register them through the registries instead of wiring them in directly", "judgment", "partial", ["E-editor-registry", "E-check-limits"], null, "Inheritance checks only enforce service base type; appropriate integration/adoption semantic.", "Use the relevant service/module/document/editor/asset/tool registry."],
        ["PL-E-006", [17, 17], "The `.box` format is shared with `Client/Source/mugen`, so keep the two in sync.", "judgment", "partial", ["E-editor-box"], null, "Separate models cross conversion; common names do not prove version/events/validation/timing compatibility. Draft/editor-only fields may differ intentionally.", "Synchronize supported .box export and consumer contracts."],
        ["PL-E-U001", [6, 6], "`run.bat`", "expressed_complete", "complete", ["E-editor-launch"], null, "Generated by Windows configure; pre-configure absence expected. Not launched.", "Use the generated Windows launcher."]
      ],
      "unresolved": [
        ["PL-E-U002", [7, 7], "Run it headless on Xvfb `:99`.", "unresolved", "none", [], ["editor_tests"], "Setup/display availability/launch unverified.", "Retain Linux headless-display requirement."]
      ],
      "coverage_statement": "All nonblank lines accounted for. Universal registry adoption and complete .box conformance remain partial."
    }
  ],
  "normative_documents": {
    "semantic_completeness_claimed": false,
    "discovery_boundary": "Root README, Server README, gateway README, Editor README and Reference/重构总计划.md only. Other specs and Client/mugen/Tools/Config guides are outside this lane's semantic-completion claim.",
    "additional_reviewed_atoms": [
      {
        "id": "PL-D-001",
        "source": ["README.md", 191, 191],
        "quote": "battle 通过增加进程扩容，不在单进程内引入线程池。",
        "category": "judgment",
        "coverage": "partial",
        "evidence": ["E-yasio", "E-topology"],
        "checks": null,
        "boundary": "Current design supports it; all process/library threading unreviewed.",
        "retained": "Scale battle by process rather than adding a worker pool."
      },
      {
        "id": "PL-D-002",
        "source": ["README.md", 202, 202],
        "quote": "大端",
        "category": "expressed_complete",
        "coverage": "complete",
        "evidence": ["E-frames"],
        "checks": null,
        "boundary": "Inspected Rust codecs; cross-language equivalence untested.",
        "retained": "Use big-endian frame integers."
      },
      {
        "id": "PL-D-003",
        "source": ["README.md", 325, 325],
        "quote": "框架路径不加锁",
        "category": "judgment",
        "coverage": "partial",
        "evidence": ["E-yasio", "E-logger"],
        "checks": null,
        "boundary": "Application event-loop state; a mutex-token ban could incorrectly reject synchronized logger internals.",
        "retained": "Keep framework state on its event-loop thread without cross-thread locking."
      },
      {
        "id": "PL-D-004",
        "source": ["README.md", 326, 326],
        "quote": "异步结果统一回调",
        "category": "judgment",
        "coverage": "partial",
        "evidence": ["E-yasio", "E-battle-lifecycle"],
        "checks": null,
        "boundary": "Examples, not all async/lifetime semantics.",
        "retained": "Deliver asynchronous results through callbacks/delegates."
      },
      {
        "id": "PL-D-005",
        "source": ["README.md", 208, 208],
        "quote": "Argon2id（v19，m=19456，t=2，p=1）",
        "category": "expressed_complete",
        "coverage": "complete",
        "evidence": ["E-account"],
        "checks": ["account"],
        "boundary": "Current helper/settings/PHC assertion, not an executed test.",
        "retained": "Use the explicit Argon2id parameters."
      },
      {
        "id": "PL-D-006",
        "source": ["README.md", 208, 208],
        "quote": "账号不存在与密码错误返回同一错误",
        "category": "mechanizable",
        "coverage": "partial",
        "evidence": ["E-account"],
        "checks": ["account"],
        "boundary": "Both branches use same constant; sampled tests focus on helpers.",
        "retained": "Return the same invalid-credentials response."
      },
      {
        "id": "PL-D-007",
        "source": ["Reference/重构总计划.md", 118, 118],
        "quote": "并在提交说明中给出示例",
        "category": "judgment",
        "coverage": "none",
        "evidence": [],
        "checks": null,
        "boundary": "Example must substantiate behavior; commit separation alone insufficient.",
        "retained": "Include a concrete behavior example in commit explanations."
      },
      {
        "id": "PL-D-008",
        "source": ["README.md", 423, 423],
        "quote": "`BattleCreateResp.code`：0 成功；1 请求解析失败；2 `battle_id` 为 0；3 `battle_id` 已存在；4 房间数满；5 会话数满；6 会话已在其他战斗中；7 创建参数非法（含未知模式、pvp/模式冲突、副本关联错误）；8 来源不是 game。",
        "category": "expressed_complete",
        "coverage": "complete",
        "evidence": ["E-battle-auth"],
        "checks": null,
        "boundary": "Only finite code mapping compared; rest of line423 unresolved.",
        "retained": "Synchronize create-response code table with handlers."
      }
    ],
    "reviewed_duplicate_clauses": [
      [["README.md", 191, 191], "当前拓扑固定为 **1 gateway + 1 game + 1 town + N battle 进程**", ["PL-S-002"]],
      [["README.md", 199, 199], "客户端只连 gateway", ["PL-S-001"]],
      [["README.md", 199, 199], "常量时间比较，失败断开", ["PL-S-007", "PL-S-008"]],
      [["README.md", 200, 200], "bind/accept 失败时进程非零退出", ["PL-S-010"]],
      [["README.md", 201, 201], "game 1–19999，battle 20000–29999，town 30000–39999", ["PL-S-053", "PL-S-054", "PL-S-055"]],
      [["README.md", 202, 202], "客户端 `len:u32 + cmd:u8 + msg_id:u16 + serial:i32`（11 字节）；后端多一个 `session_id:u32`（15 字节）", ["PL-S-058", "PL-S-059"]],
      [["README.md", 203, 203], "0 = push；请求 `-request_id`；响应 `request_id`", ["PL-S-060"]],
      [["README.md", 325, 325], "单线程 yasio 事件循环", ["PL-S-068"]],
      [["README.md", 326, 326], "不用 C++ coroutine / concurrencpp", ["PL-S-069", "PL-S-070"]],
      [["README.md", 327, 327], "不在 `run()` 里写 while/sleep 主循环", ["PL-S-U019"]],
      [["README.md", 328, 328], "日志用 spdlog（控制台 + `logs/battle_server.log` 滚动），文本英文。", ["PL-S-083", "PL-S-084"]],
      [["README.md", 330, 330], "battle 自身与 gateway 断开时进程直接退出（退出码 1）", ["PL-S-049"]],
      [["README.md", 331, 331], "上限 1024 条，满时记录英文告警并丢弃最旧结果", ["PL-S-074", "PL-S-075"]],
      [["README.md", 509, 509], "运行日志、错误文本等面向运维的输出用英文", ["PL-R-007", "PL-R-008"]],
      [["README.md", 512, 512], "Rust 按 `snake_case` / `CamelCase` 惯例。", ["PL-R-018"]],
      [["README.md", 513, 513], "不要对必有指针做空判断", ["PL-R-012"]],
      [["README.md", 529, 529], "修改目录结构、协议常量、帧格式、service_id、配置流水线或 mugen 架构时，同步更新本文件对应章节。", ["PL-R-002"]],
      [["AxmolFighter-Server/README.md", 3, 3], "拓扑固定为 **1 个 gateway + 1 个 game + 1 个 town + N 个 battle**", ["PL-S-002"]],
      [["AxmolFighter-Server/README.md", 32, 32], "不直接连任何后端服务", ["PL-S-001"]],
      [["AxmolFighter-Server/README.md", 82, 82], "所有后端配置中的 token 必须一致。", ["PL-S-009"]],
      [["AxmolFighter-Server/README.md", 84, 84], "非空时覆盖 TOML 中的 `auth_token`", ["PL-S-024"]],
      [["AxmolFighter-Server/README.md", 85, 85], "环境变量显式设为空，或最终生效的 token 为空，均视为启动错误。", ["PL-S-025", "PL-S-026"]],
      [["AxmolFighter-Server/game/gateway/README.md", 45, 45], "不匹配会返回注册失败并断开该内部连接", ["PL-S-008"]],
      [["Reference/重构总计划.md", 109, 109], "配置 id、运行时下标、枚举码、位集使用不同类型；稀疏枚举不定义 `Count`。", ["PL-R-019", "PL-R-020"]],
      [["Reference/重构总计划.md", 110, 110], "禁止从十进制位、字符串长度或前缀推断关系。", ["PL-R-021", "PL-R-022", "PL-R-023"]],
      [["Reference/重构总计划.md", 111, 111], "禁止按内容 id（buff/物品/角色编号）写特例；对规则类枚举 `switch` 不写 `default`", ["PL-R-024", "PL-R-026"]],
      [["Reference/重构总计划.md", 112, 112], "位标志写成 `1u << n`，提供命名组合，每个成员带注释。", ["PL-R-027", "PL-R-029", "PL-R-030"]],
      [["Reference/重构总计划.md", 113, 113], "在边界校验输入；不静默回落。", ["PL-R-031", "PL-R-032"]],
      [["Reference/重构总计划.md", 114, 114], "查询函数无副作用。", ["PL-R-033"]],
      [["Reference/重构总计划.md", 115, 115], "每条规则只有一个入口（扣血、施加 buff、释放提交）；界面只读事实，不重算规则。", ["PL-R-034", "PL-R-035", "PL-R-036"]],
      [["Reference/重构总计划.md", 116, 116], "影响 sim 的输入/计时器全部进入快照和 hash。", ["PL-R-037", "PL-R-038"]],
      [["Reference/重构总计划.md", 117, 117], "指令字符串由转换器解析，sim 不解析字符串。", ["PL-R-039", "PL-R-040"]],
      [["Reference/重构总计划.md", 118, 118], "行为不变的重构与行为修复分开提交", ["PL-R-041"]],
      [["Reference/重构总计划.md", 119, 119], "注释解释语义与原因，不复述代码。", ["PL-R-044"]],
      [["Reference/重构总计划.md", 120, 120], "以上能机械检查的部分加入 `check_rules.ps1`。", ["PL-R-045"]]
    ],
    "explicit_unreviewed_ranges": [
      {
        "id": "PL-D-U001",
        "path": "README.md",
        "line_count": 529,
        "ranges": [[1, 190], [191, 223], [225, 324], [325, 331], [332, 508], [510, 511], [515, 528]],
        "exceptions": "Only exact quoted clauses above are reviewed. All remaining text, including residual text on overlapping lines, remains unresolved.",
        "anchors": [
          [[76, 76], "世界快照 `kWorldSnapshotVersion` 为 28"],
          [[212, 212], "每个业务消息内嵌 `MsgId` 枚举"],
          [[510, 510], "可反射的组件与配置结构体使用 `MG_REFLECT(...)`"],
          [[510, 510], "typedef Super → 公开方法 → 私有方法 → 私有成员 → 公开成员"],
          [[511, 511], "UI 代码用 `gameui` 命名空间"]
        ],
        "reason": "Residual sim/history/config, Town/AOI/party, sync, resources, presentation, coding and attribute clauses not atomically audited.",
        "retained": "Retain every residual clause."
      },
      {
        "id": "PL-D-U002",
        "path": "AxmolFighter-Server/README.md",
        "line_count": 120,
        "ranges": [[1, 120]],
        "exceptions": "Only exact duplicate clauses above are reviewed.",
        "anchors": [
          [[38, 38], "不存在多活 game 切换"],
          [[45, 47], "重连/重注册只保留 `active_battles` 和 `player_battles`"],
          [[78, 78], "当前 P0 有意不做运行时 schema 握手"],
          [[120, 120], "各自使用不同的 `instance_id` 与配置文件"]
        ],
        "reason": "Read in full, but residual routing/persistence/reconnect/deployment/readiness/config semantics not atomically verified. AGENTS evidence does not silently complete this separate document.",
        "retained": "Retain all residual text."
      },
      {
        "id": "PL-D-U003",
        "path": "AxmolFighter-Server/game/gateway/README.md",
        "line_count": 69,
        "ranges": [[1, 69]],
        "exceptions": "Only exact clauses above are reviewed.",
        "anchors": [
          [[12, 12], "客户端也不应假设这些传输可用"],
          [[38, 38], "跨机部署时应显式改为内网地址"],
          [[40, 40], "不参与客户端消息的 `msg_id` 路由"],
          [[41, 41], "默认 30 秒"]
        ],
        "reason": "TCP-only assumptions, cross-machine binding, internal/client route separation, timeout and all startup-validation clauses not atomically audited.",
        "retained": "Retain all residual text."
      },
      {
        "id": "PL-D-U004",
        "path": "Reference/重构总计划.md",
        "line_count": 139,
        "ranges": [[1, 106], [124, 139]],
        "anchors": [
          [[4, 4], "长期可维护、可读性高、像真人写的代码优先"],
          [[29, 29], "不使用裸空格 `' '`"],
          [[36, 36], "再找用户确认"],
          [[126, 126], "配置转换（`run_config_converter.ps1`）→ headless Release + Debug"]
        ],
        "reason": "Decisions, phase sequencing, history/approval applicability, individual stage gates and visual acceptance unresolved. Gate sequence is not equivalent to a generic tests-pass check.",
        "retained": "Retain all phase/gate/decision/history text."
      }
    ],
    "non_rule_context": [
      {
        "path": "AxmolFighter-Editor/README.md",
        "lines": [1, 1],
        "quote": "# AxmolFighter-Editor",
        "meaning": "Only heading; no additional architecture rules."
      },
      {
        "path": "Reference/重构总计划.md",
        "lines": [107, 108],
        "meaning": "Coding-constraint heading."
      },
      {
        "path": "Reference/重构总计划.md",
        "lines": [121, 123],
        "meaning": "Separator/blank lines."
      }
    ]
  },
  "findings": [
    {
      "id": "PL-F-001",
      "kind": "constant_conflict_at_inspection",
      "sources": [
        "AxmolFighter-Server/AGENTS.md:70",
        "AxmolFighter-Server/AGENTS.md:74",
        "README.md:76"
      ],
      "evidence": ["E-versions"],
      "finding": "Source29/23/setup3 versus current28/21/setup2 claims mixed with history.",
      "recommendation": "Reconcile current constants; label history; preserve all behavioral and review limitations.",
      "post_fixer_status": "Not reverified."
    },
    {
      "id": "PL-F-002",
      "kind": "archive_registry_conflict_at_inspection",
      "sources": ["AxmolFighter-Server/AGENTS.md:74"],
      "evidence": ["E-archive", "E-config-registry"],
      "finding": "Observed schema7073513250190217224,22133946 bytes,39 shared+12 derived differ from cited current4170948001678182558/38-shared claim.",
      "limits": "No fresh pack/verify or compiled schemaHash.",
      "recommendation": "Retain historical values only with explicit historical labels.",
      "post_fixer_status": "Not reverified."
    },
    {
      "id": "PL-F-003",
      "kind": "operational_constraint_enforcement_gap",
      "sources": ["AxmolFighter-Server/AGENTS.md:5"],
      "evidence": ["E-topology"],
      "finding": "One-game/one-town topology is operational; registry permits distinct instances and queue tests exercise multiple game instances.",
      "recommendation": "Retain topology restriction; do not claim complete runtime enforcement."
    },
    {
      "id": "PL-F-004",
      "kind": "ambiguous_loop_prohibition",
      "sources": ["AxmolFighter-Server/AGENTS.md:62", "README.md:327"],
      "evidence": ["E-while"],
      "finding": "Literal while ban conflicts with finite parser/bounded catch-up loops; README is narrower.",
      "recommendation": "Clarify scheduling intent before adding a lexical prohibition."
    },
    {
      "id": "PL-F-005",
      "kind": "incomplete_validation_documentation",
      "sources": ["AxmolFighter-Server/AGENTS.md:69", "README.md:409"],
      "evidence": ["E-loadout"],
      "finding": "Live Game handler also returns incomplete-coverage code7, beyond documented3-6.",
      "recommendation": "Describe all Game shape checks while retaining Battle semantic authority.",
      "post_fixer_status": "Not reverified."
    },
    {
      "id": "PL-F-006",
      "kind": "box_semantic_coverage_gap",
      "sources": ["AxmolFighter-Editor/AGENTS.md:17"],
      "evidence": ["E-editor-box"],
      "finding": "Separate models cross conversion; converter omits Editor events/version checks and requires positive duration.",
      "limits": "May include intentional draft/editor-only behavior; no end-to-end bug verdict.",
      "recommendation": "Retain synchronization rule and define supported fields/export validity/validation."
    },
    {
      "id": "PL-F-007",
      "kind": "checker_semantic_scope_limit",
      "sources": ["AGENTS.md:23-40", "AxmolFighter-Server/AGENTS.md:68"],
      "evidence": ["E-check-comments", "E-check-logs", "E-check-limits"],
      "finding": "Inspected checkers do not establish universal English outputs, purity, sole ownership, complete snapshots/hashes or registry adoption.",
      "recommendation": "Retain semantic rules and attribute lexical coverage narrowly."
    },
    {
      "id": "PL-F-008",
      "kind": "english_error_rule_violation_at_inspection",
      "sources": ["AGENTS.md:23"],
      "evidence": ["E-observed-errors"],
      "producer_lines": [
        "AxmolFighter-Server/game/game/src/player/progress.rs:258",
        "AxmolFighter-Server/game/game/src/player/progress.rs:304"
      ],
      "finding": "Database-error responses used Chinese internal-error text.",
      "recommendation": "Retain English-error rule; implementation correction outside this audit.",
      "post_fixer_status": "Not reverified."
    },
    {
      "id": "PL-F-009",
      "kind": "database_endpoint_mismatch_at_inspection",
      "sources": ["AxmolFighter-Server/AGENTS.md:10"],
      "evidence": ["E-db-config"],
      "finding": "Guide127.0.0.1:5432 differed from current game.toml10.0.0.164:15432.",
      "limits": "No connection attempted; current worktree address not asserted to be intended deployment default.",
      "recommendation": "Reference configuration authority or label the guide address as an example.",
      "post_fixer_status": "Not reverified."
    },
    {
      "id": "PL-F-010",
      "kind": "resolved_launcher_audit_gap",
      "sources": ["AxmolFighter-Editor/AGENTS.md:6"],
      "evidence": ["E-editor-launch"],
      "finding": "Windows CMake generates run.bat; absence before configure is expected.",
      "recommendation": "Retain launcher guidance with generation context."
    }
  ],
  "final_self_check": {
    "root_agents_nonblank_lines_accounted": true,
    "server_agents_nonblank_lines_accounted": true,
    "editor_agents_nonblank_lines_accounted": true,
    "mixed_server_paragraphs_70_through_74_explicitly_unresolved": true,
    "residual_party_paragraphs_explicitly_unresolved": true,
    "large_behavioral_paragraphs_reclassified_as_harmless_history": false,
    "segmentation_claimed_as_semantic_completion": false,
    "partial_check_claimed_as_full_semantic_expression": false,
    "assertions_claimed_as_executed_passes": false,
    "existing_changes_preserved": true,
    "heiyue_bulk_scan": false,
    "writes": false,
    "new_agents_or_experiments": false,
    "all_text_retained_absent_deletion_evidence": true
  }
}
```