# C0 当前版本与可重复测试基线归档

日期：2026-12-21（2026-12-22 更新）  
状态：**通过**（2026-12-22 用户宣布放行；相关改动未提交）  
验收清单：[黑月切割与配置重构验收清单](../../黑月切割与配置重构验收清单.md)

本归档固定当前会话确认的版本与验证结果。每项记录都注明证据边界；命令或工作目录未出现在原始日志中时，不将其写成已证实事实。不得用较早的历史记录替代本轮证据。

## 版本与输入快照

| 仓库 / 输入 | 快照 | 证据来源与边界 |
|---|---|---|
| 根仓库 | `2158d19` | 当前会话确认；短提交号。工作树状态不代表提交快照内全部内容。 |
| Client 实际 HEAD | `a1a1a53` | 当前会话确认；短提交号。 |
| 根仓库记录的 Client gitlink | `11634a4` | 当前会话确认；仅是 gitlink，Client 实际 HEAD 以 `a1a1a53` 记录。 |
| Config | `650e8fd` | 当前会话确认；短提交号。 |
| Server | `0147b0a` | 当前会话确认；短提交号。 |
| Tools | `b084581` | 当前会话确认；短提交号。 |
| Editor | `ff6b3e09` | 当前会话确认；短提交号。 |
| UI | `b7da549` | 当前会话确认；短提交号。 |
| `AxmolFighter-Client/Content/mugen/config/config.bin` | 当前 SHA256 `bfba0862958ca9d9eadfea74fd8a9ed85d86b7e30ea2925435c4138465df21ae`（22,151,845 bytes） | 2026-12-22 对工作区文件实测，为四个技能冷却修正与三条练习绑定后重打包的产物（未提交）。2026-12-21 原始基线为 `4ba26fa1fa5e844da6c2b34dae582cac1bc4aa81ad185c0d0964c42ca496ec7c`，与 README「2026-12-16 功能与验证记录」所载指纹相同，现为历史值。 |

## 2026-12-22 修复后结果

下表取代本文后续 2026-12-21 表格中 Headless Debug 与 CLI compare 两行的结论。原始日志副本与 SHA256 见 `/Volumes/Alice/OpencodeTmp/AxmolFighter-c0-validation-20261222/MANIFEST.txt`。

| 检查项 | 结果 | 退出码 | 证据与边界 |
|---|---|---|---|
| Headless Debug 全量 | 1292 项全部通过；1,909,962 条断言全部通过；`Status: SUCCESS!` | 未捕获 | `01-headless-debug-full.log`（SHA256 `aa4d84b9…`）。包装脚本在测试结束后因 `status` 只读变量报错，进程退出码未记录，不写成 exit 0。该运行早于 Mage golden 更新；`sim_tests/` 未读取 `golden_summaries`，故 golden 更新不影响此结果。 |
| CLI compare（golden 更新前） | 74 项中 72 PASS、2 FAIL（`class4_mage` min/max） | — | `02-cli-compare-all.log`（SHA256 `fd9b15f2…`）。 |
| CLI compare（golden 更新后） | 74 PASS、0 FAIL；`class4_mage` min/max 均 golden=actual=aligned=1691 | `rc=0` | `05-cli-compare-all-after-golden.log`（SHA256 `368ef764…`）。CLI 可执行文件 SHA256 `6c8157b3061d072acb0c4b1816d1a426f7c80930039ed186dfc1dc8d80c0c4f8`（2026-12-22 13:15 重建）。命令 `./build/mugen_sim_cli compare-scenario --all`，cwd `AxmolFighter-Client/TestsHeadless`。 |
| skill-text 导出测试 | 149 passed、0 failed | — | `03-skill-text-all.log`。 |
| DungeonEntry 导出测试 | 通过；生成目录 4365 条 | — | `04-dungeon-export-real-repo.log`。 |
| Headless Debug 全量（CastQuery 修复后） | 1294 项全部通过；2,146,372 条断言全部通过；`Status: SUCCESS!` | `RC=0` | `06-headless-debug-full-castquery.log`（SHA256 `b3bc2672…`）。新增 2 项为 `SkillAiHpPercentTest.cpp`。 |
| CLI compare（CastQuery 修复后） | 74 PASS、0 FAIL；未改 golden | `RC=0` | `07-cli-compare-all-castquery.log`（SHA256 `3e93d8ee…`）。CLI 重建 `RC=0`，可执行文件 SHA256 `ade15e0964369fc095b80ba97190fa52e53eb49da92aff35b01b95462f01c64d`。 |
| Rules（CastQuery 修复后） | 无违规 | `RC=0` | `08-check-rules-castquery.log`。 |
| Battle 构建与主测试（CastQuery 修复后） | Release 重建成功；`battle_tests` 1421 `[PASS]`、0 `[FAIL]`，`all battle tests passed` | 构建 `RC=0`；测试 `RC=0` | `09-battle-build-castquery.log`、`10-battle-tests-castquery.log`。构建日志 13 行 warning，均不在 `Fixed` 或 `CastQuery`。 |

