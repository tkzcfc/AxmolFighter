# C2 执行记录：保留规则与正式实战基线

**2026-12-23｜C2 按用户授权阶段放行，实战延期交接。** Gate 1 第 2/3 次复审通过，限离线整改与延期交接。以本次归档提交记录的子仓指针为准，核对后进入 C3。正式实战尚未验收，用户最后按[最终复测清单](最终复测清单.md)测试。

**C3 对比范围：** 仅用[已核离线基线](#三套离线汇合复验)及对应输入、场景摘要。Gate 1 首审不通过；整改后三套离线汇合及[仅四服与新库的 trial4](#首审后汇合与试验)通过。后续[隔离双端启动三轮均失败](#双端启动阻断与终局复证)，启动进程在确认挂载前退出，根因未定。[离线复核](#启动对照与离线房间复算)未打通正式采集链。未注册、未登录、未跑正式实战。

**启动时点：** 用户看完[具体方案](../C1/C2候审方案.md)后回复“继续”，C2 已启动。方案与 C1 资料中的“待确认”是交接时状态，启动时未授权删除、重导、修改异常值、变更产品契约或提交。

**最新执行约定：** C2 归档后先从内到外分仓提交，再由根仓记录指针和阶段资料，核对后继续 C3；C3–C7 的门禁和逐阶段提交约定不变。不得混入无关改动，不推送，不擅改产品契约或越界语义。授权原话见[实施计划](../../黑月切割与配置重构实施计划.md#当前状态与执行约定)，进度见[验收清单](../../黑月切割与配置重构验收清单.md)。

## 2026-12-23｜输入封存与独立复核

本节报告相对 `.slim/deepwork/c2-battle-baseline/`。`inputs.md` 记录取样时间（2026-12-22 23:23:00–13 UTC）、本地封存位置、复验与派生步骤。主会话另行独立复核：证据索引 **94/94** 项通过，原输入与母本 **15,372/15,372** 个文件一致。仅证明封存输入一致，不是构建、运行或实战结果。

| 封存对象 | SHA256 |
|---|---|
| `evidence.sha256`（记录、脚本、退出码） | `6b1f51b80698a8f310f696423bd2dfba176a80af63e4c07b933f7bb3d446c4a4` |
| `records/source.sha256`（母本文件清单） | `d5482379c5c8adde56d28742a74b180a992f9f6b5b6137bc87aa42191661d0fe` |
| `config.bin`（与 [C0](../C0/README.md) 同包） | `bfba0862958ca9d9eadfea74fd8a9ed85d86b7e30ea2925435c4138465df21ae` |
| `avatar.bin` | `fb197d46a3007556c0eda184f45edb402219308695fbe7569c7a8641b084bfeb` |
| `monster.btree` | `dcf8994bd2bdbe75a2c287d9170ffb836a3c9f091631a0b335de2cc85a9082a7` |
| `scenarios.txt` | `60e342635517fba7f7c3af91875a61d06b4959773d90658279d55092f5369d11` |

- **输入范围。** `records/` 保留根仓和子仓 HEAD、状态、暂存与未暂存差异、未跟踪输入及工具链记录；不能仅按 HEAD 复原。母本含 Client、Content、Server、Config、Tools 和 Editor 的 AI 树，不含完整 Editor/UI、外部引擎或依赖缓存。外部引擎另记版本和本地差异。封存前后 HEAD/status 一致，已核文件集、权限、无软硬链接及源与副本不共用 inode。
- **分项清单。** Content 10,547 项（含地图 924）、Lua 表 57 份（含 Game/Town 直读表）、AI 树 1、mugen 364、Headless 数据 116、golden 77（37 场景 × min/max 加 3 份文本）。C0 修复后 74/74 仅为比较点，本次封存未跑摘要比较。
- **复用边界。** 只复用源码和内容。18 个既有可执行文件仅留指纹，旧缓存参数不是本轮命令。静态构建路径相同不能证明客户端包内资源、服务配置或运行时挂载相同。母本不含服务配置和凭据，不得原地构建、运行或直接启服；Town 测试编译也需要隔离的 `town.toml`。

## 2026-12-23｜离线实测与正式包核对

**本轮未达 C2 技术门禁。** 以下为封存后各自派生的结果，非一次全链路运行。报告仍相对 `.slim/deepwork/c2-battle-baseline/`；以下 `B`、`R`、`C` 分别为 `/Volumes/Alice/OpencodeTmp/` 下的 `c2battle.cDFoXi`、`c2-rust.w4r1UN2M`、`c2-client.sHw4L1I9`。路径用于查证，不在证据目录原地复跑。下列指纹均为 SHA256。

### Battle Release｜battle-run.md

工作目录 `$B/src/AxmolFighter-Server`。母本与派生树校验后仅叠加 `battle/tests/party_dungeon_test.cpp`、`battle/tests/battle_room_test.cpp`，使用离线 spdlog v1.14.1。`$B/commands`、`exits` 和 `configure.log`、`build.log`、`suite.log`、`boundary.log` 对应以下四步，均退出 0。主会话复核 `$B/run.sha256` **18/18** 项，索引指纹 `378d7dd2e04e57dbec3a93b99494a5120479cf7d7bf69252fbb3652c909d0a30`。

```sh
cmake -S battle -B battle/build -DCMAKE_BUILD_TYPE=Release -DFETCHCONTENT_FULLY_DISCONNECTED=ON -DFETCHCONTENT_SOURCE_DIR_SPDLOG="$B/spdlog" -DCMAKE_DISABLE_FIND_PACKAGE_spdlog=ON
cmake --build battle/build --config Release --parallel 2 --target battle_server battle_tests battle_rejoin_boundary_tests
./battle/bin/battle_tests
./battle/bin/battle_rejoin_boundary_tests
```

| 相对工作目录 | SHA256 |
|---|---|
| `battle/tests/party_dungeon_test.cpp` | `0dd623bfde0f314b85e9d8438ffc6c045f595a808737508a30c617ef077363b7` |
| `battle/tests/battle_room_test.cpp` | `730dbcf8694b94dc6e7f057027a92acf4e16a42501eb39eb38421ca5432cf2f5` |
| `battle/bin/battle_server` | `f53b5d2ec2d7f6e7892e85fe7cf0b50c90270cef52a1dd5ee7f1b0d124ea5ca4` |
| `battle/bin/battle_tests` | `6eb657439f3f3afcaa0f45d221d160ed27edb9333599603deb2e32aaff541435` |
| `battle/bin/battle_rejoin_boundary_tests` | `33ce8db4e281d4860e321405fc5c535a72b3deddb2b7701394176cc9c9f6d380` |

两套无过滤，分别 **1,478、35 条 PASS 断言**，不是场景数；无失败、跳过或忽略标记。`suite.log:2` 确认测试挂载 `$B/src/AxmolFighter-Client/Content`，配置与封存同包。`boundary.log:1–35` 验证 RPC 边界（含畸形请求和非 Game 来源），不计为宽限计时覆盖。

- **D19 组队**（`suite.log:684,869–878,886–898`）：首 tick 前拒重入；切入 FinalBoss 后队长掉线，余员从快照回放，下一帧仅移除一次，逐帧 hash 与权威端一致，自动拾取完成后才胜利。另测三次复活后再团灭失败。两路及下述防守失败均只发一次 60002，保留初始全员名单，最终确认后仅在线成员收到 End，结束不重复。
- **保护目标**（`suite.log:853–860`）：正式配置 1306 首波前两名英雄存活且仍可复活，友方 Athena 死亡完成触发 `FightFailure`，随后判负并验证失败结果 60002。这是受控的 Battle 测试，不是敌人自然击杀、完整波次或联机结算实测。
- **D20 决斗**（`suite.log:174–178,187–196,202–207,214–221,304–306`）：等待第 600 次回调无人 Ready 则 Abort，单 Ready 则开局；离线保留已有 Ready。等待和转态不扣 Running 宽限。离线第 1,800 次仍运行，此时可重入换路由，重新 Ready 收当前快照，旧 Offline 不影响收帧；未返回则第 1,801 次在模拟前唯一判负，结束帧为最后模拟帧。另覆盖二次掉线、重复通知、双方同 tick 到期、过期与回收拒入。这里计的是房间固定步长回调，不证明墙钟时延或真实服务调度。

**原版反例（修正前）。** `rejoin.md` 记录：若在 WaitingReady 完成改绑且新 Ready 早于首次开局，Battle 首次 Start 为 `resume=false`，不补快照（`BattleRoom.cpp:753–758`；`suite.log` 命中 `rejoin before initial start needs no snapshot`）。选角重入的客户端带 `rejoinIdentity`，收到非 resume Start 会立即判定恢复失败；只有合法的 resume Start 才会进入等快照状态（`Source/ui/battle/NetBattleMode.cpp:141,179–182,243`；补测后 `Tests/NetBattleRecoveryTest.cpp:944–954` 为拒收用例）。这是两端原版行为对照，不是本轮正式客户端复现；不能用 Running 重入或已开局后的迟到 Ready 成功来证明该组合兼容。

### Rust 工作区｜rust.md

工作目录 `$R/src/AxmolFighter-Server/game`。前两次预编译分别因缺离线 Git 对象、缺 Town 编译夹具退出 101（`$R/attempt1/`、`attempt2/`）。补齐锁定对象并从封存 Server HEAD 提取已提交的 `town/town.toml` 仅供测试后，`cargo test --workspace --locked --offline --no-run -j 3` 退出 0。随后只叠加 `game/src/game_shared/tests/` 下两文件，执行 `cargo test --workspace --locked --offline -j 2`，退出 0。主会话复核 `$R/party-run/manifest` **10/10** 项；该目录保留 `command`、`cwd`、`cargo.log`、`cargo.status`、`overlay.diff` 等。

| 对象 | SHA256 |
|---|---|
| `party_result.rs` | `23fc30d35621c58de2bb8f8835c9ba998caf517a37612f69000db5e6f4b4d033` |
| `party_return.rs` | `baa39c5649c84c78245a2c4078793e06b865c6a1ed1662e9327568d0d4e93359` |
| `party-run/manifest` | `4bdf8ce41ac6cd67c5ed6e0ad370e8817014477362bdfd611e200a28155d3d58` |
| `party-run/cargo.log` | `24f3574dd361e5ccb74fe240e230017dc7f377403635f4c22a02aeeaaa302ebc` |
| `party-run/before.sha256` 与 `after.sha256` | `48d7063a3fa569bc95c5a07b72a1b3ea222c0ac69ac33d4893238c64cf678f5b` |

**427 通过、0 失败、9 ignored**（均为 Game PostgreSQL 测试，未执行）。输入和协议差异均为空。D19 的 `party_result` 8/8、`party_return` 3/3；新增四项均在前者，覆盖失败仅认领一次且重试 Town 不重复解绑、胜利结果须含离线队长但只送余员返城、跳过重选队长的新会话、全离线清局且无人返城。未接库、未启服，不是 Battle → Game → Town 联调。

### macOS arm64 正式客户端｜client-build.md

在 `$C` 隔离环境以 `sandbox-exec -f build.sb /bin/bash build.sh initial` 调用 `$C/AxmolFighter-Client` 下的 `pwsh build.ps1 -Platform osx -Config Release -j 3`，`_AX_TESTS=OFF`，全新构建退出 0。`$C/logs/initial/` 保留 `build.log`、`exit`、`deliverables.sha256`。`python3 -B verify.py initial` 首次因误查 Xcode 成功字样退出 1，改核包装器成功行及构建退出码后退出 0（`verify.log`、`verify2.log`），未重建或改包。

正式包为 `$C/AxmolFighter-Client/build/bin/AxmolFighter-Client/Release/AxmolFighter-Client.app`。主会话将冻结 Content 与 `Contents/Resources` 逐文件核对，**10,547/10,547 一致**，含上表两份 bin；与整包清单的 10,615 个文件不是同一统计范围。**正式客户端未启动**，不证明运行时挂载或双端一致。

| 对象 | SHA256 |
|---|---|
| `Contents/MacOS/AxmolFighter-Client` | `e4d857dec48c7c66716538f3e4e5518d5984ea7fb644514e487e9dfc2e91b40f` |
| `logs/initial/AxmolFighter-Client.app.tar` | `f5040b09f584181cadb216d7e9919d372b9fb897091dfece86a31df861bd9abf` |
| `logs/initial/app.files.sha256` | `4b672f54b87dc0f4b092ca574e2a2d56cdcf2d6ea24966e15cea0fc9bd7db90c` |

### 现包双 CD 只读复核

主会话独立运行[五条能力越界](五条能力越界.md)中的探针（含源码、编译命令与输入路径），退出 0，`battle_ability` **854 条**，包哈希未变。210830、210840、210850、210860、210870 的 `cd.raw` 与 `cdPvp.raw` 均饱和到 `INT64_MAX`，仅这五条 `intervalSec.raw=7726618127957491712`。周期转换没有同样的范围保护，Release 有符号溢出为未定义行为，现包正值不能当作转换契约或禁用证据。与 D27 原 58 项分列，保留现包待裁定；本轮未 pack、重导或改值。

## 2026-12-23｜引擎选集、Headless 首轮与环境复查

### 引擎 Release 最终稿｜engine-run.md

`T=$C/test`，独立派生测试工程，`_AX_TESTS=ON`。在 `$T` 先执行 `bash isolated.sh task.sh round1 fresh`，中间稿仅构建留档、未运行；最终两文件覆盖后执行 `bash isolated.sh task.sh round2 incremental`，工程内目标命令为 `cmake --build build --config Release --target AxmolFighter-Client_test --parallel 3`，退出 0。主会话核实两份最终测试文件与实跑输入一致，`round2/build.log:671,724` 有两个 `CompileC`，`:776,799` 记录重新链接和成功。`$T/evidence.sha256` 自身 SHA256 为 `5096c567930f8e34010c676f47345b1ebd731b1a6d788228475e5703a4c2f8fd`。

| 最终输入或产物 | SHA256 |
|---|---|
| `Tests/BattleEndingFlowTest.cpp` | `253a21f023d98d4967fd02e7f010a18710d7d4969ecb4b7165f8b240fabd7a8d` |
| `Tests/NetBattleRecoveryTest.cpp` | `0964888fe9c6313aa76ffc27c1de772ab45bb6aa788e12651ad6e6827a279ed4` |
| `AxmolFighter-Client_test` 实跑可执行文件 | `f4d04ad419606424494b4a6d1ea32db18cc60f024df3cd9cb4aa4fe1012df6d3` |

从 `$T` 分别执行 `bash isolated.sh run.sh round2 suites` 和 `bash isolated.sh run.sh round2 returns`，均退出 0。主会话复核 `round2/{suites,returns}/doctest.xml`：八组选集 **121/121**（22,545 断言），返城专项 **7/7**（227 断言）。各注册 604 例，分别过滤 483、597 例，匹配后跳过均为 0；不是全量。`run.log:9–12` 核实测试包资源及各自独立写根，未启动正式客户端。

`round2/suites/hits.tsv` 对应 `NetBattleRecoveryTest.cpp` 最终稿：

- `:403`（63 断言）：合法 resume Start 后等待匹配的帧零快照，恢复后接受首个确认帧。`:944`（37 断言）：帧零非 resume Start 不能开启重入，立即拒收。
- `:552`（77 断言）：Running 组队失败收到 Abort 后仍可排队输入，直到匹配的 1424 返城才取消投递，重复推送不新增待返城。这是原版客户端行为记录，不证明 Abort 本身完成收尾。

**版本边界：** 上文 Battle 的 1,478/35 条断言来自封存原版生产代码叠加测试。引擎选集分别验证客户端接受与拒绝的条件，不证明原版 WaitingReady 首开局发出了合法恢复包。修正版独立重建及跨端文件验证见下文，不沿用原版结果。

### Headless 首轮与 CLI｜headless-run.md

`W=/Volumes/Alice/OpencodeTmp/c2-headless.LByKyM`。主会话复核首轮索引合计 **578 项**及 **74 份实际摘要**。`$W/r1/overlay.tsv` 记录七份测试输入，`r1/commands.jsonl`、`cli1/commands.jsonl` 记录命令、工作目录及退出码。可在 `$W` 用 `shasum -a 256 -c scripts.sha256 r1.sha256 cli1.sha256` 复核。

| 首轮索引 | SHA256 |
|---|---|
| `scripts.sha256` | `5162cdc64163aeb63cf64a9e44024550968ee4ecc9e2c8f7b6752c2915925ebe` |
| `r1.sha256` | `10e9318846331a359919037ead292261cf61de8a44e4d9289bf480b60fb0a433` |
| `cli1.sha256` | `d81de8ef1cf4caee58ae977e1b4a0ab0648199e60c9133d09c23ef566708412c` |

派生 Client 下 `pwsh TestsHeadless/check_rules.ps1` 退出 0、无输出。`cfg` 分别为 Debug、Release，`cmake -S TestsHeadless -B "$W/build-$cfg" -DAX_ROOT="$AX_ROOT" -DCMAKE_BUILD_TYPE="$cfg"` 和 `cmake --build "$W/build-$cfg" --config "$cfg" --target mugen_sim_tests -j 2 -- -k` 均成功。**首轮无过滤全量均退出 1**：Debug 1,306/1,307，Release 1,307/1,308，均无跳过。驱动 `r1.exit=0` 不是套件通过。

两配置唯一失败均为首轮 `CastConsumptionTest.cpp:211`，各 3 条 RNG 断言（`r1/Debug-full.log:40–49`、`r1/Release-full.log:45–54`）。分阶段诊断确认测试误将选择后的两抽状态用于提交后：AI 抽 88、13，状态 hash `10093542066723025393`；首次提交片段 110800 的 Buff 101 准入另抽 68，状态 hash `13638985772508065113`，再次请求不变。已修正测试，分别构造两抽与三抽预期，核对 Added 次数 0→1→1 和重复请求幂等，不是生产 RNG 修复。**修正后双配置全量复跑另录**，不覆盖首轮失败。专项依据见[施法与保留链](施法与保留链.md)、[命中与冻结](命中与冻结.md)、[确认帧与回放](确认帧与回放.md)。

Release CLI 在派生 `TestsHeadless/` 执行 `mugen_sim_cli compare-scenario --all`，74/74 PASS；按 37 场景 × min/max 分别执行 `mugen_sim_cli run-summary --scenario <name> --crit <档位> --output <路径>`。`cli1/actual/` 逐份对派生 golden 和历史 actual 均无字节差异，`cli1/summaries.tsv` SHA256 为 `a69942f03d8d2e2a0f7836eddcafeddf78ea2bd1dce2768b20f2f953a06562a6`。另与 C0 修复后 07 日志核对 74 行 PASS 一致；历史 actual 不等于 07 当次导出。

### Headless r2 双配置终验｜headless-run.md:38–51

在 `$W` 执行 `python3 -B rerun.py r2`，沿用首轮规则检查、配置、构建及无过滤全量参数。主会话复核 `r2/overlay.tsv` 七项，较首轮仅 `CastConsumptionTest.cpp` 变更，最终 SHA256 `c9c3e9acc4dca32da115155b78b65898d1f102a90088d45a9da99011229b8542`，未改生产代码。`r2/{before,after}.log` 核实派生树 15,376 项（母本 15,372 项加 4 个新文件），无额外变化。

`r2/commands.jsonl` 15 条命令均退出 0，`r2.exit=0`。主会话核实 `r2/{Debug,Release}-build.log:3,36` 两配置均实际重编 `CastConsumptionTest.cpp` 并完成目标；`r2/hits.log:1–20` 各配置的 10 个新增用例各列出一次。**两配置全量均 0 失败、0 跳过**，首轮测试预期差异已闭合。

| 全量日志 | 用例通过/总数 | 断言通过/总数 | 可执行 SHA256 | 日志 SHA256 |
|---|---:|---:|---|---|
| `r2/Debug-full.log:4612–4614` | 1,307/1,307 | 2,152,626/2,152,626 | `0f019ff5c53705e8785261896b0921cbd7c8852ea56c7e27bb26280ccba7ea95` | `7ac6708c4a08618fbaae5a49f4a9ff8ee29b6f880e632983a5c384975a4929d6` |
| `r2/Release-full.log:4617–4619` | 1,308/1,308 | 2,152,726/2,152,726 | `122921d88d5858ba3bd928f705245ad17eb084b7d169f141db91a38bb2893ab1` | `8701e4b315957242e24a8d14fe1baacbf3e1ca3b6370fe7be9935e8c0804952b` |

主会话复核 `r2.sha256` **45 项**、旧索引 **578 项**及 **14 项二进制与输入指纹**。在 `$W` 执行 `shasum -a 256 -c r2.sha256` 退出 0，索引自身 SHA256 `33ce9954115c8814459262e4b97f6464f2408de6ced49423912637b7cc553dd2`。`r2/old-audit.log` 确认旧证据未覆盖；CLI、Release 缓存、两份 bin、场景清单和 C0 07 指纹一致，沿用 `cli1` 的 74 份摘要，r2 未重跑 CLI。房间专项见[房间与结算](房间与结算.md)。本次终验仅覆盖 Headless，不验证 Battle 重入修正版或正式联机。

### 首审前隔离条件核查（历史）｜preflight.md

只读核查发现 `scripts/run_server_pg_tests.py:22–31,83–84` 预期 8 项，当前 Game 有 9 项 ignored，差项为 `hotbar_sixteen_slots_postgres_save_restore_and_profession_defaults`。若列举成功，全等检查会在建容器前阻断；**未运行控制器，8/9 是清单不符，不是通过率**。该控制器只供合成测试，不提供正式登录库；运行这 9 项也不是正式登录前置。

核查时尚缺独立登录空库及宿主连接身份核验、隔离四服与仅指向本轮 Gateway 的双端环境、独立用户域和写根、并行操控、按端和阶段断线、仅目标窗口录像及权威确认帧取证。后续 trial4 另用原生 PG，未使用上述合成测试控制器。

## 2026-12-23｜决斗重入修正版与跨端文件验证

**离线验证通过，非正式联机。** [决斗重入](决斗重入.md)记录原版反例、修正版投递顺序、三项计时边界和逐包对照。以下报告相对 `.slim/deepwork/c2-battle-baseline/`，证据根均在 `/Volumes/Alice/OpencodeTmp/` 下。

### 独立 Battle Release｜battle-fixed.md

`F=c2battle-fixed.oa3bzbvE`。从封存母本另派生，仅叠加 `BattleRoom.cpp/.h`、`BattleTypes.h`、`battle_room_test.cpp` 和 `party_dungeon_test.cpp`。在 `$F/src/AxmolFighter-Server` 按原版四条命令使用新目录及 `$F/spdlog`，全新配置、构建三目标、运行两个无过滤套件均退出 0。`$F/run.sha256`（30 项）自身 SHA256 `883589cc5946d9ab5815ad48c7d0a69f118293f2b890f92d19bfe789b7760ee4`，输入与产物见 `overlay.sha256`、`products.sha256`。

主会话核实 **1,508/35 条 PASS 断言**，无失败、跳过或忽略标记。`suite.diff` 对原版 1,478 条新增 32、替换掉 2 条旧预期；首个断言输出差异为序号 89（普通首次开局不发快照），不是失败。`boundary.diff` 为空。`suite.log:188–218,252–273,293–298` 覆盖 Running 宽限、单槽和双槽等待期重入；`:725,896–901,915–919,921–939` 复核 Party 拒重入、保护目标失败、余员胜利、复活耗尽和冻结名单。

### 同探针两轮与客户端消费｜bridge-server.md、bridge-client.md

1. `D=c2bridge-server.vht3CzOC`。同一探针用 `python3 -B run.py <对应的 battle/build> old old` 和 `fixed fixed` 分别重链两版 Release 产物，编译、链接、运行均退出 0。直接保存 `IBattleSender` 回调的 protobuf 字节，无网关封装。主会话核实 `old/`、`fixed/` 输入输出索引 **35/35、36/36** 项，`transfer/` 交接 **5/5** 件：原版 `old-start.pb` 与修正版 `start.pb`、`snapshot.pb`、`frames.pb`、`hashes.txt`。`transfer.sha256` 自身 SHA256 `cda1edf7911fa4542aeb7af89dd7d70dc861466aa32a18dcdf56cb3936614970`。
2. `P=c2-bridge-client.bTvGftai`。仅在独立测试副本加入探针，`bash isolated.sh task.sh build-log fresh` 重新构建，`bash finish.sh` 运行 `C2RawBattleBridge`，不启动正式客户端。主会话复核 `sources.sha256` **7 项**、`artifacts.sha256` **12 项**、`run1.sha256` **14 项**；运行索引自身 SHA256 `3a8cf6f2985c18e43dd594bc60b6119424c59851ea7d5c95d0b00b2a1c5cdaad`。`run1/doctest.xml` **2/2 通过，105＋40＝145 条断言全通过**，其余 604 例过滤，测试、运行及启动脚本退出均为 0。
3. `run1/run.log:125–149`：两个独立夹具将原始字节送入 `PushAgent::dispatchPush`。旧 Start 被拒，未启动；修正版仅重入槽收到 `resume=true` Start 和紧随的帧 0 快照，下一 tick 收首确认帧。两轮权威世界与修正版客户端 **H0=`847036560095845624`、H1=`12970354565046032198`，无首差**。客户端预测已到帧 5，比较的是 `hashAt(1)`，不是预测当前帧。普通槽仍收普通 Start，无快照。未改协议、接纳条件或计时。

**工作区复核时点：** 主会话核对八仓 HEAD 与暂存区均未变。相对 15,372 份母本，12 份文件有修改，另新增 4 个测试文件。Content 10,547 项、golden 77 项、Lua 57 份、btree 1 项、mugen 364 项均未变化。这是输入差异记录，不代表工作树干净或阶段已提交。

## 首审后汇合与试验

**截止 2026-12-23 trial4。** `gate1-review.md` 记录 C2 Gate 1 首审不通过：缺正式实战闭环；组队运行中 Failure 以 Abort 下发，已分槽客户端拒收，匹配 1424 返城不能证明展示过失败终帧；原组队轨迹止于移除参与者，未覆盖真实终局。首审未发现[决斗重入](决斗重入.md)修正引入新的确定性分歧。下列补证不改首审历史，也不是门禁复审通过。此前 Headless r2、引擎 round2、Battle 修正版和跨端文件探针分别保留，不能与下列轮次合并计数。

### 三套离线汇合复验

- **Headless**（`headless-gate1-r2.md`）：`sh launch.sh gate.py`、`focus.py`、`audit.py` 各经启动器执行，`logs/commands.jsonl` 27 步均退出 0。七件输入相对旧 r2 仅 `AuthorityTraceParityTest.cpp` 更新。规则通过；`logs/{Debug,Release}-full.log` 无过滤、无跳过，Debug **1,308/1,308**（2,154,177 断言）、Release **1,309/1,309**（2,154,277 断言）。新 CLI `compare-scenario --all` **74/74**，比较日志与旧 cli1 同哈希；`logs/cmp-old.tsv` 逐份核旧 74 份 actual 与本轮 golden 同字节，非重新导出。
- **终局边界**（`terminal-parity.md`、`focus.out`）：保留组队 37 帧截点，另以决斗真实超时终局核直跑、预测纠正、帧 30 失配恢复、同帧命令顺序和文件回放至精确终帧。专项观测 E=65，H[E]=`5851880044037902938`，不是固定金样。汇合轮双进程并发各命中 1 例、1,553 断言，哨兵未变，无回放残留；不能据待交付事件认定画面已展示。
- **引擎 Release**（`engine-gate1-r2.md`）：`bash isolated.sh task.sh final fresh`、`bash finish.sh`；`final/{suites,returns}/doctest.xml` 各注册 608 例。八组选集 **125/125**（23,595 断言），返城 **7/7**（227 断言），匹配后跳过均为 0，非全量、未含跨端文件探针。`NetBattleRecoveryTest.cpp:567,583,964,1012,1035` 区分开局前 Abort 与运行中失败：后者仍 Playing、HUD 推进，返城前两包交接、匹配 1424 后取消后续交接，非网络送达。另验第 15 秒先冲刷快照与仍延迟超时、普通迟到 Ready、确认 hash 失配重同步后下一确认匹配。原选集未丢例，新增 4 例，已有用例断言差异见 `final/assert-delta.tsv`。
- **Battle Release**（`battle-gate1-r2.md`）：新目录按修正版四步配置、构建三目标（`--parallel 3`）及无过滤运行，均退出 0。`suite.log` **1,598**、`boundary.log` **35** 条 PASS 断言，无失败、跳过或忽略标记。对首审修正版主套件 +91/−1，序列首差第 276 条，RPC 序列不变。`:448–455` 验同槽同帧限频、不同槽独立、F+29 拒绝及 F+30 放行。`:915–1037` 验 1306 保住目标、四种末敌与目标死亡竞态，以及 409/602 各自有敌跨限和提前清敌。九路均两份 End、唯一 60002、最终确认与 `end_frame` 对齐。防守和早清为受控伤害；不代表正式操作通关。另见 `scheduler-boundary.md`：禁网探针 0/450 ms 阻塞两组去除采样时间后 105/105 一致，未补墙钟停顿，不是实际服务负载试验。

### 隔离新库与四服短时试验

**制品不能混用。** `services-build.md` 的 Gateway、Game、Town 来自 `services.TqwAcZZL/target/release/`，用 `cargo build --release --locked --offline` 构建，未重新生成协议。`trial4/stack.py:13,21` 固定的是首审时的重入修正版，**不是**上述汇合版。两版 `BattleRoom.cpp/.h`、`BattleTypes.h` 指纹一致，叠加的两个测试文件不同；不能把服务运行记录归给另一二进制。

| Battle 制品 | `battle_server` SHA256 | 证据用途 |
|---|---|---|
| `c2battle-fixed.oa3bzbvE` | `e9bdaf32668ad083290c54014de45598d84594523b13f683c56b27f5a2630f2d` | 1,508/35、跨端原始消息导出、trial4 实际启动 |
| `c2battle-gate1-r2.z9DyO2nC` | `3210f0b092b6037f3c411e03d50cacf80bfedd6c632cc2af541edd0b7d5ceeca` | 1,598/35 离线汇合，未用于 trial4 |

`pg-isolation.md`：原生 PostgreSQL 16.16 仅使用私有 Unix socket、SCRAM、无 TCP。首轮普通角色核验失败后已清理；修订后仅管理员查受限设置，业务库所有者不提权，正常退出和主动抛异常均验证回收。与 Rust 的 9 项 ignored 无关。

`stack-live.md`：每轮独立新集群、空库与角色。trial1 等 Gateway 就绪超时；trial2 发现 Darwin `lsof` 的 fd 字段未匹配；trial3 稳定复查通过但 Gateway 停止超时被强停，三轮均退出 1。trial4 停止期间继续消费 PTY 并检查注销、停止标记，未据此断定上轮根因。

**trial4**（01:11:19–01:11:44 UTC，历史命令 `/bin/bash launch.sh trial4`，退出 0）：`trial4/events:1–9` 核四个 Release、10,547 项 Content、57 表、12 份 SQL，在 Gateway 与 Game 启动前分别验空库。Gateway 独占 `127.0.0.1:49761/49762`。`:10–29` 核 Game/Town/Battle（服务 0/2/1、实例均 1）双侧注册、回环连接配对、表加载与 Content 挂载；Game 的 Unix 描述符与 PG 会话交叉核对，12 项迁移版本、成功位与 SHA384 一致。`:30–38` 稳定至少 5 秒复查后按 Battle → Town → Game → Gateway 顺序正常退出，三项注销、监听释放及 PG 回收已核。未启动客户端、未创建游戏账号，不证明业务路由或长期稳定性。

### 双端启动前边界

`loopback-build.md`、`framework-delta.md`：隔离副本仅改 `AppContext.cpp:31–32` 默认端点为 `127.0.0.1:49761`，全新 arm64 Release 正式入口（`_AX_TESTS=OFF`）。主程序 SHA256 `491ee8276ac6540fdbce416fd54a2e709d676827ba957254ea8015b86a75550e`，归档 `logs/initial/AxmolFighter-Client.app.tar` SHA256 `cc6b8967ee01a5ba4f761f7bfc7227972a7570608561f0779880143549504bec`。冻结 Content 10,547 项与原包 Resources 10,609 项分别一致。除主程序外，`soft_oal` 实体及其链接所指同一库差 48 字节（16 字节链接 UUID、32 字节对应签名页哈希），代码与数据一致，非整包同字节。两端应核同一回环归档，不与原包混用。

`client-prep.md` 仅为封闭离线自验：核全包 10,615 项、固定端点和策略，用合成记录验证独立写根、连接配对与清理。`handoff()` 拒绝交接，未接入同进程四服与 PG 租约；trial4 未调用客户端回调。真实沙箱、双端挂载和写入、进程与 Gateway 反向连接、登录页画面、账号及操控均未验。端点静态检查不等于运行时连接证明。

### 可复验索引

底稿位于 `.slim/deepwork/c2-battle-baseline/`。以下路径相对 `/Volumes/Alice/OpencodeTmp/`；在各自证据根只读执行 `shasum -a 256 -c <索引>`，列为**索引自身 SHA256**，不在旧目录重新运行控制器、服务、构建或客户端。

| 证据根 | 索引（项数） | SHA256 |
|---|---|---|
| `c2-headless-g1r2.682PsB0b` | `index.sha256`（82） | `15391b4b1876444734d25a077136ee5a5f9cbfec42dfaca9a1a92b7343162188` |
| `c2-client.sHw4L1I9/test/gate1-r2.jbgJKEOy` | `review.sha256`（5） | `e92ea1f4c5eaca5ac657d0cc944415b0faafd91f9e032144f7eaa85fc0bee9dc` |
| 同上 | `evidence.sha256`（45） | `2c444ea160e44a0ed697449b307b440866eb9e79aa4db118edba0d658d3e99af` |
| 同上 | `final/inputs.sha256`（12） | `a6730fb1a08122d585e2a7124bb5da99dc1cff0090bffce1c53588b9f6c17666` |
| `c2battle-gate1-r2.z9DyO2nC` | `run.sha256`（30） | `29f9438736bb85b9e2d4fbc2d14241bfd9b832255bfd238c8f00cffab5fe458f` |
| `services.TqwAcZZL` | `evidence/manifest`（另核 `evidence/binaries.sha256`） | `f0c037b28e20ca9b93cce7f3d16ae1e95331665411df83266ea040985633a8c3` |
| `c2pg.wlOb8WQK` | `evidence.sha256`（7） | `7aff9168bef9ac020f53353bbf9cc0c1b2b93773aec6e4479bbf4601dc1785f8` |
| `c2live.P7QBZfNB/trial4` | `manifest`（8；trial1–4 各自目录共 32） | `d1ec6369272c3f1e0b2260e0b1ecaa26f8527924ba48eddcbaa9321139f4b77c` |
| `c2-loopback.ZEMf9kxe` | `logs/initial/review.sha256`（5） | `2dbee8644e5c984fdeb85e2aac951475757b292be698b641499d8bff893bf37e` |
| `c2-fw.c6Mti7se` | `manifest`（9） | `b17e5f98ba9d4f11700b16dcf33a2e7efa53b6fb897f6d4287f770619d241ea5` |
| `c2client.kAbju1` | `review.sha256`（4） | `8c98143be08f851fd55d9cb526103b38042d45e4a93de4eb07643f21d0b42d2c` |

## 双端启动阻断与终局复证

### 隔离双端启动｜client-live.md

**双端 trial1–3 与前述四服 trial1–4 属于不同试验。** 四服 trial4 没有启动客户端。双端轮次从其控制器和离线准备版派生，接入同进程就绪回调。每轮核固定回环 Release 包 10,615 项、独立 A/B 写根、新 PG 16.16 空库、Game 私有 socket 和 12 项迁移、三后端双侧注册及服务挂载；稳定至少 5 秒复查通过后才尝试启动客户端。预建写根不等于客户端实际挂载。

历史命令为在 `/Volumes/Alice/OpencodeTmp/c2pair.g9rqBMXV` 下执行 `/bin/bash launch.sh trialN`。三轮控制器均退出 **1**；已启动的客户端进程均返回 **−6（SIGABRT）**。各轮在对应子目录以 `shasum -a 256 -c manifest` 只读核验，各 10/10 项通过。下表为 2026-12-23 UTC，指纹为各轮 `manifest` 自身 SHA256。

| 双端轮次 | 启动与停止位置 | 索引 SHA256 |
|---|---|---|
| trial1 01:19:37–01:20:17 | A、B 各启动一次，下次连接核验时存活检查失败，两端均已退出。 | `1fb8d499e8f3a2f41e2c456da76d1a3333e12356143e436dc700644bd1218d08` |
| trial2 01:21:45–01:22:11 | 增加内存固定类别匹配，未命中；启动 B 前复查发现 A 已退出，未启动 B。 | `fcc9da99fb736756869be3dcb5bebd9a66fd5721c4ece69dab788d2361913e34` |
| trial3 01:23:54–01:24:23 | 增加系统目录元数据及系统库只读许可并重新固定策略；A 在同一阶段退出，未观测到 PTY 数据事件，未启动 B。 | `d81638af4c2a36dd48e123a212079e43613ed54e9b227424ade876045a37f2fa` |

`events` 首条 `BLOCKED` 是回收时发现读取线程失败；异常链中的 `network` 是存活检查位置，**不能据此诊断为网络故障**。现有证据不足以区分启动器、系统加载、框架或程序内部原因。未证明进入应用主入口或显示登录页，也未确认资源与 Documents 挂载、`UserDefault.bin` 可写描述符及 inode、两次稳定的双端 IPv4 连接与 Gateway 反向配对。六个预期写根均未发现该文件，未读其内容。

每轮均逆序回收已启动客户端；Battle、Town、Game、Gateway 依次正常退出，三项注销、进程组消失、端口释放、PG 进程与运行树清除均已核。**30 项文件核验通过是留证完整，不是启动通过。**

### 最终 Release 终局复证｜确认帧与回放

见[确认帧与回放](确认帧与回放.md)。旧 focused 两例和汇合全量、双进程结果各自保留。以下值取自 `/Volumes/Alice/OpencodeTmp/c2-terminal-proof.poRolqLi` 的最终禁网单例 `success.log`，不是从旧轮次推算。复制汇合 Release 可执行文件（SHA256 `0250fdbe975d8c7b081451316e977149d43f0b00cb8e798bf4d5e93f6363018b`），未重编或插桩；仅过滤 `AuthorityTraceParity: real duel outcome seals the exact confirmed frame and file replay`，开启成功断言输出。`success.exit`、`proof.exit` 均 0，**1/1、1,553/1,553**，过滤 1,308 例，无回放残留。`index.sha256` 自身 SHA256 `b8fcf3c5c4d0efedf77f5a8b4b997b2791a3b5ace01119ecdb536c292c6ff487`，`shasum -a 256 -c index.sha256` 已核 11/11 项。

`success.log:4144–4150,4570,5050,8134` 记录帧 30 失配恢复及 34、38、E 三次纠正。`:8206–8277` 核预测头超出终帧仍拒取 E+1，精确历史帧与文件回放尾 hash 一致：**E=65，H[E]=`5851880044037902938`**。截至 E 共 10 个待交付事件，有序摘要 `11018296998007628558`，唯一 `PvpRoundEnd` 为超时（reason=1、winnerCamp=0），重传后批次摘要不变。组队帧 37 仍是人为截点。决斗未调用呈现器，不能证明正式同局两端 `Presented`、HUD、结算或联网恢复后仅展示一次。

### 实际操作与取证限制｜control-path.md、window-preflight.md

- 仅在无私人内容的专用交互测试会话中考虑人工操作。单人轮换焦点是候选路径，须让两窗均可见且未最小化，松键后切换，先实测失焦端持续在线且确认帧推进、回焦能恢复操作。失焦释放按住状态，最小化可能停调度，二者都不能代替断线。Party、Duel 无本地自动接管；需持续并行操作时另配独立输入环境。
- 屏幕捕获、事件发送和辅助功能的只读预检在当时调用上下文均为 true，不代表工具获准、已有双焦点或已完成录制。双端同步取证须分别锁定目标单窗并对时，排除凭据、其他窗口和音频；切窗轮录、整屏后裁均不能替代。没有专用桌面、单窗条件或需新增权限时停止，不使用私人桌面或事件注入。
- 注册成功不会自动登录。将来若满足交互条件，须使用两个不同的一次性测试账号，分别经注册、登录、建角、选角、同城互见再进入正式玩法。自动 Ready 不能靠晚点接受邀请控制；等待期与运行期断线需另有分端、分阶段的控制和权威时序证据。以上均非本轮操作记录。

## 启动对照与离线房间复算

以下底稿相对 `.slim/deepwork/c2-battle-baseline/`，本机留证目录相对 `/Volumes/Alice/OpencodeTmp/`。未部署采集工具，未把离线记录当作正式同局证据。

### 启动：严格验签失败，−6 原因未定

`launch-static.md`：回环包 10,615 项与清单一致，声明的非系统依赖解析到包内，系统库名 28/28 命中共享缓存。主程序与 `soft_oal` 的链接器临时签名代码页分别 5,429/5,429、273/273 匹配；但没有封装资源签名，app、framework 及其可执行文件等五处 `codesign --verify --strict --all-architectures` 均因资源签名检查失败退出 1。**代码页匹配不等于整包验签通过，严格验签失败也不能证明是 SIGABRT 原因。**

`launch-probe.md`、`launch-control.md`、`launch-delta.md`：去掉回环例外的禁网策略下，系统 `true` 启动进程也返回 −6；另六次最小对照均 −6，两次 `printf M` 均未匹配固定字节。合成程序六轮均止于首条编译命令，未运行。其他成功组的目标和文件读取策略不同，不是同条件对照。未证实进入 main、与客户端同因或存在可确认的修复；不追加路径许可，不采集无法区分来源的 stderr。静态结果见 `c2launch.R2QDfLCe/result`，两组 `review.sha256` 分别在 `c2launch.jjYRiXf9`（61 项）、`c2control.hmRPHop3`（14 项）。

### BattleRoom v2：离线输入至回放尾

`trace-battle-v2.md`：独立派生的 BattleRoom 使用汇合版对象、`FakeSender` 和 **4 MiB 测试内存接收器**，由测试程序追加 FIN，未接正式写端。WaitingReady 换绑后重入槽收 resume Start 和帧 0 快照，普通槽收普通 Start；固定步长推进至自然超时，2,975 次运行回调含 30 次多步，末批后两份 End、一份结果。观测与未观测版所核业务事实一致，不证明调度无影响。此局 **E=3,005**，不同于上文 Headless 的 E=65。

主会话在 `c2-trace-replay-v2.nU9mAp5T` 工作目录禁网复核，仅允许写入新目录 `c2-room-recheck.XG57wIx4`。以 `c2battletracev2.7FEHpjwR/r1/ok.bin` 为输入，先 `./trace battle <输入> <新目录>/actual.replay`，再 `./trace --check-file battle <输入> <新目录>/actual.replay`。两次退出 0，`create.log` 与 `read.log` 逐字节相同。原流与 replay26 均从 H0 复算，3,005 个正帧逐帧一致，100 个周期检查点，缺失和冲突均 0；`E=F_exec=3005`，`H[E]=tail=8961235103514212725`，reason=1、winnerCamp=0。`index.sha256` 六件复核通过，自身 SHA256 `43db17f16e91542616bcd54b8b1191b1233a7c6b17a186f33c998b6d3f4a9cae`，涵盖输入、工具、回放、两份日志和退出码。

**仍未接通的边界：**

- `trace-replay-v2.md`：合成用例区分本地结果锁定帧与实际执行尾，Party 移除后仍核原槽。指定首版写端拒绝带附件的 `step`，探针退出 5、无 FIN；内存流复算成功不能证明该写端可用。
- `trace-pipe.md`：独立 fd 9 合成管道 r3 使用首版头而非 v2，仅两条正常流接纳、六种故障拒绝。未走真实客户端、服务启动器或游戏沙箱，不能与内存接收器拼成联测。
- `trace-netcheck.md`：41 个手工用例符合预期，其中 5 个合成观测匹配、36 个拒绝或单列。只核两槽三流记录关系，不解码或独立推演；没有真实客户端收包、连续确认、画面发布或 Game 结算证据。

## 延期复测与续记

以下是放行前记录的复测条件，供用户最终复测参考，不是进入 C3 前的执行指令。

1. 先确认 Alice 挂载且专用目录同卷可写，将 `TMPDIR/TMP/TEMP` 均指向独占新目录。按 `inputs.md` 复验证据与母本，按字节和权限派生独立副本，构建前再验全树。输入漂移先解释并重新取样，不沿用旧结果。
2. 停止扩大许可和重复试启。需先具备无私人内容的专用隔离图形环境及可信的启动阶段证据，才能在获准范围内另轮复验。重新核实新库、迁移、四服及 Gateway 归属，逐端确认进程存活、资源挂载、独立写根和两次稳定连接配对；不得把这些检查当作登录页可见或登录成功。
3. 具备专用交互与取证条件后，补齐单人、组队、防守、生存、D19、D20 和同局终局同步、回放。逐帧对齐权威输入、双方确认历史、恢复快照、实际发布回执与 End/Result；单列组队失败 Abort 至 1424 的输入、HUD、延迟与重试。WaitingReady 分测对端及时 Ready 与迟到，核 Start、帧零快照与首确认；20 秒首开、默认 60 秒 Running 宽限、15 秒客户端恢复预算起点不同，等待交叠仍为条件推算。

后续按日期追加：输入指纹与派生版本、用例和入口、命令与工作目录、退出码、日志和首个差异帧、结论、阻断及下一步。分开记录本轮实测与历史对照，不覆盖封存证据。
