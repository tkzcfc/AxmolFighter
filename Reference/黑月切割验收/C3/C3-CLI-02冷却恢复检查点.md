# C3-CLI-02｜非召唤武器 CLI、冷却与恢复检查点

2026-12-25｜P1。**三项专项证据支持按白名单独立归档，不代表 C3 最终通过。** 这是旧身份原子迁移前的离线对照点：`setup4 / snapshot31 / replay27` 仍是中间格式。本检查点不改战斗核心、配置、协议或版本，不新增或覆盖 golden。本文汇总已运行的结果，不把材料整理算作重跑，也不预填提交号。

## 1. 授权、计划与归档范围

依据[实施计划的 C3 契约和通过条件](../../黑月切割与配置重构实施计划.md#c3--武器独立改造与新基线)。用户 2026-12-25 授权记录：连续推进 C3–C7 工程及可自动验证部分，按原计划分阶段本地提交，**不再逐批等待“继续”，不推送**。此授权取代前批等待归档授权的安排，不撤销技术门禁、既定保护项或用户实测边界。需要实质产品取舍时单独提问。完整阶段验收后进行 Oracle 技术门禁，关键原子迁移在实施前另做独立方案复核。

**适用范围：**无需重复等待“继续”不等于免除逐批批准。当前仅 C3 已授权工程可推进，各阶段可做只读准备；C4–C7 均未开工、未放行。C5 实际写入、C6 隔离生成验收、C7 工具退役仍须分别满足前置条件、取得放行并遵守批次写入边界。

本次先由主会话核对、归档 Client，再在根仓更新对应 gitlink 和资料；不混入下一批迁移。检查点前锚点（`W/before.txt`）：根仓 `d844508c324440750e7f11759bac10ecd55fe7d0`，Client `15e85c3e809f14dacb1ee2d843bce963c0f64f90`，Content `2bef162bd79f8307716eadaa93b6077a007d4ca3`。以下清单为各仓相对路径，非已提交声明。

**Client 白名单：9 个文件。**

| 路径 | 内容 | SHA256 |
|---|---|---|
| `TestsHeadless/sim_cli/main.cpp` | C3-CLI-01 清单解析、装配和严格头部比较 | `bd977e5c641a20b35be8b639bd4e381ada2d2acad724a684e42f7543cfcf6252` |
| `TestsHeadless/data/weapon_candidates/scenarios.txt` | 6 个候选场景 | `18af836a6e80bc7f961958227ec3f1d7fc2db635fd60d5f665bf0689b8caa02b` |
| `TestsHeadless/data/weapon_candidates/single_entry.script` | 两个单入口场景共用 | `4a6d6c045d52553ee66e5bfe6d4a9a721f8878f6ac04b74671c33a67595aa72c` |
| `TestsHeadless/data/weapon_candidates/weapon_first.script` | 武器先发 | `deec219b1df769a15280644325cd28bdf642fb756c5a0a8b8779b314987fef9e` |
| `TestsHeadless/data/weapon_candidates/hotbar_first.script` | 普通栏先发 | `f1eea7bb4416b04b0697ce332ab7dfb02b24633e856674432552093c7568425c` |
| `TestsHeadless/data/weapon_candidates/weapon_hold.script` | 长按与松手 | `477af24f24ce96c5d71b97522404ce875494c6acdc2ea712dbd03f4d536c8054` |
| `TestsHeadless/data/weapon_candidates/weapon_pvp.script` | 离线双槽 PvP | `a555c96ea6b6263400b37ed8adb430f7f37447eef6627e02ada08fba6bf122ea` |
| `TestsHeadless/sim_tests/PackedWeaponCooldownTest.cpp` | 新增 `PackedWeaponCooldown` 4 例 | `5851e18e5ef788b7baab4e2b378f56cfcad67bfab56f993cc2fb737d7b7e6e11` |
| `TestsHeadless/sim_tests/PackedWeaponReplayTest.cpp` | 新增独立 `PackedWeaponRecovery` 3 例及辅助，原 suite 语义不变 | `b5309ab11e74c665e6b898f6232075f7e402e8eed2fcbfccac15e29b807802c5` |

**根仓白名单：** `AxmolFighter-Client`（只更新到本检查点子提交的 gitlink）、`README.md`（既有命名字段及仓外比较说明，SHA256 `6cfba7e3d92c30ebabea7b7d1ff2d9066cc8dd06761e317c14e0a0e96a36c6b1`）、`Reference/黑月切割验收/C3/C3-CLI-02冷却恢复检查点.md`（本文）。不含 `.slim/`、代理配置、任何其他子仓、运行日志、候选 `.summary`、历史场景、`known_deviations.txt` 或[历史 TSV](历史场景对照.tsv)。

## 2. 原始证据定位与指纹

各批使用独立的 macOS arm64 Headless 构建。下列为仓外路径，留存原始证据，不把旧目录当新运行输出目录。命令中的目录代号按此表展开。

| 代号 | 证据目录 | 当批可执行文件 SHA256 |
|---|---|---|
| W | `/Volumes/Alice/OpencodeTmp/c3-cli-preflight.PYusI5qd` | `build/mugen_sim_cli`：`c5d95a2ed219ee80b9fee1b73d13e761ee1d80d3c22ddc9c820465f13014e362` |
| E | `/Volumes/Alice/OpencodeTmp/c3-weapon-tests.xcXyyPkq` | `build/mugen_sim_tests`：`18f363278fec0e84cd1855199bb644e9b104370afa95c662c41bb26082f223d4` |
| D | `/Volumes/Alice/OpencodeTmp/c3-weapon-recovery.yrDMI40g` | `build/mugen_sim_tests`：`8ebb4bc59ac98f7c30883f38ffbf5b726e2e13bea06d3f0c57f2eec3b824a0aa` |
| P | `/Volumes/Alice/OpencodeTmp/c3-c7-continuation.yfQnl3fh` | P1 开始时的 `starting.sha256`、`root.before`、`AxmolFighter-Client.before`、`readme.before.diff`，不是第四次专项运行 |

- 输入与程序清单：`W/legacy-result-01/cli.sha256`、`W/candidate-01/inputs.{before,after}.sha256`、`E/{source-01,test-01}.sha256`、`D/build-step-01/{source,test}.sha256`。`P/starting.sha256` 同时记录只读实包 `config.bin`（`e7e3439bfd391f6e93f0efd03da803d475b8fc930f1b38b2558b9717e77daf76`）、`avatar.bin`（`fb197d46a3007556c0eda184f45edb402219308695fbe7569c7a8641b084bfeb`）。
- 保护复核：`D/resume-01/`、`D/review-01/{shared,legacy,samples,tests}.log` 对应 437 项 shared、116 项 legacy、8 项 samples、165 个其他测试，均通过。旧 `D/protected.sha256` 生成于 09:45:10，两份本地进度记录在 09:49:51/09:49:57 才更新，续接时仅这两项不匹配；当时核读后以 `D/resume-01/notes-before.sha256` 补录，未改写原清单。`D/review-01/frozen.log` 的 20 项 OK 是当时的结果，不要求恢复已停用的本地记录。
- `D/review-01/final-scope.txt` 记录恢复批结束时相对批前仅增加 Replay 测试文件差异，无暂存、空白检查通过。`P` 的起始清单承接三批合计范围；不把前批范围核验当成本次归档后核验。

## 3. C3-CLI-01：旧场景不漂移，候选只收输入

保留清单原有 7/8/9 个位置字段，追加可选 `currentWeaponId`、完整 16 槽 `hotbarLeafIds`、离线双槽 `pvp`。含命名字段的 `# scenario` 行记录实际装配、帧数与最终世界哈希；`compare-scenario` 对头部逐字比较，不套用事件容差。默认清单仍是原 37 场景，候选另用 `--manifest`。

以下为在 `AxmolFighter-Client/TestsHeadless` 下执行的关键命令模式。`CLI` 为 W 中程序，`name` 和 `crit` 分别遍历清单场景及 `min`、`max`；两轮 `round` 分别为 `first`、`repeat`。`OUT` 表示对应批次独立输出目录。精确参数、工作目录、日志和退出码见两份 `commands.jsonl`。

```sh
"$CLI" compare-scenario --all
"$CLI" run-summary --scenario "$name" --crit "$crit" --output "$OUT/$round/$name.$crit.summary"
"$CLI" run-summary --manifest data/weapon_candidates/scenarios.txt --scenario "$name" --crit "$crit" --output "$OUT/$round/$name.$crit.summary"
cmp "$OUT/first/$name.$crit.summary" "$OUT/repeat/$name.$crit.summary"
"$CLI" compare-scenario --all --manifest "$OUT/first/scenarios.txt"
```

| 核验 | 已记录结果 | W 下证据 |
|---|---|---|
| 旧清单 | `compare-scenario --all` 74 PASS；37 场景 × 2 模式 × 2 轮导出加 1 次比较，共 149 条命令 rc=0。74 组首轮、复轮、历史 golden 三方逐字节相同，TSV 与历史对照同字节。旧场景不含 WeaponSkill。 | `legacy-result-01/{commands.jsonl,matches.tsv,logs/compare.stdout,inputs.before.sha256,inputs.after.sha256}` |
| 清单边界 | 49/49 符合预期：12 个合法输入 rc=0 且各产 1 份摘要；37 个非法输入 rc=1 且无摘要。含字段重复/未知、数值越界、栏长/重复叶、职业/房间、PvP 副本及槽位错误。 | `invalid-01/results.tsv` 及各用例目录 |
| 候选重复性 | 6 场景 × 2 模式，两轮 12 对同字节，按仓外首轮清单比较 12 PASS。另将 `weapon_only min` 哈希末位 `…3a` 改为 `…3b`，`compare-scenario --scenario weapon_only --crit min --manifest <隔离负例清单>` 如期 rc=1，唯一错误 `Scenario header differs`。 | `candidate-01/{commands.jsonl,hashes.tsv,events.tsv,logs/compare.stdout,logs/negative.stdout}` |
| 离线行为 | `check.py` 只读核对既有输出，24/24 摘要通过；48 次 30060 施放均同帧正常结束，96 个同主指定根均在 +6 帧生成。52 条 stderr 拒绝只核实体、按键、原因顺序，日志无帧号。 | `behavior-01/{check.py,results.tsv,run.log}` |
| README 原文 | 把清单及 5 份脚本复制到仓外新 `OUT/first/`，以副本清单导出两轮并 `cmp`，再从首轮目录读摘要比较。原文脚本 rc=0，24/24 与候选输出逐字节一致，12 PASS。 | `readme-01/{readme.sh,stdout,stderr,exports/}` |

候选均为 class 1、职业 1、level 1、seed 20261223、AI 关闭。前五项为房间 2071501，末项为房间 30002 的离线镜像。下表是**当时**的最终世界哈希（各自 min/max 一致），不是摘要文件 SHA256，也不是迁移后的固定预期。

| 场景 | 实际施放帧与入口 | 世界哈希 |
|---|---|---|
| `weapon_none` | F25 Hotbar16；无武器入口 | `15aea4795b55afa3` |
| `weapon_only` | F12 WeaponSkill；普通栏全空 | `638c9fbfd7744e3a` |
| `weapon_first` | F12 WeaponSkill，F613 Hotbar1 | `853123865f69fd03` |
| `hotbar_first` | F12 Hotbar16，F613 WeaponSkill | `2f0a586f412b3f24` |
| `weapon_hold` | F12/F613 WeaponSkill；F640 松手后至 F1260 无第三次 | `0da98d1307d354c8` |
| `weapon_pvp` | 槽 0：F901 WeaponSkill、F2702 Hotbar1；槽 1：F920 Hotbar1、F2721 WeaponSkill | `22867056b0390c1b` |

按用户裁定，长按跨冷却重试是现有行为，不为此修改输入或核心。PvP 槽 0 的 F890 是按下，不是首发；四份 PvP 终局双方 HP 均为 7825，1900/300 是 x 坐标。CLI 摘要不直接证明共享运行实例、隐藏充能状态或交付队列，以下用实包组件测试补证。

## 4. 实包冷却与恢复：分批结果

E、D 均为独立 Release 构建，目标 `mugen_sim_tests`。关键命令模式为 `cmake -S AxmolFighter-Client/TestsHeadless -B "$B" -DAX_ROOT="$AX_ROOT" -DCMAKE_BUILD_TYPE=Release`、`cmake --build "$B" --config Release --target mugen_sim_tests`，再以 `"$B/mugen_sim_tests" --test-suite=<下表筛选>` 运行；`B` 对应 E 或 D 的 `build`。表中是各次独立结果，联合数包含焦点，不能累加成全量。

| 批次 / 结果路径 | suite 筛选 | 用例通过 / 断言通过 | 过滤跳过 |
|---|---|---:|---:|
| `E/before/result.txt` | `PackedWeaponReplay`（冷却批改前） | 2 / 2020 | 1352 |
| `E/focused-01/result.txt` | `PackedWeaponCooldown` | 4 / 567 | 1354 |
| `E/combined-01/result.txt` | `PackedWeaponCooldown,PackedWeaponReplay` | 6 / 2587 | 1352 |
| `D/focused-01/result.txt` | `PackedWeaponRecovery` | 3 / 110170 | 1358 |
| `D/combined-01/result.txt` | `PackedWeaponCooldown,PackedWeaponReplay,PackedWeaponRecovery` | 9 / 112757 | 1352 |

以上均 `Status: SUCCESS!`，两批焦点及联合命令均 rc=0。E 见 `configure-01.log`、`build-01.log`；D 的 configure、objects、build 均 rc=0，见 `build-step-01/{configure.log,objects.log,unchanged-objects.log,build.log}`。D 最终构建的 4 条 `FrameInput.h:154:5` 未使用参数警告为既有诊断。联合日志中的 4 条 `[E] resync snapshot deserialize failed`、1 条 `[W] resync frame 4 does not match snapshot frame 3` 在 E 改前即存在，属于原 `PackedWeaponReplay` 负例和包头不匹配测试，不是新增用例故障。

**冷却（E）。** 用真实 VFS、`bootstrapBattle`、逐帧 `World::tick`，只在脚本边沿提交槽位输入。武器 141007 / 叶 90052 / 技能 30060：PvE 武器与 Hotbar1、Hotbar16 与武器双向共享单个运行实例，冷却内拒绝不重置；独立长按用例核对重试和释放。离线 PvP 两槽分别持有技能簿和实例，开场 30000 ms、施后 60000 ms，核对 F900/901、F2701/2702、F2720/2721 等定点边界，非联网验证。

**恢复（D）。** 同一实包装配，职业 11，无地图、非 AI、PvE、seed 20261223、level 1，经正式角色出生入口建立世界，不直接写冷却或延迟队列。连续基准以完整合法单槽输入逐帧 tick 到 F1260。F12 唯一按下、F613 按住重试，均仅施放一次；两轮 20000 ms 定点 CD、单次充能逐帧核对，F612/F1213 仍有余量，F640 松手、F1214 恢复后不再施放。每次两条 180 ms cue 核来源绑定、配置序号、施放序号与剩余时间，F18/F619 分别按序生成 `2000300`、`2006000` 各一次。只在连续基准刚 tick 后用 trace 核对施放和归属；恢复及拷贝用反射状态、`EntitySpawned` 和 `SpawnRegistry.ordinalCounts`。

1. **快照**：在 F11/12/15/17/18/19/300/611/612/613/616/618/619/620/639/640/641/900/1213/1214/1215 共 21 处，顺次将真实 `World::serialize` 字节反序列化到新世界，核对字节并替换后续跑。
2. **回放**：`Replay` 内存编解码，核 `configSchemaHash`、内嵌 setup、完整帧与 `finalWorldHash`，从解码后的 setup 重建并按解码帧重演。
3. **权威纠错**：`RollbackSession` 确认至 F611，本地 F612 误松、F614 重按，预测至 F620，第二对根误在 F620 而非 F619 出生。`addConfirmedFrame` 补齐 F612–620 按住输入，`flushPendingRollback` 实际重推，3 个本地误预测，`rollbacks=1`、`maxDepth=resimFrames=9`。逐帧核对 F611–620 的 `hashAt` 与 `copyWorldAt`；探针核对包含 F18 双根的未交付前缀及重推每帧完整有序批次，F620 错误双根被撤回、F619 两根各一次，未调用 `clearEventsToPresent()`。

三路均逐帧比较技能簿、施法、输入历史、控制组件、表现事件及世界哈希，F1260 最终世界字节和哈希与连续运行一致。D 批前 Replay 源码 SHA256 `7d1b20045f849a685ec9d0ff3a352ced34ec83d4ca813fd4793b7f892fa86669`（`D/replay-before.sha256`）。`D/review-01/{recovery.diff,semantic-and-results.txt}` 记录：排除新增代码、头文件、默认值仍为 1 的可选序号参数和插入空行后，旧 suite 与辅助和 HEAD 一致；初次审计仅因插入空行修正比较归一化，未改产品。`D/{focused-01,combined-01}/rc` 均为 0，两个 `result.txt` 的 SHA256 依次为 `cbeefee9809f80fd5139683620fc457414ab684993b174070e833eb777eab627`、`844d755fb8511c9f7ed618f7b45f782a717e0ba0ea515e8360aff81a17dc2abe`。

## 5. 证据边界和下一步

本记录不把专项等同全量 Headless、规则检查、引擎/服务端重建、pack/verify、双端或真联网回归；内存编解码不证明磁盘回放 IO，未交付批次不证明 `Presented` 后的去重路径。未据此验收所有技能、PvP 禁叶、实机 UI、视频或召唤链。143028/K33000 玩法继续冻结，`guard-v4 STOPPED` 不绕过；主动测试按既定政策延至工程完成后的受控最终验收，结果仍缺失。

**下一步是旧身份原子迁移前的独立技术复核，不是直接删除。** 结合[旧身份恢复接受域](旧身份恢复接受域证据矩阵.md)、[快照与回放契约](snapshot-replay最终契约矩阵.md)和[新基线矩阵](WeaponSkill新基线矩阵.md)，核清字段与反射、事件写入、232/233 谓词、战斗聚合、Watch 撤销、GhostColor、版本及旧格式拒绝的共同边界。复核后按计划推进 P2 的 C3 迁移、版本与独立基线；后续 C4 按依赖闭包清理，C5 收口自有输入，C6 隔离生成并全量自动验证，C7 仅退役已证专用工具并复验。**本检查点不放行 C3 Gate 1，C4 Gate 0 仍 BLOCKED。**