修复与裁定：

- Headless SIGABRT 归因为 AI `hpPercent` 的 `hp × 100` 定点溢出（room 101393、Boss 390090、level 1834，满血约 8.81e10）。修复改为原始值精确商余运算，限于 AI 计算，未改 `Fixed` 全局语义、出生属性或配置。
- AI 技能构建的 `Fixed::fromInt(1e16)` 来自技能 501430/501440/501740/501760 的 `cd`/`pvpCd`，已改为 12000/10000。
- `room30002` 空房按用户裁定进入 Process 并按普通 PvE 胜利结算到 End。
- 练习入口绑定 systemId 82→45401、83→45301、170→42010。
- `class4_mage` 差异经二分归因到 Client `0dbf7ad`：五条子 Buff 缺失来自绑定准入门槛（`BuffRules.cpp:356,478`），八条一帧提前来自新增的 `acceptRun` 跑动取消（与参考实现"开窗后 N+1 帧最早取消"一致）。两项均由用户裁定为正确行为，`class4_mage.min/max.summary` 已按逐条提案一次性更新（新 SHA256 min `ea4c4a7f…`、max `3ec30b36…`；更新前备份在 `/Volumes/Alice/OpencodeTmp/mage_diff/golden-backup/`）。

- SkillAi selfHp 条件（原 `CastQuery.cpp:145` 先乘 100，真实配置中 22 条直接进入房间的记录、18 个角色 maxHp 超过约 8.796e10 且带 SELF_HP gate）按用户裁定在 C0 放行前修复：新增 `skill::rules::hpPercentInRange`，把上下限比较移项为精确 128 位无符号乘积（复用 `fixed_detail::multiplyUnsigned`，未改 `Fixed` 运算语义）。在原公式不溢出的输入上与原结果逐位一致（小值扫描超过 1 万组），巨额血量下精确；生命值经 `writeHp` 夹在非负锁血下限之上，故断言 `hp >= 0`。CLI 74/74 未改 golden。

上述改动均未提交。

## 2026-12-21 原始结果摘要（历史）

