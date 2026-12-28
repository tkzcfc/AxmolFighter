# AxmolFighter — Agent Guide

**新客户端 Demo：默认不读取**

只有用户明确要求当前会话参与 **Godot 新客户端 Demo** 时，才进入 `AxmolFighter-Godot/` 并按其 `AGENTS.md` 读取相关文档。其他会话及其子代理默认跳过整个子仓库：启动、上下文恢复、全仓搜索和文档索引时都要排除该目录，不读取其中的任何文档（包括 `AGENTS.md`、`README.md`、`docs/`）或该 Demo 的交接记录。普通“客户端”任务指 `AxmolFighter-Client/`。跨仓 Git 盘点可核对指针与状态，无需读取 Demo 文件内容。

A fighting game. The client is C++ on the Axmol engine. The backend is Rust microservices plus a C++ battle server. One battle core, `AxmolFighter-Client/Source/mugen`, is compiled into both the client and the battle server.

The main architecture doc is `README.md`, written in Chinese UTF-8. In PowerShell, read it with `Get-Content -Encoding utf8`. **Update README.md** when you change the directory layout, protocol constants, frame format, service_id, config pipeline or mugen architecture.

## Layout (git submodules)
| Dir | What | Details |
|---|---|---|
| `AxmolFighter-Client` | Axmol C++ client and shared `mugen` battle core | `AxmolFighter-Client/AGENTS.md` |
| `AxmolFighter-Server` | Rust gateway/game/town services and C++ battle server | `AxmolFighter-Server/AGENTS.md` |
| `AxmolFighter-Config` | Source Lua config tables | `AxmolFighter-Config/AGENTS.md` |
| `AxmolFighter-Tools` | Codegen: config.bin, protobuf, UI text and Spine export | `AxmolFighter-Tools/AGENTS.md` |
| `AxmolFighter-Editor` | Axmol-based animation/hitbox/scene editor | `AxmolFighter-Editor/AGENTS.md` |
| `AxmolFighter-UI` | FairyGUI editor project (edited in the FairyGUI editor; no build) | — |

`heiyue/` is **not** a submodule: local reference game source (Cocos2d-x Lua), gitignored, read-only. See "Porting from heiyue" below.

The Axmol engine is not in the repo. It needs `AX_ROOT` and the `axmol` CLI from `tkzcfc/axmol@release_custom` (clone it, then run `pwsh $AX_ROOT/setup.ps1`).

## Global rules
- The project is unreleased. **Do not add compatibility layers or shims**; you may change interfaces.
- **不要以“最小改动”补丁为目标。** 功能和修复必须先理清相关权威数据、规则入口及调用链，完整修正本次需求涉及的逻辑；必要时一并消除相关重复和不一致，并验证关键状态转换。以完整性、清晰度和可维护性决定改动范围，避免无关扩展。
- Delegate independent work to specialist agents with exclusive write scopes; use up to **15 concurrent subagents** when useful. Reconcile changes before final validation, and reuse verification only while its code and inputs remain unchanged.
- Comments may be in Chinese. **Log and error strings must be in English.**
- In comments under `Client/Source/**` and `Server/**`, never name the reference product (Chinese name, pinyin or English name). Also never cite `E:\...` paths or planning-doc paths. Describe what the code means instead.
- Don't add defensive null checks. Results after ensureXxx are never null; `ECSManager::tryGet<T>()` (or `MG_GET_COMPONENT`) can return null.
- C++ `class` non-public data members use the `m_` prefix; `struct` fields use bare `camelCase` names without `m_`. Restrict `struct` to public data aggregates (ECS components/singletons/events/views, config/IO records, value types, with at most lightweight helpers); types encapsulating private state, invariants, or resource lifecycles must be `class`. Rust uses `snake_case` / `CamelCase`.

## Coding constraints (readability first)
1. Config ids, runtime indices, enum codes and bitsets use distinct types. Sparse enums have no `Count` member.
2. Never infer relations from decimal digits, string length or prefixes.
3. No special cases keyed on content ids (buff/item/role numbers). Put the rule in config fields instead. A `switch` over a rule-kind enum has no `default` (rely on `-Wswitch`).
4. Bit flags are `1u << n` (use `MG_ENUM_FLAGS`), with named combinations and a comment on every member.
5. Validate input at boundaries (converter, server, room setup). Never silently fall back to a default.
6. Query functions have no side effects.
7. Each rule has exactly one entry point (HP change, buff admission, cast commit). UI reads facts and never recomputes rules.
8. Every input or timer that affects the sim is in the snapshot and the hash.
9. The config converter parses command/DSL strings. The sim never parses strings.
10. Behavior-preserving refactors and behavior fixes go in separate commits. Behavior-preserving ones must give byte-identical scenario summaries. Behavior fixes explain each summary diff.
11. Comments explain meaning and reasons, not what the code does.
12. Enforce the parts that can be checked mechanically in `AxmolFighter-Client/TestsHeadless/check_rules.ps1`.

