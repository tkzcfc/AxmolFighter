# 全局规则→检查→命令映射

本表保留 Root、Server、Editor 的 225 条指南记录（200 条 rules + 25 条 unresolved），另列 8 个规范文档原子性质；35 个重复子句保留在[机器映射](global-rule-check-command-map.json)中，不另算独立收益证据。原九字段数组与完整数据保存在 [rules-global.json](rules-global.json)。与[领域映射](rule-check-command-map.md)合起来，七份 AGENTS 均有代表记录；未引述/未分类余文仍 unresolved，不声称全文完成。

表中 normalized_property 逐字取自 applicability_and_limits；它与精确引文及证据一起限定该原子性质。expressed_complete 不覆盖混合原文整句，也不是新执行成功。[定位回执](validation/global-reference-review.json)确认 233/233 引文和 238/238 位置及档案身份，只证明定位/身份；[父代理最终复核](validation/parent-global-review.md)已收口，已读源码群和限制另列于[全局报告](audit-global.md)，不能替剩余性质背书。默认未决余文与原始时间边界保留。

下列命令是原始 guidance。oracle 和本 lane 均未运行这些命令；只有 rules/structure 入口由父代理统一工程执行复用，原命令字符串没有另行逐条执行。Rust 测试、数据库集成、构建、格式化、生成入口都不从工程回执推断通过。

`rules` 原命令带 -RepoRoot；实际 param 在 check_rules.ps1:1–15 明确声明该参数，故保留合法原值，无需纠正 overlay。只另列根工作目录和父代理实际默认根入口的执行说明；原始 JSON 不改。

| check ID | 原命令 | cwd | 原始条件/限制 | 本轮实际执行边界 |
| --- | --- | --- | --- | --- |
| rules | `pwsh -NoProfile -File AxmolFighter-Client/TestsHeadless/check_rules.ps1 -RepoRoot .` | . | Server pass at lines472-477 invokes comment checks only. Does not establish universal English output, purity, sole ownership, complete snapshots/hashes or Editor registry adoption. | 仅该入口随父代理统一检查运行；原字符串未另行执行 |
| structure | `python3 scripts/check_structure.py --root .` | . | Lines2-6 explicitly exclude header semantic accuracy, rule ownership, purity and snapshot completeness. Checks four mugen macros, not Editor registries. | 仅该入口随父代理统一检查运行；原字符串未另行执行 |
| auth | `cargo test --manifest-path AxmolFighter-Server/game/Cargo.toml -p backend-framework internal_auth` | . | 无额外字段；仍受行级边界限制 | 未运行；不得推断通过 |
| gateway | `cargo test --manifest-path AxmolFighter-Server/game/Cargo.toml -p gateway` | . | Does not prove deployment topology or every OS failure. | 未运行；不得推断通过 |
| tcp | `cargo test --manifest-path AxmolFighter-Server/game/Cargo.toml -p base tcp_server::tests` | . | Inspected assertions cover normal shutdown and bind failure; no direct accept-failure injection assertion found. | 未运行；不得推断通过 |
| game_disconnect | `cargo test --manifest-path AxmolFighter-Server/game/Cargo.toml -p game gateway_disconnect_preserves_battles_and_accepts_late_result_once` | . | 无额外字段；仍受行级边界限制 | 未运行；不得推断通过 |
| town | `cargo test --manifest-path AxmolFighter-Server/game/Cargo.toml -p town` | . | 无额外字段；仍受行级边界限制 | 未运行；不得推断通过 |
| account | `cargo test --manifest-path AxmolFighter-Server/game/Cargo.toml -p game player::account::tests` | . | Helper tests do not exercise complete database login/registration. | 未运行；不得推断通过 |
| upgrade | `cargo test --manifest-path AxmolFighter-Server/game/Cargo.toml -p game skill_upgrade` | . | PostgreSQL integration test remains ignored. | 未运行；不得推断通过 |
| levels | `cargo test --manifest-path AxmolFighter-Server/game/Cargo.toml -p game confirmed_skill_levels_default_chain_to_one_and_preserve_other_professions` | . | 无额外字段；仍受行级边界限制 | 未运行；不得推断通过 |
| upgrade_pg | `cargo test --manifest-path AxmolFighter-Server/game/Cargo.toml -p game skill_upgrade_postgres -- --ignored` | . | AXMOL_TEST_DATABASE_URL identifies a test database with CREATE SCHEMA permission.；Creates an isolated schema. Not executed. | 未运行；不得推断通过 |
| battle | `AxmolFighter-Server/battle/bin/battle_tests` | . | Appropriately rebuilt binary and Client Content.；Room/config/queue test target does not compile BattleServer.cpp or BackendClient.cpp. | 未运行；不得推断通过 |
| battle_build | `cmake --build AxmolFighter-Server/battle/build --config Release --target battle_server battle_tests` | . | Build entry; not executed. | 未运行；不得推断通过 |
| client_build | `pwsh -NoProfile -File AxmolFighter-Client/build.ps1 -Config Release` | . | Build entry only; script internals belong to another lane. | 未运行；不得推断通过 |
| pack | `pwsh -NoProfile -File AxmolFighter-Tools/config_converter/run_config_converter.ps1` | . | Authoring/build command, not executed. Existence does not enforce repacking after edits. | 未运行；不得推断通过 |
| proto | `pwsh -NoProfile -File AxmolFighter-Tools/protoc/run_proto_gen.ps1` | . | Generation entry, not executed. No freshness gate established; game_town.proto excluded. | 未运行；不得推断通过 |
| editor_format | `clang-format --dry-run --Werror --style=file AxmolFighter-Editor/Source/app/EditorRuntime.cpp` | . | Named file's formatting only. | 未运行；不得推断通过 |
| editor_tests | `axmol build -p linux -xc -D_AX_TESTS=ON -DAX_WITH_VPX=OFF` | AxmolFighter-Editor | Build entry only. Linux graphics initialization, executable output path and Xvfb execution unverified. | 未运行；不得推断通过 |