| 检查项 | 结果 | 退出码 / 终止 | 证据边界 |
|---|---|---|---|
| Headless Debug | 527 项中 526 通过、1 失败；638621 条断言中 638619 通过、2 失败；进程 SIGABRT | `PIPELINE_EXIT_CODE=134` | `/Volumes/Alice/OpencodeTmp/AxmolFighter-c0-main/logs/c0-headless-debug.log`。LLDB 隔离见下文；两条证据分别记录原始全量失败和断点栈。 |
| CLI 构建 | 日志显示 `mugen_sim_cli` 构建完成 | 未记录 | `/Volumes/Alice/OpencodeTmp/AxmolFighter-c0-cli/logs/c0-cli-build.log`。日志未记录完整构建命令或 cwd。 |
| CLI compare | 74 个场景结果中 72 PASS、2 FAIL；`class4_mage` min/max 各 136 errors | compare 进程 `PIPELINE_EXIT_CODE=1` | `/Volumes/Alice/OpencodeTmp/AxmolFighter-c0-cli/logs/c0-cli-compare.log`。日志未记录实际启动命令或 cwd；可按已构建 CLI 和默认 manifest 复现为 `./build/mugen_sim_cli compare-scenario --all`，cwd `AxmolFighter-Client/TestsHeadless`，但这是推导的复现方式，不是原始执行事实。 |
| Rules | 检查通过 | `PIPELINE_EXIT_CODE=0` | `/Volumes/Alice/OpencodeTmp/AxmolFighter-c0-rules/logs/c0-check-rules.log`。日志未记录命令或 cwd。 |
| Rust workspace | 423 passed、9 ignored、0 failed | `PIPELINE_EXIT_CODE=0` | `/Volumes/Alice/OpencodeTmp/AxmolFighter-c0-rust/logs/c0-cargo-test.log`。backend-framework 50、base 11、game 244 passed + 9 ignored、gateway 44、protocol 0、town 74；另有 doc-test suites 均为 0。244 是 game 包结果，不是 workspace 总数。日志中的编译路径不证明启动 cwd。 |
| Battle 构建 | `battle_tests` 与 `battle_rejoin_boundary_tests` 两个目标均构建完成 | `PIPELINE_EXIT_CODE=0` | `/Volumes/Alice/OpencodeTmp/AxmolFighter-c0-battle/logs/c0-battle-build.log`。未记录构建命令或 cwd。 |
| Battle 主测试 | 1421 `[PASS]`，末尾 `all battle tests passed` | 未记录 | `/Volumes/Alice/OpencodeTmp/AxmolFighter-c0-battle/logs/c0-battle-tests.log`。仅据该日志记测试输出，不推定进程退出码。 |
| Battle rejoin 边界测试 | 35 `[PASS]`，末尾 `battle_rejoin_boundary_tests passed` | 未记录 | `/Volumes/Alice/OpencodeTmp/AxmolFighter-c0-battle/logs/c0-battle-rejoin.log`。仅据该日志记测试输出，不推定进程退出码。 |
| Config selftest | selftest 运行并报告 `Program exited with code 0`；日志有一条 `lower_report.txt` 写入失败提示，随后 `pack_report_output: PASS` | 0（程序记录） | `/Volumes/Alice/OpencodeTmp/AxmolFighter-c0-main/logs/c0-config-selftest.log`。未记录 cwd 或 pipeline exit code。 |
| Config selftest rerun | selftest 运行并报告 `Program exited with code 0`；同样出现 `lower_report.txt` 写入失败提示且 `pack_report_output: PASS` | `PIPELINE_EXIT_CODE=0`（程序记录 exit 0） | `/Volumes/Alice/OpencodeTmp/AxmolFighter-c0-main/logs/c0-config-selftest-rerun.log`。未记录 cwd。 |
| Config 相对参数 pack | 使用相对输入路径后无法打开配置表 | `PIPELINE_EXIT_CODE=1` | `/Volumes/Alice/OpencodeTmp/AxmolFighter-c0-main/logs/c0-config-pack.log`。日志证明参数为相对路径，不证明 cwd。 |
| Config 绝对参数 pack | 写出 `config.bin`，schemaHash `9982992328165368411` | `PIPELINE_EXIT_CODE=0`（程序 exit 0） | `/Volumes/Alice/OpencodeTmp/AxmolFighter-c0-main/logs/c0-config-pack-absolute.log`。 |
| Config verify | 配置验证通过 | `PIPELINE_EXIT_CODE=0`（程序 exit 0） | `/Volumes/Alice/OpencodeTmp/AxmolFighter-c0-main/logs/c0-config-verify.log`。 |
| 定向普通 PvE 空敌人 fixture（Release） | configure/build 成功；1 case、67 assertions passed，0 failed | `PIPELINE_EXIT_CODE=0` | `/Volumes/Alice/OpencodeTmp/AxmolFighter-c0-empty-room.7Qx3mA/run.log`。第一次运行仅因指定 `TMPDIR` 目录不存在而失败，属环境准备问题，不计为产品失败。测试动态选取有效 RoomConfig 行；范围与限制见下文。 |
| attempt 3 运行态时钟取证 | `mugen_sim_cli` 串行重建成功；LLDB 未形成有效运行态变量值；min/max `run-summary` 均成功且各自与独立 actual `cmp=0` | 构建 `0`；summary `0`；LLDB 取证未完成 | `/Volumes/Alice/OpencodeTmp/AxmolFighter-c0-mage-clock3/build.log`、`lldb-trace.log`、`entry-trace.log`、`role-entry-trace.log`、`source-trace.log`、`final-min.log`、`final-max.log` | 具体构建命令为 `cmake --build build --target mugen_sim_cli --parallel 1`（cwd=`AxmolFighter-Client/TestsHeadless`）。重建后旧 executable/object debug-map mismatch 不再出现；函数入口参数不可见、源行断点无 location、脚本被终止，故 WorldClock/Pause/ScheduledActions/Timeline/MotionState/SkillCast/RoleState 仍无有效值。该 `run-summary` 结果不是全量 compare 通过证据。 |