Refactor roadmap and decisions: `Reference/重构总计划.md`.

## Porting from heiyue
- 查询原版功能或数值时，先读 [参考资料首页](Reference/heiyue/README.md)。查入口、按钮与跳转看 [27 功能手册](Reference/heiyue/数值分析/27功能入口/手册/README.md)，查业务规则、依赖和玩家流程看 [28 业务手册](Reference/heiyue/数值分析/28业务手册/README.md)，查参数、推导和模拟看 [数值专题](Reference/heiyue/数值分析/README.md)。已有明确答案时直接引用对应章节，不重复翻查原版代码和配置。
- 文档缺失或互相矛盾时，先核对已有取证记录，再按引用定点回查只读原版；区分配置、客户端调用、服务端未知和模型假设。把核实结果、出处及尚未解决的问题同步写回对应专题。27 的七份分册和系统索引由源表生成，修订入口时更新源表、再生受影响的产物并核对，不直接改生成页。
- 分析、查阅或移植原版功能时，发现代码 bug、不合理逻辑、配置与调用冲突或体验问题，在本次工作中及时登记到[缺陷与不合理记录](Reference/heiyue/数值分析/缺陷与不合理记录.md)，不要等到实机复现才记录。按“已证实缺陷、确定的逻辑风险、证据冲突、待验证疑点”分级，注明触发条件、源码位置或配置键、影响和验证边界。同一问题沿用编号，补证后同步更新相关专题。区分原版问题与分析记录误读；`heiyue/` 保持只读，不把原版行为直接当作新项目的设计要求。
- Before porting, read the `Reference/heiyue-*.md` docs first, then only the specific `.lua` files they cite (`path:line`). **Don't bulk-scan `heiyue/src`.** Lua sources are UTF-8.
- Only systems that are actually loaded are authoritative: `SkillPool`, `SkillBase`, `AttackRole`, AEBT for roles and behaviac for AI.

## Cross-cutting pipelines
- **Config:** edit `AxmolFighter-Config/table/*.lua`, run `AxmolFighter-Tools/config_converter/run_config_converter.ps1`, and the output is `Client/Content/mugen/config/config.bin`.
- **Protocol:** edit `Server/game/protocol/pb/*.proto`, then run `Tools/protoc/run_proto_gen.ps1`. It generates code into `Client/Source/net/` and `Server/battle/src/protocol/`.
- **Rebuild both:** after changing `mugen`, protocol or config, rebuild the client **and** the battle server (`cmake --build AxmolFighter-Server/battle/build`, then run `AxmolFighter-Server/battle/bin/battle_tests`).

## Reference docs (`Reference/`, Chinese UTF-8)
| Doc | Contents |
|---|---|
| `heiyue-结构.md` | Entry doc: bootstrap, `src/` layers, live vs dead modules, frame loop, object graph, file index |
| `heiyue-战斗逻辑.md` | Runtime battle: casting, SkillPool/AttackRole, collision/hit, damage formula, hit states, buffs, displacement, hitstop, sync |
| `heiyue-战斗配置.md` | Every battle table: fields, readers, cross-refs, lookup chain |
| `heiyue-AI与行为树.md` | AEBT nodes, ROLE tree branches, leaf actions, behaviac AI |

The old `server-*.md` docs were removed; server design is summarised in `README.md` and `AxmolFighter-Server/AGENTS.md`.

## Cloned Dependency Source

Read-only dependency source repositories are available under
`.slim/clonedeps/repos/` for inspection. Do not edit these clones.

- `.slim/clonedeps/repos/cocos2d__cocos2d-x/` - `cocos2d/cocos2d-x` at `cocos2d-x-3.14.1` (`f4246cb72a5e02f80f20af7ab6de373f62f07ad9`); the `cocos/editor-support/spine` subtree is the official baseline for the local reference runtime audit.