| ID | 路径与原行区间 | 精确原引文 | normalized_property / 适用与限制原文 | 分类 / 原子覆盖 | check ID | evidence ID |
| --- | --- | --- | --- | --- | --- | --- |
| PL-R-001 | AGENTS.md:5 | In PowerShell, read it with `Get-Content -Encoding utf8`. | PowerShell reads only; other readers may decode UTF-8 directly. | mechanizable / none | 人工复核；无 executable check | 未引用 |
| PL-R-002 | AGENTS.md:5 | **Update README.md** when you change the directory layout, protocol constants, frame format, service_id, config pipeline or mugen architecture. | Requires understanding change/document correctness; touching a file is insufficient. | judgment / none | 人工复核；无 executable check | E-check-limits |
| PL-R-003 | AGENTS.md:15 | edited in the FairyGUI editor | UI authoring; no project validator inspected. | judgment / none | 人工复核；无 executable check | 未引用 |
| PL-R-004 | AGENTS.md:15 | no build | UI repository workflow, not consumers of exports. | mechanizable / none | 人工复核；无 executable check | 未引用 |
| PL-R-005 | AGENTS.md:17 | read-only | heiyue reference files; no heiyue source scanned. | judgment / none | 人工复核；无 executable check | 未引用 |
| PL-R-006 | AGENTS.md:22 | **Do not add compatibility layers or shims** | Intent/interface semantics required; not deletion authorization. | judgment / none | 人工复核；无 executable check | E-check-limits |
| PL-R-007 | AGENTS.md:23 | **Log and error strings must be in English.** | Log atom: selected MG_LOG lines only. | judgment / partial | rules | E-check-logs |
| PL-R-008 | AGENTS.md:23 | **Log and error strings must be in English.** | Error atom: contrary producers observed; no universal language gate. | judgment / none | 人工复核；无 executable check | E-check-logs, E-observed-errors |
| PL-R-009 | AGENTS.md:24 | never name the reference product (Chinese name, pinyin or English name) | Named Client/Server comments; recognized spellings/file scopes only. | mechanizable / partial | rules | E-check-comments |
| PL-R-010 | AGENTS.md:24 | never cite `E:\\...` paths | Checker recognizes broader drive-letter backslash paths, not every path spelling. | mechanizable / partial | rules | E-check-comments |
| PL-R-011 | AGENTS.md:24 | or planning-doc paths | Known patterns only. | mechanizable / partial | rules | E-check-comments |
| PL-R-012 | AGENTS.md:25 | Don't add defensive null checks. | Requires proven non-null contracts; nullable lookups need checks. | judgment / none | 人工复核；无 executable check | E-nullable |
| PL-R-014 | AGENTS.md:26 | C++ `class` non-public data members use the `m_` prefix | Access-aware AST rule possible; examples do not enforce names. | mechanizable / none | 人工复核；无 executable check | E-editor-registry |
| PL-R-015 | AGENTS.md:26 | `struct` fields use bare `camelCase` names without `m_` | Acronym/generated-code policy needed for a precise checker. | mechanizable / none | 人工复核；无 executable check | E-editor-box |
| PL-R-016 | AGENTS.md:26 | Restrict `struct` to public data aggregates | Public access detectable; aggregate purpose/lightweight helpers semantic. | judgment / none | 人工复核；无 executable check | E-check-limits |
| PL-R-017 | AGENTS.md:26 | types encapsulating private state, invariants, or resource lifecycles must be `class` | Ownership/invariant/lifecycle meaning requires review. | judgment / none | 人工复核；无 executable check | E-editor-registry |
| PL-R-018 | AGENTS.md:26 | Rust uses `snake_case` / `CamelCase`. | Rust lints cover naming categories; denying gate unestablished. | mechanizable / partial | 人工复核；无 executable check | E-rust |
| PL-R-019 | AGENTS.md:29 | Config ids, runtime indices, enum codes and bitsets use distinct types. | Sample types do not identify every semantic domain/conversion. | judgment / partial | 人工复核；无 executable check | E-types |
| PL-R-020 | AGENTS.md:29 | Sparse enums have no `Count` member. | Needs precise sparse-enum definition. | mechanizable / none | 人工复核；无 executable check | E-types |
| PL-R-021 | AGENTS.md:30 | Never infer relations from decimal digits | Legitimate formatting/index arithmetic differs from relationship inference. | judgment / none | 人工复核；无 executable check | E-check-limits |
| PL-R-022 | AGENTS.md:30 | string length | Relationship inference, not legitimate length validation. | judgment / none | 人工复核；无 executable check | E-check-limits |
| PL-R-023 | AGENTS.md:30 | or prefixes | Relationship inference, not parser/filesystem prefix handling. | judgment / none | 人工复核；无 executable check | E-check-limits |
| PL-R-024 | AGENTS.md:31 | No special cases keyed on content ids (buff/item/role numbers). | Selected names banned, not arbitrary numeric behavior; fixtures/annotations differ. | judgment / partial | rules | E-check-limits |
| PL-R-025 | AGENTS.md:31 | Put the rule in config fields instead. | Appropriate reusable configuration requires design judgment. | judgment / none | 人工复核；无 executable check | E-check-limits |
| PL-R-026 | AGENTS.md:31 | A `switch` over a rule-kind enum has no `default` | Rule-kind identification and enabled warning flags unverified. | mechanizable / none | 人工复核；无 executable check | E-battle-auth |
| PL-R-027 | AGENTS.md:32 | Bit flags are `1u << n` | Must distinguish flag enums from ordinary numeric enums. | mechanizable / none | 人工复核；无 executable check | E-types |
| PL-R-028 | AGENTS.md:32 | use `MG_ENUM_FLAGS` | Examples, no universal gate. | mechanizable / partial | 人工复核；无 executable check | E-types |
| PL-R-029 | AGENTS.md:32 | with named combinations | Meaningful combinations depend on domain use. | judgment / none | 人工复核；无 executable check | E-types |
| PL-R-030 | AGENTS.md:32 | a comment on every member | Presence check possible; explanatory quality semantic. | mechanizable / none | 人工复核；无 executable check | E-types |
| PL-R-031 | AGENTS.md:33 | Validate input at boundaries (converter, server, room setup). | Selected validators do not enumerate every input/invariant. | judgment / partial | battle | E-room, E-lua, E-auth-resolve |
| PL-R-032 | AGENTS.md:33 | Never silently fall back to a default. | Inspected schemas/loadouts reject; authored defaults differ. | judgment / partial | battle | E-schema, E-loadout |
| PL-R-033 | AGENTS.md:34 | Query functions have no side effects. | const/names do not exclude alias/global/RNG/cache effects. | judgment / none | 人工复核；无 executable check | E-check-limits |
| PL-R-034 | AGENTS.md:35 | Each rule has exactly one entry point (HP change, buff admission, cast commit). | Banned API names do not prove sole semantic ownership. | judgment / partial | rules | E-check-limits |
| PL-R-035 | AGENTS.md:35 | UI reads facts | Includes alone do not prove read-only behavior. | judgment / partial | rules | E-check-limits |
| PL-R-036 | AGENTS.md:35 | never recomputes rules | Duplicated calculations can use allowed views/config. | judgment / partial | rules | E-check-limits |
| PL-R-037 | AGENTS.md:36 | Every input or timer that affects the sim is in the snapshot | Requires future-state/data-flow review; rendering/transport clocks differ. | judgment / none | 人工复核；无 executable check | E-check-limits |
| PL-R-038 | AGENTS.md:36 | and the hash | Reflection/version lists do not prove complete hash traversal. | judgment / none | 人工复核；无 executable check | E-check-limits |
| PL-R-039 | AGENTS.md:37 | The config converter parses command/DSL strings. | Selected runtime parser spellings only; lowering audit belongs to another lane. | judgment / partial | rules | E-check-limits |
| PL-R-040 | AGENTS.md:37 | The sim never parses strings. | Current check targets selected rule APIs, not all parsing; DSL versus IO boundary matters. | judgment / partial | rules | E-check-limits |
| PL-R-041 | AGENTS.md:38 | Behavior-preserving refactors and behavior fixes go in separate commits. | Requires behavior/commit review, not labels. | judgment / none | 人工复核；无 executable check | 未引用 |
| PL-R-042 | AGENTS.md:38 | Behavior-preserving ones must give byte-identical scenario summaries. | Byte comparison possible; correct rebuilt binary/scenarios/baseline essential. | mechanizable / none | 人工复核；无 executable check | 未引用 |
| PL-R-043 | AGENTS.md:38 | Behavior fixes explain each summary diff. | Enumerated diffs alone do not justify behavior. | judgment / none | 人工复核；无 executable check | 未引用 |
| PL-R-044 | AGENTS.md:39 | Comments explain meaning and reasons, not what the code does. | Comment quality not inferred from presence; also reflects line24's final sentence. | judgment / none | 人工复核；无 executable check | E-check-limits |
| PL-R-045 | AGENTS.md:40 | Enforce the parts that can be checked mechanically in `AxmolFighter-Client/TestsHeadless/check_rules.ps1`. | Feasible check selection/correspondence needs review. | judgment / partial | rules | E-check-limits, E-check-comments |
| PL-R-046 | AGENTS.md:45 | Before porting, read the `Reference/heiyue-*.md` docs first | Before porting; this audit did not port behavior. | judgment / none | 人工复核；无 executable check | 未引用 |
| PL-R-047 | AGENTS.md:45 | then only the specific `.lua` files they cite (`path:line`) | Requires citation-to-source provenance. | judgment / none | 人工复核；无 executable check | 未引用 |
| PL-R-048 | AGENTS.md:45 | **Don't bulk-scan `heiyue/src`.** | Tool scope auditable; no repository gate found. | mechanizable / none | 人工复核；无 executable check | 未引用 |
| PL-R-049 | AGENTS.md:45 | Lua sources are UTF-8. | Encoding contract; no reference Lua read. | mechanizable / none | 人工复核；无 executable check | 未引用 |
| PL-R-050 | AGENTS.md:46 | Only systems that are actually loaded are authoritative: `SkillPool`, `SkillBase`, `AttackRole`, AEBT for roles and behaviac for AI. | Bootstrap/load paths unreviewed; file existence insufficient. | judgment / none | 人工复核；无 executable check | 未引用 |
| PL-R-051 | AGENTS.md:49 | edit `AxmolFighter-Config/table/*.lua` | Imported/project-owned source rules have lower-level constraints outside lane. | judgment / partial | pack | E-pipelines |
| PL-R-052 | AGENTS.md:49 | run `AxmolFighter-Tools/config_converter/run_config_converter.ps1` | Existence does not enforce invocation. | mechanizable / none | pack | E-pipelines |
| PL-R-053 | AGENTS.md:49 | the output is `Client/Content/mugen/config/config.bin` | Client abbreviates AxmolFighter-Client. | mechanizable / partial | pack | E-pipelines, E-schema |
| PL-R-054 | AGENTS.md:50 | edit `Server/game/protocol/pb/*.proto` | Server abbreviates AxmolFighter-Server; generated files are consumers. | mechanizable / partial | proto | E-pipelines |
| PL-R-055 | AGENTS.md:50 | then run `Tools/protoc/run_proto_gen.ps1` | No freshness gate; exclusions explicit. | mechanizable / none | proto | E-pipelines |
| PL-R-056 | AGENTS.md:50 | It generates code into `Client/Source/net/` | C++ output directory, not all-language/all-proto coverage. | mechanizable / partial | proto | E-pipelines |
| PL-R-057 | AGENTS.md:50 | and `Server/battle/src/protocol/` | Internal C++ output; game_town excluded. | mechanizable / partial | proto | E-pipelines |
| PL-R-058 | AGENTS.md:51 | rebuild the client | Dependency expression is not proof workflow ran. | judgment / none | client_build | E-shared-build |
| PL-R-059 | AGENTS.md:51 | **and** the battle server | One consumer's build does not establish the other's. | judgment / none | battle_build | E-shared-build |
| PL-R-060 | AGENTS.md:51 | then run `AxmolFighter-Server/battle/bin/battle_tests` | Entry exists; no run or gate established. | mechanizable / none | battle | E-shared-build |
| PL-R-061 | AGENTS.md:65–66 | Do not edit these clones. | Dependency clones; no files changed. | judgment / none | 人工复核；无 executable check | 未引用 |
| PL-R-062 | AGENTS.md:68 | the official baseline for the local reference runtime audit | Baseline provenance; clone revision/content not independently verified. | judgment / none | 人工复核；无 executable check | 未引用 |
| PL-R-U001 | AGENTS.md:19 | It needs `AX_ROOT` and the `axmol` CLI from `tkzcfc/axmol@release_custom` | Entire external-engine prerequisite/setup instruction unverified. | unresolved / none | 人工复核；无 executable check | E-editor-build |
| PL-R-U002 | AGENTS.md:25 | Results after ensureXxx are never null | Universal ensureXxx postcondition unproved. | unresolved / none | 人工复核；无 executable check | E-nullable |
| PL-S-001 | AxmolFighter-Server/AGENTS.md:3 | Clients connect only to the gateway. | All client/deployment paths unreviewed. | judgment / partial | gateway | E-routing, E-frames |
| PL-S-002 | AxmolFighter-Server/AGENTS.md:5 | exactly **1 gateway + 1 game + 1 town + N battle processes** | Scripts instantiate; registry permits distinct instances. | judgment / partial | 人工复核；无 executable check | E-topology |
| PL-S-003 | AxmolFighter-Server/AGENTS.md:5 | Do not load-balance across game or town instances. | Deployment policy not enforced by registry. | judgment / none | 人工复核；无 executable check | E-topology |
| PL-S-004 | AxmolFighter-Server/AGENTS.md:9 | Clients on `0.0.0.0:17000` | Checked-in default, configurable. | mechanizable / partial | gateway | E-routing |
| PL-S-005 | AxmolFighter-Server/AGENTS.md:9 | internal services on `127.0.0.1:17100` by default | Checked-in default; explicit deployments can differ. | mechanizable / partial | gateway | E-routing |
| PL-S-006 | AxmolFighter-Server/AGENTS.md:9 | `ServerRegReq.auth_token` must match `gateway.auth_token` | Current registration authorization branch. | expressed_complete / complete（仅窄性质） | gateway | E-auth-register |
| PL-S-007 | AxmolFighter-Server/AGENTS.md:9 | constant-time compare | ct_eq use, not full timing/security audit. | expressed_complete / complete（仅窄性质） | gateway | E-auth-register |
| PL-S-008 | AxmolFighter-Server/AGENTS.md:9 | mismatch disconnects | Failure/Close enqueueing, not successful network delivery. | expressed_complete / complete（仅窄性质） | gateway | E-auth-register |
| PL-S-009 | AxmolFighter-Server/AGENTS.md:9 | Game/town/battle send the same secret from their configs. | Propagation exists; deployment values require review. | judgment / partial | auth | E-auth-register, E-auth-resolve |
| PL-S-010 | AxmolFighter-Server/AGENTS.md:9 | A listener bind or accept failure is fatal | Actual propagation traced; no accept-failure injection assertion. | expressed_complete / complete（仅窄性质） | tcp, gateway | E-listeners |
| PL-S-011 | AxmolFighter-Server/AGENTS.md:9 | normal signal shutdown is successful | Clean signal/cleanup; concurrent faults remain errors. | expressed_complete / complete（仅窄性质） | tcp, gateway | E-listeners |
| PL-S-012 | AxmolFighter-Server/AGENTS.md:10 | development only | Credential deployment policy, not a validator. | judgment / none | 人工复核；无 executable check | E-db-config |
| PL-S-013 | AxmolFighter-Server/AGENTS.md:10 | \| game \| Rust \| 0 \| | Current constants; no parity gate. | expressed_complete / complete（仅窄性质） | 人工复核；无 executable check | E-routing |
| PL-S-014 | AxmolFighter-Server/AGENTS.md:11 | \| battle \| C++20 \| 1 \| | Service-ID atom. | expressed_complete / complete（仅窄性质） | 人工复核；无 executable check | E-routing |
| PL-S-015 | AxmolFighter-Server/AGENTS.md:12 | \| town \| Rust \| 2 \| | Current constants. | expressed_complete / complete（仅窄性质） | 人工复核；无 executable check | E-routing |
| PL-S-016 | AxmolFighter-Server/AGENTS.md:11 | C++20 | CMake language requirement, not compiler-version proof. | expressed_complete / complete（仅窄性质） | battle_build | E-shared-build |
| PL-S-017 | AxmolFighter-Server/AGENTS.md:11 | with `RUNTIME_IN_AXMOL=0` | Target definition/render exclusion; not total dependency audit. | expressed_complete / complete（仅窄性质） | battle_build | E-shared-build |
| PL-S-018 | AxmolFighter-Server/AGENTS.md:12 | At startup town loads `town.lua` for valid town map ids | Startup load/ID validation, not every later use. | expressed_complete / complete（仅窄性质） | town | E-lua, E-town-reconnect |
| PL-S-019 | AxmolFighter-Server/AGENTS.md:12 | relative table paths resolve from the config file's directory | TownConfig transformation. | expressed_complete / complete（仅窄性质） | town | E-lua |
| PL-S-020 | AxmolFighter-Server/AGENTS.md:14 | start the gateway first | Launch ordering/fixed delays do not prove readiness. | judgment / partial | 人工复核；无 executable check | E-scripts |
| PL-S-021 | AxmolFighter-Server/AGENTS.md:16 | **These don't include battle.** | Normal membership excludes battle; PID corruption/identity races separate. | mechanizable / partial | 人工复核；无 executable check | E-scripts |
| PL-S-022 | AxmolFighter-Server/AGENTS.md:17 | builds once | Initialization outside watch loop; not executed. | expressed_complete / complete（仅窄性质） | 人工复核；无 executable check | E-scripts |
| PL-S-023 | AxmolFighter-Server/AGENTS.md:17 | restarts only nonzero battle exits | Current watch-loop decision. | expressed_complete / complete（仅窄性质） | 人工复核；无 executable check | E-battle-lifecycle |
| PL-S-024 | AxmolFighter-Server/AGENTS.md:25 | `AXMOL_INTERNAL_AUTH_TOKEN` overrides the TOML internal token for gateway/game/town/battle when nonempty. | Inspected helpers/call sites. | expressed_complete / complete（仅窄性质） | auth, battle | E-auth-resolve |
| PL-S-025 | AxmolFighter-Server/AGENTS.md:25 | An explicitly empty environment value | Empty-env rejection; strength/rotation excluded. | expressed_complete / complete（仅窄性质） | auth, battle | E-auth-resolve |
| PL-S-026 | AxmolFighter-Server/AGENTS.md:25 | or an effective empty token is a startup error | Named loaders propagate failure. | expressed_complete / complete（仅窄性质） | auth, battle | E-auth-resolve |
| PL-S-027 | AxmolFighter-Server/AGENTS.md:25 | local-development-only | No deployment enforcement established. | judgment / none | 人工复核；无 executable check | E-routing |
| PL-S-028 | AxmolFighter-Server/AGENTS.md:25 | has no Rust/C++ code default | Inspected defaults empty; not exhaustive data-flow proof. | mechanizable / partial | auth, battle | E-auth-resolve |
| PL-S-029 | AxmolFighter-Server/AGENTS.md:26 | Game and town read their required Lua source tables directly through mlua at startup. | Loaders/startup traced; every schema requirement not audited. | mechanizable / partial | town | E-lua |
| PL-S-030 | AxmolFighter-Server/AGENTS.md:26 | Client and battle instead read packed `config.bin` | Shared loader/build identified; entire consumer startup chains unreviewed. | judgment / partial | battle | E-schema, E-shared-build |
| PL-S-031 | AxmolFighter-Server/AGENTS.md:26 | validate its schema hash | Config::loadBytes rejection, not all caller correctness. | expressed_complete / complete（仅窄性质） | 人工复核；无 executable check | E-schema |
| PL-S-032 | AxmolFighter-Server/AGENTS.md:26 | restart game/town to reload Lua | No source-edit-to-restart gate. | judgment / none | 人工复核；无 executable check | E-lua |
| PL-S-033 | AxmolFighter-Server/AGENTS.md:26 | There is intentionally no runtime schema handshake at this stage. | Architecture boundary; absence not exhaustively proved. | judgment / none | 人工复核；无 executable check | E-lua, E-schema |
| PL-S-034 | AxmolFighter-Server/AGENTS.md:28 | salted Argon2 hashes | Current hash-to-registration-SQL path; external modifications excluded. | expressed_complete / complete（仅窄性质） | account | E-account |
| PL-S-035 | AxmolFighter-Server/AGENTS.md:28 | `accounts.password_hash VARCHAR(255) NOT NULL` | Migration preserves original NOT NULL; applied database unqueried. | expressed_complete / complete（仅窄性质） | 人工复核；无 executable check | E-account |
| PL-S-036 | AxmolFighter-Server/AGENTS.md:28 | deletes existing plaintext rows | Explicit migration, not authorization to run against arbitrary data. | expressed_complete / complete（仅窄性质） | 人工复核；无 executable check | E-account |
| PL-S-037 | AxmolFighter-Server/AGENTS.md:28 | apply this on the next game-service start | Startup migration invocation; database execution untested. | expressed_complete / complete（仅窄性质） | 人工复核；无 executable check | E-account |
| PL-S-038 | AxmolFighter-Server/AGENTS.md:30 | Each upgrade locks the owned character row | Owned SELECT FOR UPDATE. | expressed_complete / complete（仅窄性质） | upgrade_pg | E-upgrade |
| PL-S-039 | AxmolFighter-Server/AGENTS.md:30 | compares `expected_level` | Current predicate. | expressed_complete / complete（仅窄性质） | upgrade | E-upgrade |
| PL-S-040 | AxmolFighter-Server/AGENTS.md:30 | persists exactly +1 | Validated +1 persisted before commit; no run claimed. | expressed_complete / complete（仅窄性质） | upgrade_pg | E-upgrade |
| PL-S-041 | AxmolFighter-Server/AGENTS.md:30 | `upgradeLevelLimit` is the clickable cap | Server predicate only; client click behavior unreviewed. | expressed_complete / complete（仅窄性质） | upgrade | E-upgrade |
| PL-S-042 | AxmolFighter-Server/AGENTS.md:30 | `unlockRoleLevel + currentLevel * upgradeLevelStep` | Signed calculation widened to i64. | expressed_complete / complete（仅窄性质） | upgrade | E-upgrade |
| PL-S-043 | AxmolFighter-Server/AGENTS.md:30 | preserving signed config values | No negative sentinel reinterpretation in predicate. | expressed_complete / complete（仅窄性质） | upgrade | E-upgrade |
| PL-S-044 | AxmolFighter-Server/AGENTS.md:30 | against an isolated schema | Unique schema created; all failure-cleanup behavior not established. | mechanizable / partial | upgrade_pg | E-upgrade-schema |
| PL-S-PROG-01 | AxmolFighter-Server/AGENTS.md:30 | Skill progression is server-authoritative | Server validates/computes final level; client consumers separate. | expressed_complete / complete（仅窄性质） | upgrade | E-upgrade, E-skill-wire |
| PL-S-PROG-02 | AxmolFighter-Server/AGENTS.md:30 | and free | No charge in inspected path; no whole-economy/trigger proof. | mechanizable / partial | upgrade_pg | E-upgrade-cost |
| PL-S-PROG-03 | AxmolFighter-Server/AGENTS.md:30 | adds `character_skill_levels(character_id, leaf_id, level)` | Migration declaration only. | expressed_complete / complete（仅窄性质） | upgrade_pg | E-upgrade-schema |
| PL-S-PROG-04 | AxmolFighter-Server/AGENTS.md:30 | a cascading character FK | Explicit FK and ignored cascade assertion. | expressed_complete / complete（仅窄性质） | upgrade_pg | E-upgrade-schema |
| PL-S-PROG-05 | AxmolFighter-Server/AGENTS.md:30 | composite primary key | Key(character_id,leaf_id). | expressed_complete / complete（仅窄性质） | upgrade_pg | E-upgrade-schema |
| PL-S-PROG-06 | AxmolFighter-Server/AGENTS.md:30 | `level >= 1` | Schema CHECK/assertion. | expressed_complete / complete（仅窄性质） | upgrade_pg | E-upgrade-schema |
| PL-S-PROG-07 | AxmolFighter-Server/AGENTS.md:30 | Missing rows mean learned Lv1 only for leaves in the current profession's ancestor-chain skill trees | Valid loaded tables/saved rows; chain/merge inspected. | expressed_complete / complete（仅窄性质） | levels | E-upgrade-defaults |
| PL-S-PROG-08 | AxmolFighter-Server/AGENTS.md:30 | saved levels from other professions are retained | Merge retains saved rows; upgrade eligibility separate. | expressed_complete / complete（仅窄性质） | levels | E-upgrade-defaults |
| PL-S-PROG-09 | AxmolFighter-Server/AGENTS.md:30 | also used by profession changes | Same owned-row lock; mixed-operation database race test not found. | expressed_complete / complete（仅窄性质） | upgrade_pg | E-upgrade-locks |
| PL-S-PROG-10 | AxmolFighter-Server/AGENTS.md:30 | Do not use `overflowLevelLimit` | Excluded by current DTO/loader/predicate; future additions not gated. | mechanizable / partial | upgrade | E-upgrade-cost |
| PL-S-PROG-11 | AxmolFighter-Server/AGENTS.md:30 | charge `upgradeConsumeFactor` | No current charge or field load. | mechanizable / partial | upgrade_pg | E-upgrade-cost |
| PL-S-PROG-12 | AxmolFighter-Server/AGENTS.md:30 | or alter battle damage | Change-scope restriction; whole-sim effects not audited. | judgment / none | 人工复核；无 executable check | E-upgrade-cost |
| PL-S-PROG-13 | AxmolFighter-Server/AGENTS.md:30 | Selection and progression share the session transition guard | Same guard mechanism; account-rebinding races separate. | expressed_complete / complete（仅窄性质） | upgrade | E-upgrade-locks |
| PL-S-PROG-14 | AxmolFighter-Server/AGENTS.md:30 | cache confirmations must match the live account session, character and profession | Checks exist; separate locks/sequential tests leave concurrent atomicity unresolved. | judgment / partial | upgrade | E-upgrade-cache |
| PL-S-PROG-15 | AxmolFighter-Server/AGENTS.md:30 | Run the PostgreSQL integration test | Entry exists; no execution or workflow gate established. | mechanizable / none | upgrade_pg | E-upgrade-schema |
| PL-S-045 | AxmolFighter-Server/AGENTS.md:33 | Game reconnects to its gateway | Implementation exists; state test is not real TCP reconnect. | mechanizable / partial | game_disconnect | E-game-disconnect |
| PL-S-046 | AxmolFighter-Server/AGENTS.md:33 | clears account/session routes, battle/town session indices, pending duels, selected characters and scene transition locks | Named current fields, not all future state. | expressed_complete / complete（仅窄性质） | game_disconnect | E-game-disconnect |
| PL-S-047 | AxmolFighter-Server/AGENTS.md:33 | preserves `active_battles` and `player_battles` | Gateway loss only, not process loss/shutdown. | expressed_complete / complete（仅窄性质） | game_disconnect | E-game-disconnect |
| PL-S-048 | AxmolFighter-Server/AGENTS.md:33 | Accepted results remove the `battle_id` record for deduplication, including when no player session is live. | Claim and offline-result assertion; party restoration separate. | expressed_complete / complete（仅窄性质） | game_disconnect | E-game-disconnect, E-party-claim |
| PL-S-049 | AxmolFighter-Server/AGENTS.md:34 | Battle exits with code 1 on its own gateway disconnect/failure | Stop-to-main path; no fault injection. | expressed_complete / complete（仅窄性质） | 人工复核；无 executable check | E-battle-lifecycle |
| PL-S-050 | AxmolFighter-Server/AGENTS.md:34 | A game instance going offline leaves rooms running. | Current handler only updates queue membership. | expressed_complete / complete（仅窄性质） | 人工复核；无 executable check | E-battle-lifecycle |
| PL-S-051 | AxmolFighter-Server/AGENTS.md:35 | Town clears all transient scene/player/AOI/session/enter state on gateway disconnect | Known maps clear; future-state completeness not proved. | mechanizable / partial | town | E-town-reconnect |
| PL-S-TOWN-01 | AxmolFighter-Server/AGENTS.md:35 | It does not restore players or old session IDs | Current cleared maps not repopulated on reconnect; scene counter separate. | expressed_complete / complete（仅窄性质） | town | E-town-reconnect |
| PL-S-TOWN-02 | AxmolFighter-Server/AGENTS.md:35 | players re-enter through game | Concrete Game source required; gateway forwarding authorization separate. | expressed_complete / complete（仅窄性质） | town | E-town-reconnect |
| PL-S-TOWN-03 | AxmolFighter-Server/AGENTS.md:35 | Intentional shutdown still exits normally. | Ordinary clean signal path, not startup/forced-termination cases. | expressed_complete / complete（仅窄性质） | town | E-town-reconnect |
| PL-S-TOWN-04 | AxmolFighter-Server/AGENTS.md:36 | Town records the source game instance on each successful enter (including re-entry). | Insertion/re-entry assignment and assertions. | expressed_complete / complete（仅窄性质） | town | E-town-removal |
| PL-S-052 | AxmolFighter-Server/AGENTS.md:36 | removes only its players through normal scene removal | Source filter/remove_player path. | expressed_complete / complete（仅窄性质） | town | E-town-removal |
| PL-S-TOWN-05 | AxmolFighter-Server/AGENTS.md:36 | broadcasts leave to AOI neighbors | Push generation/send invocation for maintained neighbors; graph correctness/delivery separate. | expressed_complete / complete（仅窄性质） | town | E-town-removal |
| PL-S-TOWN-06 | AxmolFighter-Server/AGENTS.md:36 | reclaims empty scenes | Scene/key removal and assertions. | expressed_complete / complete（仅窄性质） | town | E-town-removal |
| PL-S-053 | AxmolFighter-Server/AGENTS.md:43 | \| 1–19999 \| game \| | Checked-in routing; all-message range/uniqueness gate absent. | mechanizable / partial | gateway | E-routing |
| PL-S-054 | AxmolFighter-Server/AGENTS.md:44 | \| 20000–29999 \| battle \| | Same global-check limitation. | mechanizable / partial | gateway | E-routing |
| PL-S-055 | AxmolFighter-Server/AGENTS.md:45 | \| 30000–39999 \| town \| | Same global-check limitation. | mechanizable / partial | gateway | E-routing |
| PL-S-056 | AxmolFighter-Server/AGENTS.md:46 | \| 60000–60999 \| internal game↔battle \| | Current declarations sampled; no complete internal-range gate. | mechanizable / partial | 人工复核；无 executable check | E-internal-ids |
| PL-S-057 | AxmolFighter-Server/AGENTS.md:47 | \| 61000–61999 \| internal game↔town \| | All declarations/routing not audited. | mechanizable / partial | 人工复核；无 executable check | E-pipelines |
| PL-S-058 | AxmolFighter-Server/AGENTS.md:49 | Client frame, 11 bytes: `len:u32 cmd:u8 msg_id:u16 serial:i32`. | Rust codec layout; no cross-language test. | expressed_complete / complete（仅窄性质） | 人工复核；无 executable check | E-frames |
| PL-S-059 | AxmolFighter-Server/AGENTS.md:49 | Backend frames add `session_id:u32`, making 15 bytes. | Rust codec and C++ constants. | expressed_complete / complete（仅窄性质） | 人工复核；无 executable check | E-frames |
| PL-S-060 | AxmolFighter-Server/AGENTS.md:50 | 0 means push, `-id` a request, `+id` a response. | Response conversion checked; all sender semantics not enforced by integer codecs. | mechanizable / partial | gateway | E-frames |
| PL-S-061 | AxmolFighter-Server/AGENTS.md:51 | `BattleCreateReq/Resp` 60000/60001 | Source declarations, not generated freshness. | expressed_complete / complete（仅窄性质） | 人工复核；无 executable check | E-internal-ids |
| PL-S-062 | AxmolFighter-Server/AGENTS.md:51 | `BattleResultReq` 60002 | Source declaration. | expressed_complete / complete（仅窄性质） | 人工复核；无 executable check | E-internal-ids |
| PL-S-063 | AxmolFighter-Server/AGENTS.md:51 | `BattleRejoinReq/Resp` 60003/60004 | Source declarations. | expressed_complete / complete（仅窄性质） | 人工复核；无 executable check | E-internal-ids |
| PL-S-064 | AxmolFighter-Server/AGENTS.md:51 | `BattleCancelReq/Resp` 60005/60006 | Source declarations. | expressed_complete / complete（仅窄性质） | 人工复核；无 executable check | E-internal-ids |
| PL-S-SKILL-WIRE-01 | AxmolFighter-Server/AGENTS.md:52 | `SkillUpgradeReq/Resp` 1510/1511 | Source ID mapping only. | expressed_complete / complete（仅窄性质） | proto | E-skill-wire |
| PL-S-SKILL-WIRE-02 | AxmolFighter-Server/AGENTS.md:52 | `leaf_id=1` | Request int32 field1. | expressed_complete / complete（仅窄性质） | proto | E-skill-wire |
| PL-S-SKILL-WIRE-03 | AxmolFighter-Server/AGENTS.md:52 | `profession_id=2` | Request int32 field2. | expressed_complete / complete（仅窄性质） | proto | E-skill-wire |
| PL-S-SKILL-WIRE-04 | AxmolFighter-Server/AGENTS.md:52 | `expected_level=3` | Request int32 field3; no chosen final-level field. | expressed_complete / complete（仅窄性质） | proto | E-skill-wire |
| PL-S-SKILL-WIRE-05 | AxmolFighter-Server/AGENTS.md:52 | `code=1` | Response source field1. | expressed_complete / complete（仅窄性质） | proto | E-skill-wire |
| PL-S-SKILL-WIRE-06 | AxmolFighter-Server/AGENTS.md:52 | `message=2` | Response source field2. | expressed_complete / complete（仅窄性质） | proto | E-skill-wire |
| PL-S-SKILL-WIRE-07 | AxmolFighter-Server/AGENTS.md:52 | `leaf_id=3` | Response source field3. | expressed_complete / complete（仅窄性质） | proto | E-skill-wire |
| PL-S-SKILL-WIRE-08 | AxmolFighter-Server/AGENTS.md:52 | `level=4` | Server-derived when known; early errors can use0 per proto. | expressed_complete / complete（仅窄性质） | upgrade | E-skill-wire, E-skill-errors |
| PL-S-SKILL-WIRE-09 | AxmolFighter-Server/AGENTS.md:52 | `profession_id=5` | Loaded identity when available; early failures can use0. | expressed_complete / complete（仅窄性质） | upgrade | E-skill-wire, E-skill-errors |
| PL-S-SKILL-WIRE-10 | AxmolFighter-Server/AGENTS.md:52 | `character_id:int64=6` | Source int64 field6. | expressed_complete / complete（仅窄性质） | proto | E-skill-wire |
| PL-S-SKILL-WIRE-11 | AxmolFighter-Server/AGENTS.md:52 | `CharacterInfo.skill_levels=17` | Repeated source field17. | expressed_complete / complete（仅窄性质） | proto | E-skill-wire |
| PL-S-SKILL-WIRE-12 | AxmolFighter-Server/AGENTS.md:52 | `SkillLevelInfo{leaf_id=1, level=2}` | Finite pure-value schema mapping. | expressed_complete / complete（仅窄性质） | proto | E-skill-wire |
| PL-S-SKILL-WIRE-13 | AxmolFighter-Server/AGENTS.md:52 | on creation/list/selection | Server paths traced; client/generated freshness unreviewed. | mechanizable / partial | upgrade_pg | E-skill-restore |
| PL-S-SKILL-WIRE-14 | AxmolFighter-Server/AGENTS.md:52 | it includes current-chain Lv1 defaults plus all saved levels | Valid tables/rows/current merge paths. | expressed_complete / complete（仅窄性质） | levels | E-upgrade-defaults, E-skill-restore |
| PL-S-SKILL-WIRE-15 | AxmolFighter-Server/AGENTS.md:52 | Codes: 0 success, 2 missing/unowned character, 3 unknown leaf, 4 outside current chain, 5 cap, 6 role-level gate, 7 stale expected level, 8 profession mismatch, 401 invalid login/session, 405 battle, 409 transition, -1 internal error. | One finite code mapping; assertions inspected, not executed. | expressed_complete / complete（仅窄性质） | upgrade, upgrade_pg | E-skill-errors |
| PL-S-SKILL-WIRE-16 | AxmolFighter-Server/AGENTS.md:52 | Messages are English. | Finite upgrade producers inspected; no language gate or other-endpoint claim. | judgment / partial | upgrade | E-skill-errors |
| PL-S-065 | AxmolFighter-Server/AGENTS.md:58 | validates and claims the battle before any await | Synchronous handler prefix only. | expressed_complete / complete（仅窄性质） | game_disconnect | E-party-claim |
| PL-S-066 | AxmolFighter-Server/AGENTS.md:58 | one Arc-owned recovery task per battle | Scheduling dedupe/Arc capture; lifecycle/handoff/races unresolved. | mechanizable / partial | 人工复核；无 executable check | E-party-claim |
| PL-S-067 | AxmolFighter-Server/AGENTS.md:59 | After editing `.proto` files, run `AxmolFighter-Tools/protoc/run_proto_gen.ps1` | Same workflow as root; exclusions remain. | mechanizable / none | proto | E-pipelines |
| PL-S-068 | AxmolFighter-Server/AGENTS.md:62 | It runs on a single yasio thread. | Current construction; all future/library threading not gated. | mechanizable / partial | battle_build | E-yasio |
| PL-S-069 | AxmolFighter-Server/AGENTS.md:62 | No coroutines | Battle C++; Rust async/vendor/generated scopes differ. | mechanizable / none | 人工复核；无 executable check | E-check-comments, E-yasio |
| PL-S-070 | AxmolFighter-Server/AGENTS.md:62 | or concurrencpp | No dependency/symbol gate found. | mechanizable / none | 人工复核；无 executable check | E-check-comments |
| PL-S-071 | AxmolFighter-Server/AGENTS.md:62 | sleep loops | C++ scheduling, not watchdog restart delay. | mechanizable / none | 人工复核；无 executable check | E-yasio |
| PL-S-072 | AxmolFighter-Server/AGENTS.md:62 | use yasio timers | Current tick, not universal future scheduler enforcement. | mechanizable / partial | battle_build | E-yasio |
| PL-S-073 | AxmolFighter-Server/AGENTS.md:64 | Do not add reconnect logic. | Current restart behavior exists; future changes not gated. | judgment / partial | 人工复核；无 executable check | E-battle-lifecycle |
| PL-S-074 | AxmolFighter-Server/AGENTS.md:65 | FIFO capped at 1024 | Isolated queue, not durable delivery. | expressed_complete / complete（仅窄性质） | battle | E-queue |
| PL-S-075 | AxmolFighter-Server/AGENTS.md:65 | overflow logs and drops the oldest result | Current log/pop branch/assertion. | expressed_complete / complete（仅窄性质） | battle | E-queue |
| PL-S-076 | AxmolFighter-Server/AGENTS.md:65 | Game online flushes the queue | Current callbacks plus queue behavior. | expressed_complete / complete（仅窄性质） | battle | E-queue, E-service-snapshot |
| PL-S-077 | AxmolFighter-Server/AGENTS.md:65 | a failed send retains the head for the next online event or result send | Boolean Sender contract; local success has no ACK guarantee. | expressed_complete / complete（仅窄性质） | battle | E-queue |
| PL-S-078 | AxmolFighter-Server/AGENTS.md:66 | are the room-creation validation boundary | Named validators exist; sole ownership/all invariants unproved. | judgment / partial | battle | E-room |
| PL-S-079 | AxmolFighter-Server/AGENTS.md:67 | `BattleCreateReq`, `BattleRejoinReq` and `BattleCancelReq` are accepted only from game | Each current handler guards source; transport handlers outside room tests. | expressed_complete / complete（仅窄性质） | 人工复核；无 executable check | E-battle-auth |
| PL-S-080 | AxmolFighter-Server/AGENTS.md:67 | Cancel additionally requires a `WaitingReady` room | Current manager gate. | expressed_complete / complete（仅窄性质） | battle | E-battle-auth |
| PL-S-081 | AxmolFighter-Server/AGENTS.md:67 | removes the room and its session routes without a `BattleResultReq` | Manager erasure and sampled no-result assertion. | expressed_complete / complete（仅窄性质） | battle | E-battle-auth |
| PL-S-082 | AxmolFighter-Server/AGENTS.md:67 | Create uses `BattleCreateResp.code` 8 for a non-game source; rejoin uses code 4. | Finite source-rejection mapping. | expressed_complete / complete（仅窄性质） | 人工复核；无 executable check | E-battle-auth |
| PL-S-083 | AxmolFighter-Server/AGENTS.md:68 | Logs go through spdlog to `logs/battle_server.log` | Default sinks, not exclusion of all alternate output. | mechanizable / partial | 人工复核；无 executable check | E-logger |
| PL-S-084 | AxmolFighter-Server/AGENTS.md:68 | in English | Server checker only checks comments. | judgment / none | 人工复核；无 executable check | E-logger, E-check-logs |
| PL-S-085 | AxmolFighter-Server/AGENTS.md:69 | expands `BattlePlayerSpec.hotbar` into `PlayerSetup.hotbarLeafIds` | Slot-ID-to-dense setup path. | expressed_complete / complete（仅窄性质） | battle | E-loadout |
| PL-S-086 | AxmolFighter-Server/AGENTS.md:69 | rejects the room if `mugen::loadout::validate` fails | Rejection branch; shared predicate correctness outside lane. | expressed_complete / complete（仅窄性质） | battle | E-loadout |
| PL-S-087 | AxmolFighter-Server/AGENTS.md:75 | the Client submodule must be present | Source/Content dependencies; launch/config path context matters. | mechanizable / partial | battle_build | E-shared-build, E-content |
| PL-S-088 | AxmolFighter-Server/AGENTS.md:69 | Battle server is the authority for loadouts | Validation boundary exists; all possible alternate rule owners not audited. | judgment / partial | battle | E-loadout |
| PL-S-U002 | AxmolFighter-Server/AGENTS.md:10 | `[tables] dir` points at `AxmolFighter-Config/table` | Checked-in directory plus config-relative resolution; external config may differ. | expressed_complete / complete（仅窄性质） | 人工复核；无 executable check | E-lua |
| PL-S-U003 | AxmolFighter-Server/AGENTS.md:12 | required `[tables] dir` | Required serde fields/startup errors; dedicated missing-field assertion not found. | expressed_complete / complete（仅窄性质） | town | E-lua |
| PL-S-U004 | AxmolFighter-Server/AGENTS.md:17 | `run-battle.ps1` remains the one-shot debugging path. | Single invocation/exit; no script run. | expressed_complete / complete（仅窄性质） | 人工复核；无 executable check | E-scripts |
| PL-S-U010 | AxmolFighter-Server/AGENTS.md:35 | then retries and re-registers the same instance | Immutable configured identity; real outage not exercised. | expressed_complete / complete（仅窄性质） | town | E-town-reconnect |
| PL-S-U020 | AxmolFighter-Server/AGENTS.md:65 | registration response's service snapshot and subsequent online/offline pushes | Current C++ callback wiring. | expressed_complete / complete（仅窄性质） | 人工复核；无 executable check | E-service-snapshot |
| PL-S-U022 | AxmolFighter-Server/AGENTS.md:66 | `BattleCreateResp.code` values are listed in the root `README.md`. | README423 matches0-8 mapping; no parity gate. | expressed_complete / complete（仅窄性质） | 人工复核；无 executable check | E-battle-auth |
| PL-S-U023 | AxmolFighter-Server/AGENTS.md:67 | Cancel codes: 0 cancelled, 1 room missing, 2 running/ended, 3 malformed request, 4 non-game source. | Enum0-2 and handler3-4 verified; transport branches outside room target. | expressed_complete / complete（仅窄性质） | battle | E-battle-auth |
| PL-S-U001 | AxmolFighter-Server/AGENTS.md:5 | Postgres account/character data is durable; in-progress battle/rejoin indices and battle results are volatile. | Complete crash boundaries/persistence/reconstruction not audited. | unresolved / partial | 人工复核；无 executable check | E-game-disconnect, E-queue, E-account |
| PL-S-U005 | AxmolFighter-Server/AGENTS.md:18 | edition 2024, Rust 1.85 or newer | Edition sampled; actual language/dependency MSRV unverified. | unresolved / partial | 人工复核；无 executable check | E-rust |
| PL-S-U006 | AxmolFighter-Server/AGENTS.md:26 | After editing source tables | Refresh atoms reviewed; sufficiency for every consumer/table unreviewed. | unresolved / partial | 人工复核；无 executable check | E-pipelines, E-shared-build |
| PL-S-U007 | AxmolFighter-Server/AGENTS.md:30 | cache confirmations must match the live account session, character and profession | Account-rebinding/disconnect versus cache mutation atomicity unresolved; no whole-paragraph concurrency/damage-isolation claim. | unresolved / partial | upgrade | E-upgrade-cache |
| PL-S-U008 | AxmolFighter-Server/AGENTS.md:33 | A game process restart loses those in-progress indices. | All startup/reconstruction paths not audited. | unresolved / partial | 人工复核；无 executable check | E-game-disconnect |
| PL-S-U009 | AxmolFighter-Server/AGENTS.md:34 | has no ACK or restart durability | Queue has no ACK; all transport/persistence paths not traced. | unresolved / partial | 人工复核；无 executable check | E-queue |
| PL-S-U011 | AxmolFighter-Server/AGENTS.md:36 | broadcasts leave to AOI neighbors and reclaims empty scenes | Local removal/emission atoms reviewed. Full neighbor-graph correctness and successful delivery remain unreviewed. | unresolved / partial | town | E-town-removal |
| PL-S-U012 | AxmolFighter-Server/AGENTS.md:52 | Free skill upgrade uses `SkillUpgradeReq/Resp` 1510/1511. | Source/server atoms reviewed; generated/client consumers and concurrent-session races unreviewed. | unresolved / partial | upgrade | E-skill-wire, E-skill-restore, E-skill-errors |
| PL-S-U013 | AxmolFighter-Server/AGENTS.md:53 | Party protocol uses game ids 1320–1343 and pushes 1420–1425. | Entire remaining paragraph: ownership/order/revision/authorization/expiry/dispatch/presence/removal unreviewed. | unresolved / none | 人工复核；无 executable check | 未引用 |
| PL-S-U014 | AxmolFighter-Server/AGENTS.md:54 | Party dungeon entry accepts 1–4 members | Entire orchestration paragraph: guards/reservation, selection, Create cardinality, cancellation, cleanup, return order, failure notification/handoff unreviewed. Validators are insufficient. | unresolved / partial | 人工复核；无 executable check | E-room |
| PL-S-U015 | AxmolFighter-Server/AGENTS.md:55 | `PartyActionResultPush` 1425 | Entire fields/actors/consume-once/expiry/replay/locks/roster/accepted-return-ID paragraph unreviewed. | unresolved / none | 人工复核；无 executable check | 未引用 |
| PL-S-U016 | AxmolFighter-Server/AGENTS.md:56 | `TownScenePlayersResp.enter_ids[i]` reports the session's latest consumed attempt | Entire high-water/accepted-ID/successor/persistence/retry/rollback/no-wrap contract unreviewed. | unresolved / none | 人工复核；无 executable check | 未引用 |
| PL-S-U017 | AxmolFighter-Server/AGENTS.md:57 | Duel startup creates a room, binds both sessions, leaves town, then sends `DuelStartPush`. | Entire orchestration/cancel-order/result/rollback contract unreviewed. | unresolved / none | 人工复核；无 executable check | 未引用 |
| PL-S-U018 | AxmolFighter-Server/AGENTS.md:58 | The task owns transition guards, Battle-unbind retries and Town restoration | All line58 except identified claim/scheduling atoms unresolved: dispatcher, handoff, lifetime, completion and all stated transport-test coverage. | unresolved / partial | 人工复核；无 executable check | E-party-claim |
| PL-S-U019 | AxmolFighter-Server/AGENTS.md:62 | no while/sleep loops | Literal while ban conflicts with bounded parser/catch-up work; README327 is narrower. | unresolved / partial | 人工复核；无 executable check | E-while, E-yasio |
| PL-S-U021 | AxmolFighter-Server/AGENTS.md:65 | The queue does not survive process restart. | Local ownership visible; full reconstruction/persistence absence not established. | unresolved / partial | 人工复核；无 executable check | E-queue |
| PL-S-U024 | AxmolFighter-Server/AGENTS.md:69 | The game service only checks slot ids and duplicates (`SkillSlotsSyncReq` error codes 3–6). | Live handler also returns incomplete-coverage code7; only/3-6 scope incomplete. | unresolved / partial | 人工复核；无 executable check | E-loadout |
| PL-S-U025 | AxmolFighter-Server/AGENTS.md:70 | Shared sim uses snapshot28/replay21 | ENTIRE mixed line70 semantically unresolved: S4c/d/e behaviors, chronology, readers, pause/input, archive, phase stops/approvals/limits. Current29/23/setup3 conflicts with28/21/setup2 text. Constants do not complete paragraph. | unresolved / partial | 人工复核；无 executable check | E-versions, E-config-registry, E-archive |
| PL-S-U026 | AxmolFighter-Server/AGENTS.md:71 | `LockstepAuthority` accepts only strictly increasing source frames per slot. | ENTIRE authority/input/statistics/test-coverage paragraph unreviewed here; named tests are not semantic coverage proof. | unresolved / none | battle | 未引用 |
| PL-S-U027 | AxmolFighter-Server/AGENTS.md:72 | On player disconnect, `releaseSlot` clears queued input | ENTIRE disconnect/readiness/rejoin/rebase/resync/prediction paragraph unreviewed here. | unresolved / none | battle | 未引用 |
| PL-S-U028 | AxmolFighter-Server/AGENTS.md:73 | Shared casting is pure `queryCastAvailability` → `prepareCast` → `commitCast` | ENTIRE casting/history paragraph unresolved: purity/ownership/order/AI/cardinality/types/permissions/counts/golden/phase/visual claims. Not harmless non-rule history. | unresolved / none | 人工复核；无 executable check | 未引用 |
| PL-S-U029 | AxmolFighter-Server/AGENTS.md:74 | Current packed schemaHash is `4170948001678182558`, with 17 source-only tables and 38 shared + 12 derived runtime tables. | ENTIRE remaining Ghost/latch/lowering/reachability/history paragraph unresolved, including17-source/3-recipient counts. Live schema/count conflicts observed. | unresolved / partial | 人工复核；无 executable check | E-config-registry, E-archive, E-versions |
| PL-E-001 | AxmolFighter-Editor/AGENTS.md:6 | `build.bat` (runs `axmol build -p win32`) | Wrapper matches; Windows environment/run unverified. | mechanizable / partial | 人工复核；无 executable check | E-editor-build |
| PL-E-002 | AxmolFighter-Editor/AGENTS.md:7 | `axmol build -p linux -xc -DAX_WITH_VPX=OFF` | Documented invocation only; Linux/VPX build unvalidated. | mechanizable / none | 人工复核；无 executable check | E-editor-build |
| PL-E-003 | AxmolFighter-Editor/AGENTS.md:8 | `-D_AX_TESTS=ON` (doctest, in `Tests/`) | Target/main/context/result chain established; graphics/output/Xvfb unverified. | mechanizable / partial | editor_tests | E-editor-build |
| PL-E-004 | AxmolFighter-Editor/AGENTS.md:8 | Format: `.clang-format`. | Configuration/per-file command; no whole-project gate. | mechanizable / partial | editor_format | E-editor-build |
| PL-E-005 | AxmolFighter-Editor/AGENTS.md:16 | register them through the registries instead of wiring them in directly | Inheritance checks only enforce service base type; appropriate integration/adoption semantic. | judgment / partial | 人工复核；无 executable check | E-editor-registry, E-check-limits |
| PL-E-006 | AxmolFighter-Editor/AGENTS.md:17 | The `.box` format is shared with `Client/Source/mugen`, so keep the two in sync. | Separate models cross conversion; common names do not prove version/events/validation/timing compatibility. Draft/editor-only fields may differ intentionally. | judgment / partial | 人工复核；无 executable check | E-editor-box |
| PL-E-U001 | AxmolFighter-Editor/AGENTS.md:6 | `run.bat` | Generated by Windows configure; pre-configure absence expected. Not launched. | expressed_complete / complete（仅窄性质） | 人工复核；无 executable check | E-editor-launch |
| PL-E-U002 | AxmolFighter-Editor/AGENTS.md:7 | Run it headless on Xvfb `:99`. | Setup/display availability/launch unverified. | unresolved / none | editor_tests | 未引用 |