### CLI 产物与结果表核验

| 项目 | SHA256 / 结果 | 说明 |
|---|---|---|
| CLI 可执行文件 `TestsHeadless/build/mugen_sim_cli` | `f0645b268d015bec63bd8bfc05e47091e2ee7959bdaba92b8c3b7bb798adfe20` | 2026-12-21 实测，历史值；2026-12-22 重建后的产物哈希见上文修复后结果。 |
| 默认 manifest `TestsHeadless/data/golden_summaries/scenarios.txt` | `60e342635517fba7f7c3af91875a61d06b4959773d90658279d55092f5369d11` | 清单第 2 行说明其用于 `compare-scenario --all`；CLI 默认 manifest 为 `data/golden_summaries/scenarios.txt`。 |
| `config.bin` | `4ba26fa1fa5e844da6c2b34dae582cac1bc4aa81ad185c0d0964c42ca496ec7c` | 2026-12-21 实测，历史值；当前值 `bfba0862…` 见版本快照表。Pack 日志另报 schemaHash `9982992328165368411`，并报告 buff 有 172 个 numeric values saturated；该日志记录与当前产物哈希是不同种类的证据。 |
| 主会话 `results.tsv` 原件与归档副本 | 两者 SHA256 均为 `bac478aee1518500376fdcd6fca6dbdb7473d19c44598cd0b12d0a94cefe6911`，`cmp` 一致 | 74 条数据均为 `rc=0`；72 条 actual/golden SHA 相同，2 条不同。这里的 `rc=0` 表示单项 summary 生成成功，不代表 compare 相等；compare 总进程退出码为 1。副本位于本目录 [`results.tsv`](results.tsv)。 |

Compare 日志报告 Mage min/max 各 136 errors（131 mismatch、5 missing、0 extra），各自 golden 1696 行、actual 1691 行。直接对照两组 actual/golden 摘要，均可见 5 个事件缺失，并有 8 个事件各提前 1 帧；具体事件和成因不在此归为已证结论。CLI 报告的 `shifted=7` 是比较器统计，不能直接改写成“8 个事件”。原始 compare 日志没有启动命令或 cwd；上述命令及 cwd 是根据可执行文件位置与默认 manifest 推导的可复现调用。

因 Headless Debug 与 CLI 失败，C0 仍未通过、未闭合；rules、Rust、Battle 的通过不能覆盖这些失败。（2026-12-21 结论；两项失败已由上文 2026-12-22 修复后结果取代。）

### attempt 3 运行态时钟取证边界