下列 8 个规范文档原子性质单独计数，不并入指南 225 条，也不完成其所在文档。

| ID / 来源 | 精确原引文 | 原子边界原文 | 分类 / 覆盖 | check ID / evidence ID |
| --- | --- | --- | --- | --- |
| PL-D-001 / README.md:191 | battle 通过增加进程扩容，不在单进程内引入线程池。 | Current design supports it; all process/library threading unreviewed. | judgment / partial |  / E-yasio, E-topology |
| PL-D-002 / README.md:202 | 大端 | Inspected Rust codecs; cross-language equivalence untested. | expressed_complete / complete |  / E-frames |
| PL-D-003 / README.md:325 | 框架路径不加锁 | Application event-loop state; a mutex-token ban could incorrectly reject synchronized logger internals. | judgment / partial |  / E-yasio, E-logger |
| PL-D-004 / README.md:326 | 异步结果统一回调 | Examples, not all async/lifetime semantics. | judgment / partial |  / E-yasio, E-battle-lifecycle |
| PL-D-005 / README.md:208 | Argon2id（v19，m=19456，t=2，p=1） | Current helper/settings/PHC assertion, not an executed test. | expressed_complete / complete | account / E-account |
| PL-D-006 / README.md:208 | 账号不存在与密码错误返回同一错误 | Both branches use same constant; sampled tests focus on helpers. | mechanizable / partial | account / E-account |
| PL-D-007 / Reference/重构总计划.md:118 | 并在提交说明中给出示例 | Example must substantiate behavior; commit separation alone insufficient. | judgment / none |  /  |
| PL-D-008 / README.md:423 | `BattleCreateResp.code`：0 成功；1 请求解析失败；2 `battle_id` 为 0；3 `battle_id` 已存在；4 房间数满；5 会话数满；6 会话已在其他战斗中；7 创建参数非法（含未知模式、pvp/模式冲突、副本关联错误）；8 来源不是 game。 | Only finite code mapping compared; rest of line423 unresolved. | expressed_complete / complete |  / E-battle-auth |

实际工程通过及真实正反例见[工程专用映射](engineering-map.md)。所有未覆盖余文、原始 unresolved 范围和重复子句均保留，无指南修改、删除或新消融。