attempt 3 已完成“运行态时钟取证尝试”，但没有裁定运行态时钟原因。串行重建后旧 executable/object debug-map mismatch 不再出现；LLDB 仍因函数入口参数不可见、`ClockSystem.cpp:29` 源行断点无 location，以及脚本被外层终止等原因，没有得到目标帧 548–572、实体 104 的 `WorldClock`、`PauseComponent`、`ScheduledActions`、`ActionTimeline/clip completion`、`MotionState`、`SkillCast` 或 `RoleState` 有效值。不得据此归因暂停、调度、片段结束或施法状态。

重建后的 min/max `run-summary` 均成功，并分别与独立 actual `cmp=0`；min SHA256 为 `ea4c4a7f73b3fa027650feef6cca8b4ea73e0ebb76cb2f377c7e867d990337c3`，max SHA256 为 `3ec30b36272f2ba9debe43728ef1aab3614040749463527c50ec61618608e2df`。这只证明两个单场景 summary 生成结果与 actual 字节一致，**不等于全量 `compare-scenario --all` 通过**。运行态时钟归因缺口仍未闭合，C0 继续**未通过 / 未闭合**。（2026-12-22 更新：插桩轨迹证明 F569 为跑动取消结束，二分归因到 `0dbf7ad` 的 `acceptRun`，该缺口已闭合。）

### 定向空敌人生命周期证据

当前工作区 fixture diff 在 `AxmolFighter-Client/TestsHeadless/sim_tests/DungeonEntryTest.cpp` 新增一个测试：从 RoomConfig 表动态选取具备有效地图与玩家出生位置的行，并用 scoped override 构造普通 PvE 空敌人房间。它不以 `room30002` 或特定内容 ID 选行。

定向 Release configure/build 成功，doctest 报告 1 case / 67 assertions passed、0 failed，pipeline exit 0。第一次运行因指定的 `TMPDIR` 目录不存在而失败；该次失败是环境目录准备问题，不计为产品失败。

此证据只覆盖动态选取的有效 RoomConfig 行所构造的普通 PvE 空敌人生命周期：Process、FightVictory 记录和排队、Victory、FightEnd、End，最终 `victory=true` / `failure=false`，且无敌对非玩家角色。它不裁定 room30002 的玩法或教学语义，也不解释 Headless exit 134 或 Mage compare 差异。C0 仍为**未通过 / 未闭合**。（2026-12-22 更新：room30002 按用户裁定走普通 PvE 结算；exit 134 已归因为 AI `hpPercent` 溢出并修复，修复后 Headless 1292/1292。）

## 内容与生成链观察

| 观察 | 记录与边界 |
|---|---|
| 入口链 | `Explore:152 → stage901 → room30002`。生成结果 `/Volumes/Alice/OpencodeTmp/dungeon-catalog.Ak8ybd/dungeon_entries.json` 记录 `map_copy[9999]` 的 practice 行指向 stage 901 / room 30002；这不代表正式副本流程已经验收。 |
| `room30002` | `/Users/fangcheng/work/AxmolFighter/AxmolFighter-Config/table/room.lua` 中 authored `monsterIds={-1}`，因此是空房间。该事实不证明空房间符合玩法预期。 |
| 技能冷却边界 | `501430`、`501440`、`501740`、`501760` 的 `cd` 与 `pvpCd` 均配置为 `1e+16`，超过 `Fixed::fromInt` 可表示整数范围。技能簿初始化会转换普通冷却，已有 LLDB 栈显示 AI 技能构建路径传入该值；当前证据支持共享运行时 / 配置边界缺陷候选。没有证据证明该数值意为禁用。详见本目录上级会话证据记录 `.slim/deepwork/c0-evidence-review/cooldown.md`。 |
| `map_copy[9999]` | `source` 是 UI 导出目录身份信息，不是运行时 Copy 引用；对应条目的 `copyId=0`，以 stage 901 / room 30002 复核启动。UI 导出依赖外部来源表，且当前没有完成可重放的全链核验。 |
| UI 导出与配置源 | 导出的 `dungeon_entries.json` 出现 `map_copy[9999]`，而当前 `copy.lua` 未找到 `id = 9999`。这是待核对的引用一致性疑点，不足以判定错误：Config 责任说明明确 `dungeon_entry.lua` 是独立手工维护的 UI 导出清单，独立于 Import 与 config.bin。需核实清单引用规则及正式生成/消费链，不得把 `copy.lua` 当作该清单的直接生成源。UI 发布日志 `/Volumes/Alice/OpencodeTmp/dungeon-ui-cc8cxzlz/publish.log` 只证明 `Screen_Dungeon` 发布完成。 |

### DungeonEntry 定向复跑与栈结论

定向复跑日志 `/Volumes/Alice/OpencodeTmp/dungeon-entry-rerun.d4YTun/dungeon-entry.log`（2026-12-21；shell 退出码未记录）报告 9 个用例中 8 通过、1 失败，7 条断言失败。失败表现为 7 个练习房间没有存活 PvE 敌人；日志以 doctest `Status: FAILURE!` 收尾。该复跑与原始 527 项全量运行是不同执行，不能互相替代。

隔离 LLDB 日志 `/Volumes/Alice/OpencodeTmp/AxmolFighter-c0-debugger2/logs/dungeon-entry-lldb.log` 记录断点栈：`Fixed::fromInt(value=10000000000000000)`（`Fixed.h:51`）→ `sim/ai/AiRules.cpp:887 buildMonsterSkillBook` → `AiRules.cpp:907/1016` → `AiSystem.cpp:30` → `DungeonEntryTest.cpp:321`。`10000000000000000` 是传给 `Fixed::fromInt` 的值，不是唯一 ID；栈帧同时显示 `firstId=501430`、`key=(kind=Monster,value=0)`、`aiIds size=1`。栈指向 AI 技能构建路径，该值与 `room30002` authored `monsterIds={-1}` 空敌人事实相互独立。结论为**共享运行时 / 配置边界缺陷候选**，不是测试断言本身导致。LLDB 文件末尾 `PIPELINE_EXIT_CODE=0` 仅是调试器日志管线状态，不代表原 Headless 通过；C0 仍未通过、未闭合。（2026-12-22 更新：四个技能的 `cd`/`pvpCd` 已改为 12000/10000，该候选已闭合。）

## 后续闭合条件

2026-12-22 状态：

1. [x] 主会话复核日志与摘要对应关系。2026-12-21 的 Headless exit 134 已归因为 AI `hpPercent` 溢出；修复后 Headless Debug 1292/1292（退出码未捕获）。
2. [x] AI 技能构建的超范围冷却值来自四个技能的 `cd`/`pvpCd`，已修正配置并重打包 `config.bin`。
3. [x] `class4_mage` 差异已二分归因到 `0dbf7ad`，用户裁定为正确行为并批准更新 golden；更新后 CLI 74/74、`rc=0`。
4. [x] `room30002` 按用户裁定走普通 PvE 空房结算；练习入口绑定和导出器门槛已修正，`dungeon_entries.json` 4365 条。
5. [x] 2026-12-22 用户宣布 C0 通过。通过依据为上文「2026-12-22 修复后结果」表与 MANIFEST 日志 01-10；所有修复与 golden 更新仍未提交，基线对应当前工作区而非某个提交。
6. [x] `CastQuery.cpp:145` selfHp 溢出按用户裁定在放行前修复（`hpPercentInRange`）；修复后 Headless Debug 1294/1294（`RC=0`）、CLI 74/74（`RC=0`）、rules `RC=0`、`battle_tests` 1421 PASS（`RC=0`）。

## 证据索引

各项原始记录与命令索引见[命令结果索引](命令结果索引.md)，原始结果表副本见[`results.tsv`](results.tsv)。证据复核报告见仓库内 [.slim/deepwork/c0-evidence-review/archive.md](../../../.slim/deepwork/c0-evidence-review/archive.md)。本归档由子会话于 2026-12-21 建立；主会话负责审阅并最终验证。
