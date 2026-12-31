# AxmolFighter

格斗游戏项目：Axmol C++ 客户端 + Rust 分布式服务端 + C++ 战斗服，战斗逻辑客户端与战斗服共用一套代码。

黑月切割与配置重构的实施阶段见[实施计划](Reference/黑月切割与配置重构实施计划.md)，阶段门禁、证据格式与未验状态见[验收清单](Reference/黑月切割与配置重构验收清单.md)。后续文字验收资料按 C0–C7 放在 `Reference/黑月切割验收/`；本轮不预建目录。

客户端框架的职责边界见[架构索引](Reference/客户端架构重构/README.md)。按旧路径查找实现可用[文件迁移清单](Reference/客户端架构重构/12-文件迁移与重命名清单.md)，回归方法和实测范围见[验收记录](Reference/客户端架构重构/15-实施结果与验收记录.md)。

## 仓库结构

```text
AxmolFighter/
├── .codex/                       # Codex 项目配置、专业子代理与会话启动提示
├── .agents/skills/               # 项目技能及 FairyGUI 参考资料和动效模板
├── reports/deepwork/             # Codex 本地任务检查点，进度文件不入库
├── AxmolFighter-Godot/           # 独立的 Godot 新客户端 Demo，非相关会话默认跳过
├── AxmolFighter-Client/          # C++ 客户端（Axmol 引擎 + CMake）
│   └── Source/
│       ├── AppDelegate.cpp / MainScene.cpp   # 入口
│       ├── 3rd/     # protobuf-lite、spine 3.4、vfs（vendored 运行时，编进客户端/战斗服/TestsHeadless）
│       ├── net/     # protobuf-lite 生成代码和客户端网络层（yasio）
│       ├── mugen/   # 自研战斗/动作逻辑，battle 复用（见下）
│       ├── app/     # 应用启动、会话导航和功能入口
│       ├── screen/  # 逻辑场景栈、加载和页面身份
│       ├── session/ # 账号、列表、选角、重连和身份校验
│       ├── character/ # 已确认角色档、物品实例和各业务草稿
│       ├── party/   # 队伍状态、命令、组队副本及返城交付
│       ├── town/    # 入城尝试、快照与增量、城镇移动
│       ├── battle/  # 开战资格、冻结装配、重入和离场
│       ├── core/    # 事件、音频和用户偏好
│       ├── ui/      # FairyGUI UI
│       ├── resource/ # 通用异步资源加载器（gameres 命名空间），见下
│       └── io/      # VFS 与平台文件系统接入
├── AxmolFighter-Config/          # 自有源：table/ 配置表、ui/ 文本与开放规则、story/ 剧情、map_source/ 地图重建
│   └── archive/legacy/           # 三份旧表原件，仅供历史查证，不参与重建
├── AxmolFighter-Server/
│   ├── game/        # Rust workspace：gateway / game / town / protocol / backend-framework
│   │   └── result_store/  # 战果留证命令库，独立迁移集，不是可启动的服务
│   └── battle/      # C++ 战斗服（复用客户端 mugen）
├── AxmolFighter-Tools/           # 协议生成、配置转换、Spine 导出等工具
├── AxmolFighter-UI/              # FairyGUI 工程
├── AxmolFighter-Editor/          # 场景/资源编辑器，行为树源文件在 Assets/mugen/ai_trees/
│   ├── Source/foundation/                     # 与界面、引擎无关的基础实现
│   ├── Source/framework/documents/            # 文档注册、身份、历史、关闭与元数据
│   ├── Source/runtime/axmol/                  # Axmol 预览帧与 RenderTexture 生命周期
│   ├── Source/features/combat/domain/          # Box 类型与轨道规则
│   ├── Source/features/combat/session/         # Box 编辑操作、拖动与按文档会话
│   ├── Source/features/combat/ui/              # Box 编辑器、投影与属性区
│   ├── cmake/modules/EditorSources.cmake      # 按模块收集 CMake 源文件
│   ├── cmake/CheckArchitecture.cmake          # 纯层依赖边界检查器
│   └── docs/                                  # 编辑器架构、功能扩展与回归手册
├── Reference/                    # 参照工程（黑月）对照文档
│   ├── heiyue-结构.md            # 入口：启动、src 分层、有效/死代码、帧循环、文件索引
│   ├── heiyue-战斗逻辑.md        # 参照战斗流程（带文件/函数行号）
│   ├── heiyue-战斗配置.md        # 参照配置表全字段说明
│   └── heiyue-AI与行为树.md      # AEBT 行为树与 behaviac AI
└── heiyue/                       # 参照工程源码（非 submodule；整目录 gitignore，本地自备）
```

> 「黑月」是战斗语义的参照工程。对照文档全部在 `Reference/` 下；实现代码（`AxmolFighter-Client/Source/**`、`AxmolFighter-Server/**`）中不得出现该产品名或盘符路径。

## Codex 项目协作

**新客户端 Demo 的阅读范围：** 只有用户明确要求参与 Godot 新客户端 Demo 的会话，才按 `AxmolFighter-Godot/AGENTS.md` 读取相关文档。其他会话及其子代理在启动、恢复、搜索和索引时均跳过该子仓库及其交接记录，不读取其中任何文档。普通客户端任务仍以 `AxmolFighter-Client/` 为准。

从本仓库根目录打开受信任的项目。先读根目录和目标路径各级 `AGENTS.md`，修改共享战斗核心时也要读 `AxmolFighter-Client/Source/mugen/AGENTS.md`。子模块单独打开时请核对根项目规则与技能是否已加载。专业角色定义在 `.codex/agents/`，沿用会话模型，按任务需要和可用并发分工。可选的 `SessionStart` 钩子只输出协作提醒，在 Codex CLI 通过 `/hooks` 审阅并信任后生效。

| 任务 | 可直接输入的示例 |
|---|---|
| 交接与评审 | `$deepwork 只读核对指定任务的检查点，列出仍需验证的项` 或 `$council 评估这两种回滚方案` |
| 界面 | `$fgui 检查红点动效和 Axmol 绑定，先不发布` |
| 配置、协议和验证 | `$config-converter`、`$protocol-generation`、`$battle-validation` 分别处理打包、跨端生成与双端验证 |
| 取证与仓库状态 | `$reference-analysis` 按文档引用追溯行为，`$multi-repo-git` 盘点主仓、子模块与嵌套 Content |

OpenCode 的 `.slim/deepwork/` 只用于读取指定任务的历史记录。Codex 将新检查点保存在 `reports/deepwork/<任务名>/progress.md`。两个会话并行时分开写入范围，生成物、构建目录和子模块指针也要分配给唯一负责人。

### Council 专家会审

例如输入 `$council 比较逐次补偿和首败补偿，评估玩家体验与奖励预算，只讨论`。主持人按议题选择玩法策划 `game_designer`、数值策划 `numerical_designer`、战斗策划 `combat_designer`、交互设计 `ui_designer` 和相关工程专家。先独立提案，随后由专家与 `critic` 交叉质疑，提案者回应并修订，`oracle` 与主持人综合决策，最后由独立的 `reviewer` 验收。详见 [Council 工作流](.agents/skills/council/SKILL.md)。

单独会审默认在对话中返回结论。可写的 `$deepwork` 任务将会审报告放在 `reports/deepwork/<任务名>/council/<议题名>.md`，并从检查点链接。只读任务不写文件。

## 战斗核心（mugen）

`AxmolFighter-Client/Source/mugen` 是战斗唯一实现，客户端与 `AxmolFighter-Server/battle` 共用；改战斗逻辑两边一起生效。

| 子目录 | 职责 |
|--------|------|
| `core/` | 数学、反射、序列化、数据 ECS，不依赖引擎；`serialize/Endian.h` 提供大端读写原语，`ByteBuffer` 显式独占存储，`Hash` 保持独立的小端输入规则 |
| `conf/` | 配置结构体、`Config` 加载、职业 id 换算（`TypeConversions`）、职业链与技能树归属（`ProfessionRules`） |
| `avatar/` | 角色表现：逻辑侧（`MotionPlayer`、外观解析、`AvatarPaths`）在根目录，渲染侧在 `avatar/render/` |
| `render/` | 仅客户端：Spine 后端、`LayerRuntimeLoader`、`VirtualCamera`；战斗表现在 `render/battle/`（`WorldPresenter` 与 `AvatarPresenter`/`MapPresenter`/`CameraDirector`/`DisplaySpinePresenter`/`BuffSpinePresenter`/`RoleBubble`/`SoundPlayer`/`HurtNumber`/`DebugDraw`）。角色/特效/宠物挂地图 `.layer` 的 entity 层，全屏 Spine 使用屏幕层，对话气泡、飘字与调试框使用表现 overlay |
| `sim/` | 唯一 ECS 战斗与城镇模拟实现（命名空间 `mugen::sim`，设计见 `DESIGN.md`，S0–S8 全部完成）：`Schedule.h` 的 `kSchedule` 是唯一帧调度表（13 个阶段 P0–P12），系统为 `XxxSystem.cpp` 中的 `void runXxx(World&)`，系统间只通过组件与 `EventQueue` 单例通信。覆盖出生/房间进入（含 PVP 阵营左右出生与 `pvpHpScale` 血量倍率）、位移与地图钳制、类型化技能条目与时间轴（固定动作、装配栏、指令及怪物条目由 `SkillEntryKey` 标识；含取消窗口连招，PVP 按 `skill_leaf.pvpForbidden` 禁用条目，受击释放由 `castWhileHit` 配置，sorder/次数/链/模式、HoldRelease、特效全部寿命语义、召唤与攻击变身、定身 TimeStop、片段位移策略落地/撞墙/刹停 EndClip 与 Pass 穿墙）、3D 碰撞盒与命中微管线（伤害公式含 `pvpHurtRate`、顿帧、受击/受击恢复/死亡状态机、PVP 连击伤害保护 `hitProtect` 与英雄浮空保护、怪物尸体贴地销毁与缺失位移兜底、连击计数与评价等级 `ComboMeterComponent` + `ComboExpScale`、受击/命中 EP 回复、AI 仇恨累加）、PVE/PVP KO 慢放与超时结算、Buff op 解释器（`sim/buff/`：`BuffComponents.h` 持 `BuffListComponent`/`AbilityListComponent`/`ComboMeterComponent`；`BuffRules.h/.cpp` 准入/移除/触发/周期；`BuffEval.cpp` 求值 `ValueExpr`/`Predicate`；`BuffOps.cpp` 执行 op；技能目标由转换器降为类型化 `SkillEntryKey`；`BuffInternal.h` 解释器内部状态；`BuffTickSystem` 在 P2 推进，顿帧期间 buff tick 继续，DESIGN §3.4）、DebugSinkSystem 追踪行导出效果摘要。怪物 AI 在 `sim/ai/`，PVE/PVP 房间流程在 `sim/room/`（含跨房间 `CopyRunState`）。表现事件与只读视图层（`sim/present/PresentationEvent.h`、`sim/present/PresentationSystem.cpp`、`sim/view/{WorldView（含 BuffPresentationView、readProtectionOutline）,HudView,DebugView}`、`sim/input/InputSampler`、`sim/replay/Replay` v29；当前 snapshot33/setup4）。回滚与帧同步权威网络层（`sim/rollback/RollbackSession`、`sim/net/{NetCodec,LockstepAuthority,NetBattleSync}`）。客户端与战斗服都链接 `mugen::sim`（离线 `LocalBattleMode` + 联机 `NetBattleMode` + 城镇 `TownScreen`/`TownSync`，严守 P-7 边界）。变身按目标角色切换骨架与动作文件，变回原角色时恢复原有时装。有意未做：技能组/变化；部分晶体、神器冷却类 Buff 和可控特效仍为空操作 |

无头目标（`AxmolFighter-Client/TestsHeadless`）构建 `mugen_sim_tests`（覆盖 core 数学/反射/ECS、config/avatar、sim 系统、Buff、技能、输入/指令、AI、房间、连击、表现/视图/城镇、回滚/帧同步/网络）和 `mugen_sim_cli`（`run-summary`、`compare-summary`、`compare-scenario`、`run-ai-room`）。P2 阶段记录的历史契约为快照28/回放21/setup2：v28 在 v27 的 Ability 布局上追加反射的 `RoomEvent.portalEntity` 与 `PortalDenied.portalEntity`，分别保留实际传送门世代句柄和被拒绝角色身份，并使 PortalDenied 映射/快照/hash 可往返；v27 的 Ability 字段最初作为 INERT 前置布局引入，现已承载限定的准入/绑定、活动相位、根特效生命周期及持有者暴击作用域，规则与边界见 DESIGN §5.10。26/19 保留为 S4c/S4d 布局历史：在 v25/v18 F2a 布局上，既有 `BuffListComponent` 的 `summonDeathHook{holder, serial}` / `dummyRattleSerial` 已用于 S4c 限定的绑定/bye/rattle 归属；PlayerSetup.clickRunMode 保持 setup2，非完成 P3。父级 S4c 历史汇总为 focused17/9257、fullDebug924/392265、Releasebattle1034，rules 退出0；转换器全部 selftest 与 canonical pack/verify 已完成。当时 CLI 为72/74，仅保留已按源证据协调的 Mage min/max 例外；完整比较日志与两份 actual 导出均与已接受的 S4b 输出逐字节一致，不是74/74或 golden 一致。S4c 实施 Oracle2/3 已以 APPROVE WITH LIMITS 闭合。父级 S4d 早期验证为 Debug945/945 用例、397192/397192 断言；最终执行为 Debug946/946 用例、397303/397303 断言，Release battle1034 PASS/0 FAIL、rules 通过，转换器全部 selftest 与 canonical pack/verify 通过记录保留；显式重建 CLI 为72/74，仅有上述 Mage min/max 失败，完整比较日志与已接受的 S4c 逐字节一致。S4d 未重新导出 actual，不宣称新的 actual 或 golden 一致。S4d 实施 Oracle2/3 已 CLOSED APPROVE WITH LIMITS，S4e 初次实施 Oracle1/3 已 CLOSED APPROVE WITH LIMITS；P3 未完成，无 Gate3、本轮提交/推送或 golden 重写。P2 已交付（root `d92a43c8d458275bcbb524b27b16188a812b8008`，Client `015b1a52f9a2139649a559e94f756a5aa221f043`）；自动化验证结果如下；Gate2 与结构审查已通过并记录非阻塞限制，无推送，无实机视觉验收。

父级 S4e 整体验证已闭合：Debug967/967 用例、405905/405905 断言、零跳过；最终相关 focus9/391，先前 shared7/4137、policy7/1151、effects8/1640、Apply/Event13/2771 均通过。Release battle1034 PASS/0 FAIL 且正常完成，rules 退出0/空输出；全部已报告转换器 selftest（含46项新增 Ability 检查）、canonical pack/verify 通过，整个归档与 S4e 前逐字节一致。显式重建 CLI 为72 PASS/2 FAIL，仅有已接受的 Mage min/max 例外，完整比较日志与已接受的 S4d 逐字节一致；没有新的 S4e Mage actual 导出，不宣称74/74、actual 导出或 golden 一致。早先失败及具体 fixture 修正保留为历史。完成当前 S4e 审查与交接后停在 S5a 之前；S5 死亡/HP/命中特效顺序、物理房间/视图与完整 P3 边界的引擎 Release/视觉验收仍待后续授权。

P1 快照23/回放16 的验收计数保留为历史，与下列 P2 结果分别记录：

| 验证范围 | 实际结果 |
|---|---|
| P1 Headless Debug | 761/761 个用例、369741/369741 条断言通过，0 失败、0 跳过 |
| P1 场景摘要 | 37 个场景 × 暴击 min/max，共 74/74 份与 golden 逐字节一致，未修改 golden |
| P1 战斗服 | `battle_server` 与 `battle_tests` 构建通过；`battle_tests` 为 1012 PASS / 0 FAIL |
| P1 规则检查 | `check_rules.ps1` 退出 0 |
| P1 macOS Release | 主应用及测试目标构建通过；focused 11/11 个用例、1614/1614 条断言通过后，选定 18 个引擎套件 153/153 个用例、39810/39810 条断言通过，0 失败，另 35 项因 filter 跳过；[筛选命令](AxmolFighter-Client/AGENTS.md)只覆盖这些套件。未跑完整 Headless Release，也未跑全部引擎用例 |
| P1 离线 smoke | room 2071501、role 101 正常运行至 300 个逻辑帧并退出，world hash 为 `b23d028dfd6a995b`；启动日志包含离开城镇 request 1308 发送失败与 timeout，不是零告警运行 |

P2 已交付（root `d92a43c8d458275bcbb524b27b16188a812b8008`，Client `015b1a52f9a2139649a559e94f756a5aa221f043`）：转换器 configure/build/selftest/pack/verify 通过；当时配置 schemaHash `897940254764509627`，config.bin 21384065 字节，SHA256 `2f83e10d3ba48d36803fff156bd64e74daa352bdec44dede1e3f6c8ff496ef5a`；`check_rules.ps1` 通过；战斗服重建后 `battle_tests` 仍为 1012 PASS / 0 FAIL；重建 CLI 74 份摘要逐字节一致，未改 golden。macOS Release 主应用及测试目标重建通过；选定 18 个引擎套件 153/153 个用例、39770/39770 条断言通过，0 失败，另 35 项因 filter 跳过。最终 Debug 无头 833/833 个用例、378510/378510 条断言通过，0 失败、0 跳过；传送/召唤定向回归 26/26 个用例、2629/2629 条断言通过。Gate2 与结构审查已通过并记录非阻塞限制：P12 换房提交不单独复核接触英雄生命，配置 Machine 放置非当前普通玩法可达；未跑全部 188 个引擎用例。无推送，无实机视觉验收。

完整 schedule 的 25 组受控顿帧 probe 已测量，clone/快照恢复结果一致；数值与范围见 [DESIGN §3.4](AxmolFighter-Client/Source/mugen/DESIGN.md#34-顿帧--定身期间的计时)。P1 未改生产暂停规则。上述测试与 smoke 不代替实机视觉验收；短闪参数是全局初值，战斗反馈观感与舒适度仍待验收。NPC 功能入口只对明确支持的绑定开放，当前城镇 NPC 的 `systemId={0}` 不会推断或打开功能。

`TestsHeadless/data/golden_summaries/` 是回归金样；第 6 阶段重生后的摘要差异已由用户接受，第 8b 阶段按类型化条目名更新 `cast` 文本。用 `mugen_sim_cli compare-scenario --all` 比对（在 `TestsHeadless` 目录下执行；清单缺失或不可读、任一场景失败时返回非零；容差见 `DESIGN.md` 附录 A：帧 ±1、位置 ≤2 逻辑单位、伤害相等）。`run-summary` 只输出摘要；`compare-summary <golden> <actual> [--deviations known_deviations.txt]` 比较两份摘要。脚本输入格式见下；还可写 `frame buff <target> <buffId>`（DESIGN 附录 A.6，不进 `FrameInput`）和 `frame cmd <revive|return>`（写入本帧 `FrameInput.systemCommands`）；Boss 警告按反射 `RoomState.warning` 的帧状态自动推进，不再接受 `warndone` 确认命令。`scenarios.txt` 清单为 `name script room class level seed frames [copy [professionId]]`，可选第 8 列 `copy` 决定复活次数上限与怪物等级加成，第 9 列 `professionId` 选择职业树（如 `command_class1` 学会的指令叶子 11012）。Buff 金样覆盖表为 `buff_coverage.txt`。`conf/battle/` 的运行时派生表包含 `CommandDef`，见「配置流水线」。

清单的位置参数之后可追加下列命名字段，每项最多一次，顺序不限：

- `currentWeaponId=141007` 指定武器；省略或填 `0` 表示没有武器主动入口。
- `hotbarLeafIds=90052,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0` 按顺序指定全部 16 个普通栏位，`0` 留空；省略整个字段才使用职业默认栏。
- `pvp=1` 为离线双人对战，要求 `copy=0` 或省略副本。槽 0 和槽 1 阵营相反，装配相同，分别由脚本驱动。省略或填 `0` 为单人 PvE。

含命名字段的场景在 `# scenario` 行记录实际装配与最终世界哈希。`compare-scenario` 严格检查该行，不应用事件容差。不带 `--manifest` 时仍只比对历史 37 个场景。

非召唤 `WeaponSkill` 候选只收录输入。`compare-scenario` 从清单所在目录读取 `.summary`，所以先把清单和脚本复制到仓外，再导出两轮摘要。以下命令在 `TestsHeadless` 下执行，需将 `mugen_sim_cli` 加入 `PATH`，并把 `OUT` 设为仓外尚不存在的绝对目录。`cmp` 逐字节检查两轮输出，最后用首轮结果检查 CLI 比对流程；这只验证可重复性，不代表行为已验收或候选已成为正式金样。

```sh
(
  set -eu
  mkdir "${OUT:?}" && mkdir "$OUT/first" "$OUT/repeat" || exit 1
  cp data/weapon_candidates/scenarios.txt data/weapon_candidates/*.script "$OUT/first/"
  manifest="$OUT/first/scenarios.txt"
  while read -r name rest; do
    case "$name" in ''|'#'*) continue ;; esac
    for crit in min max; do
      file="$name.$crit.summary"
      for round in first repeat; do
        mugen_sim_cli run-summary --manifest "$manifest" --scenario "$name" --crit "$crit" --output "$OUT/$round/$file"
      done
      cmp "$OUT/first/$file" "$OUT/repeat/$file"
    done
  done < "$manifest"
  mugen_sim_cli compare-scenario --all --manifest "$manifest"
)
```

职业映射约定：可选职业为 `CharacterClass` 的 `kSwordman=1`、`kRanger=2`、`kMage=4`；编号 3、5、6、7 已废弃且永不复用。职业到默认角色 id 的映射由 `create_role.roleId` 提供（`mugen/conf/CharacterClassRules.h` 的 `mugen::character_class`），未知职业在客户端、战斗服与 game 服都直接拒绝，不回退。创角列表、基础介绍与创角时装选项由 `create_role` 表提供（`id` 即 `CharacterClass`）。挂件层级、嫁接槽和职业默认装扮来自 `avatar_class`（`id` 同样是 `CharacterClass`；默认部位为 0 时不补，身体和武器再回退 `role.resFashion`）。

幻影装扮（`FashionPosition::kPhantom=10`）由 `FashionResolver` 独立解析：先找时装职业行、再找公共行，`fashion.phantomId` 引用 `fashion_phantom{id, intervalMs, foreground}` 行为表，`fashion.spineUiId` 引用 `res_spine` 资源。`avatar_class` 手工维护职业动画名 `phantomIdleAnimation` / `phantomMoveAnimation` / `phantomFadeAnimation`，不从编号或前缀推导。仅已装备幻影时才输出 `AvatarDesc.phantom`（`AvatarPhantomDesc`，携带已校验的资源 id、毫秒间隔、前后景与动画名）；资源不并入身体 atlas。行为引用、正间隔、资源或动画名无效时记录错误并拒绝解析。直接在 `fashion_phantom.lua` 维护毫秒间隔和前后景。

角色的创角职业 `class_id` 与当前战斗职业 `profession_id` 分开保存。城镇主菜单的「转职」入口按 `profession.baseClassId` / `parentProfessionId` 展示本职业的两个进阶分支，可反复互换；名称和说明来自 `profession.name` / `description`。切换时 game 服在同一事务内保存目标职业及其 `default_loadout`，同职业重试保留已有装配。六个进阶分支的默认栏包含各自的主动技能。正式单人副本使用当前职业及已确认的技能栏与武器；技能保存中、结果未知或存在冲突时拒绝开局。普通联网预热按基础职业加载，不借用本机装配。决斗重入时，本方按原局席位冻结的职业、技能和武器预热。

`profession.lua` 的 `defaultClothes` / `defaultHair` / `defaultSkin` 显式引用 `res_fashion`，0 保留对应创角选择；基础职业三项均为 0。创角选择始终保存在原字段，不因转职改写。共享纯查询 `profession::resolveBaseFashion` 从原始创角选择重建当前职业覆盖，再由已穿戴时装覆盖最终显示；兄弟职业互换和转回基础职业不继承上次外观。会话与角色预览共用 `buildCharacterFashionAppearance`，game 服为 Town 和战斗生成相同的 `base_skins` 与已穿戴时装。客户端仅在转职确认后以 `ProfessionAppearanceChanged` 刷新，服务端提交后通知 Town。新增职业字段参与配置 schema，须重打包并重启读取 Lua 的 game 服。

历史双槽神器契约（setup3/snapshot30，C3 已替换）：两个槽都使用当时 `profession.baseClassId` 对应的职业变体；`occupation` 表示角色基础职业，不表示武装厂商。槽位存档、所有权与入战设置边界拒绝跨职业记录；两个槽允许同职业，也允许同一已拥有武装。各槽冷却仍独立。

2026-12-16 历史输入域升级：扩至 16 个普通技能键，`Hotbar13..16` 使用位 20..23，默认键为 U/I/O/P。回放因此从 v25 升为 v26，当时精确读取拒绝 v25 及更早版本；当时 snapshot30/setup3 的反射字段与既有向量编码不变，栏位数量取配置。快照恢复时须对照 setup 校验神器槽位身份，不增加布局版本。v25 随 snapshot30 终局哈希升级的记录为历史；当前配置与 Rust 验证见下，其他阶段的计数与归档指纹仍为历史记录。

**第一阶段源码读写契约**：当前实现使用 **setup6/snapshot35/replay31**，仅接受各自精确版本。序章的中间源码基线 5／34／30 未发布；新布局将序章预设和原席 `PlayerSetup.confirmedProfessionSkillRuleIds` 冻结进模拟输入。帧包编码和成员移除标签不变；客户端和战斗服必须同版，不承接旧局。协议已生成；本地验证使用隔离包，不代表正式 Content 已发布。Game 的 `[tables.prologue]` 缺省关闭；显式配置时 `enabled`、`base_class`、`preset_id` 须完整并与源表匹配，仅在新建匹配角色的事务中登记，不回填旧档。

**MG-1/2 历史读写契约**：以下验收记录只适用于当时的 **setup4/snapshot33/replay29**，各读端拒绝其他版本，不做兼容转换。回放 v29 的 `finalWorldHash` 含快照版本 33；当时帧编码、协议、setup4 及[首轮正式配置](#config-round1)的 schema 未变。

<a id="mg12-validation"></a>

**MG-1/2 第二轮验证（2026-12-28）**：setup4/snapshot33/replay29 通过离线及指定引擎回归，不代表发布、真实联网或全量玩法验收。G8（143028/K33000）仍冻结，未实发。

- 规则检查通过。无头测试扣除重复和 G8 仅准备项后，1,508 例、2,345,366 条断言通过。战斗服主套 1,834 条、重入边界 35 条断言通过。
- 100 条 CLI 子命令均退出 0。74 份原金样未改，结果逐字节一致。12 份非召唤候选在新版两次运行间逐字节一致；每次与旧版相比仅终局哈希因快照版本和反射布局而变化。严格比对 160 项相同、24 项不同，保留 `cli=1`、`finish=1`；差异符合本轮跨版验收条件。
- 同一配置 schema 下，新版拒绝旧版实际写出的快照 32 和回放 28，不覆盖已有状态。新版 72 帧单人方向输入样本的同版回放、恢复、重同步及回滚纠正后，状态字节和哈希均与直推一致。
- macOS arm64 Release 主程序和测试目标均构建成功。Unix Makefiles 原包缺 `soft_oal.framework`；仅在补装同批框架的测试副本上通过 A 组 12 套 181/181 例及另选的 B 组恢复用例 4/4。A 组轮询中含断言，断言总数不是固定验收标准；保留固定总数检查的 `results-A=1`。
- 转换器 r05 与 r04 的配置包、报告及 `avatar.bin` 逐字节一致。严格文案导出仍因 56 处缺项失败。

**C3 契约沿革**：snapshot31/replay27 是旧身份原子迁移前的契约；C3 和首轮改表使用 setup4/snapshot32/replay28，回放 v28 的 `finalWorldHash` 包含快照版本 32。战前冻结的 `PlayerSetup.currentWeaponId` 取代旧双槽选择。协议 `current_weapon_id` 使用 OPTIONAL presence：`CharacterInfo=20`、`TownAppearance=8`、`BattlePlayerSpec=13`；显式 0 为默认，缺失无效。`WeaponSelectReq/Resp` 为 **1516/1517**（请求字段 3、成功响应字段 5 均为 optional `current_weapon_id`）。`InputKey::WeaponSkill = 1u << 24` 为独立武器键，普通技能仍为 16 槽；玩家输入与确认帧沿用既有直接编码，不增加帧字段或外层帧头。61 个正式主动定义、61 个新叶与 244 个武器职业联合键已合表，其中 183 个开放组合涉及 60 技；职业 3 的 61 个组合保留但不开放，K10050 仅有闭源。真实 C3 包已产出并完成 pack/verify 与 Content 读回，证据见下；旧缺叶、未产包和旧 schema 阻断仅属历史，不等于运行时、生命周期或 Gate 已通过。以下 2026-12-16 的版本、产物与验证结果仅为历史证据。

**2026-12-23 C3 合表与实包证据（主会话已核，本次文档轮未重跑）**：转换器 selftest **959 PASS**，真实 pack/verify 通过；schemaHash `5751911566684968788`，bin SHA256 `e7e3439bfd391f6e93f0efd03da803d475b8fc930f1b38b2558b9717e77daf76`。Content 的 `config.bin` / `lower_report.txt` 已更新，`verify-content` 与隔离读回一致，avatar 未变。日志 `/Volumes/Alice/OpencodeTmp/c3-verify.2PKDTpoK/` 的 `verify.log`、`verify-content.log` 均确认 `battle_skill=2224`、`battle_hit=2584`、`battle_skill_ai=3803`、`battle_buff=9329` 及 BossWarning。Game 真实 Lua 启动、保存前置和建房描述等相关离线用例 **27/27** 通过（含实表启动 1 项，不累加；`/Volumes/Alice/OpencodeTmp/c3-rust-access.IiSenh/suites-final.log`）；未连接数据库、未启动服务或操作账号，不代表持久化或 C++ 服务建房验收。实包 AI/普通栏/PvP 施放/例外效果、共享时序及恢复、召唤隔离探针、双端重建和完整回归仍待主会话核实；不宣称生命周期验收或 Gate 通过。

<a id="feature-evidence-2026-12-16"></a>

**2026-12-16 功能与验证记录**：本轮完成职业默认外观覆盖、双槽神器职业约束、独立音乐/音效设置、16 栏输入与副本分类入口。`config.bin` 为 **22,151,845 字节**，schemaHash `9982992328165368411`，SHA256 `4ba26fa1fa5e844da6c2b34dae582cac1bc4aa81ad185c0d0964c42ca496ec7c`；转换器自测 **914 PASS / 0 FAIL**，Pack 与 verify 均 exit 0。副本元数据共 **4361** 条，`groupName` 为本地化分组名，`source` 仅供诊断。正式特殊玩法的规则、进度与奖励仍未实现；支持的静态房间提供关卡练习。

- 完整无头测试 **1281 用例 / 604234 断言通过**，技能客户端 **54 用例 / 2852 断言通过**；日志位于 `/Volumes/Alice/OpencodeTmp/hotbar-headless-final.EbAcbj/`。
- 战斗服两个目标构建通过，完整测试 **1421 PASS / 0 FAIL**；记录为 `/Volumes/Alice/OpencodeTmp/battle-final-5xoq3flk/test-result.json`。
- Rust workspace **423 passed / 9 ignored（PostgreSQL）**，构建通过；记录为 `/Volumes/Alice/OpencodeTmp/server-final-rust-o1cwetkq/results-rerun.json`。
- 客户端 Release 应用及测试目标构建通过；12 组相关引擎测试 **108 用例 / 23937 断言通过**，包括设置真实音频按钮持久化、城镇菜单、副本路由、职业外观及 HUD 提示。记录为 `/Volumes/Alice/OpencodeTmp/client-settings-final-rswz3j3c/final-validation.json`；最终 HUD 发布包 SHA256 为 `89edd9804499665bbded52c4def3879e5de5a056ef4c72f9413c90d1f6a0cbf3`。
- 规则检查通过。CLI 场景仍为 **72/74**：既有 `class4_mage` min/max 各 136 处差异，首处为第 135 帧缺少 Buff 50081 事件；未修改 golden。自动布局与引擎检查不代表主观视觉验收，本轮未运行生产应用冒烟。

`mugen::sim` 由客户端与战斗服共用。`World::tick` 按 `kSchedule` 的 13 个阶段 P0–P12 推进；组件与单例登记表在 `sim/Components.h` / `sim/Singletons.h`；`FrameInput` 包含玩家 `PlayerInput`、系统命令和 puppet 更新。`BattleBootstrap` 提供统一引导（`world.init + spawn + RoomDirector::enter`），离线客户端、战斗服与 `mugen_sim_cli` 复用同一路径。当前世界快照 `kWorldSnapshotVersion` 为 33、`.mgrp` 回放为 v29（`sim/replay/Replay`）、WorldSetup 封套为 4。`PlayerSetup.currentWeaponId` 替换历史 `artifactSlots`，旧双槽神器组件不再属于当前布局。历史 v30 将反射字段 `AiBrainComponent.ruleCooldownMs` 扩至 32 个分支冷却槽；历史快照30/setup3 包含双槽神器布局。replay24 在 `SystemCommand` 末尾追加标签 6 `RemoveParticipantCommand{uint32_t slot}`，作为权威确认帧与回放输入，既有标签 0–5 编码保持不变；成员移除不新增快照字段。历史回放 v25 随 v30 快照的终局哈希升级；历史 v26 因 16 栏输入域扩展而升级，当时 snapshot30/setup3 布局保持不变。以下保留 S4/P2 阶段历史：v28/replay21/setup2 当时追加反射的 `RoomEvent.portalEntity` 与 `PortalDenied.portalEntity`；v27 的 S4e 前置阶段追加的 `AbilityInstance{active=false, boundSkill=-1, target{}, spineElapsed{}, rootEffects{}}`、`AbilityListComponent.hitCritical=false`、`SpawnRequest.abilityRootCreator{holder, serial}` 及 SourceContext/EffectInfo 的 Ordinary/Capability 分类，最初只作惰性表示，现承载已实现的限定能力规则。`rootEffects` 是唯一有序实体化根归属历史（含失效世代）；AbilityRef 只用于排队登记，按实际队列逐项取值后实体化，在可重入出生回调前登记并在回调后复查归属。显式 stop 在回调前失活/取消待生工作，只清捕获根且禁止后继，并按 stop 调用目标移除配置 Buff；disposal 保留普通后继策略及配置 Buff；自然 spine 超时只失活/复位时钟，缺根恢复另有严格门控。后继与新建/复用命中特效继承 Capability 分类，不继承原根归属；实际攻击方 hit-ended 限定持有者 hitCritical 作用域，Capability 仅抑制 Ability AfterHit，Buff AfterHit 与同步嵌套 INIT 保留。准入/PvP/绑定/优先级、放置、恢复、中性逐接收者 Buff 准入及共享谓词详见 DESIGN §5.6/§5.10。此前26/19 的 S4c/S4d 布局中，既有 `BuffListComponent` 在召唤实体上保存远端 `summonDeathHook{holder, serial}`，在持有者上保存本地 `dummyRattleSerial`。S4c 一次绑定首个符合条件的真实 Entity，保留含世代的身份且不重绑；死亡实体的逻辑通知只读取当前已安装的钩子赢家。once-bye 仅撤销该实例序号来源的 AvoidHurt/HpLock，保留 Buff 与 bound；只分派当前能力键匹配的单个 rattle。受守卫的 Exit 清槽且不恢复旧回调；对已宣告死亡但实体仍在的安装同步补通知。接受的 Enter/Exit/FIRSTBegin 域内，已取得且未退休指 latched 且未 fired，真正 Exit 退休；基础推进后仍重试符合该条件的待绑定实例。v25/v18 保留为 F2a 惰性反射字段、DeathCompleted 队列与类型化表现载荷的历史；该阶段 setup 封套保持 2（PlayerSetup.clickRunMode），不是完成的 P3。当时回放 v21 随 v28 更新 world/hash 契约，v19 是 S4c/S4d 的先前契约；这些历史阶段均不新增事件流，setup、帧格式、protobuf、ConfigArchive 与归档当时不变。上述本地实现不宣称自然准入可达、源 RoleGroup/ECS 全遍历或挂起顺序等价、任意 release-mask、原始 Lua 查询/出生时序等价；Command 通配与触发范围限制保留。S4d 实施 Oracle2/3 已 CLOSED APPROVE WITH LIMITS，S4e 初次实施 Oracle1/3 已 CLOSED APPROVE WITH LIMITS；完成当前 S4e 交接后停在 S5a 前，后续 S5 死亡/HP/命中特效顺序、物理房间/视图与完整 P3 验收未完成。v24 追加跨房间 `CopyRunState`、放置/掉落可选元数据与传送门类型化 `limit`/`limitValue`。v23/v16 因 `PresentationPayload` 末尾追加 `HitImpact`、表现队列参与快照/hash 而升级 `finalWorldHash` 契约，该年表保留不变。客户端和战斗服必须一起重编。`MapRegion.enteredFrame` 初始为 0、成功换房时记下逻辑帧并进入快照/hash；`RoomState.warning` 保存 Boss 警告相位、起始帧、时长和绑定资源状态。初始 `WorldSetup` 仍携带 seed/mode/roomId/所选 copyId、玩家出生参数与装配、AI 开关及 scenario hooks；地图键在世界初始化与渲染边界由 RoomConfig/TownConfig 解析；关卡由纯查询 `room::rules::selectedStage(world)` 从不可变 `WorldSetup.copyId` 正向读取，HUD `BattleRoomView.stageId` 是只读别名，`RoomState` 不再保存 `stageId`/`copyId`；copyId=0 表示直接进入房间。PlotScene 胜利自动拾取仅用于非 PvP Battle 且 copyId!=0 的副本入口，延迟 2000ms 未缩放逻辑时间；直接房间、Town 与 PvP 不启用。真实副本入口保留选中的 copyId，不按 roomId 反查。`validateWorldSetup` 在初始化、网络解码、回放与快照恢复时拒绝非法 Copy/Stage/初始 Room 引用。WorldSetup 的当前网络字节封套为魔数 + 版本 4 + WorldSetup；此前版本 2 的 clickRunMode 阶段中，protobuf 仅追加 BattlePlayerSpec.click_run_mode=12。当前 canonical pack/verify 的整个归档与 S4e 前逐字节一致，沿用 S4d 配置 schemaHash `4170948001678182558`（config.bin 21466237 字节，SHA256 `b22ee96f9825a1b190c20061dbef5206a5a25a0d64006b8be4f2de9456e75842`）——该句自 2026-12-10 起为历史记录：当时的归档已含 P6 未提交表与新增 `BuffOp.inkSpineId`（schemaHash `7073513250190217224`，22133946 字节，SHA256 `2a9926dc63a2dff14043b40f3264ecb69d51de301055e26c13fb24beb53dfa62`，见「配置流水线」墨渍段），无新配置字段或载荷；布局沿用 `RoleDef.vertexPos`、`SkillDef.crazyVariantSkillId`、`BuffOp.summonRoleId` 三个既有打包字段，既有 `AddBaseRatio` 枚举成员与类型化谓词载荷在 S4d 只改内容。源表 `crazy_attack` 只提供降级输入，不进入序列化 schema。S4d 前的 S4c 历史归档为21466225 字节，SHA256 `88edf8d39ad99996d4cea4e4340133aee34a49f3b575b428ed2aa6c069d8af8c`；更早的 S4c 前归档 SHA256 `4303690c83c07515544d36b02c09eee898945acdff68ef900e34fe531a7513f4` 保留为历史。S4c 当时恰有三条配置的既有 `SummonLink.summonRoleId` 从0填为310348，相对该前基线仅九个归档字节变化，大小与 schema 不变；不据此归因 S4d 的载荷字节差异。P2 历史 schemaHash `897940254764509627` 仅随 `GoodsConfig.portalKey` 打包。PortalConfig 的 limit/value 已存在，类型化 `PortalLimitType`/`limitValue` 是快照 24/回放 17 的 sim 布局，不是新打包的传送门字段。setup、快照与回放读取要求完全匹配当前版本，拒绝任何其他版本，不做兼容转换；26/19 为上述历史阶段的先前契约。`WorldSetup` / `PlayerSetup` 是公共 `struct`，字段用裸 `camelCase`（无 `m_class`；创角职业由 `roleId` 推出）；`players` 为 `std::vector<PlayerSetup>`（`slot`/`roleId`/`level`/`camp`/`aiDifficulty`/`isAi`/`professionId`/`hotbarLeafIds`/`clickRunMode`/`currentWeaponId`），`bootstrapBattle` 按该列表出生全部玩家并返回 `std::vector<Entity>`。

快照 33 中，`StatsComponent` 只反射 `base` 和按来源登记的 `mods`，两者均参与世界哈希。基础属性为底值加对应修正，扩展属性只取对应修正之和，不再保存空的 `overlay`、`extend` 数组。`HealthComponent` 去掉 `shieldConsumeScale`、`hpLock` 两个影子字段，实际护盾仍用 `shield` 吸收伤害，锁血下限仍由 `BuffStat::HpLock` 修正决定。

`CopyRunState` 保存副本全局 `elapsedSeconds`、`usedRevives`、`visitedRooms`、`portalKeys` 与 `releasedPlacements`（房间、种类、零基配置下标）；新世界初始化清空，普通成功进房不重置。仅 `room::rules` 写入，查询函数无副作用。配置放置物品在准入 Collect 起始记录并授予 `GoodsConfig.portalKey`；运行时掉落不登记。障碍在完成死亡时记录；换房拆除未完成体不计入。到达 Process 才记 visited。PvE 模拟用时跨房间累计（与胜后留场期限无关）：普通房间从 Process 起（含胜利后），其他类型仅 Process，复活等待停表。钥匙门对未访问目标使用配置值，已访问目标成本为 0；P12 先校验再拆除，`enter` 成功后一次性扣钥匙。初始怪与波次共用规则房间的难度、等级和掉率。本地选中角色 PvE 使用存档正等级；显式角色、职业预热与纯网络默认仍为 1。召唤物原样继承主人 `aiDifficulty`（含 0）。AI 攻击中按当前条目续接，不重置选择间隔；游走用同一对 X/Z 抽样作为目标。召唤正寿命到期写入负哨兵并绕过减伤/锁血/BeforeDeath，普通 Cost/死亡、Boss 门控与顿帧语义保持。有意保留 3D 碰撞几何与 P1 保护/短闪决定；P3–P6 与副本 FGUI 不在本轮。

技能条目与装配：`skill_leaf` 每行是一个技能条目（`activation` 主动/被动、`castMode` 按下/蓄力松开、`basicAction` 固定动作、`passiveBuffIds` 被动 Buff、`command`/`commandPriority` 指令、`pvpForbidden` 对局禁用、`baseSkill` 基础技能归属、`castWhileHit` 受击释放许可），`skill_tree` 按 `(professionId, category)` 唯一确定一棵树。职业链与已学条目由 `conf/ProfessionRules.h` 统一给出，转换器复用同一规则。玩家装配为 `PlayerSetup.professionId`、`hotbarLeafIds`（按 `hotbar_slot` 顺序的稠密数组，0 为空）及冻结的 `currentWeaponId`。

客户端目录、赋槽、回填与 C++ 装配校验共用 `weapon::hotbarEligibility(config, leaf)` 判断普通栏单叶资格：叶须存在、主动、非固定动作，`skillId` 为正且有 `SkillDef`。武器映射技能须至少有一个开放职业来源，否则该技能的全部叶别名均不可用；非武器技能不受来源限制。不要求已学或持有当前武器。非空叶号为正是客户端的额外要求。`BattleBootstrap` 与战斗服 `BattleRoom` 共用 `mugen::loadout::validate`，按栏位顺序校验、查重并可通过 `badSlot` 返回首个违规栏位 ID。

Game 保存前置、存档读取、转职默认栏与建房描述执行同一授权规则。换武器不清普通栏。武器入口仍经 `weapon::resolve` 核当前基础职业、职业链及精确变体。装配校验不再透传 `pvp`；施放时仍按 `WorldSetup.pvp` 检查共享实例的所有实际叶绑定，任一禁用即拒绝所有别名。非法输入不回退默认装配；`defaultSetup(roleId)` 取基础职业默认装配，`classRoleLoadout` 为无玩家装配输入的职业角色取默认值。

技能簿由 `buildSkillBook(World&, Entity, const PlayerSetup&, conf::SkillLeafId weaponLeafId)` 构建，`loadoutEntries` 与资源预热共用固定动作 → 普通装配栏 → 已学栏外指令 → Weapon 的顺序。`SkillBookComponent::hotbar` 记录普通栏位 → 条目下标（`kNoSlot` 为空），`entries` 保存 `SkillEntryKey{kind, value}`。种类为 `BasicAction`、`Hotbar`、`Command`、`Monster`、`MonsterSpecial` 及 `Weapon`；前五种摘要为 `basic:attack|sprint|dodge|crazy`、`hotbar:N`、`command:<leafId>`、`monster:N|wake|backup|idle`，`Weapon` 为 kind 6/value 0（`weaponEntryKey()`，摘要 `weapon`），不占普通栏，也不匹配 Command 通配。武器选择本身不授予指令，指令候选仍须已学且使用非 Weapon 入口。`skills` 保存 `SkillBinding{slot, runtimeIndex, configId, leafId, step, stepCount, link, mode, finally}`；`runtimes` 对每实体/configId 仅保留一个 `SkillRuntime`，普通栏与 Weapon 的同配置别名共享 CD、充能及 AI 尝试状态，不因入口重复初始化。`SkillRuntime` 不再持有 slot/leaf/link/mode。已学被动在出生时接入 `passiveBuffIds`。HUD 只读 `hotbarRows`、`basicActionRows` 与独立 `readWeaponSkill`。

`baseSkill` 与装配位置无关，当前标记九个叶子：10050/10060/10070、20050/20060/20070、40050/40060/40070；`ResetSkillCD` 与冷却条件/表达式按来源叶子判断，连段及狂暴变体沿用该归属。`castWhileHit` 当前全部为 false，施法可用性与受击 FSM 共用该许可，装配到第 9 栏不会自动获得破招能力。

联机回滚由 `sim/rollback/RollbackSession` 提供（编译进客户端与战斗服，无引擎依赖）。会话持有 `World`、按固定深度 `kMaxRollbackFrames` 保存每帧快照，按槽位维护已确认/预测输入：本地槽位用 `addLocalInput` 提交预测；远端槽位或没有本地输入的帧，从当前世界的 `PlayerInputStateComponent` 取方向和 held，pressed/released 清零、lateSteps 为空，即预测「状态不变」，不复制旧边沿或迟到步骤。`addConfirmedInput` 接收服务器确认（乱序、重复幂等、冲突记错误），确认与已用预测不一致时回滚到最早不一致帧之前的快照并重推；`samePlayerInput` 比较也包含有序 `lateSteps`。预测帧数超过窗口深度时 `advanceTo/tick` 返回 false 停止推进（stall），避免快照被覆盖。`resync(frame, snapshot)` 采用服务器快照复位并丢弃旧历史。会话累计 `rollbacks/maxDepth/resimFrames/stalls/mispredictions` 统计。

联机同步的服务器权威侧由 `sim/net/` 提供：`NetCodec` 用 `BinaryArchive` 将 `WorldSetup` / `PlayerInput` / `FrameInput` 编解码为确定性字节串（承载在 protobuf `bytes` 字段），解码拒绝非法方向、未知键位、不自洽的边沿或越界/矛盾的步骤序列。`LockstepAuthority::submitInput` 按槽位要求来源帧严格递增，拒绝重复或非单调提交、超前 `kMaxInputLead`(90) 帧、客户端注入非空 `lateSteps`，以及相对上一份已接受输入 held 无法合法执行的边沿。返回 true 表示接受（包括只保留电平），false 才表示拒收；窗口外的过旧递增来源帧仍接续提交 frame/held 并保留电平。首次到达时目标帧已 tick 的输入，迟到不足 `kMaxLateCarryFrames`(12) 帧时按来源帧升序写入下一帧的 `PlayerInput.lateSteps`（`InputStep{direction, pressed, released}`）；消费时从世界上一帧 held 逐步校验，无法执行的步骤只留最终电平、边沿计入 droppedInputs，方向不变且无边沿的步骤省略。`InputSystem` 先逐步回放方向与按放边沿，再处理本帧主体；按住重复与普攻连发相位每世界帧只在主体推进一次，不按位 OR 或修补边沿。迟到 ≥12 帧只更新最新方向/held，丢弃过期边沿。`needsInput` 供调用方在解码前跳过重发与非递增帧，`inputStats` 给出迟到 / 顺延 / 丢弃累计与「到达富余帧数」窗口统计。`step()` 推进下一帧并返回确认 `FrameInput`，缺失槽位沿用状态且清空边沿/步骤；每 `kHashInterval`(30) 帧记录确定性哈希，`outcome()` 返回 `BattleOutcome`，`serializeWorld` 产出重同步快照。`releaseSlot` 清除该槽位待处理输入、把提交帧基线重置为当前已推进帧，并向下一帧注入 Neutral、held=0、released=上次 held。服务端每次发送快照前调用 `rebaseSlot`，以当前世界 held/帧重建接收槽位的提交基线并清除其未来帧与补发队列；对账重同步与重连都与客户端 `NetBattleSync::resync` 的采样基线一致。`NetBattleSync` 把权威确认接入客户端回滚会话。回放 `.mgrp` 当前格式 v29（快照33/setup4）：`MGRP` 魔数 + 版本 29 + schemaHash + `WorldSetup`（含 seed、roomId 与所选 copyId，不带网络 setup4 封套）+ 连续帧输入（含 lateSteps 和权威系统命令）+ 终局 `finalWorldHash`（含快照版本 33）；`RemoveParticipantCommand` 使用追加的系统命令标签 6，保留标签 0–5，回放只读 v29，成员移除不新增快照字段；`lateSteps` 不直接进入组件或世界快照，表现事件由同版本模拟重建，不新增回放事件流。

### 输入、指令与默认键位

本地 PvE 自动战斗由 `ui/battle/LocalAutoFightController` 逐帧生成普通玩家输入。手动操作立即接管，松手后连续空闲 30 个有效逻辑帧再恢复自动。暂停、剧情和首领警告期间冻结倒计时。主动关闭后需手动重开。回放记录实际提交的帧输入，自动开关、接管计时和锁定目标只保存在本地控制器。

`sim/view/AutoFightView` 按角色和难度的 `targetScopeX/Z` 筛选有效敌人，优先响应嘲讽。`AutoFightTactics` 保留当前目标，目标失效时重选，掉血后每 300 个有效采样帧重评，并区分巡逻、警戒和等待刷怪。单向巡逻遇到边界或传送门后折返，等待期间仍逐帧索敌。站位取自 `chaseScopeX/Z`，无有效横向范围时按双方半径和跑动步长留出缓冲。过近时优先后退，贴墙可反击。

`AutoFightSkillView` 只读查询按键、技能和独立 `autoAiGate` 条件。`AutoFightSkills` 在本地维护检查间隔、次数和独立随机序列。搓招前先面向目标，末方向和终键同帧提交，手动接管时单按技能键不会补齐自动方向。远程技能可提前起手，只有短程技能可用时允许进入其射程。历史双槽神器曾按槽位就绪顺序触发、各自计冷却；C3 已替换为单个冻结的武器选择，不再按双槽调度。普通技能只提前预约同槽续段，换招前重新判断距离。候选先枚举普通栏、再 Weapon、指令及普攻，按续段/转职/普通/指令/普攻优先级稳定排序后按共享 runtime 去重，避免同技双入口重复选取或遮住当前续段。

C3 三路 AI 独立：普通 AI 使用标准 `skillAiId` / `SkillDef.aiGate`，`normalAiDisabled` 在 `AiDirect` 的零门槛放行前拒选，不能被槽位覆盖绕过；玩家自动使用 `autoAiGate`；`arenaAiGate` 仅保存竞技数据，当前无独立竞技运行入口，不以 PvP 模式代替竞技开关。K33000 原普通 AI 302200 缺失，显式 `skillAiId=0` 且 `normalAiDisabled=true`，只禁普通 AI，不禁手动或玩家自动，也不借用自动 322015 或竞技 312140。

中间房胜利后，`sim/view/AutoPortalView` 先寻可拾取钥匙，再从移动范围内能接触的门中选择允许进入的新房间。没有直接出口时，可经已探索房间折返，找回漏捡的钥匙。防守房指向本房波次模板的门不参与选路和下一房判定。移动会参考障碍命中盒绕行，实际拾取、门接触和钥匙扣费仍走原规则。若开门前已在门内则先走出再进入。换房时清理锁定目标并保留自动状态，失败或[正式终房锁胜](#pve-victory)时停止。锁胜后不再开门、接受传送接触或自动选路；即使已有传送请求，P12 也在加载、拆房和扣钥匙前取消。

M06 指令编译器归 `AxmolFighter-Tools/config_converter/command/CommandCompiler.h/.cpp` 所有，命名空间为 `mugen::tools::command`，由转换器显式编译。无头构建仅 `mugen_sim_tests` 为构造测试配置而编入该 `.cpp`，并私有包含 converter 根目录；`mugen_base`、`mugen_sim`、`mugen_sim_cli`、客户端应用与战斗服不编入指令编译器。运行时只消费 `CommandDef`，不解析指令字符串。

`sim/net/ProtocolLimits.h` 是 `mugen::sim::net` 四个协议常量的唯一声明源：`kMaxInputLead=90`、`kHashInterval=30`、`kReceivedWindowFrames=64`、`kHashHistoryFrames=900`；`LockstepAuthority.h` 与 `NetBattleSync.h` 直接包含它。当前格式为 setup4/snapshot33/replay29、成员移除标签 6。

`sim/net/LocalInputSchedule` 持有本地已排程输入、最近输入和排程前沿，按原顺序提交回滚会话并保留冗余发送历史；`InputTiming` 持有配置、时钟估计、领先量、输入延迟及反馈窗口，只接收调用方传入的时间和排程前沿。`NetBattleSync` 保留会话、采样与启动/重同步协调，启动时在快照探针前后分阶段更新时钟状态。`sim/rollback/SnapshotHistory` 持有固定深度的快照环和保留下界，使用 `World::clone` 存储；`PresentationDelivery` 持有表现去重键环和待交付事件，清空待交付列表不会清除去重键。`RollbackSession` 保留输入预测、统计、回滚与重置次序及克隆探针，在原调用位置包围快照存储。

回滚初次装入已有第 F 帧的世界时，快照位置、保留下界和已确认输入均从 F 开始。预测窗口查询不写统计；只有实际推进尝试被窗口阻止时才计一次停顿，并在采样输入前完成准入。外部系统命令中的全局暂停与慢放保留标签 1/2，但整帧拒绝，必须先校验再修改世界、输入历史或排程；网络沿用解码失败的警告/跳过策略，回放拒绝该输入，不新增断线或终止客户端策略。剧情阻挡、顿帧与 KO 慢放仍由各自规则控制。

`sim/input/InputTypes.h` 的 `InputDirection` 是屏幕绝对 8 向加 Neutral；`aimOf` 是方向到移动象限/角度的唯一换算。`InputKey` 是 flags：Attack/Jump/Skill/Dodge/Crazy/Awaken 占位 0–5，Hotbar1..16 占位 8–23，独立 WeaponSkill 占 bit24；历史 Artifact1/Artifact2 的位 6/7 永久非法，不复用。命名组合 `HotbarAll=0x00FFFF00u` 仅含普通栏，`Any=0x01FFFF3Fu` 含全部合法键；`InputKeyMask` 为同一类型的位集别名。实际普通装配栏数量按 `hotbar_slot` 表，打包拒绝超过 16 行，WeaponSkill 不占普通栏。

`PlayerInput{slot, direction, held, pressed, released, lateSteps}` 表示帧末方向/按住状态、本帧边沿及主体之前的有序迟到步骤。`lateSteps` 至多 `kMaxLateCarryFrames`(12) 步，`InputStep` 不单存 held，按 `inputHeldAfter` 逐步推导；单边沿只能按下此前未按住的键或松开此前按住的键，双边沿按前态解释为按放或松按。`isValidPlayerInput(input, previousHeld)` 校验每步及主体，要求结果等于最终 held；无世界前态的编解码校验可推导的步骤矛盾，`isValidFrameInput` 还拒绝重复槽位。缺少某槽位输入 = 状态不变、没有新边沿；显式默认输入表示 Neutral、无键按住，也须满足前态校验。同帧点按同时置 pressed/released，不置 held。边界要求 `pressed & ~held ⊆ released`、`released & held ⊆ pressed`，违反即拒绝，不修正。`PlayerInputStateComponent` 保存 direction/held、普攻连发相位 `attackHeldFrames`、32 条方向变化/按键按下历史（frame、绝对方向或 key、当帧 facing）以及环形缓冲与历史序号，全部进入快照 18 和 hash；`PlayerControlComponent.requests` 仅保存本帧有序请求并逐帧排空，暂停/顿帧期间的 `pending` 为单槽施法预输入，新请求覆盖旧请求，同键 Held 不覆盖原 Pressed 的历史序号；松开键掩码与方向变化标记也进入快照/hash，恢复时只消费最新预输入一次。迟到步骤按序写历史，帧号记消费它们的当前逻辑帧。

`InputSystem` 更新状态并生成按下/按住/松开请求，`PlayerIntentSystem` 在可控制且非施法时每帧按当前方向生成移动意图（Neutral 停止，其余跑动），硬直结束后仍按方向便继续移动；施法中方向变化仍供 FreeMove/方向列读取。普攻按住每 `input_rule.attackRepeatFrames`（当前 6）帧请求一次，其余动作/装配栏键按住每帧请求；Skill 仅按下边沿查指令，本身无动作，Awaken 预留。`HoldRelease` 已实现：`SkillCastComponent` 记录当前与缓存下一招的发起键及提前松开状态，松开对应键切到 `SkillDef.releaseSequences`；按住重复不重启蓄力。当前源数据没有此类条目，单测构造配置覆盖。PVP 禁用由 `skill_leaf.pvpForbidden` 判断，普通栏、指令与 Weapon 共用施放检查；同一共享 runtime 的所有实际绑定中任一叶禁用即拒绝，不能换别名入口绕过，未绑定叶不参与。

指令流水线：`skill_leaf.command` / `commandPriority` → 转换器调用 `mugen::tools::command::build`（`AxmolFighter-Tools/config_converter/command/CommandCompiler.h/.cpp`） → `battle_command`（`conf/battle/CommandDef{id=leafId, skillId, steps, priority}`）→ 技能簿预排候选 → `resolveKeyPress`。空串不允许指令释放；语法只接受 `↑↓←→↖↗↙↘` 和 `<Attack>`/`<Jump>`/`<Skill>`，无空白、最多 8 步且以按键结尾，横向编译成相对朝向的 Back/Forward。打包拒绝非法语法、被动或 basicAction 叶子带指令、同一基础职业谱系（含兄弟转职）出现相同步骤（不同优先级也不允许）。运行时只读编译结果，不解析字符串。`input_rule` 必须恰有 id=1 一行，`attackRepeatFrames` 与 `commandStepFrames` 均为正数；当前相邻指令步最大间隔为 9 帧。

指令只在结尾键按下边沿从历史向前匹配，跳过 Neutral 和未要求的斜向，要求的斜向必须出现，其他不匹配方向中断；`↓↓` 需要中间松开产生两次方向变化。朝向锁定为首步记录的 facing。候选为已学主动指令叶子，无需装配；排序为优先级降序 > 步数降序 > 技能 id 升序，取第一个匹配且可释放者，全部不可释放时回到键本义。成功后推进 `commandHistoryFloor`，历史不再被重复利用。栏外候选以 `SkillEntryKind::Command` 和 leaf id 标识，已装配的指令条目复用其 `Hotbar` 条目；叶子 11012 已加入树 11，指令为 `←↓→<Skill>`。

本地战斗、联网战斗与城镇共用 `sim/input/InputSampler`，仅采样状态及边沿；同轴对向方向键后按者优先，`hasChange` 检查变化。`ui/input/KeyBindings` 默认：方向键移动；X=Attack，C=Jump（当前基础动作 Sprint），空格=Skill，Z=Dodge，V=Crazy，B=Awaken；A/S/D/F/G/H=Hotbar1..6，Q/W/E/R/T/Y=Hotbar7..12，U/I/O/P=Hotbar13..16，N（`KEY_N`）=WeaponSkill。HUD/虚拟摇杆也只回调对应键的按下/松开。`KeyBindings::save()` 通过 Axmol `UserDefault` 的 `input.keyBindings` 保存整套 `KEY_NAME=InputName` 文本。`load()` 只读，缺键使用默认值。空串、重复物理键、未知物理键或逻辑输入（含旧 Artifact1/2）会整套拒绝，记录英文错误，内存采用默认值并返回 false。`BattleScreen` 和 `TownScreen` 启动输入时调用 `loadAndRepair()`，才会修复损坏记录。默认值、序列化与校验在无引擎依赖的 `KeyBindingsData`，改键界面留待设置界面。`ClickRunModeData` 按正 int64 `characterID` 生成 `input.clickRunMode.<十进制ID>`，存储文本只接受规范 `0`/`1`/`2`（`2` 在枚举校验前归一为 Run），非法文本拒绝且不改写；`ClickRunModeStore` 只用 Axmol `UserDefault` 读写，缺键不创建并视为 Run，保存只写 `0`/`1`。本机会话与城镇启动经 `resolveSessionClickRunMode` 填入 `PlayerSetup.clickRunMode`；显式离线角色、职业预热与联网仍为 Run。`SettingsPanel` 保存前核对选角身份，写后复读。损坏值在进城前提示修复或返回登录。

手机 HUD：`BattleHudPanel` / FairyGUI `Screen_Battle/SkillPad` 在右下固定普攻、跳跃、闪避，普通技能为 16 个；旧双神器按钮为历史布局。独立根节点 `weaponSkill` 绑定 `InputKey::WeaponSkill`（默认 `KEY_N`），通过 `HudView::readWeaponSkill(hudWorld(), player)` 读取入口、叶子、图标、可用性及共享 CD/充能，默认武器或无有效绑定时无武器槽，不占普通栏也不重算规则。爆气使用 `InputKey::Crazy`，觉醒仍为隐藏占位。`HotbarPager` 按 `HudView::hotbarRows` 的 `hotbar_slot.page` 分页，动态发现 `skill0`..`skill15`，按全局 `hotbarKey(index)` 绑定并隐藏空余节点；默认 16 栏均在第 1 页，第 13–16 栏的默认装配为 0。切页先松开仍按住的栏位键，页码不进入 sim；冷却读取 `HudView`。不据此宣称视觉验收完成。

场景脚本改用下列格式，同帧同槽位行合并为一份输入，缺帧保持状态；`buff` / `cmd` 行语义不变：

```text
<frame> <slot> dir <Neutral|Up|UpRight|Right|DownRight|Down|DownLeft|Left|UpLeft>
<frame> <slot> press <Attack|Jump|Skill|Dodge|Crazy|Awaken|Hotbar1..Hotbar16|WeaponSkill>
<frame> <slot> release <Key>
<frame> <slot> tap <Key>
```

键名区分大小写；历史 Artifact1/Artifact2 作为未知键拒绝，不映射为 WeaponSkill。

表现事件带稳定身份以便回滚去重：`PresentationEvent` 的 `ordinal` 每帧从零重计，`seq` 仍为全局单调；`RollbackSession` 收集各帧事件，按「帧 + 实体 + ordinal + 载荷」哈希去重后经 `eventsToPresent()` 输出，重推产生的同帧同内容事件被跳过、误预测产生的新事件照常呈现（不撤销已播放事件）。联机和离线战斗都由 `WorldPresenter::presentEvents(events, …)` 消费显式列表，不再按 `seq` 单调去重。离线 `LocalBattleMode` 在引导后及每次成功 tick 后立即复制事件，`TownScreen` 在初始化后及每次成功 tick 后同样复制到 `LocalPresentationBatch`，按 tick 先后与帧内原序保留待交付副本；零 tick 渲染不重新收集世界队列，而是重试尚未确认的批次，已确认的批次不重播。联机 `NetBattleMode` 保留 `RollbackSession::eventsToPresent()` 中的有序事件，只有收到 `Presented` 才调用 `clearEventsToPresent()`。sim 的事件生命周期不变：`PresentationEvents` 保留至下一帧 P0 才清空，队列及序号参与快照/hash；客户端批次不进入 sim。

`WorldPresenter::present` / `presentEvents` 返回交付确认 `PresentationStatus`：`Preparing` / `Failed` 均不消费供给批次，调用方保留有序副本；`Presented` 表示整批已按既有事件过滤与消费策略处置，调用方此时才清空批次，并不表示每条事件都播放。两个入口共用私有批次管线，分别保持世界队列序号去重与显式交付列表的消费策略。事件消费后重新读取血条视图，避免节点回收后沿用旧借用。`conf/map/LayerDocument` 持有地图 JSON 文档并校验对象根；逻辑加载与渲染加载各自保留 IO、诊断、字段解释和独立读取时机。

`AudioManager` 分别持久化音乐与音效开关（`audio.musicEnabled` / `audio.effectsEnabled`）。地图 `soundId` 只在 `WorldPresenter` 成功发布候选地图时提交，Preparing/Failed 保留原曲；音量与循环读取 `res_sound` 作者值，同曲更新增益/循环且不重播。地图音乐使用带代次的所有权，旧表现层析构不能停止新地图已认领的曲目。静音与后台切换保存作者增益，恢复时按对应开关还原。

房间候选 `PendingEntry` 持有目的地 `MapPresentationView{mapKey, roomId, enteredFrame}`、`MapPresenter::Prepared`（同图时使用分离的 entity 根）及独立 `AvatarPresenter`；候选相机、普通角色与头顶生命条资源包通过就绪检查后才提交，准备或失败期间保留已发布房间。`loadMap` 同样先 prepare 成功再释放旧房间。城镇先预检 NPC 配置，`commitPending` 在候选角色层上创建全部静态 NPC，成功后才替换旧房间；远端角色不阻塞就绪。首次发布失败不揭盖，确认重建时沿用尚未消费的 1424 返城数据，取消则返回登录。

交付确认与 `presentationReady()` 分开：后者描述已发布画面的就绪状态，用于揭盖和打开 HUD，不能据此清空事件。`LocalBattleMode` / `NetBattleMode` 在每次 `Presented` 后克隆当前世界与本地角色身份供 `hudWorld()` / `hudLocalPlayer()` 读取，普通 tick 也刷新；已有发布后遇到 `Preparing` / `Failed` 则保留上一份 HUD 事实并冻结玩法控制。`publishedRevision()` 不是 HUD 刷新的唯一触发器。20016 报告 KO 或超时终局时，客户端须等权威 `end_frame` 对应的世界返回 `Presented` 后再显示结算。无法取得该帧时明确报错，禁止用当前世界代替。Duel 已确认的投降或断线判负立即结算。组队[锁胜窗口](#victory-window)不是终局通知。

技能按钮避让仅在 `Presented` 时一起更新相机可见区域和本机角色的插值原点 `{x, y+z}`，准备或失败时保留上一份投影。原点不叠加受击抖动或骨架偏移；避让只调整透明度，不改变点击和施法。

战斗文本由 `WorldPresenter` 在既有事件接受过滤之后，按原序复制 `FightTip`、`SceneTitle`、`PortalDenied` 到专用待交付批次；`takeTextBatch()` 一次转交并清空，`textEpoch()` 标识文本入口。换房、同地图新入口或帧号倒退触发的候选在提交时先重置旧文本入口，再消费本次确认批次；`Preparing` / `Failed` 不把供给事件送入文本队列。成功的网络快照重同步和退出仍经既有显式重置清理文本；这些客户端状态不进入模拟、快照或 hash。

`IBattleMode` 转发文本入口与批次；实际 `BattleScreen::onLoadingRevealed()` 回调之前禁止排空，保留 HUD 创建前产生的引导文本。`BattleHudPanel` 在玩家 HUD 数据有效性判断之前处理入口清理及文本交付，揭盖后以真实秒数推进 `ui/battle/BattleTextPresentation`；该对象借用 `Screen_Battle/BattleTextPresentation` 节点，并在节点和资源包释放前销毁。传送门拒绝提示只匹配当前本地角色的完整世代句柄。

三个文本域独立读取 `/UI/fight_tips.json`、`/UI/scene_names.json`、`/UI/content_text.json`，排队记录持有查询结果副本；缺失、无效或不可显示的记录给出包含域、资源路径及具体 ID 的英文诊断。UI 文本导出器默认严格校验；经项目确认，正式发布可显式添加 `--allow-missing-battle-text`，仅对这三个域缺失的引用行或显式 `zhcn` 告警并跳过，畸形数据仍拒绝。当前已发布 186 条提示、2373 条场景名和 1 条传送门文本，其中场景 300000 为 `1-1`；仍缺 54 个实际场景标题引用及动作 `4022101` / `4022201` 引用的 FightTip `16301`，不补造文案，运行时遇到缺项报告对应 ID 的 `entry is missing`。提示记录保留原始 `nextTips`，后继缺项不使整个文本域失效。三份资源经两次真实导出逐字节一致及实际 C++ store 加载验证；新增 macOS 资源后需重新 configure/build。V5 组件已隔离发布并合入，客户端验证与整体验证门尚未完成。

逐击反馈来自 `sim::HitImpact{bool critical}`，`event.entity` 为受击目标；只按内部 `HitEvent.result == HitResult::Hit` 的直接事实产生，零伤害仍通知。Miss/Evade/NoDamage 与 DOT/Heal 不触发，不从 HP 变化或飘字反推命中。Avatar 按普通/暴击两档短闪，计时包络只在 render 层，与既有状态亮度叠合，不写模拟状态。专用 `avatar_hit_flash` shader 只提高 RGB；状态亮度的原 alpha 语义保持不变，命中结束后精确恢复原材质对象，共享 `avatar_intensity` 未改。本轮顿帧仅测量，不改变玩法计时；短闪参数是全局初值，实机观感与舒适度仍待验收。

表现层显示节点复用与伤害飘字（`WorldPresenter`）：`AvatarPresenter` 按实体句柄逐帧比对外观身份（实体组 + 配置行 id + 是否绑定动作文件），回滚恢复快照后同一句柄指向另一个实体时回收并重建显示节点（同时丢弃该句柄的宠物与换装覆盖）。无时装的 Avatar / 无动作文件的 Spine 节点摘下后按外观键进入复用池（每键上限 8、合计上限 64，复位颜色/缩放后重放动作），`loadMap` 与表现层析构时清空；时装角色实例私有，不入池。P-7：`render/` 与 `ui/` 只通过 `sim/view/` 读取世界事实，另可 include `sim/present/PresentationEvent.h`、`sim/present/ResourcePlanQuery.h`、`sim/debug/DebugCommands.h` 与 `sim/town/TownCommands.h` 这四个窄公共接口头；不 include 组件头或 sim 内部实现。`PresentationEvent` 的 `HurtNumber` 载荷携带 `critical`、`hasContact`、`contact`（命中接触点，屏幕平面），不进入追踪输出。伤害飘字用位图字体 `Content/mugen/font/hurt_{normal,hero,crit,word}.fnt`（共用图集 `shared.png`，普通数字 / 受击数字 / 暴击数字 / 状态文字），`ax::Label::createWithBMFont` 按字体池化，按 50ms 步进播放 20 步（放大回落 → 停留 → 上升淡出），最多同时 64 个可见标签。暴击正伤害的数字与“暴击”共用随机偏移和时钟，按缩放后的高度分行，超限时整组回收。`Miss` 显示“未命中”，`Evade` 显示“闪避”，仅按下闪避键不发提示。Buff 飘字按下文的生效规则触发。其余预留字形及标记见 `Content/mugen/font/README.md`。新增 `Content` 资源后需重新 configure（`cmake -S AxmolFighter-Client -B AxmolFighter-Client/build`）才会进入 Xcode 产物。`Content/mugen/font` 不进 Xcode Copy Files；应用与引擎测试目标均通过 `mg_sync_bundle_fonts` 在 POST_BUILD 同步到包内（macOS `Contents/Resources/mugen/font`，iOS 扁平包 `mugen/font`，在隐式签名之前），增删改一次正常构建即生效。Win/Linux 仍符号链接 `Content`。


特效预建与材质：转换器保留 `effect.preloadCount` 到 `EffectDef`（参与配置 schema hash），本地与联网战斗在加载地图后通过 `collectBattleEffectIds(setup)` 收集装配和房间怪物可达的特效，并按外观键预建节点；同键汇总可达配置的预建数，配置容量优先于普通 8/64 回收上限。`WorldView` 复用快照字符串，`AvatarPresenter` 用实体状态标记存活。`RoleIntensity` 通过独享材质 uniform 传入真实倍率；`Ghost` 从当前只读事实恢复启用状态，每 0.12s 捕获一次插值姿态并在 0.5s 内淡出；保护描边由纯查询 `view::readProtectionOutline` 按当前合闩来源恢复，捕获只含主身体及已嫁接槽，不含独立翅膀、武器、光环；旧 `SuperArmorBorder`/`WhiteFrame` 事件仅作诊断。自定义 shader 位于 `Client/Source/shaders`，由 Axmol 自动编译。联网面板额外统计 snapshot 克隆次数及平均/最大耗时；`RollbackSession` 仅提供非序列化探针，墙钟和计时结果留在 `NetBattleMode`，耗时包含在已有 sim/net 统计内。

Ghost 生命周期：角色与特效片段进入即启用，零值 Ghost cue 也有效，退出即停；事件保留为诊断，渲染不靠事件锁存。纯查询 `VisualEntityView.ghostActive` 是类型匹配的当前片段 Ghost 或真正取得狂暴的 `BuffInstance.latched`；`ghostSamplingPaused` 仅来自 `PauseComponent.paused`。降级的 Crazy 仅在实际 false→true 时手动取得门闩，End/Exit 只释放一次，转换器要求 `maxStacks=1` 且 persistent op 为空。这些查询复用既有反射状态，其自身不新增布局；v23/v16 由 `HitImpact` 升级，v24/v17 来自 CopyRun/放置/传送门契约，v25/v18 来自 F2a 基础布局；先前26/19 包含既有 BuffList 的两个 S4c 回调归属槽及限定的绑定/bye/rattle 实现，此前27/20 的 S4e Ability 布局最初惰性引入，现承载限定运行规则；当时28/21 在此基础上追加反射的 `RoomEvent.portalEntity` 与 `PortalDenied.portalEntity`。空事件批次、快照及回滚后均以当前事实重新协调 Ghost。冻结/定身停止发射且暂停 0.12s 采样相位，开关切换保留相位，已发射残影仍在 0.5s 内淡出；Boss 警告或 `actionScale=0` 本身不等于冻结。

Ghost 捕获只含主身体及已嫁接槽，不含独立挂件；位置用插值 forecast 的 `{x, y+z}`，尺寸取源身体包围盒，以宽度一半为画布脚底原点，朝向只镜像一次。shader 输出 `(C*A, A)`，`SRC_ALPHA + ONE` 混合得到 `C*A²`。颜色来自显式配置，`WorldPresenter::setEntityGhostColor` 另提供按实体外观身份守卫的外部 RGB 覆盖入口；接口不代表已实现伙伴玩法或伙伴状态。

保护描边：`view::readProtectionOutline(const World&, Entity)` 每次 present 都按准入顺序重算最先存活的合闩来源（latched ∧ ¬removing ∧ Lowered ∧ Active persistent Visual），连续游玩与冷恢复都如此。连续游玩中，更早准入但延迟激活的另一样式来源可以改样式并重开绘制时钟；同样式重叠交接保留时钟与开场。冷恢复因没有反射首次展示/纪元而重开绘制时钟，不能复原历史相位。暂停中新发生且仍占用已分配隐藏画布时，可能暂时沿用旧画面直到解除暂停（源实现也如此）。WhiteFrame 消费端已接入；Buff 159 仅在 fightType 7/25/8/32/35 准入，默认 0 被拒绝，不宣称普通副本一定出现。不再声称保护描边无法从当前事实恢复；保护描边仍不新增反射状态。P1 当时保持快照23/回放16/setup1；v24/v17/setup1 来自 CopyRun/放置/传送门；v25/v18 来自 F2a 基础布局；先前26/19 包含既有 BuffList 的两个 S4c 回调归属槽及限定的绑定/bye/rattle 实现，此前27/20 的 S4e Ability 布局最初惰性引入，现承载限定运行规则；当时28/21 在此基础上追加反射的 `RoomEvent.portalEntity` 与 `PortalDenied.portalEntity`，setup2 仍来自 PlayerSetup.clickRunMode。画布仍用一像素描边、0.09s 起始缩放和 0.3s 金红闪烁。

连击与评价由 `ComboMeterComponent` 提供：命中时累加连击数并结算评价经验，超时（`kComboTimeMs` 2000ms）清零，并按评价等级每帧衰减。评价经验按 `kComboStageExp` 阈值（200/500/1000/1700/2500）映射为评价等级，封顶 2500；击杀与眩晕各额外增加 `kComboKillExp`/`kComboStunExp`（50），首领（roleType 4）按 `kComboBossExpRate`（3）倍率结算，击杀奖励按目标去重。评价等级供 Buff/能力条件读取；连击规则按评价等级写入 `ComboExpScale` 倍率。

连击数 250 归入最后一档（M=3、N=1.5）。特效最后一个片段因撞墙 EndClip 结束时不生成后继特效，退出片段清理位移策略前保留该结束原因。变身表现事件携带本次实际替换的旧、新实体句柄。`bootstrapBattle` 失败后清空世界，包括未序列化的临时状态。

`Config::loadBytes` 校验候选归档后，从该归档重建受击保护角色到 Buff、随机掉落角色到物品、仅有未开放武器来源的技能 ID 集合三项索引。最后一项按技能合并来源，不缓存叶属性。全部成功才连同归档一起替换；失败时原加载状态、行存储、借用指针和索引均保留。

`AvatarAssetArchive` 是头像资源的构建与归档数据，按原顺序保存 `aniDatas`、`combatTimelines`、`motionMaps`；`AvatarAssetCache` 只持有加载、绑定、清理和只读查询，转换器直接写归档，保持既有字节与 schema。配置转换在索引前要求配对数组长度相等，并拒绝无效模式、目标、观察器容量和非正缩放；运行时 `ConfigSemantics` 校验归档仍保留的语义，再发布配置与索引。源表中已被转换丢弃的信息必须在转换端校验。

逻辑地图加载区分读取、解析或对象根失败与合法空地图；`MapRegion` 完整加载成功后才替换已有区域。世界初始化失败恢复默认世界，房间传送先确认目的地图可加载，再执行旧房间清理和费用扣除。

`core/ecs` 是数据 ECS，不含 `core/bt` 与 `core/ecs/System.h`。`Entity` 是低 20 位 index、高 12 位 generation 的句柄，0 无效。`ECSManager<ComponentTuple, SingletonTuple>` 按登记顺序固定类型 id，以 sparse/dense 数组保存可拷贝的反射组件，tuple 保存单例。生产登记表在 `sim/Components.h` / `sim/Singletons.h`；核心不依赖测试头文件。系统是 `void runXxx(World&)` 自由函数。

`destroy` 只标记，实体到 `flushDestroyed` 才失效。回收的 slot 按销毁请求顺序进入 FIFO 空闲表，存活列表稳定压缩，generation 用尽的 slot 永久退役。`each<Ts...>(fn)` 按创建顺序遍历，以本层遍历开始时的实体数量为界。只读和可写遍历共用深度计数，同一世界由单线程访问。最外层遍历退出前禁止回收和反序列化。遍历深度只属于当前实例，复制构造时从零开始，赋值时保留目标实例的深度。组件池增删后须重新 `get/tryGet`，避免使用因扩容或交换移除而失效的引用。

快照按登记顺序保存实体分配状态、组件池和单例，保留待销毁次序、下一创建序号和空闲表。`ECSManager::writeSnapshot` 可以嵌入世界归档，最外层写入者统一调用 `finish()`。`hash` 对快照字节使用 xxh64。`ECSManager::deserialize` 只接受从未分配 slot 的空管理器，失败时保留原状态。`World::clone()` 复制世界配置、初始化标记和独立的 ECS 数据，副本从遍历深度零开始。

系统入口仍由 `kSchedule` 统一调度。单次施法、角色推进和命中结算等过程在各自实现文件内封装。跨帧状态留在 ECS 中，纯查询独立于提交操作。同步回调可能改变实例列表或触发下一层结算，回调返回后按实体句柄和实例序号重新定位需要继续操作的数据。

施法 API 在 `sim/skill/SkillRules` 分为三步：`queryCastAvailability(const World&, entity, skillIndex, CastSource)` 为纯查询，返回 `CastAvailability`，不触发 Buff、不消耗 RNG 或次数；`prepareCast` 对有效条目触发 `BeforePrepareSkill` 后重查条件，并仅在 `AiDirect` 下设置 SkillAi 检查冷却、抽概率并扣减可用次数，成功返回 `PreparedCast`；`commitCast` 立即开始施放或写入下一招/切招。`CastSource{PlayerKey, AiDirect, Command}` 区分释放来源，只有 AI 直发检查 SkillAi 闸门；玩家按键本义和指令共用准备/提交入口。

`sim/skill/LoadoutBook` 持有装配条目枚举与技能簿构建，保留学习、装配栏、链与模式的既定顺序；施法与冷却入口仍在 `SkillRules`。`sim/input/InputHistory` 只负责历史环写入和按固定键序记录按下沿，方向请求、朝向采样、警告门控和连发推进由 `InputSystem` 持有。`sim/skill/timeline/ClipPlaybackQuery` 按显式角色/特效种类读取片段并复制播放配置；进入、退出、控制和 cue 执行仍在原时间轴入口，配置采样位置不变。

`sim/ai` 先按出生难度从 `role.aiId` 选出 `AiDef`，再用 `AiDef.treeId` 通过 `Config::getById<AiTreeDef>` 查找 [行为树目录](AxmolFighter-Editor/Assets/mugen/ai_trees/) 定义的树。多个 AI 可选同一棵树，引用无效时不回退。当前 `ai.lua` 每行都显式指定 `treeId = 1`，怪物行为不变。

所有树共用 `BehaviorTree` 遍历逻辑和 `AgentDecision` 的条件与动作。根 `Selector` 的子节点顺序决定分支优先级，失败时同帧继续，成功或运行中则停止遍历。树 1 的八个分支依次处理激怒警觉、视野警觉、巡逻后尝试待机技能、巡逻、普通技能、追击、游走和待机。进入警戒后即使警觉技能失败，也保留警戒并解除旧移动的抢占限制。玩家输入路径不变。

`AiSystem` 在 AI 阶段按优先级降序、原配置索引升序，通过纯 `queryCastAvailability` 筛选并依次调用 `prepareCast`，完成准备 Buff、概率抽样、检查冷却与次数消耗；全部失败时同帧继续追击/游走。首个成功请求的绑定下标写入反射字段 `IntentComponent.preparedAiSkill`（`SkillBindingIndex`，`kNoSkill=-1` 表示无请求，0 合法），并经 `completeCastSelection` 更新共享间隔。该字段与直发 `presetSkillIndex` 独立，不再保存候选数组和计数。Wake/Idle 同样在选择阶段准备。`SkillRequestSystem` 先处理直发，再对已准备的 AI 请求调用唯一提交入口 `commitCast`，不重复准备；待处理受击可以阻止提交，但不跳过已完成的 AI 尝试消耗。Wake/Idle 未绑定 SkillAi 配置时直接通过该闸门。移动仍共用 `RoleFsmSystem` / `LocomotionSystem`；攻击中跳过行为树，同条目续接仍允许；移动中只允许更高优先级的分支抢占。`WorldSetup::aiEnabled` 可整体关闭怪物决策，并随回放/快照归档，保证跨端重放一致。自动战斗、走向传送门不在此实现范围。

`sim/room` 装配战斗房间的门、障碍和物品：门采用 Close/Active/Transfer 三阶段，未锁胜时 Fight_End 才开放 Room 类型门；碰撞请求延迟到帧尾换房，保留玩家与 `isPassRoom` 角色句柄和池状态。障碍按受击次数销毁，死亡掉落接入命中结算，物品抛射完成后可拾取并施加 Buff。

房间原型装配与初始/波次生成由 `RoomSpawnRules` 持有；`RoomRules` 保留进入顺序、副本状态、掉落和传送规则。`GoodsRules` 中的 `acceptGoodsCollect` 是唯一收集准入事务：校验阶段和钥匙余额后，依次锁定拾取者、记录放置释放、写入余额并重置动作与音效。物理接触的奖励仍由 `InteractSystem` 在准入成功后执行；自动拾取保留自己的阶段与奖励策略。

`RoomDirectorSystem` 推进 PVE 房间状态机（清场、Clear/Defense/Survive、波次、复活、KO 慢放）与 PVP 决斗（按 `WorldSetup::pvp` 分支，不按房间类型猜测：禁用复活，出生位置不读房间 `actorPos*`，而按阵营分左右两队；玩家阵营不得为中立 1，`bootstrapBattle` 会拒绝中立玩家；一方被清空判 KO，超时按剩余生命比例判定）。模拟内的复活和回城命令走 `FrameInput.systemCommands`；胜负读房间事实，不以表现事件交付为准。锁胜后的个人返城由外层处理。限时与出生生命倍率来自 `WorldSetup::pvpTimeLimit`（默认 100 秒）与 `pvpHpScale`。

<a id="pve-victory"></a>

**正式主线终房与胜后留场**

- 单人和组队共用[模拟判据](AxmolFighter-Client/Source/mugen/DESIGN.md#final-victory)：可见章 `mainCopys` 的非 PvP Battle，在 `FinalBoss` 房实际进入胜利且未失败才锁胜。清敌、胜利排队或没有可走的门都不算。锁胜前（含同帧）先处理守护目标死亡、清怪超时和团灭；团灭有共享次数则等复活后重查，无次数则失败。锁胜后不再改判。
- 存活者可继续移动、战斗和拾取。锁胜时或之后阵亡者留在原镜头观战或返城，不可操控、拾取或复活，不提示、不扣次数。终房自动拾取仍按未缩放的模拟时间延迟 2000 ms，按槽位升序选首位存活队员；拾取和 Collect 尾段都不决定关房。
- 单人由 `LocalBattleMode`、组队由 Battle 在首次锁胜时各为本局启动一次 `VictoryDeadline`：按包含睡眠的连续时钟计时 60 秒，后台和卡顿不延时。到期先于新请求和追帧，恢复时已超时就立即按胜利收尾并进入返城流程。权威端读时失败须报错并按胜利正常收尾一次，不换时基。期限不进模拟、快照、哈希或回放；联网客户端只[估算剩余时间](#victory-window)。
- 交互约定：原 HUD 非模态显示胜利、倒计时与个人返城，收起暂停和自动；返回键与按钮同路。单人按锁胜时冻结的用时、最高连击和评价展示，组队不推算成绩。单人导航明确失败后只手动重试，不重开、不重置期限；组队按[离席与返城](#party-departure)处理。

`sim/room/CampHealthSummary` 为房间判定和表现事件共用的纯查询：按实体创建顺序汇总带玩家槽位的活动英雄（含已死亡英雄），排除回收中实体，再按阵营总生命与总上限求比例；总上限非正时比例为零。存活人数、阵营是否在场和胜负规则仍由房间导演持有。

Buff 求值通过 `BuffInternal.h` 的只读 `Query` 采样当前寄存器与实例身份，`BuffEval.cpp` 每次按身份查询，不持有跨回调实例指针；可变 `Exec` 仅用于执行。`sim/buff/AbilityRules` 持有根特效创建者校验、首个出生回调前登记及回调后继续判定，由 `sim/life/EffectAssembly` 装配特效时调用。`EntityFactory` 保留分派、队首排空与房间元数据附加。非活动但仍存在的能力可接收根，保留含失效世代的有序历史；停止、销毁和恢复策略仍由原生命周期入口执行。

`sim/combat/ContactRules` 持有接触路由与上下文填充，接触排序、命中闸门和结算仍在各自入口。`sim/role/HitStateRules` 推进倒地完成闩和未完成时的计时；状态转换及进入回调仍由 FSM 在追击处理后的原位置执行。

`sim/view/WorldFacts` 提供当前 tick 输入的只读事实入口，借用只在 tick 内有效；世界保留输入指针的安装和移除职责。战斗服复活准入通过既有 `HudView` 房间事实读取复活状态。`DamageBox` 仅保留几何与反射，调试绘制位于 `render/debug/DamageBoxDebug.h`；`avatar/data/SpineAssetQuery` 统一资源表到动作路径的查询，装配入口保持原有查询时机和独立缩放规则。属性曲线使用 `conf/keys/AttributeCurveKey` 区分 profile 与 level，运行时和转换器共享同一排序键；配置行和归档格式不变。

命中与 DOT 共用 `combat::rules::standardHurt`：英雄用物攻与等级伤害表，召唤物递归取最终主人的标准伤害，其它角色用基础伤害与十级分段伤害表；召唤物没有有效最终主人时标准伤害为零。命中公式的攻防倍率、暴击与增伤仍读取直接攻击者的属性。

## 配置流水线

维护入口见 [Config 逐表索引](AxmolFighter-Config/README.md)。仅改表可单独 Pack；要从自有输入重建整套数据，使用 [整链重建说明](AxmolFighter-Tools/config_converter/README.md#整链重建)，不要用 `publish-data` 代替。以下从仓库根运行，使用已构建的转换器。macOS 先确认 `/Volumes/Alice` 已挂载且 `OpencodeTmp` 同卷可写，新建独占目录，把 `TMPDIR`、`TMP`、`TEMP` 都指向它；另备独立的 Content 资源根（含 `mugen/spine`）。

```sh
python3 -B AxmolFighter-Tools/config_converter/prepare_avatar_v3.py \
  --editor AxmolFighter-Editor --output "$TMPDIR/avatar-v3"
python3 -B AxmolFighter-Tools/config_converter/rebuild_data.py \
  --root . --converter AxmolFighter-Tools/build/config_converter \
  --assets "<独立Content资源根>" --avatar-workspace "$TMPDIR/avatar-v3/Workspace.json" \
  --output "$TMPDIR/rebuilt" --allow-missing-battle-text
```

第一步在隔离前准备正式 B 的 v3 输入。第二步从 `--root` 读取 Config 四目录与 Editor 行为树，用私有地图/AI 工作空间和独立的 v3 动作工作空间生成 `$TMPDIR/rebuilt/Content`，并核对 v3 源、F02 与正式 B 的归档指纹。输出目录必须在项目与各输入树外、尚不存在；失败保留现场，重试换新输出。结果供对照，不覆盖正式 Content，也不是完整客户端资源包。示例开关只透传给 UI 导出：当前 FightTip `16301` 有两处缺失引用，另缺 54 个房间标题；默认严格模式会拒绝，详见下文。

重建后从仓库根单独核对源表样例和发布地图；AI 双表对照另见[独立校验](AxmolFighter-Tools/config_converter/README.md#独立校验)。

```sh
AxmolFighter-Tools/build/config_converter lua AxmolFighter-Tools/config_converter/script/validation/validate_tables.lua AxmolFighter-Config
python3 -B AxmolFighter-Tools/config_converter/script/validation/validate_layers.py \
  --converter AxmolFighter-Tools/build/config_converter --source-dir AxmolFighter-Config/map_source \
  --layer-dir "$TMPDIR/rebuilt/Content/mugen/map" --all
```

**C6 隔离重建（历史记录）**：当时通过自有输入接替验证。与 C4/D27 基线相比，11 张表共 891 行有变化，行身份不变；`config.bin` 的 SHA-256 从 `c6bb037d…` 变为 `6c418a88…`，后者为当时的正式包。`avatar.bin` 与正式 B 逐字节一致；11 份 UI JSON（含剧情）与当时本地已更新版本一致；924 份地图剔除 `_gen_meta_` 后正文一致。此结论不替代实机验收。

<a id="config-round1"></a>

**首轮改表后的正式配置**：`AxmolFighter-Client/Content/mugen/config/config.bin` 为大端 MGCF v1，`schemaHash=7905952562687231088`，21,493,719 B，SHA-256 `9b3dae69a115e553f1bebb2c52b39df326410fca9683616c5418b937950e2292`。正式 Content 的 `verify` 读回成功；51 张表中 47 张字节不变，Stage、Town、Weapon、`battle_ai` 共净减 116,641 B。正式 B `avatar.bin` 未变。

首轮验收使用 setup4/snapshot32/replay28，格式升级另见 [MG-1/2 第二轮验证](#mg12-validation)。严格文案导出仍因 56 处缺项失败；macOS 原包缺 `soft_oal.framework`，定向测试只在补装框架的隔离副本运行。G8（143028/K33000）仍冻结，未实发。

`pack <ConfigDir> <ContentDir>` 与 `publish-data <ConfigDir> <ContentDir>` 都接受 `[--workspace <Workspace.json>] [--official]`，各选项最多一次。省略项目文件时用编译时默认值（通常为 `AxmolFighter-Editor/Workspace.json`），指定项目加载失败不回退。AI 树只读所选项目文件所在目录下的 `Assets/mugen/ai_trees/*.btree`，不递归，不由 `ConfigDir` 或个人挂载决定。`--official` 忽略个人挂载，不切换资源版本。

在[独立 Editor](AxmolFighter-Editor/README.md#怪物行为树) 中的 `/mugen/ai_trees/` 新建或编辑 Behavior Tree。每个 `.btree` 文件用 JSON v1 定义一棵树，见[怪物通用行为树](AxmolFighter-Editor/Assets/mugen/ai_trees/monster.btree)。树的 `id` 必须是正整数，在所有文件中唯一。`config_converter` 按树 ID 排序，每棵树生成一行 `battle_ai_tree`（`AiTreeDef`）。`SubTree` 只能是根的直接子节点。打包时按序插入被引用树的根分支，每次展开独立分配节点 ID 和分支冷却。展开后每树 1 到 32 个根分支、最多 256 个节点、深度上限 16。循环引用、缺失引用或超限均报错。根下标为 0，`children` 按执行顺序保存本树的零基下标。树名、注释和画布坐标不写入 `config.bin`。转换器和归档语义校验共用 `validateAiTree`，逐树检查。新增和选用行为树的示例见[怪物 AI 配置指南](AxmolFighter-Config/AI.md#编辑怪物行为树)。

1. **`AxmolFighter-Config/table/*.lua` 是已登记配置表的唯一维护源**，Pack、Game、Town 各自按需直接读取。项目注解、增删行与顺序已落实到表中。直接维护 `skill_tree` 的职业、类别和 `leafIds` 顺序（树 11 含 11012）、`skill_leaf` 的输入与许可、`attribute` 的逐级属性、资源筛选后的有效行与路径，以及 `town`、`camp`、`room` 各自的传送门和 NPC 槽位与 X/Z 坐标。地图重建不回填这些摆放值。
2. Pack 登记 **57 份 Lua 输入 = 38 张共享表 + 19 张降级源表**，不含派生表，也不计仅由服务端读取的主线、准入等业务表。原 `table/` 下的 `armament.lua`、`artifact.lua`、`dungeon_entry.lua` 已原样移至 `archive/legacy/`，见[新旧路径对照](AxmolFighter-Config/README.md#未登记文件与旧映射)。保留历史记录中的旧路径和行号；归档原件不得删除、移回或重新登记。旧注解、旧映射不参与维护或重建，不重导覆盖 Config。
3. `config_converter` 使用两层登记：`AxmolFighter-Tools/config_converter/source/SourceTables.h` 的 `MG_SOURCE_TABLES` 登记降级源表；`conf/ConfigTables.h` 的 `MG_CONFIG_TABLES` 登记 38 张共享表和 15 张派生表。第一阶段新增 `prologue_preset.lua`、`profession_skill_access.lua`，生成 `battle_prologue_preset` 与 `battle_profession_skill_access`；Game 亦读取相关 Lua，但任务交付事实不进 `config.bin`。转换器按实际战斗键核基础默认栏、序章临时武器及玩家可达链。C3 已退休 `armament`/`artifact` 登记；`weapon` 用 `WeaponKey{WeaponId, CharacterClass}` / `KeyByWeaponAndClass` 解析职业变体。武器主动技能的名称、说明、详情图来自 `activeLeafId` 绑定的 `skill_leaf`，战斗图标来自首段 `SkillDef.icon`。施法走 PlayerIntent → SkillRequest → query/prepare/commit，CD/充能属于共享技能实例，不存在独立双槽 CD。

   C3 的 61 个标准技能及对应叶子直接维护在 `skill.lua` / `skill_leaf.lua`：树外 Active/Press、单次、无后继、一个空方向列 `{{}}`，基础 MP/EP/晶体为 0，PvE CD 20 秒、PvP 开场 30 秒/施后 60 秒。D08 移除技能升级成长链，普通槽位装配仍按叶子和职业授权规则校验。独立 `skill_cue` 现有 61 行，schema 为 `{id, pvpInitialCdMs, normalAiDisabled, arenaAiGate, autoAiGate, cues}`，按序保存前置 10、主体 108、后置 3 项尝试；`SkillLower` 要求扩展行的自动/竞技 AI 为存在的正引用，普通 AI 禁选时 `skillAiId` 恰为 0，否则为存在的正引用。数据与产包不证明实际效果；拒绝/排队不扣费、不起 CD、不发 cue，以及共享打断、延迟、暂停/命停与恢复仍须逐帧验证，不据此声称生命周期验收。

   **历史 P6 双槽流水线（C3 不再运行）**：当时为 17 张 source-only、39 张共享 + 13 张派生表。神器表把武装、职业、星级显式映射到 `item_artifact_star.skill_id[1]` 对应的 `item_artifact_skill` 元数据 id；该 id 不是普通战斗 `SkillDef`。当时 P6 临时表按作者数据导出其 `buff_id`（`buffIds`）与 `skill_type`（`skillType`，可选 0/1 元素向量；源字段缺失即导出空数组，不套用源表 `__default_table` 默认值）。`buffIds` 在角色出生时准入，`specialAbilityIds` 的按钮事件保留可执行操作，资源按装配星级行预加载；按键触发 `BeforeArtifactSkill` 和 `AfterArtifactSkill`，使用次数在两者之间增加。`delay` 按毫秒换算，零延迟立即触发 `ArtifactButton`，有延迟时在首个到期帧按槽位触发一次。`skillCd` 保留秒单位，空数组不补冷却；自动模式单纯等待效果到期不会重新点按。此段保留旧实现沿革，不是现行装配或真实 C3 打包证据。

   资源路径字段写成 VFS 虚路径 `/mugen/...`。进程入口创建唯一的 `VirtualFileSystem`，把 `Content` 挂到虚根 `/`；`mugen::io::setVfs` 让战斗核共用该对象。客户端 `VfsFileUtils` 通过 `FileUtils::setDelegate` 接管引擎读写：`/mugen`、`/UI` 等走 VFS，axslc 着色器仍走原生搜索路径。C++ 结构体字段必须与 Lua 表一一对应；多余字段、缺失字段、类型错误、非整数写入整数字段和重复 id 会在一次检查中汇总报告。equip/fashion 按 `(id, occupation)` 排序去重检查，五种 ordinal 音效表保留行序。文件头为 `MGCF + version + schemaHash`，运行时 schema 不匹配会拒绝加载。客户端统一使用 `conf/ReflectedConfig.h` 的 `mugen::conf::Config::instance()`，加载接口为 `load/loaded`；`find<T>/get<T>` 按登记策略接受 id、`{id, occupation}` 或从 1 开始的 ordinal，`weapon` 则用 `WeaponKey`，`findById/getById` 仅用于 KeyById 表。`res_fashion.spine` 支持单 atlas 字符串和 atlas 列表（例如常态/变身双形态）；渲染侧按 `FashionAppearance::transformed` 选择列表索引 1，缺失时回退索引 0。引用链使用可空 find，时装职业由角色 id 推导，职业行缺失时再查 occupation=0 的公共行。默认打包命令：

```powershell
pwsh -NoProfile -File AxmolFighter-Tools/config_converter/run_config_converter.ps1 --skip-configure
```

运行时配置有两个消费面：Game/Town 启动时通过 mlua 读取各自需要的 Lua 源表。Game 另读 `story/other_story.lua`，第一阶段还用 `mainline_task`、`pve_first_steps` 和 `town` 核任务目标、普通两关及 NPC 放置。从 `chapter`、`copy`、`stage` 派生的旧组队目录仍只取可见章节（`isHide == 0`）的 `mainCopys`，沿 `Copy.stageId → Stage.roomId` 建立副本到首房 ID 的映射，并不代表个人正式准入已启用。客户端和 Battle 读取打包后的 `config.bin` 并校验 `schemaHash`。共享输入变更后须重新打包、重编客户端与 Battle，并重启直接读 Lua 的服务；不能凭 schema 相同或只替换其中一侧判断发布输入一致。

直接在 `action.lua` 和 `action_effect.lua` 维护修正后的时间轴，`effectIds` 与 `effectFrames` 按下标配对，`-1` 占位也消耗一帧记录。打包器严格校验特效和镜头两组平行数组。

`ai.lua` 的 `skillPriorityLevel`（优先级）与 `skillPriorityLevelCd`（间隔）是按下标配对的等长一维整数数组。打包拒绝嵌套或两列不等长，但不要求与 `skillIds` 等长。`skillIds` 的普通技能槽上限 `kMaxAiSkillSlots=32` 与行为树根分支上限 `kMaxAiBranches=32` 相互独立；计时器按间隔数组的原长建立，不按技能槽数截断或补齐。没有计时器的尾部槽不参加普通选招；多出的计时器仍倒计时、参与 `SkillReady` 和同级重置，不增加技能槽。详见[怪物 AI 槽位规则](AxmolFighter-Config/AI.md#先按槽位读表)。

`pack` 在源表降级后、写入归档前调用与运行时加载相同的 `validateConfigSemantics`。语义错误写入 `lower_report.txt`，报告写入失败也会阻止发布归档。需要绑定的规则不能使用表示“未绑定”的编号 0。`BuffAddByDetector` 的首参数在转换为定点数前就必须是整数选择器 1–10，10 表示范围内除自身外的敌方。此范围只适用于区域目标选择，不扩大普通子 Buff 准入选择器或 Ability 的支持域。

全屏墨渍（BuffSuperBlind）于 2026-12-10 接入作者配置：`inkSpineId` 直接在 `buff_rule.lua` 维护（当时共 162 行，默认 0，行 55 `BuffSuperBlind` 为 3010，即 `res_spine` 的 `/mugen/spine/effect/tx_buff_mozhi`）。`source::BuffRuleConfig.inkSpineId` 只存在于源表，不进 `config.bin`；`BuffLower` 经 `RuleIndex.inkSpineIdById` 把规则值降为新增反射打包字段 `conf::battle::BuffOp.inkSpineId`（默认 0），BuffSuperBlind 持久化 `BuffOp{Visual, InkScreen, inkSpineId}`。边界校验：BuffSuperBlind 行 `inkSpineId<=0` 为降级错误（不静默空操作）；任何 op 的 `inkSpineId>0` 必须在 `res_spine` 存在同 id 行（pack 阶段按 BossWarningCompile 先例校验）。运行时 `BuffOps::visualCue` 只在合上（on!=0）时携带资源编号，解除保持 `CueEvent.id=0`；`PresentationSystem` 仅对 `ev.id>0` 发射 `InkScreen`，解除不产生事件，不会误停播放中的实例；`InkScreenPresenter` 与其 `"animation"` 约定不变。该阶段使用快照 29 / 回放 23；`PresentationEvents` 参与世界哈希，因此 BuffSuperBlind 场景的 `finalWorldHash` 改变（数据后果，非布局升级）。重触发语义冻结：门闩首次合上每实例只发一次，同实例再准入不重放，整段移除后重新准入的新实例重放，同帧两个 subType 按序消费、后者胜。墨渍接入时的 `config.bin` 为历史记录，schemaHash `7073513250190217224`，22133946 字节，SHA256 `2a9926dc63a2dff14043b40f3264ecb69d51de301055e26c13fb24beb53dfa62`；该包由当时工作树（含 P6 未提交表 `artifact`、`crazy_attack` 与全部 P6 降级改动）重打包而成，前文的 S4d canonical 记录（21466237 字节 / `b22ee96...` / `4170948001678182558`）与 P6 临时包记录（22085782 字节 / `93ae506a...` / `5894896828499729100`）自此时起均为历史，不代表当前归档。

战斗状态飘字由 `BuffLower` 将规则映射为 `BuffPresentation.hurtWord`。`Stun` 和 `Durance` 在控制首次生效时显示“眩晕”和“缠绕”。`Poison` 和 `Cold` 每次执行 `Enter` 中的持续伤害操作时显示“剧毒”和“寒冰”，因此有限次数的周期伤害每次生效都会显示。单独添加、移除 Buff 或改变 HP 均不会触发状态文字。`BuffOps` 发送 `CueKind::BuffHurtWord`，`PresentationSystem` 转换成 `HurtNumberTips`，与 `showTips`、`spineId` 独立。既有表现队列参与快照和哈希，触发新事件的帧可能改变哈希，快照、回放与 setup 布局不变。新增反射字段改变配置 schema，客户端与战斗服须一同重编并加载同一份重打包的 `config.bin`。本次打包 schemaHash `569515162425661917`，22151561 字节，SHA256 `8ff636fb2e94deaf7dba57fe8b22a04813855b2fd85517c095658aa94d2aa626`。

工具还提供 `scaffold <ConfigDir> <kind>`、`verify <ContentDir>`、`selftest` 和统一 `publish-data` 入口。地图重建以 `AxmolFighter-Config/map_source/` 为输入；`publish-maps` 以编辑器工作空间挂载的 `Assets/mugen/map/*.layer` 为发布输入，校验地图 JSON 及运行时资源引用后同步到 `Content/mugen/map`。`.layer` 保持 JSON 并由 VFS `/mugen/map` 直接读取，不进入 `config.bin`。`pack-avatar <ContentDir>` 独立从编辑器工作空间读取 `.box` / `.motion`，以 `/mugen/...` 为 key 和来源路径写入 `Content/mugen/config/avatar.bin`。文件头为 `MGAV + version + schemaHash`，运行时 schema 不匹配会记录错误并拒绝加载。`publish-data` 顺序执行 `pack`、`pack-avatar`、`publish-maps`。`spine-box` 按 Spine 包围盒生成 `.box`；局部 Y 是前后纵深预览，按具体 effect action 到 Spine animation 的显式引用使用半径，局部 Z 是包围盒高度。同一毫秒的采样合并为最后状态以保持关键帧时间严格递增。

编辑器与转换器共用 `AxmolFighter-Editor/Source/workspace` 和 `Source/3rd/vfs`。默认挂载按 `AxmolFighter-Editor/Workspace.json` 顺序匹配，`Assets/mugen/box`、`Assets/mugen/motion`、`Assets/mugen/map` 和 `Assets/mugen/ai_trees` 可写，`AxmolFighter-Client/Content` 只读挂载到 `/`。本地可用同目录 `Workspace.local.json` 覆盖挂载列表。`pack` 不更新 `avatar.bin` 或地图副本。

**正式 `avatar.bin`（B）使用 v3 加 F02 四份动作文件。禁止用当前 Editor v4 直接 `pack-avatar` 或全量 `publish-data` 覆盖 B。** `run_publish_data.ps1` 必须显式传 `-ContentDir` 指向已存在的隔离目录，不再默认写正式 Content；`publish-data` 在写入前拒绝本仓 `AxmolFighter-Client/Content` 及其别名。`--official` 不能把 v4 变成 v3。上面的 v3 工作空间只挂载框和动作，不用于配置或地图打包。仅重建 B 时见[独立打包步骤](AxmolFighter-Tools/config_converter/README.md#avatarbin-打包)。

**地图重建与发布分开。** 自有 `AxmolFighter-Config/map_source/` 以 `maps.lua` 登记 924 份 `scenes/` 场景源，`resources.lua` 保存 110 条资源映射。重建只向空暂存目录新增 `.layer`，不从 Editor 成品倒灌，不删除或覆盖人工地图；旧 `_gen_meta_` 不作为重建或运行时输入。发布仍用 `publish-maps <ContentDir> --official` 从 Editor 地图挂载校验并同步运行时副本。仓库根重建命令：

```powershell
pwsh -NoProfile -File AxmolFighter-Tools/config_converter/run_map_convert.ps1 -Converter AxmolFighter-Tools/build/config_converter -SourceDir AxmolFighter-Config/map_source -AssetRoot AxmolFighter-Client/Content -OutputDir "<空目录>" -All
```

**十份 UI JSON** 仅由 `AxmolFighter-Tools/config_converter/script/ui/export_skill_text.lua --axmol <仓库根>` 读取 `AxmolFighter-Config/ui/` 的 `text_name.lua`、`text_content.lua`、`fight_tip.lua`、`open_function.lua` 和 `Config/table/` 中关联的技能叶子、动作、角色、NPC、房间、传送门、章节、副本与阶段表生成。技能文本始终导出；其余九份（含 `--dialogue-output` 动作对白、`--role-name-output` 角色名）按显式路径选择。

F08、F09 已交付本地文案与导出，未实机验收。F08 修正 `text_content.lua` 的 13 个说明键，覆盖 115 个 `command` 为空的技能，未补指令或改冷却、消耗。F09 通过 `copy.nameId` 引用 `text_name.lua` 的 278 个名称键 `19000001`–`19000278`，同步副本目录和独立文本；640 个正式 Copy 的身份、顺序与准入未变。

**剧情另行导出**：`export_story_metadata.lua --axmol <仓库根> --output "<绝对暂存目录>/story_metadata.json"` 读取 `Config/story/` 的 `other_story_set.lua`、`other_story.lua`、`other_story_data.lua`、`text_story.lua`，并校验 `Config/table/room.lua` 各位置 `storyId` 到剧情集合的引用。房间仅参与校验。产物为 int64-safe JSON，不计入上述十份，暂存不等于正式发布。本轮 `Content/UI/story_metadata.json` 和战斗 UI 包已正式落地；按用户决定[保留任务门槛](Reference/黑月切割验收/C7/统一交接.md#d07-剧情任务门槛)，正式单人副本目前不会自动播放剧情，待任务系统提供权威进度后再启用。

NPC 界面数据由 `export_skill_text.lua` 导出：`--npc-output <文件>` 对应 `AxmolFighter-Client/Content/UI/npc_text.json`（VFS `/UI/npc_text.json`），包含 `names`（NPC id → `text_name` 名称）、`speech`（`sayText` 引用的 `text_content`）和 `chat`（`chatText` 引用的 `text_content`，每项是独立对话候选）。`--npc-function-output <文件>` 对应 `AxmolFighter-Client/Content/UI/npc_functions.json`（VFS `/UI/npc_functions.json`），按源功能码导出 `functions{code: {name, openLevel, subsystems}}`；来源为 `open_function` 的 `nameId`、`openLevel` 与 `subsystems`。两份 JSON 由客户端 `NpcInteractionData` 校验并消费，不加入 `config.bin`，不改变其 schema。

**副本入口与地图**：沿 `Copy.stageId → Stage.roomId → Room.mapKey` 取首房和地图。Pack 要求非零 `roomId` 指向已有房间，主线入口首房的 `mapKey` 不得为空。保留 4 个 `roomId=0` 的阶段；只有未被任何 Copy 引用的阶段可以不绑定首房。

**副本目录与文案（C4 PRAC-01B）**：`export_skill_text.lua` 只取可见章节（`isHide == 0`）的 `chapter.mainCopys`，不读 `chapter.copys` 或归档清单 `archive/legacy/dungeon_entry.lua`。脚本一次读取副本归属、关名和首房 ID，供两份输出共用。即使只导出文案，引用的 Stage 缺失或首房 ID 不是正 int32 也拒绝导出。两份输出均不进 `config.bin`。

- `--dungeon-entries-output <文件>`：`export_dungeon_entries.lua` 只校验开放规则并将共享数据投影为 `/UI/dungeon_entries.json`，按章节 ID 升序、章内原序输出 **640** 条正式 `Stage/Copy`。主线 `systemId=14`，`openLevel` 取 `open_function[14].openLevel`（当前为 1，0 表示关闭）；缺行、行 ID 不符或等级不是非负 int32 时拒绝导出。
- `--dungeon-text-output <文件>`：`/UI/dungeon_text.json` 各组按自身 ID 升序输出，含 53 个 `chapters`、相同的 640 个 `copies` 和 9 个名称可解析的 `stages`。缺失阶段名称只告警，不替换文案或删掉副本。客户端 `DungeonEntryStore` 与 `DungeonText` 分别校验整份文件，主线目录或文案无效时禁用开战。

选关页只公开「主线」和「狩猎」两个标签。探索、挑战、活动仍可按类别直入；城镇 44 经传送门 150 进入狩猎（功能 19）的路径也保留。

城镇传送门按 `Town.portalIds` 的原数组下标对齐 `Town.portalDestRoomIds` 和 `portalDestType`，保留占位，不以槽号重新索引。每个门只取目标数组首项，按类型解释为功能码（1）或城镇 ID（5），不跳到后续目标。目标城镇无效时提示，未知功能码或不支持的类型记录日志并拒绝跳转。

同一脚本提供三个须显式指定文件路径的可选开关：`--fight-tips-output <文件>`、`--scene-names-output <文件>`、`--content-text-output <文件>`，预期 VFS 名分别为 `/UI/fight_tips.json`、`/UI/scene_names.json`、`/UI/content_text.json`；省略开关不生成对应文件。三者均为裸 JSON 对象，分别保存 `tipID → {textContentId,text,type,priority,time,nextTips,image}`、`sceneNameID → 原文`、`contentTextID → 原文`，原样保留 UTF-8、标记、空白、占位符和字面转义。既有五份输出的纯文本化与告警策略保持原有规则。

默认严格校验三个战斗文本域。`--allow-missing-battle-text` 仅允许 FightTip、SceneTitle、PortalDenied 缺失引用行或缺失显式 `zhcn` 时告警并跳过，不放宽畸形数据、非字符串、无效 UTF-8、CLI 或序列化错误，也不改变其他域的告警规则。校验和序列化在打开任何请求的最终输出前完成。目的路径检查仅覆盖字面规范化冲突，不能识别原生文件系统别名。完整导出须先使用新建并经原生解析的绝对暂存目录，把全部十份输出显式指定为互异 ASCII 文件名的直接子文件，预检无既有目标、链接或原生别名，完整校验后才可发布；不保证多文件原子发布或后续 OS 写入失败时回滚。来源、数值传输边界、暂存示例与验证命令见 [独立文本导出说明](AxmolFighter-Tools/config_converter/README.md#技能界面文本独立导出)。

源数据仍缺少动作 `4022101` / `4022201` 共用的 FightTip `16301`，以及 54 个实际房间 `sceneName` 引用对应的标题。正式 Content 当前分别发布 186 条提示和 2373 条场景名；显式允许缺项时，导出器报告这 56 个引用并省略对应记录，不补造文案。PortalDenied 无缺项告警。严格模式仍拒绝这些缺项；两种行为及逐项来源诊断由独立导出回归覆盖。此独立 JSON 导出不改 `config.bin`、schema、快照或回放版本，无需 Pack；旧版 115 个独立导出回归用例通过是历史记录，不代表本轮验收。

Ghost 配色由 source-only `ghost_color.lua` 的显式 `rgb`、`classIds`、`roleIds` 经 `GhostColorLower` 写入 `RoleDef.ghostColor`（可选 `GhostColor{RGB8}`）；当前 3 个启用职业通过 `create_role.roleId` 绑定，加 199 个独立角色显式绑定，共 202 项，Swordman 为 RGB(0,47,127)。白色也须显式列出，不按编号后缀、取模或主人继承颜色。Crazy 接收者检查仅覆盖实际 AI/职业技能后继链 → clip buffs → 类型化 Kids/Apply（含有效 Choice 分支），当前 3 个接收者；无法证明为自身的非 self 路由报错，不代表覆盖所有 Buff 准入根。Ghost 配色打包当时 schemaHash 为历史值 `13061230570816910464`；P2 历史值为 `897940254764509627`（当时 schema 变化仅新增 `GoodsConfig.portalKey`）。当前规范打包沿用 S4d 的 `RoleDef.vertexPos`、`SkillDef.crazyVariantSkillId`、`BuffOp.summonRoleId` 三个既有打包字段的 schemaHash `4170948001678182558`，config.bin 21466237 字节，SHA256 `b22ee96f9825a1b190c20061dbef5206a5a25a0d64006b8be4f2de9456e75842`——该句自 2026-12-10 起为历史记录，当时的归档已含 P6 未提交表与新增 `BuffOp.inkSpineId`（schemaHash `7073513250190217224`，见「配置流水线」墨渍段）；S4e canonical pack/verify 确认整个归档与 S4e 前逐字节一致，无新字段或配置载荷。既有 `AddBaseRatio` 枚举成员与类型化谓词载荷在 S4d 只改内容，源表 `crazy_attack` 只提供降级输入，不进入序列化 schema。转换器 selftest 含 `ConfigFoundationLowerTest` 20/20 通过，S4e 全部已报告 selftest（含46项新增 Ability 检查）及 pack/verify 通过；这不代替 Gate3 或视觉验收。Ghost 配色自身不新增世界布局；v23/v16 由 `HitImpact` 升级，v24/v17/setup1 来自 CopyRun/放置/传送门；v25/v18 为 F2a 基础布局；先前26/19 包含既有 BuffList 的两个 S4c 回调归属槽及限定的绑定/bye/rattle 实现，此前27/20 的 S4e Ability 布局最初惰性引入，现承载限定运行规则；当时28/21 在此基础上追加反射的 `RoomEvent.portalEntity` 与 `PortalDenied.portalEntity`，setup2 仍来自 PlayerSetup.clickRunMode。

技能目标降级有三个独立命名空间：`skill_slot_code.lua` 保存 `ModifyCDSkillNew` / `DisableSlots` / `SealSkill` 技能部分及条件249 `OnCooldown` 使用的 OPERATION 操作码 1–19；`skill_judge_slot_code.lua` 保存条件 175 的编码 1–28；条件 243 `JudgeTable` 的 1/2/3 与 −1 独立处理，175/243 语义不变。两张表均为 `{id, slot}`，由 `lower/SkillSlotCodeLower.cpp` 的唯一规则把源槽位名降为 `SkillEntryKey`；编号指令槽、指令组及 `JudgeTable` 均降为 `Command, value=0`（任意栏外指令条目），其他目标精确匹配。`OnCooldown` 只读类型化目标，任一匹配条目 `cd>0` 即真，不要求 timing 或正在施法；空目标为假，不回退原始技能 id。未知码、未知槽位名和怒气 P（操作码 20 / 条件码 29）报错，sim 不解释字母或原始编码。Buff op / 谓词只保留类型化 `targets`；神器 no-op 的 id 仍是独立神器编号。`baseSkill` / `castWhileHit` 与其他条目项目字段直接在 `skill_leaf.lua` 维护。
受击保护由 `buff.lua` 的 `hitProtectRole` 声明：`AirJuggle`、`PvpHit`、`GetUp`、`Frame`、`Revive`、`Wake` 各由唯一一行承担，转换器与运行时加载均校验。英雄醒来通过 `grantHitProtect(Wake)` 查询该配置，不在模拟代码中固定 Buff id。

Buff 的 `CoolingSlots` / `CoolingSlotTable` 按正在冷却的基础装配栏计数：同栏续段只计一次，仅包含常态主链（`link=1`、`mode=1`），不计爆气模式、额外链和栏外条目。

`LuaReader` 要求稠密数组和显式反射字段，整数列使用 Lua 整数。非有限数、整数列小数及越界值拒绝；只有 `buff.times` 的超大正整数次数，以及 `buff.innerCd`、`buff.interval`、`buff.cdPvp`、`special_ability.SpecialAbilityCD` / `SpecialAbilityCDPvp` 的超大正计时值允许封顶，并告警记录原值与存储值。`special_ability.interval` 是 `int64_t` 整数秒，降级时必须通过 `Fixed::tryFromInt`（−8796093022208 至 8796093022207）。超界会在 `lower_report.txt` 中报告表、行、字段和原值，Pack 失败且不覆盖 `config.bin`。

按[五条能力的周期裁定](Reference/黑月切割验收/C2/五条能力越界.md)，`Config/table/special_ability.lua` 为 210830、210840、210850、210860、210870 显式设置 `interval=-1` 秒。它们只订阅初始化事件，不累计周期；两列 CD、概率及独立的 2 秒结束倒计时不变。无周期不等于禁用。当时 Debug 和 Release 均可打包，854 条能力全部入包。

源表和非派生共享表仍按 `MG_CONFIG_REFS` 检查。`conf/validation/PackedRefs.h` 的 `MG_PACKED_REFS` 统一登记 35 项无条件归档引用的目标表和空值规则。空值按字段区分禁止、允许 0、允许 −1、允许两者及 AI 槽内位置。降级时按字段遍历各行，汇总全部引用错误，数组下标从 1 开始；打包与加载共用的 `validateConfigSemantics` 按行依语义顺序检查，首错即停，下标从 0 开始。非法占位或缺目标阻止发布；`validateStageBindings` 单独校验可见章节、Copy、Stage 与房间绑定。这不代表已覆盖所有动态资源或 UI 文本引用。

运行时派生表放 `conf/battle/`（命名空间 `mugen::conf::battle`，见 `Source/mugen/DESIGN.md` §9）：`SkillDef`/`ClipDef`/`EffectClipDef`/`EffectDef`/`HitDef`/`RoleDef`/`BuffDef`/`AbilityDef`/`AiDef`/`AiTreeDef`/`SkillAiDef`/`CommandDef`/`BossWarningDef`。`RoleDef` 同时保留角色名称（`nameId`）、分层血条（`hpBarCount`）、脚底缩放（`shadow`）、对白气泡位置（`dialogPos`）、Buff 表现锚点（`buffPos`/`buffScale`）及恰好两个作者偏移的 `vertexPos`（`FixedVec2`，空或缺项不回退）等表现数据，转换器打包后由只读视图、HUD 和客户端表现层消费。它们是**派生表**（登记在 `MG_DERIVED_TABLES`，是 `MG_CONFIG_TABLES` 的子集），其中 `AiTreeDef` 单独编译自所选项目的 `Assets/mugen/ai_trees/*.btree`，其余由 `config_converter` 在读完全部源表后、写盘前，用 `AxmolFighter-Tools/config_converter/lower/` 的纯函数（每族一个 `.cpp`：`SkillLower`/`ClipLower`/`EffectLower`/`HitLower`/`RoleLower`/`BuffLower`/`AbilityLower`/`AiLower`，条件编号共用 `LowerBuffShared`；指令由 `lower/Lower.cpp` 调用工具侧 `mugen::tools::command::build`（`command/CommandCompiler.h/.cpp`）编译）计算并按 `id`（`KeyById`）排序，随归档一起进 `schemaHash`。Boss 警告由独立手工表 `boss_warning.lua` 提供 `{id=1, resourceId, animation}` 单例绑定，转换器读取 `res_spine` 指向的 Spine 资源及动画原始时长，编译为 `BossWarningDef{id, resourceId, animation, durationFrames}`。sim 固定按绑定 id 1 查找；资源编号、动画名和编译帧数只作为配置值。房间 `isWarning[1]` 的 Boss 角色 Spine 是另一项资源，不属于共享背景绑定。数据流：源表 `buff`/`buff_rule`/`special_ability` → 转换器降级 → `conf/battle` 的 `BuffDef`/`AbilityDef` → `config.bin` → 运行时解释器（op / 谓词 / `ValueExpr`）；指令为 `skill_leaf.command`/`commandPriority` → `CommandDef` → sim 匹配。`input_rule` 和技能条目的项目字段均由 Config 直接维护。

Buff 规则类、条件编号与空作用（神器、晶体、可控特效）的行数写在 `lower_report.txt` 的 buckets 段：buff 9337 行（9203 降级、128 no-op、6 unsupported）；ability 854 行全部降级。仍有部分神器冷却类 Buff、晶体和可控特效操作未执行。降级把 `effectIds/effectFrames`、`cameraId/cameraFrame` 等平行数组合并为按帧排序的 cue 列表；`skill` 的抬起释放语义保留为 `SkillDef::releaseSequences`/`pressTimeMs`（`releaseSequences` 为空表示没有抬起释放段；条目是否按蓄力释放由 `skill_leaf.castMode` 决定）。`SkillDef` 携带 `icon` 与 `crazyVariantSkillId`（默认 0，由源表 `crazy_attack` 对照填写，不按内容 id 特判），`RoleDef` 携带 `headImage`/`resFashion`/`tier`/`spineRelativePosition`/`vertexPos`，`EffectDef` 携带 `tier`/`spineRelativePosition`，`BuffDef` 携带 `presentation`（`icon`、`spineId` 等）且 `BuffOp.summonRoleId` 保持默认 0，S4c 对既有 `SummonLink` 按绑定能力的 `special_ability.effectId` 首项 → `action_effect.summonId` → role 填写（读取 `action_effect`，不以同 id 的实体 `EffectDef` 代替），运行时 UI/渲染直接读 `conf::battle::*Def`，不再依赖源战斗表。`HitDef.hitMust` 源值只接受 0/1。降级诊断写入 `Content/mugen/config/lower_report.txt`（与 `config.bin` 同目录）。`role.lua` 101、102、104（玩家职业）的 `roleType` 已由 3 改为 1（玩家类型）：运行时据此跳过怪物 AI、死亡不掉落、不参与清场判定。

上述 Buff 9337 行（128 no-op）及墨渍接入时 162 条 `buff_rule` 是历史统计。复验现行为 Buff **9329** 行（**9203 lowered / 120 no-op / 6 unsupported**）、`buff_rule` **160** 行；这些统计不代表真实 C3 打包、verify 或验收完成。

## 网络与服务架构

服务端为 Rust 微服务 + C++ 战斗服。当前拓扑固定为 **1 gateway + 1 game + 1 town + N battle 进程**；battle 通过增加进程扩容，不在单进程内引入线程池。当前不支持多个 game 或 town 同时承载业务。

| 服务 | service_id | 语言 |
|------|-----------:|------|
| game | 0 | Rust |
| battle | 1 | C++20 |
| town | 2 | Rust |

- 客户端只连 gateway；后端启动后向 gateway 注册，gateway 按 `msg_id` 范围路由。默认客户端监听 `0.0.0.0:17000`，内部监听 `127.0.0.1:17100`（`game/gateway/gateway.toml`）。能连上 17100 并不等于可注册：`ServerRegReq.auth_token` 必须与 gateway / 各服务配置中的共享密钥一致（常量时间比较，失败断开）。非空 `AXMOL_INTERNAL_AUTH_TOKEN` 可覆盖 TOML；显式设置为空或最终 token 为空会在启动时报错。仓库中的 `axmol-dev-internal-token` 和数据库凭据仅用于本地开发，不是部署密钥。
- Gateway 的客户端或内部监听在 bind/accept 失败时进程非零退出；正常信号退出为成功，不再出现监听失败后空转。
- 服务实例编号必须能无损表示为非负 `i32`。注册和本地配置均拒绝超过 `2147483647` 的编号，避免转换后误入负数自动选服分支。
- msg_id 范围：game 1–19999，battle 20000–29999，town 30000–39999；game↔battle 内部 60000–60999，game↔town 内部 61000–61999。
- TCP 帧使用大端序。客户端与 Gateway 共用 12 字节头 `len:u32 + cmd:u8 + msg_id:u16 + serial:i32 + compression:u8`。后端帧在后面追加 `session_id:u32`，头长 16 字节。`len` 包含帧头和载荷。
- `compression` 位于从 0 起算的偏移 11，默认值 `0` 表示载荷原样传输。当前发送端只写 `0`，接收端在解析业务消息前拒绝所有其他值。业务、控制及服务间转发的内外层帧均使用同一约定。客户端、Gateway、Game、Town 和 Battle 必须配套升级，不能混用旧帧头。
- Gateway 和后端的单帧上限仍为 1 MiB。业务转发需预留后端头，载荷上限为 1,048,560 字节。仅发给网关的控制帧可携带 1,048,564 字节。客户端接收上限仍为 10 MiB。具体边界见[网络通信框架](Reference/客户端架构重构/03-网络通信框架.md#wire-header)。
- serial：0 = push；请求 `-request_id`；响应 `request_id`；后端回包取负。
- 服务间转发使用 `PB::GatewayInternal::ForwardToServerReq`，payload 为完整后端帧。外层控制帧还要计入转发消息自身的编码长度，网关重写来源和目标后再次检查总长。
- **服务断连语义**：game 自身与 gateway 断开后由 `backend-framework/src/gateway_client.rs` 重连；清除账号/战斗/城镇会话绑定、待定决斗、选角缓存与场景切换锁，但保留 `active_battles` 和 `player_battles`，接受迟到的结果并支持玩家重新登录后回到进行中战斗；game 进程重启会丢失这些进行中索引。town 断开 gateway 后清空全部场景、玩家、AOI、会话和 enter 状态，重连并重新注册同一实例，不恢复旧玩家或 session，玩家须经 game 重新进入。battle 断开 gateway 仍以退出码 1 退出，由 `watch-battle.ps1` 重启；game 实例下线不会停止战斗房间。
- **故障假设**：gateway 是单点。账号和角色存档由 Postgres 持久化；进行中对局的重建索引、battle 进程内结果队列（最多 1024、溢出丢最老、无 ACK）都可因进程重启丢失。

账号表最初为 `accounts.password VARCHAR(128)`。迁移 `20261217000009_accounts_password_hash.sql` 删除已有明文账号（无法转哈希）后把列改名为 `password_hash VARCHAR(255)`。注册保存带随机盐的 Argon2id（v19，m=19456，t=2，p=1）哈希；登录验证哈希，账号不存在与密码错误返回同一错误。开发库随 game 服启动自动迁移，不必手动重建。

### Game 和 Town 的状态归属

- `game/game/src/delegate.rs` 实现 `BackendDelegate`，创建 `player` 会话并接收服务生命周期通知。`game_shared/mod.rs` 的 `GameShared` 装配后端连接、数据库池、配置表、`account::AccountRuntime` 和 `domain::DomainState`。账号运行时管理登录绑定、账号互斥、选角缓存和场景切换 guard。`domain` 下的 `battle`、`town`、`party`、`duel` 分别管理战斗归属与路由、城镇绑定与代次、队伍与副本记录、决斗邀请与准备状态。
- `player` 分发客户端请求，`app` 编排进出城镇、决斗与重连、组队与副本 RPC。`domain::rejoin` 负责选角时的重连判定和结果转换，`domain::town` 与 `domain::battle` 各自维护服务生命周期。`game_shared` 子模块在原有锁和 guard 下协调跨域提交、断线清理、结果认领及返城恢复。`repository` 负责角色和成长数据读写，`values::CharacterProgress` 保存成长数据，`mapping` 负责角色和队伍的协议转换。
- `game/town/src/rules` 定义移动和 AOI 规则及共享值类型。`scene` 下的 `attempts`、`membership`、`presence` 和 `aoi` 分别处理进入编号高水位、场景成员变更、在场查询和订阅。`TownShared` 在同一把锁内更新 `SceneManager` 并将推送入队。被拒绝的新进入尝试仍消耗编号，只有成功进入才提交成员关系。

## Protobuf

- proto3 + `optimize_for = LITE_RUNTIME`；每个业务消息内嵌 `MsgId` 枚举，C++ 用 `PB::Game::FooReq::Id` 取协议号。
- `.proto` 源文件在 `AxmolFighter-Server/game/protocol/pb/`：
  - `client_game.proto`（PB.Game）/ `client_battle.proto`（PB.Battle）/ `client_town.proto`（PB.Town）
  - 内部协议：`game_battle.proto`（PB.BattleInternal）/ `game_town.proto`（PB.TownInternal）
  - 纯类型统一放 `game_types.proto`（PB.Types）
- C++ 生成：`AxmolFighter-Tools/protoc/run_proto_gen.ps1`。客户端协议输出到 `AxmolFighter-Client/Source/net/`，服务器内部协议输出到 `AxmolFighter-Server/battle/src/protocol/`（当前 `game_town.proto` 在忽略列表）。
- Rust 生成：`AxmolFighter-Server/game/protocol/build.rs` 在 Debug 等非 Release 构建中只读 `.proto`，拒绝旧自动编号注释标记 `//@build_automatically_generate_message_id@` 和重复消息号。先在临时目录生成，再逐件替换 `src/` 中字节有变化的输出；发布出错时尝试回滚，不保证整批原子性或崩溃恢复。Release 直接使用已提交的 `src/*.rs`，不重新生成。
- 组队协议使用 game 1320–1343 与 push 1420–1425：支持命名队伍、revision/inDungeon、稳定有序 slot、opaque invitation_id/request_id、浏览/查看/同城无队伍玩家、邀请接受/拒绝、主动申请与队长审批/拒绝、队长转让、主动离队及队长副本入口。game 维护最多 4 人的易失权威队伍状态与 30 秒请求。三种离席意图中，仅普通退队和已确认的胜前主动退出移除成员，胜后个人返城不退队；异常掉线保留离线成员的稳定槽位、姓名、基础职业与转职资料并更新 online 状态，全部成员离线才解散队伍。普通离城与 town 实例丢失的在场复核规则独立保留，协调的副本往返不等同于退队。
- 1326/1327、60007/60008 的意图与身份回显、60002 的退队证据、20013/20015 的锁胜窗口须随客户端、Game 和 Battle 同步部署；消息号和战斗帧编码不变，不兼容旧空请求，不设降级路径。
- 登录 1000/1001 只认 `LoginResp.account_info=6`、`server_config=5` 和 `result=7`。旧字段 3、4 及名称已保留禁用。注册 1002/1003 与创角 1200/1201 明示 `CommitStatus`。创角成功使用 `summary=4` 和 `player_id=5`，角色列表 1202/1203 使用 `roster=4`，包含玩家 ID 和摘要。两个响应均禁用原字段 3 及名称。始终区分缺失列表和已确认的空列表。
- 选角 1204/1205 使用 `result=8` 区分普通进入、决斗重入、明确拒绝和需要重新同步。`snapshot=7` 一次返回玩家归属、角色和背包。`CharacterInfo` 禁用旧字段 9、10，装备和时装只在 `InventoryInfo` 中出现。`active_pet_id=15` 必须显式存在，0 表示不跟随。普通选角附带队伍时，本人必须在线，玩家 ID、基础职业、转职均须与快照相符。重读 1206/1207 只允许当前绑定角色，取回完整快照后只更新仍待核对的域。
- 换装 1500/1501 声明目标角色，每个部位选择已持有实例或首次穿戴的配置。空方案表示全脱。确认后整批回传衣橱，包含未穿实例。旧实例不会因换装重新编号。已发请求结果未知时先核对，禁止依靠重发判断是否成功。
- 角色写入按目标角色和 `commit_status` 核对结果。明确拒绝不携带确认数据。结果未知或提交后需刷新时均可能返回 409，保留目标角色并用 1206 读回。回执身份、版本或内容矛盾也要核对，禁止按错误码自动重发。
- 装配、换装、宠物和剧情写入共用[选角包长校验](Reference/客户端架构重构/11-服务端与协议调整.md#selection-size)。提交前按新角色状态和当前队伍构造普通选角响应。超过上限返回 413 和 Rejected，保留原记录。实际重登时按当时的队伍重新校验。
- 技能、转职或武器写入时，Game 在行锁内发现原档消失或装配基准已变，会封存原选角。写回执须同时为 412、Rejected、角色 ID 为 0 且无确认数据。若写回执超时，1207 也能报告原选角已封存，返回 412 且无快照。客户端核对当前请求与身份后重新认证、重选并核对草稿，不重发写入。读到其他角色或读取中换代仍返回 409。详见[装配失效与回读](Reference/客户端架构重构/11-服务端与协议调整.md#sealed-selection)。
- 宠物 1506/1507 使用 `PetTarget`。每只只提交有变化的等级、星级，跟随字段可省略，显式 0 取消跟随。确认时返回涉及的完整行和实际跟随，保留未编辑行和缺配置的历史行。旧的全量覆盖字段已禁用。
- 剧情 1512/1513 核对角色和 64 位剧情 ID。`CharacterInfo.story_seen=18` 与 `20261209000020_character_story_seen.sql` 使用同一标识。Game 按配置核验后幂等写入，控制器停止等待不会撤销已提交的记录。
- 技能 1504/1505 传角色、职业和完整 16 槽，显式全空有效。转职 1508/1509 同时指定角色、预期原职业和目标职业，回传实际职业、完整槽位与武器。技能、转职、武器共用角色行锁。确认转职后按当前队伍和会话复核成员，实际职业变化才推进队伍版本。
- D08 移除技能升级与等级存档，原 `SkillUpgradeReq/Resp` 消息号 1510/1511 及 `CharacterInfo` 的字段号 17 和名称 `skill_levels` 永久保留，不再复用。装配仍通过 `SkillSlotsSyncReq/Resp`（1504/1505）保存，`CharacterInfo.skill_slots=13` 与 `BattlePlayerSpec.hotbar=11` 保留，不传技能等级。历史迁移 `20261219000011_character_skill_levels.sql` 不改；`20261226000023_drop_character_skill_levels.sql` 在事务内对 `character_skill_levels` 取 `ACCESS EXCLUSIVE` 锁，设置 `row_security=off` 并要求 `READ COMMITTED`。非空即中止，须获批离线处理；仅空表才执行 `DROP TABLE … RESTRICT`，不清除技能槽位。
- C3 武器选择使用 `WeaponSelectReq/Resp`（1516/1517）。请求为 `character_id:int64=1 / profession_id=2 / optional current_weapon_id=3`，响应为 `code=1 / message=2（英文）/ character_id:int64=3 / profession_id=4 / optional current_weapon_id=5 / commit_status=6`。仅成功且身份、职业、确认值匹配时更新选择。`CharacterInfo.current_weapon_id=20`、`TownAppearance.current_weapon_id=8`、`BattlePlayerSpec.current_weapon_id=13` 均为 OPTIONAL：显式 0 表示默认武器，缺失无效，入战冻结值须与外观一致。`CharacterInfo` 保留 11/12/19 及旧名字为 reserved，`TownAppearance` 保留 7 / `armament_id` 为 reserved；旧 1514/1515 双槽保存路径已退休。
- 当前存档迁移 `20261223000022_character_current_weapon.sql` 在事务内对 `characters`、`character_artifact_slots`、`character_armaments` 取 ACCESS EXCLUSIVE 锁，关闭 row-security 过滤并要求 READ COMMITTED。旧 `armament_appearance_id` 非零或 NULL、任一旧槽记录或武装库存非空都会阻断，须获批离线处理，不静默转换或丢弃。检查通过后才删除两张旧表及旧外观列，新增非负、NOT NULL、DEFAULT 0 的 `characters.current_weapon_id`。
- **历史双槽存档/协议（非现行 C3）**：神器槽位保存曾使用 `ArtifactSlotSyncReq/Resp`（1514/1515）。请求字段 `slots=1`，每项为 `PB.Types.ArtifactSlotInfo{slot=1, armament_id=2, occupation=3, star=4}`，slot 是显式 1 基位置（1 或 2，各出现一次），空槽为全零并清除该位置；线上不携带 SkillDef/buff/cd/delay。响应字段 `code=1 / message=2（英文）/ confirmed_slots=3（服务端确认的已占用槽位，按 slot 升序，全清空时为空）/ character_id:int64=4`。当时错误码：0 成功（同一集合幂等重存）、2 未选角色/无所有权、3 槽位形状无效（超过两项、slot 越界或重复、空槽字段不全零、占用槽 armament_id<=0 或 occupation 不在 1..4 或 star 不在 1..25）、4 角色当前职业无效或槽位 occupation 与角色基础职业不匹配、5 武装不属于该角色、401 登录会话无效、405 战斗中、409 切换中、-1 内部错误。存档由迁移 `20261220000021_character_artifact_slots.sql` 新增 `character_artifact_slots(character_id, slot, armament_id, occupation, star)`（角色外键级联、slot CHECK IN (1,2)、(character_id, slot) 主键），只存已占用槽位；缺失行即空槽，不并入整表重写的 `ArmamentSync`/`character_armaments`。当时占用槽须符合角色基础职业，armament_id 校验 `character_armaments` 中存在该行（所有权），允许两个槽重复使用同一已拥有武装；服务端不加载 armament.lua，也不按 `character_armaments.star` 封顶 star。事务锁角色行后整表替换并 bump `updated_at`，提交后才更新会话缓存。`CharacterInfo.artifact_slots=19` 随创角、角色列表和选角恢复，只含已占用槽位，不补全零条目。此路径已退休，仅保留历史证据。

## 城镇同步模型（town）

城镇内角色同步采用「客户端本地预测 + 服务端权威校验 + 固定频率广播」，外观由 game 服权威下发。

### 消息一览

| msg_id | 方向 | 消息 | 说明 |
|---|---:|---|---|
| 1320/1321 | C↔game | `PartyCreateReq/Resp` | 创建队伍并返回队伍快照 |
| 1322/1323 | C↔game | `PartyInviteReq/Resp` | 邀请同场景在线玩家 |
| 1324/1325 | C↔game | `PartyRespondReq/Resp` | 接受/拒绝邀请；接受必须回显 party_id |
| 1326/1327 | C↔game | `PartyLeaveReq/Resp` | [普通退队、胜前退出并退队、胜后仅个人返城](#party-departure)；原样回显意图与身份 |
| 1328/1329 | C↔game | `PartyKickReq/Resp` | 当前队长仅可踢离线成员；target_player_id 指定目标 |
| 1330/1331 | C↔game | `PartyBrowseReq/Resp` | 浏览当前 game 实例的队伍 |
| 1332/1333 | C↔game | `PartyInspectReq/Resp` | 查看队伍名、队长、revision、inDungeon 与有序成员 |
| 1334/1335 | C↔game | `PartyNearbyReq/Resp` | 当前 town 场景内在线且未入队玩家 |
| 1336/1337 | C↔game | `PartyJoinReq/Resp` | 申请加入队伍 |
| 1338/1339 | C↔game | `PartyJoinRespondReq/Resp` | 队长审批/拒绝入队申请 |
| 1340/1341 | C↔game | `PartyTransferCaptainReq/Resp` | 队长转让 |
| 1342/1343 | C↔game | `PartyEnterDungeonReq/Resp` | 队长发起全队副本进入；失败回滚 |
| 1420/1421 | game→C | `PartyInvitePush/PartyStatePush` | 邀请通知 / 队籍、队长、版本及已发布的副本占用；退队发空成员墓碑 |
| 1422 | game→C | `PartyJoinRequestPush` | 队长收到入队申请 |
| 1423/1424 | game→C | `PartyDungeonStartPush/PartyDungeonReturnPush` | 全员占用 1421 后开局 / 个人返城凭据，可早于整局结束和 1327 |
| 1425 | game→C | `PartyActionResultPush` | 经有效邀请/入队申请编号关联的接受或拒绝结果 |
| 30000 | C→town | `TownMoveReport` | 本地预测移动样本（含 30 Hz 本地逻辑帧 `sample_frame=6`，移动逐步采样；停止与纠正确认也采样） |
| 30001 | town→C | `ScenePlayerEnterPush` | AOI 内玩家进入（外观 + 运动状态） |
| 30002 | town→C | `ScenePlayerLeavePush` | AOI 内玩家离开 |
| 30003 | town→C | `ScenePlayerAppearancePush` | 玩家外观变化（换装/切宠物） |
| 30004 | town→C | `ScenePlayerStatesPush` | 固定 tick 批量广播有序运动样本（不含自己；`tick_ms` 为广播周期） |
| 30005 | town→C | `TownPositionCorrectionPush` | 仅发给发送者：权威位置校正 + 序号 |
| 30006 / 30007 | C→town→C | `TownPingReq` / `TownPingResp` | 经网关的已绑定 Town 路由独立测量往返；静止也能测，不改变移动状态或入场编号 |
| 1302/1303 | C↔game | `EnterSceneReq/Resp` | 进入城镇；Resp 携带场景内玩家快照（外观+运动） |
| 1308/1309 | C↔game | `LeaveSceneReq/Resp` | 离开城镇（进入本地副本等离线战斗时调用，town 据此刻推送 `ScenePlayerLeavePush`） |
| 61000/61001 | game↔town | `TownEnterSceneReq/Resp` | 进入场景编排（携带外观） |
| 61002/61003 | game↔town | `TownLeaveSceneReq/Resp` | 离开场景 |
| 61004 | game→town | `TownUpdateAppearanceReq` | 外观变化单向通知 |
| 61010/61011 | game↔town | `TownSameScenePlayersReq/Resp` | game 在组队邀请/接受前复核所有相关玩家仍在同一 town 场景 |
| 61012/61013 | game↔town | `TownScenePlayersReq/Resp` | 默认查询同场景全员。副本返城以 `subscribed_only=true` 查询本人及当前 AOI 订阅玩家，关闭 AOI 时仍返回全员。响应 `scene_id=8` 为实际内部实例内场景，`standing_enter_id=9` 只证明查询本人当前可信入场；匹配已接受号，不以最近耗号代替。Game 与 Town 需配套更新 |
| 61014/61015 | game↔town | `TownNpcPresenceReq/Resp` | 首期协议源：核当前已接受入场、实际场景、NPC 放置和可信站位。仅合资格或已核实超距返回同一次检查所得的实际场景 ID；缺失或不匹配不证明明确拒绝。客户端不可调用 |
| 61016/61017 | game↔town | `TownEnterStandingSceneReq/Resp` | 首期协议源：从服务端地图锚入场，或从精确原入场的可信站位返回，不收客户端坐标 |

**第一阶段协议与启用边界**：1205/1207 的 `CharacterSnapshot.prologue=4` 显式区分不适用、待体验（携带冻结的预设 ID）、已结束（携带原终态）。1208/1209 只确认引导结束，不是正式通关。1520/1521 查询主线或原操作回执；1522/1523 办理接取、交付及追踪。NPC 办理必须由 Town 按本次确认复核；关页、到达交互区及打开关卡详情都不提交。当前普通客户端只读；Game 未取得发布健康证明时不将未知历史解释为空，写入依赖未满足时不办理。原键回执查询独立于当前进度和奖励配置。

`MainlineView.current.clear` 是任务实际目标；仅在此步骤，Game 还须按同一份个人历史给出 `next_clear=6` 作为导航目的地。普通 101 未过时先引导 101，过后引导 102；101 不抵任务 2。`ledger=7` 仅列独立核实的已入账经验：关卡按普通目标汇总笔数和总额，任务按已交接取号列原回执。缺字段表示账目未核实，空列表不表示奖励为零。导航与通关不依赖入账，历史回执不能覆盖当前角色快照。旧 Stage 奖值不参与准入或原单定价。

主线写入或原回执确认后，由选角会话补读当前任务，关页不取消这次刷新。首次取得视图、入账证据变化或确认有经验奖励时，客户端通过 1206 核实当前等级、经验和职业技能授权。没有 `ledger` 时每次刷新都核对，不按相同任务列表去重。出发确认等待本次成长核对，之后再查原点击条件；失败后可刷新主线重新核实。待核期间暂停新局，不修改已冻结的战斗。1206 本身不能解封未决写入。

具备独立核验能力的 Game 在装配保存及副本、决斗新开局前核对当前成长。只有同一选角代次和同一份原档案才能采纳成长及相应授权变化。队伍占用和本局参战等级随同一次修订发布，1421、1423 和 1343 与建房描述一致。若主线原单冻结后独立关卡经验到账，恢复时仍须确定原单未提交、无未决操作，且除合法成长外原档案不变，才可按未提交证明处理。

一人队同镇重入时，原站位在申请可信出生前失效。若回复中断，Game 留下本次尝试的关联信息，不授予 NPC 办理或返城权限。后续须核对原选角、队伍修订、场景及 Town 实例代次：61013 证实原尝试已受理，或有匹配的 61017 明确拒绝且 61013 证实恰好消耗该号、原可信入场仍在，才可用更高号重新申请。新站位仍需新 61017 和网关绑定确认；不复用旧坐标。

从主线进入选关页时，无队只能手动创建一人队，收到权威队伍状态后再单独确认出发。两次操作前都刷新主线，核对选角、规则版本、接取号、目标关卡和队伍版本。目标变化或多人在队时不代为调整队伍，也不改走本地战斗。普通选关保留本地和组队入口；本地挑战不写个人通关。

1342 `PartyEnterDungeonReq.mainline_departure=3` 仅用于主线定向一人队，携带原点击时的队伍号、修订号及角色号。Game 必须匹配原队和本人；请求在途期间入队、换队或变更修订时拒绝该次出发，不改走普通多人局。未携带该字段的普通选关沿用原选路：配置内一人队仍走受控准入，普通多人局不写正式个人进度。

1521 原操作查询有两种专用结果，均须完整回显原键、`code=409` 且不带 `view`。`ORIGINAL_CLOSED=15` 表示独立核实原操作未提交、且已永久封闭，不能再生效；`RETRY_ORIGINAL=16` 仅表示独立确认未提交并重新授权，保留原单，须手动复核条件并以同一操作号、同一载荷重试。两者都不是发奖凭据，不得用于普通视图或 1523。仅 `RECEIPT_NOT_FOUND`、超时或缺证均不得清单或重发。

`player/reward/inputs.rs` 定义尚未发布的经验输入格式。受信适配器须按原发布组合分别提供升级阈值、各普通目标的固定经验奖行，不从 `Stage`、当前等级或测试数据推算。缺一关奖单只停该关新入账；缺必要阈值时，任务 2 的 1000 经验和交付同笔停止，任务 1 无奖交付不依赖阈值。已提交原单只核对原件和独立回执，不按新价重算。未提供正式奖单或阈值。

`game_battle.proto` 中 `PhaseOneOpening` 及 `PhaseOneOriginals` 是隔离核验的内部数据载荷，不分配消息号，不是网关路由或正式收妥 ACK。判胜、逐席末笔与封账、全队收尾、关权、条件释放、收妥、个人通关及经验入账分别核实；旧 60002 和 1424 不授通关或奖励。消息头与服务号不变。

按账号和角色找回持久占用时，须核原开局字节、发布和输入摘要，不能据此推定 Create 已送达或未送达。找回不自动重发、恢复裁决权或释放占用。历史原单按原发布核验；跨发布承接规则未定，新准入仍要求同发布的有效前驱。Game 投影中的战斗代次、终局号和封账号使用非零 8 字节大端值，保留无符号原件号全域。

`game/result_store` 提供 Battle 留证域的 SQLx 命令及独立迁移源，不由 Game 启动执行，也不允许 Battle 直接访问 Game 业务表。留证原件和待交内容同笔保存；新事实和关权按原局同锁互斥。占用方只能核有限关闭证明，不能提前查到胜负。交付方按原件查询，发送成功不消除待交。身份、授权和逐笔耐久证明没有默认提供者，SQL 提交成功、单机文件或隔离测试均不能授予正式权限。主线原单查询不依赖当前经验配置，但仍须核原角色、原键、原回执及其耐久证明。

受控入口由 `GameShared::with_mainline` 在构造时注入，选角、重登和普通一人队开局共用独立角色读回。默认 `GameShared::new` 未安装该能力，配置内一人队在预绑定前拒绝，不改走普通 Create。受控 `BattleRoomManager::createIsolated` 的 `ResultDelivery` 只向留证端口交件：终局及本人封账读回后，才发带原锁胜帧、`remaining_ms=0` 的胜利窗口，供玩家主动返城，不启动普通组队倒计时。缺证不补零。收尾核实后的旧通知只负责原局生命周期。

`Store::courier_step` 对每个原件先核 Game 原键；仅明确未写且重新取得授权时投递一次。Game 收件、个人通关、封账、因果首通和经验入账分开确认。重读原件不授予重启后的裁决权。以上端口尚无正式部署、授权与介质损毁恢复实证。

`World::goodsAudit()` 提供从开局第 0 帧开始的逐帧只读记录，包括预置和动态出生、实际接纳的物理或自动拾取、常规回收及换房清理。按原事件的房间、入房帧和实体世代判断，不从帧末是否存在反推。它不参与模拟决策、快照、回放或哈希；克隆、恢复、换流或缺帧不得用于连续审核。没有观察到地物不等于经济末笔为 0。

`ProfessionSkillAuthorization` 只由 Game 确认并下发，分别位于 `CharacterSnapshot=5`、`BattlePlayerSpec=14`、`FrozenDuelSeat=9` 及成功的 `ProfessionChangeResp (1509)=8`。确认规则 ID 必须为正且严格升序，显式空列表表示未授予，缺字段不等于空列表。剑士受控转职须达到 20 级并完成独立的 `swordman_transfer` 交付；1509 的 `code=10` 表示未满足该门槛。成功响应将授权与转职、技能栏和武器一同确认；正式施放还须匹配当前分支。重入沿用原席冻结事实，序章试用不签发正式资格。

**常驻 Ping 的测量终点。** 城镇使用上述业务请求；有在线会话的单人本地副本使用 `CMD_GATEWAY_MESSAGE` 下的 `GatewayPingReq` / `GatewayPingResp`（4 / 5），网关在认证后直接回答，不转发至 Game。两组消息均为空体，用现有帧头的请求/响应序号配对，不改帧格式。客户端按本机单调时间测量，每 2 秒至多发起一次，同一时间只保留一个请求；3 秒未返回即失效，样本最多保留 5 秒。切换连接、场景或测量终点时不沿用旧值。探测不占用业务忙状态。

组队副本与决斗复用 `BattleInputPush.client_time_ms` → `BattleFramesPush.echo_client_time_ms`，显示经网关到战斗服的往返时间，包含等待战斗服广播的时间，不是玩家之间的延迟。显示采样不改变输入调度或预测。没有有效样本时显示 `--`；战斗调试信息可在设置中单独开关，不控制常驻 Ping。

### 组队流程

重连选回保留角色时，Game 在选角确认路径恢复该成员的在线状态，并通过 `SelectCharacterResp.party`（字段 6）返回权威队伍快照；客户端先初始化新的角色会话身份再采用该快照，不依赖可能先于选角响应到达的推送。选角会话的 TownInbox 统一订阅 30001–30004。返城窗口内可按连接代次和入场号暂存早到消息。客户端独立核对队籍与返城：1421 更新队籍；`PartyDungeonFlow` 仅接收匹配选角身份、原场次、副本和入场水位的 1424，城镇加载完成后按快照、增量的顺序交付。缺口或溢出会阻止交付并触发恢复。离队墓碑仍保留 revision 水位，但空成员关系不阻止后续单人入本；进行中的副本仍禁止重复入本，个人早返不解除原队伍的副本占用。

1. game 会话必须已登录、选角并在 town；队长创建队伍后可邀请同一场景的在线玩家。
2. game 在发送邀请和接受邀请前，通过 `TownSameScenePlayersReq` 复核场景归属，并再次检查 session、战斗和 town 实例，避免邀请期间离开城镇或换号。
3. 队员接受时必须回显 `party_id` 和 `invitation_id`；game 以邀请记录和队伍 id 原子确认加入。拒绝不需要保持同场景，但邀请仍会被消费。主动申请由队长回显 `request_id` 审批；1425 将有效结果通知邀请者或申请者，过期与重放不产生结果提示。
4. 当前队长异常离线时，按稳定槽位顺序选最早在线成员接任；普通成员离线不换队长，原队长重连也不自动夺回队长。显式队长转让与队长主动离队后的接任保留各自权限规则，继任者必须在线；全部成员离线或最后一人主动离队时解散。异常掉线保留成员槽位、姓名、class_id、profession_id，重连仅恢复普通在线成员身份。队长可通过 `PartyKickReq` 踢离线成员，不能踢在线成员。交接向新队长重推仍有效的待审批申请，沿用原申请编号与剩余有效期；申请提交时再次核对查询场景前记录的队长和 revision，拒绝跨交接提交的旧请求。成员或在线状态变动递增 revision；退队推送保留原 `party_id` 和新 revision、使用空成员列表，客户端保留该墓碑以拒绝迟到快照。
5. 只有队长可发起副本，须同时提交 `copy_id` 和 `room_id`。Game 检查队长权限和副本状态后先以 400 拒绝非正 ID，再检查人数（1–4 人）和离线成员。队内有离线槽位时，须等待该成员回来或由队长踢出。两个 ID 均为正但副本不在正式目录或首房不匹配时，同样返回 400 `invalid dungeon selection`，不发起 Town RPC，也不预留队伍。目录检查不涉及副本开放等级。副本运行中禁止重返当前战斗、招募和新增席位。

   通过后，Game 复核全队场景与会话、预留全员迁移状态，先通过 gateway 选定具体 battle 实例，再只向该实例创建带有 `copy_id` 与独立 `party_dungeon_id` 的房间。预选前记录服务生命周期代际，预选后登记房间意图与下线处理互斥；收到下线通知后不会遗漏恢复记录，也不会向同实例的新进程重发旧房间的创建或撤销。预留即阻止准入，但摘要与详情仍显示未入本。全员绑定并离开城镇后，按原预留 ID 发布开局，版本再加一；先向全员发完占用为真的 1421，再发任何 1423，无需队员确认。失败不发布占用或开局。建房被拒或未获确认时，Game 沿用 503 `battle creation was not confirmed` 和原回滚流程：保留迁移锁并向同一实例确认撤销，再确认解绑和恢复城镇，完成后才解除预留；battle 实例下线则由返回恢复任务接管。
6. `BattleResultReq` 必须匹配来源实例、battle/copy/partyDungeon/开局冻结的完整参与者后才消费一次；中途减员不修改该结果 roster 或重算开局怪物参数。每个副本的返回任务独立运行，重试不会阻塞其他房间结果的接收；battle 实例下线也会恢复仍在线的原会话。Game 为成员重新进入原 town scene，个性化 1424 携带 town 接受的 `enter_id` 和玩家快照；客户端采用该快照并更新入场编号，不再重复发送 `EnterSceneReq`。个人与整局恢复按成员状态协调（含待确认意图及胜前退队佐证），跳过已返城者，并以 battle/run/玩家/原 session 约束解绑和索引清理，防止重复返城或旧组清理覆盖离队者后来的新副本。个人恢复不释放预留；整局恢复或回滚完成时仅按原 `PartyReservationId` 释放，不得清除同队长的新预留。正常副本往返保留队伍，异常掉线保留离线 party 资料但不保留当前地图席位。队伍和进行中的恢复记录均只存于内存，不支持跨 game 实例迁移或 game 进程重启恢复。
7. 主动离席按下述意图区分。异常断线只移出本局，不证明退队；重新登录走普通选角和城镇流程，不重返本局。

<a id="party-departure"></a>

**离席与返城**（`PartyDepartureIntent`）

| 1326 意图 | 仅填写的正值身份 | Game 的处理 |
|---|---|---|
| 1 `LeaveParty` | `party_id`、`party_revision` | 核当前会话、队伍版本及本人无战斗索引，再移除队籍。断线重登后不再持有原局者也可主动普通退队。 |
| 2 `WithdrawDungeon` | 原 `battle_id`、`party_dungeon_id` | 胜前退出并退队；须有 Battle 受理证据才删队籍，恢复本人。 |
| 3 `ReturnAfterVictory` | 同上 | 锁胜后仅本人返城，保留队籍、队长和共同预留，其余成员继续。 |

另两个身份字段须为零。拒绝未指定、未知、缺失、混用或过期身份；副本操作须核本人及原会话，不能降级为普通退队。胜前请求迟至锁胜被拒后，由玩家重新选择，不自动改为返城。

1327 原样回显意图与四个身份字段。客户端先核当前选角、请求和完整回显：`0` 仅表示受理；`400/401/404/409/503` 分别为参数、会话、无队籍、状态冲突和 Battle 明确拒绝；`202`、其他码、错回显或传输不确定均按未知恢复，不重发、不改队籍、不自行返城。仅明确未发、确认未转发或明确拒绝后，才可按当前身份与阶段手动重试。同选角、同队同版本的普通退队在已发、未知或受理待 1421 时也不可重复发送；旧回调不能解除新请求。1424 可先于 1327，收到后只重试返城导航，不重发离席。见 [Battle 回执与结果证据](#party-evidence)。

邀请与入队申请的有效期由 game 提供：`PartyInviteResp.remaining_ms=4`、`PartyInvitePush.remaining_ms=6`、`PartyJoinResp.remaining_ms=4`、`PartyJoinRequestPush.remaining_ms=7`。成功创建或推送的有效动作携带正剩余毫秒数；重发待审批申请沿用原申请编号与剩余时间，不重新计时。客户端按会话推进剩余时间，弹窗和按钮读取统一状态，动作到期后可重新发起；这些字段不改变消息 id 或战斗帧格式。

普通城镇切换以 town 实际接受的场景为准：同场景重入保留队伍，切换场景或确认已离开则立即退队；入场、离场响应丢失时查询权威在场快照，并校验原登录会话、绑定代次和服务生命周期，迟到响应不能修改替换会话。战斗期间拒绝普通 `LeaveSceneReq`，不能借缺少 town 绑定绕过副本迁移。组队期间拒绝切换到其他角色，同角色选择仍可进行；选角的数据库加载和缓存确认都受原会话约束。

客户端入口位于 `Source/ui/party/TeamPanel`，由城镇主菜单的组队按钮打开；`PartyCommands` 接收页面命令，`net/party/PartyGateway` 负责网络请求和推送，`PartyNavigation` 管理权威入战及返城票据，`PartySession` 按登录和选角身份隔离消息，`PartyStore` 按队伍维护 revision 和墓碑。创建、浏览详情、申请与审批、同场景邀请、转让和离队均读取服务端事实。FGUI 源组件在 `AxmolFighter-UI/assets/Screen_Town`，发布到客户端 `Content/UI/Screen_Town`；`Screen_Battle` 的 `PartyHud` 最多显示三位队友的姓名、血量与队长标记，位于左侧摇杆上方。联网副本复用 `NetBattleMode`，每位成员使用 `BattleStartPush.local_slot` 控制自己的英雄。

组队副本中，`PartyMotionPlayback` 只为远端真人队友回放已确认的待机和自由走跑。优化模式把同点的末步与待机合并；缺少后继样本时，末步默认最多延长 1 个逻辑帧，积压时最多以 3 倍速追赶。停止确认未到时不猜待机，也不补预测步。锁胜留场须同时有权威窗口和已确认的终房锁胜事实。实时交互、切房、重入和结算使旧队列失效。符合条件的地面普攻可在 65 ms 内消去位置来源切换产生的差值，动作立即接管；跑动中按攻击键实际触发的冲刺不做该过渡。

PK 默认保留原版实时轨迹，不回放组队队列。面板可单独启用实验策略：`DuelMotionGuidance` 读取远端真人的连续确认与预测位移，`DuelMotionFilter` 只调整原 `PoseTrack` 采样后的地面显示位置。仅在起步确认零位移且预测已停、或连续及时确认后短时断供时限制新增超前。确认缺口窗口不是模拟预测帧数上限。缺确认时无法区分对手已经停步还是继续移动，后者可能显示偏慢；攻击、受击、闪避等交互立即使用实时轨迹，接管时可能多跳一段。位置调整不能撤销已交付的预测命中。两种模式都不延迟本地输入，不改变判定、快照、哈希或结算。

开发期间 Debug 和 Release 都提供联网战斗 ImGui 面板。组队默认「优化」，可切换「原版」或调确认缓冲、追赶上限和接管过渡；PK 默认「原版」，切换「实验」后可调起步预测比例、确认缺口窗口和纠正消退。「恢复默认」只重置当前模式。移动参数只对本场生效，与输入延迟、网络模拟、常驻 Ping 和持久化的战斗信息文字开关相互独立。

`PartyMemberInfo` 位于 `client_game.proto`（PB.Game）：`player_id=1`、`name=2`、`class_id=3`、`level=4`、稳定 `slot=5`、`captain=6`、`profession_id=7`、`online=8`。离线 party 展示读取这些保留资料，不依赖已从地图销毁的英雄。

### 关键类型（`game_types.proto`，PB.Types）

- `TownVec3`：定点坐标（字段值 / 1000 = 像素），服务端整数运算避免浮点漂移。
- `TownVel`：协议保留的速度字段（像素/秒，浮点）；不参与服务端位移预算，也不是时间线尾端外推来源。
- `TownMovement`：`pos`（定点）+ `facing`（0=左/1=右）+ `moving` + `vel` + `state`（motion 名）。
- `TownAppearance`：`class_id` + `name` + `level` + `fashions[]`（`position`/`config_id`）+ `pet_id` + `base_skins[]`（`position`/`res_fashion_id`）+ optional `current_weapon_id=8`（显式 0 为默认，缺失无效）；历史 `armament_id=7` 已 reserved。
- `TownPlayerInfo`：`player_id` + `appearance` + `movement` + `motion_seq=4`（进入快照用；同一玩家在场期间递增，重入沿用序列）。

### 流程

1. **进入**：客户端 `EnterSceneReq`（目标 + 出生运动状态 + 非零 `enter_id`）→ game 用选中角色构造 `TownAppearance`，转发 `TownEnterSceneReq` 给 town → town 返回 `TownEnterSceneResp`（场景内玩家快照 `TownPlayerInfo[]`）→ game 绑定 town 后回 `EnterSceneResp`，请求编号原样回传。同一会话的入场编号必须递增，town 拒绝旧尝试，包括显式离开后迟到的请求。
2. **移动**：客户端本地预测并发送 `TownMoveReport`（`client_seq` + `client_time_ms` + `movement` + `ack_correction_seq` + `sample_frame=6`）；采样帧是本地成功推进的 30 Hz 逻辑帧号，仅用帧差表示样本间隔。town 要求入场编号匹配且客户端序号、采样帧严格递增，按服务端接收时间维护位移预算；超预算位移沿方向 clamp 并回 `TownPositionCorrectionPush`。校正回包关联原 `client_seq`，客户端吸附后在后续上报确认；确认前丢弃在途上报，不校验也不推进预算时间。有效运动、停止及强制校正都生成权威样本。
3. **广播**：town 按固定 tick（默认 10 Hz）批量发送变化玩家样本，排除接收者自身。同一玩家一批可含多条按 `motion_seq` 递增排列的样本。`server_time_ms` 是整批共用的广播时间戳，`tick_ms` 是共同广播周期，两者都不是样本间隔；样本间隔由 30 Hz 逻辑帧差表示。`TownStateEntry.motion_seq=4`、`elapsed_frames=5`、`reset_motion=6`；重置样本的帧差为 0，普通样本为 1–30。服务端保留有界有序待发历史；采样缺口或历史溢出时清空旧段，以新样本重置基线。
4. **外观变化**：game 服换装/切宠物后发 `TownUpdateAppearanceReq` → town 广播 `ScenePlayerAppearancePush`。
5. **AOI**：开启时按地面 XZ 距离维护双向订阅：进入 `aoi_radius` 收到双方完整快照，超过更大的 `aoi_leave_radius` 才退出；进入响应、状态和外观推送共用同一订阅集合。移动只检查九宫格候选及已有邻居，空格随迁移回收。两个半径同时为 0 时全场同步，且不建立全连接邻居集合；默认保持关闭，启用前须确认进入半径覆盖最大视口并留出移动预取距离。
6. **离开**：客户端进入本地副本/决斗时发 `LeaveSceneReq`（1308）→ game 转发 `TownLeaveSceneReq`（61002）→ town 把玩家移出场景并向当前订阅邻居广播 `ScenePlayerLeavePush`（AOI 关闭时为同场景其他玩家）；返回城镇时重新 `EnterSceneReq`。
7. **game 下线**：town 记录成功进入场景的来源 game 实例。该实例 `ServerOfflinePush` 时仅移除它所管理的玩家，向 AOI 邻居广播离开并回收空场景，其他 game 实例的玩家继续留在 town。同场景重新进入成功也会更新所属 game 实例。town 自身与 gateway 断连时清空场景，再重连注册，玩家需重新进入。

### 客户端模型（`Source/town/TownSync` + `TownScreen`）

- **入场消息隔离**：每次请求分配跨界面生命周期递增的 `enter_id`，只接收当前编号的响应和推送；响应前的四类远端增量按到达顺序暂存，成功时先应用全量快照再重放，失败、超时或退出时清空。`TownPlayerInfo.motion_seq` 是全量快照的运动序号水位；应用快照建立时间线基线后，FIFO 重放只接受序号大于该水位的样本，已包含在快照中的样本会跳过，避免重放重复历史。`EnterSceneReq/Resp.enter_id=5`、`TownEnterSceneReq.enter_id=8`、`TownEnterSceneResp.enter_id=6`；客户端移动上报字段为 5，进入/离开/批量状态推送字段为 2，外观/校正推送字段为 3。推送编号属于接收者，由 town 在生成批次时固定；移动上报和校正也必须匹配当前编号。
- **副本返城增量缓存**：返城等待窗口内暂存的城镇增量随条目保存 steady-clock 实际收包时刻；套用全量返城快照后按原收包时间重放，维持同一运动时间线。
- **本地预测上报**：每个 `TownMoveReport.sample_frame=6` 是本地成功推进的 30 Hz 逻辑帧号；移动逐步采样，停止和强制校正确认也生成样本。坐标按定点 `round(px × 1000)` 编码；`client_seq` 递增，`ack_correction_seq` 回填最近应用的校正序号。
- **权威校正**：收到 `TownPositionCorrectionPush` 且 `seq ≥ 最近已应用校正序号` 时，把本地玩家吸附到权威位置（直接写 `Transform`，表现层大位移走既有 teleport snap），否则丢弃过期校正；吸附后把 `ack_correction_seq` 置为该序号并强制下一帧立即上报，使服务端尽快收到确认。
- **远端时间线**：`TownSync` 按玩家维护有序运动样本；`motion_seq` 校验顺序，`elapsed_frames`（30 Hz 逻辑帧）还原相邻采样时长，`reset_motion`、序号缺口、采样间隔过长或缓冲超限时清理旧连续段并以新样本建立基线。批次 `server_time_ms` 与 `tick_ms` 用于估计共同播放时刻，不充当样本间隔。暂存的推送保留 steady-clock 实际收包时刻；每个渲染时刻统一采样 pose/action。到达时间线尾端后保持尾端状态，不外推，也不叠加第二层插值。
- **外观/宠物**：远端玩家按 `TownAppearance`（`class_id → roleId`、`base_skins → baseFashion`、`fashions → equipFashion`、`current_weapon_id` 与基础职业解析武器挂件、`pet_id → 宠物`）在进入与 `ScenePlayerAppearancePush` 时应用；旧 `armament_id` 投影为历史。本地玩家宠物来自 角色确认值 `CharacterProfile::activePetId`（响应 `PetFollowChanged`）。表现层按实体维护宠物（`AvatarPresenter` 实体 → `PetFollower` 映射），离开时清理。
- **同屏预算**：`TownCrowdSelection` 为远端玩家独立分配可见、正常动画和装饰名额，默认分别为 12 / 4 / 2；低档为 6 / 2 / 0，高档为 20 / 8 / 4。主角和场景实体不占名额。选中或交互对象优先，其次屏内近邻；正常动画名额优先给移动者。普通名单每 200 ms 重评，采用 2.5 s 驻留、距离改善门槛和视口边缘缓冲，重要对象可立即顶替但不突破上限。
- **呈现分级**：名单内普通远端按 20 Hz 更新骨骼姿态，位置仍逐渲染帧插值；装饰名额控制宠物、光环和幻影。Reduced 档的起步、停止、转向及取消隐藏边界在采样根节点立即更新，不叠加第二层 alpha，也不沿用旧纠偏；普通姿态更新仍受动画预算调度。隐藏仅暂停呈现，保留木偶同步及完整最新外观；身体、挂件、宠物和独立层幻影均停止更新，恢复时直接定位到最新动画时间。隐藏节点最多暂存 12 个、2.5 s，超期释放；远端身体请求与实际创建每帧各最多一个，且不阻塞场景加载完成。
- **换装调度**：远端角色初建和换装共用请求额度，按实体轮转。异步返回的身体另行轮转创建，同步创建同时占用两项额度。场景、特效和本地角色的骨架创建另计。同一角色换装时保留已显示的身体，身份变化时撤下旧外观。
- **传送门可读性**：普通远端实际遮住有效传送门保护区时缓入淡化，离开后恢复；主角及当前重要交互对象保持不透明。淡化只影响表现，不改变移动、传送或模拟规则。

- **NPC 显示与查询**：`TownNpcPresenter` 拥有静态 NPC 节点，`WorldPresenter` 转发 `pickTownNpc`、`queryTownNpc`、`townNpcTargets`、`queryTownNpcContact` 和按下反馈入口。句柄由弱 `occurrence` 与放置槽组成，不延长节点寿命。点击只命中可见主身体的实际边界，标题、附属层、阴影及作者半径不扩大点击区；接触另用编译 `.box` 投影相交与作者纵深门槛。NPC 109 的可见点击几何为空，但仍有编译接触框，不补造点击半径。NPC 不创建模拟实体，不增加同步协议或世界快照状态。
- **NPC 接近与取消**：`TownScreen` 持有 `TownNpcInteraction`，后者管理选择、指针及对话发生身份，并由 `TownNpcApproach` 输出普通方向意图；每个逻辑步与 `InputSampler` 的物理采样组合成原有 `PlayerInput`，经既有城镇预测和上报路径移动。替换选择、接触停步或取消均显式发送 Neutral，不能以缺省输入代替停止；真实接触并等待停稳后才就绪。手动方向、失焦或后台（`InputFocus`）、弹层、纠偏、传送与界面切换均取消旧发生身份。`UIManager` 在 Showing/Visible/Hiding 期间按实际显示阻挡世界输入，并以打开序号识别被其他界面打断的完成回调；旧弱句柄或旧回调不能打开功能。
- **NPC 非任务对话**：类型 1/3 从一次有效身体点击开始接近；类型 2 只走真实接触进入沿分发功能，不接受点击，阻挡期间的接触不延后触发。`makeTownNpcDialogue` 从已解析的 `chatText` 候选中只选一条，不拼成多页；`NpcDialogue` 按完整 UTF-8 码点逐字显示，首次继续补全、再次继续结束，取消不计完成。对话后的功能分发只在对话已到 `Hidden`、原发生身份仍有效且无其他弹层时进行。任务接取、进度、提交与奖励仍留待后续实现。
- **NPC 功能策略与当前配置**：`systemId.front()` 是源功能码，和 `FeatureId` 枚举序号分开；附加参数不受支持。显式映射为 `2 → Dress`、`23 → Pet`、`32 → Skill`、`85 → Profession`、`128 → Weapon`；33 不支持，不转到技能或转职。组码 7/21 沿导出配置的首个正 `subsystems` 子项解析，以最终叶子的 `openLevel` 判定开放（0 为未开放、等级不足为锁定），不猜测屏幕或 NPC 专属绑定。`closeSystemPx.front()>0` 时先检查对话前的等级门槛。只有 Ready 才经 `FeatureEntry` 打开已有面板；锁定、未开放及未知/不支持/参数无效均显示反馈，`Equip` 不在 NPC 支持映射内。当前城镇 41/42 的八个 NPC 均保持 `systemId={0}`，没有功能入口；成功完成对话只关闭，不会打开任何屏幕。

- **副本入口（FGUI）**：本地角色进入传送门触发圈（`town/TownPortalTrigger`，圈半径 = 门的作者半径 + 角色半径；存在 NPC 弹层、当前顶层不是本屏或输入焦点不在本屏时门控，出生在圈内或权威校正都不会制造触发，离圈再入才能重开）时，`TownScreen` 推入独立 `DungeonSelectScreen`（`Screen_Dungeon` 包）。主菜单「副本」按钮以 Stage 默认目录打开同一页面。列表点击只选择；「开始」保留所选 `copyId` 和初始 `roomId`，无队时使用会话角色与装配进入正式本地 PvE（`offlineLaunch=false`），有队时由队长发起 `PartyEnterDungeonReq`。返回点由仅客户端的 `TownReturnSource`（随战斗参数携带，绝不进入模拟快照或协议）在战后回填既有 `TownBootParams`；战斗结束不自动重开副本页。
- **目录与启动复核**：`Source/ui/dungeon/DungeonEntry` 的 `resolveDungeonCatalog` 查询目录，`findRunnableEntry` 按类别、字符串 `entryId` 与当前等级复核开放状态、可见章节归属及 Copy → Stage → 初始 Room 链路。`groupName` 为本地化分组名，`source` 仅供诊断。正式目录仅含上述 640 条主线副本；副本页不提供「离线练习」或特殊房间练习。开发者 `--offline-room` 直进房间与无头测试 `practiceFixture()` 独立保留；其他分类及 `PracticeRoom/Unavailable` 的解析能力不代表正式发布。旧目录计数、验证结果和[特殊副本本地练习审计](Reference/特殊副本本地练习审计.md)仅为历史记录。

### 配置（`game/town/town.toml`，`[sync]`）

`[tables] dir` 为必填配置，指向 Lua 源表目录；相对路径按 `town.toml` 所在目录解析（仓库配置为 `../../../AxmolFighter-Config/table`）。town 启动时加载 `town.lua`，合法的城镇地图 id 以该表为准。

| 键 | 默认 | 说明 |
|---|---|---|
| `max_speed` | `600.0` | 最大移动速度（像素/秒） |
| `tolerance` | `1.5` | 位移校验容差（相对 max_speed 的倍数） |
| `burst_seconds` | `0.5` | 位移预算突发时长（秒）；预算上限 = `max_speed × tolerance × burst_seconds` |
| `tick_ms` | `100` | 广播 tick 间隔（毫秒，默认 10 Hz） |
| `aoi_radius` | `0.0` | AOI 进入半径（地面 XZ 像素）；与退出半径同时为 0 时关闭 |
| `aoi_leave_radius` | `0.0` | AOI 退出半径；开启时必须大于进入半径，且定点换算后仍有迟滞间隔 |

## Battle 战斗服约定

- 单线程 yasio 事件循环；网络事件、RPC 超时和战斗 tick 在同一线程，框架路径不加锁。
- 不用 C++ coroutine / concurrencpp；异步结果统一回调。
- 周期逻辑用 yasio timer/scheduler，不在 `run()` 里写 while/sleep 主循环。
- 日志用 spdlog（控制台 + `logs/battle_server.log` 滚动），文本英文。
- 框架层 `src/framework/`：`BackendCodec`（帧编解码）、`BackendClient`（连接 gateway、注册、负载上报、收发与 delegate 分发）、`RpcManager`（pending/超时）、`Logger`（spdlog 初始化）、`Protocol.h`（service_id / cmd 常量）。业务通过 `BackendDelegate` 接入。
- **自身断连不重连**：battle 自身与 gateway 断开时进程直接退出（退出码 1）；`run-battle.ps1` 只做一次构建并启动，`watch-battle.ps1` 构建一次并仅重启非零退出的 battle。game 下线（`ServerOfflinePush` service_id 0）时房间继续运行。
- **结果暂存**：在线 game 实例集合来自 gateway 注册回复的服务快照与后续 `ServerOnlinePush` / `ServerOfflinePush`。没有在线 game 时，`BattleResultReq` 进入进程内 FIFO（上限 1024 条，满时记录英文告警并丢弃最旧结果）；game 上线时按序发送到任一在线 game，发送失败保留队首，下一次上线或结果发送时重试。该缓存不跨 battle 进程重启保存。
- 流程：game →(RPC)→ battle `BattleCreateReq/Resp`；客户端 `BattleInputPush` 等消息经 gateway 路由到绑定 battle 实例，细节见下「战斗同步模型」。

## 战斗同步模型（battle）

联网战斗采用「服务器权威 lockstep + 客户端回滚」，取代旧的 30Hz 全量 `world_dump` 快照模型：

- battle 服以 30 Hz 墙钟固定 tick 推进共享的 mugen `sim::World`，收集各槽位输入、确认后广播每帧输入（`BattleFramesPush`）。广播与房间墙钟调度的整数毫秒间隔 `kBattleFrameMs` 由 `sim::kLogicDtMs.toInt()` 得到（当前 33 ms），保留现有截断节奏；sim 内部仍使用完整定点帧时长。
- 客户端本地预测推进；收到服务器确认后按帧对账，确认与预测不一致时回滚到最早不一致帧并重推（`sim/rollback/RollbackSession`，见「战斗核心」）。
- **自适应输入领先量**：客户端在「估计服务器帧 + 输入领先量」处预测并提交输入。估计服务器帧由 `BattleFramesPush` 到达时刻校时得出，天然落后真实帧约一个单向时延 d，输入再花 d 才到服务器，所以输入到达时约领先服务器「领先量 − 2d」帧，领先量至少要覆盖一个 RTT 加抖动，否则输入会在目标帧被 tick 之后才到达（迟到）。固定 4 帧领先量只能容忍约 66 ms 单向时延，因此领先量改为闭环自适应，由 `BattleStartPush.input_delay_frames`（当前 4，`kInputDelayFrames`）给出初值。
  - **服务器反馈**（`BattleFramesPush`，按接收方槽位个性化）：`input_slack_min/frame/samples` = 自上次推送以来该槽位首次到达的输入帧里最小的「到达富余帧数」（输入帧号 − 到达时已 tick 帧 − 1，负数为迟到）及对应帧号；`late_inputs` = 该槽位累计迟到帧数；`echo_client_time_ms` = 回显该槽位最近一条 `BattleInputPush.client_time_ms`（只回显一次），客户端用它测 RTT（含至多一个服务器 tick 的持有时间，略偏大）。`LockstepAuthority` 用每槽位最后接受的来源帧号拒绝冗余重发与非递增提交，`kReceivedWindowFrames`=64 仅限制过旧来源帧参与统计，窗口外仍接续提交 frame/held 并保留电平。
  - **客户端控制律**（`NetBattleSync::onServerFeedback`，纯整数）：最小富余 < `m_slackTargetFrames`(2) 时立即按缺口增大（单次至多 `m_maxLeadStep`=8），上限 `min(m_maxLeadFrames=30, 回滚深度−16, kMaxInputLead−8)`；只有一个观察窗口（`m_shrinkWindowFrames`=30 帧）内最小富余始终 ≥ 目标 + `m_shrinkMarginFrames`(2) 才缩小，每窗口至少 1 帧、富余大时约缩富余的三分之一，且不低于 `ceil((srtt + 2·rttvar)/frame_ms)` 与 `m_minLeadFrames`(2)。领先量变化后，帧号早于生效帧的旧样本被忽略，避免途中数据造成连续超调。
  - **不跳帧、不改写**：领先量只改变 `targetFrame`。增大时本地预测多追几帧（帧号连续）；缩小时 `targetFrame` 低于当前帧，`NetBattleMode::onUpdate` 自然等待。每个帧号只生成并发送一次输入（有推进需求且未达到追帧上限时，先调用 `RollbackSession::admitAdvance`，通过后才调用 `InputSampler::sample`；窗口阻塞的实际尝试只计数一次且不消费边沿，`canAdvance` 只作无副作用查询）；冗余重发只会重发同一帧的同一内容。
  - **迟到输入处理**：迟到 < `kMaxLateCarryFrames`=12 帧时，按来源帧升序把 `InputStep{direction, pressed, released}` 写入下一个未 tick 帧的 `PlayerInput.lateSteps`，逐步消费后再处理本帧主体，保留方向序列与重复点击；仅相邻相同且无边沿步骤可合并。确认广播后，发送方客户端必要时回滚为服务器结果（一次 `localMispredictions`），对账包含步骤。迟到 ≥12 帧丢弃边沿但仍保留最新 direction/held，避免停留在旧按住状态；缺失输入保持状态且清空边沿/步骤。服务端只自行生成 lateSteps，拒绝客户端注入、非递增/重复来源帧及相对此前 held 非法的步骤。`net_duel_sync_test` 在 20/60/120/200 ms 单向时延 + 抖动、以及 20→150 ms 突变与 200→20 ms 恢复下验证：收敛后服务器不再记录任何迟到输入、本地输入不被改写、同帧号输入内容唯一；领先量收敛到约「RTT（含抖动）帧数 + 2~3 帧」。
- **本地英雄「被拉回 / 重影」的根因与对策**（`net_duel_sync_test` 的 `runMovementSuite`：键盘式 / 摇杆式持续移动，100~400 ms 单向时延 + 抖动、100→300 ms 突变与 300→100 ms 恢复）：
  1. **表现层插值进度与逻辑 tick 不同相（稳态重影的主因，无需任何回滚也出现）**：联网时逻辑 tick 由时钟估计驱动，旧实现的渲染 alpha 是独立回绕的墙钟锯齿，与「previous/current 随 tick 滚动」不同相，位置在一个逻辑帧内来回跳约 27 单位。现在 `TickAlpha`（`render/battle/PoseTrack.h`）从最近一次逻辑 tick 起算 alpha（tick 迟到停在 1、不回绕）。
  2. **开局校准期输入必然迟到**：初始领先量（4 帧）远小于 RTT，起步的方向命令在服务器目标帧之后才到，被顺延 / 丢弃后客户端回滚——起步即被拉回。现在首个 RTT 样本直接把领先量抬到覆盖 RTT（`ceil(1.25·rtt/frame_ms)` + 目标富余）；`NetBattleSync::inputReady` 在首个 RTT 样本到达前、以及领先量增大后的追帧期间（帧号 < 估计服务器帧 + 领先量 − 容差）不采样本地输入（按键状态保留，放行后的第一帧照常发出，`NetBattleMode` 与测试客户端一致）。领先量变化后的「生效帧」同样跳过追帧期间的帧，避免连续超调（领先量峰值 28→20 @200 ms）。
   3. **迟到过久的移动状态被丢弃**：见上，丢掉最新方向/held 会让服务器权威状态与本地永久不一致（此前实测一次回滚拉回 220~770 单位）；现保留来源帧最新的状态，仅丢过期边沿。
  4. **回滚后的硬拉回**（本地玩家档；对端角色的长时间常数档见下一条）：`PoseTrack` 在回滚前后记录角色位置差，`NetBattleMode::applyRollbackCorrections` 把差交给 `WorldPresenter::applyCorrection`：轨迹整体平移使显示位置连续，偏移以 100 ms 时间常数指数衰减；超过 400 单位或跳帧 > 8 / 帧号回退（重同步）才直接吸附。只读模拟位置，不改写模拟状态，确定性不受影响。
  实测（修复前 → 后，本地英雄）：稳态（收敛后）显示层反向抖动事件 212~801 次 → 0；本地错误预测 / 回滚（全程含校准期）2~15 → 0（稳定链路）；服务器对本槽位丢弃的输入 1~7 → 0；100→300 ms 突变的瞬间仍会有 2~11 次回滚（不可避免，之后 0），显示层按上面 4 平滑消化。
- **高延迟下「对端被拉回」的根因与对策**（RTT > 300 ms 时对端移动的英雄在其停下 / 转向时被明显拉回）：远端输入缺失时预测方向/held 不变且无边沿，使跑动状态持续；对端改为 Neutral 要等确认帧到达才知道，本地回滚会把对端英雄从「预测多跑出去的位置」拉回，错误预测窗口 ≈ 本地领先确认帧的帧数 + 单向时延 ≈ 1.5×RTT（RTT 445 ms 实测回退 175~320 单位，超过 400 单位还会被旧平滑直接吸附）。两处对策：
  1. **对端角色用更长的纠正平滑**（只在表现层，不改模拟 / 哈希）：`PoseTrack` 有 `CorrectionProfile::Local / Remote` 两档，`AvatarPresenter::present` 对镜头跟随实体（本地玩家）用 Local（时间常数 `kCorrectionTauSec`=0.1 s，吸附阈值 `kMaxCorrection`=400，与此前完全一致），其余角色用 Remote：衰减时间常数随当前偏移长度从 `kRemoteCorrectionTauMinSec`=0.1 s 线性增至偏移 ≥ `kRemoteTauFullOffset`=450 时的 `kRemoteCorrectionTauMaxSec`=0.3 s（偏移衰减变小时时间常数同步变短，尾段不拖长），吸附阈值放大到 `kRemoteMaxCorrection`=900，250~500 单位的纠正滑行而不瞬移；偏移始终衰减到 < `kOffsetEpsilon` 后严格归零（对端静止时不留漂移）。跳帧 > 8 / 帧号回退（重同步）/ 单帧模拟位置跳变 > 500（瞬移）仍直接吸附并清偏移。
  2. **自适应本地输入延迟 D**（`NetBattleSync`，默认 `LocalDelayMode::Auto`）：采样于第 t 帧的本地输入被安排到第 t + D 帧生效，并立即（提前 D 帧）随 `BattleInputPush` 发给服务器；本地预测的第 t 帧用 D 帧之前安排好的输入，所以本地英雄只是晚 D 帧响应按键（输入延迟 D×33 ms），不产生任何本地错误预测。与此同时「输入领先量 + D」保持不变（D 每增 1 帧，领先量减 1 帧并清空富余样本的旧有效起点），服务器看到的输入时刻、迟到余量都不变，而客户端少领先服务器 D 帧——本地对远端预测的窗口缩短 D 帧，对端被回滚拉回的距离随之变小。`shrinkFloor` 的 RTT 下限也扣除 D。
     - **调度与过渡（每个帧号恰好一份输入、发出后不再改写）**：`m_scheduledThrough` 是已安排输入的最大帧号。`NetBattleSync::submitLocalInput(frame, input)` 把采样安排到 `frame + D`：D 增大时中间空出的帧补状态不变、无边沿输入（缓冲）；D 减小时 `inputReady` 对「生效帧已被占用」的那一帧返回 false，`NetBattleMode` 因此不调用 `InputSampler::sample`（状态与边沿保留到下一次采样，与校准期 / 追帧期的门控一致）。冗余重发环容量为 `m_redundantInputFrames + D`，重发内容与首次发出逐字节一致；`resync(frame, snapshot, sampler)` 丢弃全部待发/已排程本地输入，以快照帧重置 `m_scheduledThrough`，并用本地槽位的 direction/held 重置调度状态和采样基线；反馈样本的生效帧按输入帧号（= 推进帧 + D）计。
     - **控制律**（`updateLocalDelay`，每次反馈调用）：平滑 RTT ≤ `m_localDelayRttThresholdMs`(250) 时 D = 0，否则目标 = `ceil((srtt − 250) / 2 / frame_ms)` 封顶 `m_localDelayMaxFrames`(5)；升得快（每 `m_localDelayRaiseIntervalMs`=100 ms 升 1 帧）、降得慢（RTT 加上 `m_localDelayLowerMarginMs`=30 ms 滞回后算出的目标仍低于当前 D 并持续 `m_localDelayLowerHoldMs`=2000 ms 才降 1 帧），始终一次变 1 帧。调试可切 `Auto / Forced(m_localDelayForcedFrames，上限 m_localDelayDebugMaxFrames=10) / Off`。无协议改动。
  3. **实测**（`net_duel_sync_test` 的 `runRemotePullbackSuite`：槽位 0 反复「右跑 0.9 s、停 1.5 s、左跑 0.9 s、停 1.5 s」，槽位 1 的客户端用与 `WorldPresenter` 同一套 `PoseTrack` 显示槽位 0；单向时延 d、抖动 0.2d；回退 = 权威停下后 1.1 s 内显示位置相对已达最远点的回退；back100 = 100 ms 内最大回退距离，越小越像滑行、越大越像瞬移；跳变 = 单个 60 Hz 渲染帧显示位移 > 40 单位的次数）：

     | 单向 / RTT | 方案 | D | 回退 max / avg | back100 max | 跳变 |
     |---|---|---|---|---|---|
     | 150 ms / 344 | 旧（无 D、本地平滑） | 0 | 247.6 / 122.3 | 153.2 | 2 |
     | | 仅远端平滑 | 0 | 247.5 / 122.2 | 99.0 | 0 |
     | | 仅 D | 2 | 210.9 / 103.9 | 130.0 | 2 |
     | | D + 远端平滑 | 2 | 210.9 / 103.9 | 89.4 | 0 |
     | 200 ms / 445 | 旧 | 0 | 320.9 / 175.8 | 199.5 | 43 |
     | | 仅远端平滑 | 0 | 320.6 / 175.6 | 115.2 | 0 |
     | | 仅 D | 4 | 247.6 / 135.9 | 153.2 | 5 |
     | | D + 远端平滑 | 4 | 247.4 / 135.7 | 99.0 | 0 |
     | 250 ms / 567 | 旧 | 0 | 394.3 / 206.6 | 394.3 | 61 |
     | | 仅远端平滑 | 0 | 393.4 / 205.4 | 128.0 | 0 |
     | | 仅 D | 5 | 293.3 / 154.2 | 178.7 | 20 |
     | | D + 远端平滑 | 5 | 292.9 / 154.0 | 107.6 | 0 |

     RTT ≤ 250（单向 100 ms）D 恒为 0，行为与此前完全一致。平滑负责把瞬移变成滑行（back100 −35%~−70%、跳变归零），D 负责缩短回退距离（avg −15%~−25%）；本地英雄在 Auto 下仍满足「稳态 0 次本地错误预测、不被拉回」（movement 套件）。
- 预测规则：远端槽位（及本地未提交输入的帧）从当前世界预测 direction/held 不变、pressed/released 为零；按住连发在 sim 内确定性推进，不重复旧按下边沿。`InputSampler` 只采样方向、按住与边沿，缺失输入不代表松开，因此持续移动几乎不会错预测；对端点击攻击、松键或改变方向才会产生新差异并触发回滚，每次回滚重推约「输入领先量 + 单向时延」帧（此前 20/60 ms 实测 5–8 帧，连点普攻约 2 次回滚/秒）。`RollbackStats` 把错误预测拆成 `localMispredictions`（本地输入被服务器改写，网络正常时应为 0）与 `remoteMispredictions`（对端新输入，预期内），`RollbackSession` 会丢弃已落出回滚窗口的输入历史并忽略窗口外的迟到确认。
- 联网调试面板（`NetBattleMode::renderDebugPanel`）最顶部是醒目的 `延迟(RTT): XX ms  抖动: XX ms` 与输入领先量行（`BattleDebugPanel::renderNetLatency`，<100 ms 绿 / <200 ms 黄 / 其后红），`Battle Debug` 窗口在联网模式下同样显示该行（`IBattleMode::netInfo`）；面板还带「模拟延迟」调试滑条（上行 / 下行额外延迟与抖动，默认 0，只在 `NetBattleMode` 内延迟收发战斗消息，同方向保持顺序，用于本机复现高延迟，面板 RTT 会包含它），并统计回滚改写本地 / 对端英雄位置的次数与距离，另有「本地输入延迟」模式（自动 / 固定 / 关闭）与固定帧数滑条，面板与 `Battle Debug` 的网络行都显示当前 D（帧 / ms）与模式。其余显示当前输入领先量（帧 / ms）、测得 RTT 与抖动、服务器累计迟到输入数与最近一次富余帧数，以及最近一秒的回滚 / 重推 / 追帧 / 停顿计数，以及 sim（本地预测推进）、net（确认输入 + 回滚重推 + 对账）、present（表现层）三段的平均 / 最大耗时，另记整场最坏值；一秒窗口内最长渲染帧超过 60 ms 时输出一条限频的英文卡顿日志，无逐帧日志。
- 每 30 帧双方各自计算帧哈希对账（`BattleFrameHash`）；不一致时客户端发 `BattleResyncReq`，battle 下发 `BattleSnapshotPush`（当前帧世界快照）复位。
- 传输暂走 TCP，经 gateway 按 msg_id 范围路由到 service_id 1 的 battle 实例。

客户端联网决斗由 `AxmolFighter-Client/Source/ui/battle/NetBattleMode` 承载：进入后发 `BattleReadyReq`，收到 `BattleStartPush` 解码 `WorldSetup` 并交给 `sim/rollback/RollbackSession` 引导世界，按「估计服务器帧 + 自适应输入领先量」本地预测；`BattleInputPush` 回带冗余输入、客户端哈希与发送时间戳，`BattleFramesPush` 确认输入、携带输入到达反馈并做哈希对账，不一致发 `BattleResyncReq`、收到 `BattleSnapshotPush` 复位。时钟同步与哈希/冗余/重同步决策集中在无引擎依赖的 `mugen::sim::net::NetBattleSync`，由 `TestsHeadless/sim_tests/NetBattleSyncTest.cpp` 做无头回环测试。`RollbackSession::tick` 在服务器确认帧领先当前帧（客户端启动阻塞或卡顿后追帧）时仍继续推进，不做无符号减法；`AxmolFighter-Server/battle/tests/net_duel_sync_test.cpp` 用真实 `BattleRoom` + 两个 `NetBattleSync` 客户端、虚拟墙钟、时延与时钟域偏移做端到端回归。表现层外观：镜头跟随实体（本地玩家）使用本机会话时装；对端玩家使用 game 服在创建战斗时下发的外观（`BattlePlayerSpec.appearance` → `BattlePlayerInfo.appearance`，即 `TownAppearance`），`NetBattleMode` 在引导世界后用 `WorldPresenter::setEntityAppearance` / `setEntityPet` 覆盖对端槽位实体。`TownAppearance → FashionAppearance` 的转换集中在 `ui/progress/SessionFashionAppearance` 的 `fashionAppearanceFromTown`，由 `TownSync` 与 `NetBattleMode` 共用。外观只用于表现，不进入 `WorldSetup` / 模拟 / 哈希。

### 消息一览

| msg_id | 方向 | 消息 | 说明 |
|---|---:|---|---|
| 20010 | C→battle | `BattleReadyReq` | 客户端进入战斗界面后通知准备就绪 |
| 20011 | battle→C | `BattleStartPush` | 战斗开始参数（mugen `WorldSetup` + 帧参数 + 玩家列表含外观）；`resume=true` 表示战斗已在进行，紧随一条快照 |
| 20012 | C→battle | `BattleInputPush` | 本地预测输入帧（mugen `PlayerInput`）+ 客户端帧哈希 |
| 20013 | battle→C | `BattleFramesPush` | 确认帧输入与帧哈希；组队锁胜后附 `victory_window=11` |
| 20014 | C→battle | `BattleResyncReq` | 按帧号请求快照重同步 |
| 20015 | battle→C | `BattleSnapshotPush` | 当前帧世界快照与 `server_time_ms`；组队锁胜后附 `victory_window=6`；仅 Duel 可断线重入 |
| 20016 | battle→C | `BattleEndPush` | 最终结束（阵营、原因、`end_frame`、原玩家结果），不是锁胜或个人返城凭据 |
| 20017 | C→battle | `BattleLeaveReq` | 仅 Duel 投降；PartyDungeon 忽略，副本离席走 Game 1326 |
| 20018 | C→battle | `BattleReviveReq` | 仅锁胜前组队全灭等待时申请共享复活，携带当前 battle_id |
| 1411 | game→C | `DuelStartPush` | 决斗成立（`battle_id`/`room_id`/对手信息/`class_ids`：全部参战者职业 id，按槽位升序，供客户端预加载技能特效），客户端切换到联网战斗界面并发 `BattleReadyReq` |
| 60000/60001 | game↔battle | `BattleCreateReq/Resp` | 创建战斗（房间/种子/pvp/玩家描述，`mode`、`copy_id`、`party_dungeon_id`） |
| 60002 | battle→game | `BattleResultReq` | 单向上报原全员结果、模式、副本运行及 `pve_result`，附 `withdrawn_player_ids=10` |
| 60003/60004 | game↔battle | `BattleRejoinReq/Resp` | 仅 Duel 重连改绑；PartyDungeon 含 WaitingReady 均拒绝（RPC；code 0 成功 / 1 不存在 / 2 已结束 / 3 无可重返席位 / 4 非 game） |
| 60005/60006 | game↔battle | `BattleCancelReq/Resp` | 创建后的编排失败时撤销等待就绪的房间（RPC；code 0 成功 / 1 房间不存在 / 2 已运行或结束 / 3 请求解析失败 / 4 来源不是 game） |
| 60007/60008 | game↔battle | `BattleRemovePartyMemberReq/Resp` | 仅 Game，核原局、运行、玩家、原会话和意图；[回显与幂等](#party-evidence) |
| 1205 | game→C | `SelectCharacterResp.rejoin`（`BattleRejoinInfo{battle_id, room_id, class_ids, seat}`） | 决斗重入时必须携带原局席位和冻结装配，组队副本重连走普通登录和城镇 |

关键类型在 `game_types.proto`（PB.Types）：`BattlePlayerSpec`（`session_id`/`player_id`/`character_id`/`name`/`class_id`/`slot`/`camp`/`level`/`appearance`/`profession_id`(10)/`hotbar`(11)/`click_run_mode`(12，0=Run、1=WalkThenRun)；`appearance` 由 game 服用 `town_appearance_from_character` 从角色构造，与城镇外观同一份）、`SkillSlotInfo`（`slot` 是 `HotbarSlotId`，即 `hotbar_slot` 表 id；`leaf_id` 是 `skill_leaf` id，0 为空）、`BattlePlayerResult`（`player_id`/`slot`/`camp`/`win`）。

`game_battle.proto` 的 `BattleMode`：Duel=0、PartyDungeon=1。`BattleCreateReq` 追加 `mode=6`、`copy_id:int32=7`、`party_dungeon_id:uint64=8`；`pvp=4` 必须与模式一致（Duel=true，PartyDungeon=false）。Duel 的 copy/party 关联必须为 0。PartyDungeon 必须给出正 `copy_id` 与非零副本运行标识，玩家阵营只能为 Our/OurFriend。Battle 依据 `config.bin` 独立正向校验 Copy→Stage→首房，再核对副本是否属于可见章节的 `mainCopys`；共用首房不代表副本可互换。这项目录限制不适用于开发直进、回放或 Duel。`BattleResultReq` 原样回报 `mode=6`、`copy_id=7`、`party_dungeon_id=8`，追加 `pve_result=9`：NONE=0（Duel）、VICTORY=1、FAILURE=2、ABORTED=3。PvE 的 `winner_camp=0`，队伍胜利时所有玩家 `win=true`；组队结算使用类型化结果，不借用队友阵营作为胜方。

PartyDungeon 以 60002 的 `pve_result` 区分结果，`reason` 只粗分胜利 Ko 与失败或中止 Abort。中途离席不套用 Duel 断线宽限。共享 PvE 按全部人类英雄槽位判定敌对关系和存活，AI 槽位不计入队伍存活人数。当前 setup4/snapshot33/replay29；`RemoveParticipantCommand{slot}` 在回放 v24 追加为 `SystemCommand` 标签 6，属于权威确认帧与 replay 输入，旧标签 0–5 不变，只接受 v29 回放，成员移除不新增快照字段。

<a id="victory-window"></a>

**锁胜窗口与终局**：仅在 PartyDungeon [正式终房锁胜](#pve-victory)后，20013 和 20015 携带 `VictoryWindow{lock_frame=1, remaining_ms=2}`。`lock_frame` 为首次锁胜确认帧（非追帧批尾），须为正且不晚于消息所报帧，局内不变；剩余值为 0–60000 毫秒。客户端只取本地连续时钟估算与新权威值的较小者，不比较跨机时钟；迟包不能延长，估算失效或归零仍接收权威更新，不自行结束。锁后不挂回锁前、缺窗口或锁胜帧冲突的快照。本人状态待确认时暂缓操作，继续同步并保留返城，只按已确认世界判定观战，不以预测头锁胜或判死。20016 只表示整局最终结束，不替代 1424。

<a id="party-evidence"></a>

**Battle 回执与结果证据**：Game 向原实例发送 60007（`battle_id`、`party_dungeon_id`、`player_id`、原 `session_id`、`intent=5`，仅意图 2/3）。60008 回显这五项（`intent=6`）。房间保留期间按首次受理原因幂等，原身份同意图可跨阶段确认，断线或其他原因不是同意图。仅完整匹配的 `0` 是受理回执。

- `2` 成员无效、`4` 命令拒绝、`5` 来源未授权对应 1327 的 `503`；`6` 尚未锁胜、`7` 已锁胜、`8` 离席原因冲突对应 `409`。超时、错回显或未知码且原局仍可操作时，仅 Game 向 Battle 重试原操作，不是客户端重发 1326。
- 收到 `1`（房间不存在）或 `3`（已结束）且无佐证，未决请求被结果或实例下线接管但无证，或发送后原局、路由、预留变更而不能安全提交，返回 `202`。不凭房间消失、离线或胜负删队籍。
- 60002 的 `withdrawn_player_ids` 仅列 Battle 已受理的胜前退队者，须为原名单中不重复的正 ID，Duel 必为空。Game 只在首次合法结果认领时为原席位待决的 `WithdrawDungeon` 补证，提交仍核原局、会话和预留。原局仍在时，收到 1/3 后释放个人迁移锁，保留胜前退队待办以核验迟到结果；重复结果不能补证，胜后返城和断线均不算主动退队。

多人 PvE 的房间出生位置由共享规则确定：单个作者锚点按槽位顺序展开为确定性队形，完整多锚点配置保留各槽位作者位置；入口校验目标地图的移动范围与角色脚印，拒绝缺失或无法容纳队伍的落点。经传送门换房时，以传送门实际目的地计算队形，在拆除旧房间和扣钥匙前完成校验，失败则取消本次传送、保留旧房间与余额。单人保留作者首位置及传送落点，PvP 保留既有阵营出生与精确传送位置；不增加快照字段或修改配置格式。

锁胜前，部分成员倒下不打断战斗；团灭等待时任一队员可发送 `BattleReviveReq`（20018）。Battle 校验运行中的 PartyDungeon、当前 battle id、在线且就绪的调用者及权威 `reviving/canRevive` 事实后，在下一确认帧提交既有 `ReviveCommand`；同帧多人的请求只扣一次共享复活次数。客户端通过确认帧与快照同步全员复活，不直接改写本地生命值。锁胜后禁止复活；[副本离席](#party-departure)不走复活或投降。

Game 从 `create_role.hairLooks` 和 `clothLooks.skinId` 校验创角选择与默认皮肤，并用 `res_fashion` 校验资源。角色列表只批量读取已穿时装，按 `fashion.lua` 的 `id`、`occupation` 和 `position` 复核预览。Game 另读 `fashion_suit.lua` 校验可穿套装，并从 `pet.lua` 取得首次宠物目录及等级、星级上限。启动时还需要 `[tables].dir` 同级的 `story/other_story.lua` 来验证剧情 ID。

game 服装配：启动时用 mlua 读取 `hotbar_slot`/`profession`/`default_loadout`/`res_fashion`，并把 `skill_leaf` 传给 `tables/selection.rs`，结合 `skill`/`weapon`/`create_role`/`avatar_class`/`res_spine` 校验选择，不加载 `skill_tree`（目录由 `game.toml` 的 `[tables] dir` 配置，相对该文件；入口 `game/src/tables.rs`）。`SkillSlotsSyncReq` 在保存前共用普通栏授权校验（错误码 3 未知栏位、4 栏位重复、5 条目无效或未授权、6 同一条目装在多个栏位）；普通栏不要求已学或持有当前武器，武器映射技能须有开放职业来源，闭源技能的全部叶别名一并拒绝。启动默认栏、读存档、转职与建房描述同样复核，battle 服建房仍用共享 `loadout::validate` 作最终边界。PvP 禁用属于施放门控，不在装配时预拒。构造 `BattlePlayerSpec` 时 `profession_id` 取角色已保存的当前职业；`hotbar` 有保存记录则下发保存的非空栏位，从未保存过则用当前职业的默认装配。历史迁移 `20261215000006_reset_character_skill_slots.sql` 清空的是旧枚举槽位，非上述 D08 等级表迁移。离线描述校验不代表数据库持久化或 C++ 服务建房验收。

### 流程

1. **决斗接受**：被邀请方 `DuelRespondReq(accept=1)` → game 生成 `battle_id`/`random_seed`，按双方选中角色构造 `BattlePlayerSpec`（挑战者槽位 0/阵营 2=`EntityCamp::Our`，目标槽位 1/阵营 8=`EntityCamp::Enemy`；双方必须分属互相敌对的阵营位，中立阵营的特效无法命中，世界引导会拒绝）。
2. **创建**：game →(RPC)→ battle `BattleCreateReq`（房间 30002、pvp=true）→ `BattleCreateResp(battle_instance_id)`。
3. **绑定**：game 请求 gateway 将双方 session 绑定到 battle 实例（service_id 1），然后让双方离开城镇。创建成功后的任一步失败时，先向创建房间的同一 battle 实例发送 `BattleCancelReq`，再解绑已绑定的 session 并撤销本地战斗记录；房间不存在视为已清理，撤销失败记日志但仍继续回滚。
4. **开始**：game 向双方下发 `DuelStartPush`（battle_id + 房间 id + 对手信息），客户端切换到联网战斗界面。
5. **准备**：客户端发 `BattleReadyReq`；全部就绪后 battle 向各就绪槽位发 `BattleStartPush`（WorldSetup/帧参数/玩家列表+外观）。
6. **帧循环**：客户端 `BattleInputPush` 预测输入 ↔ battle `BattleFramesPush` 确认帧，按帧哈希对账，不一致走 `BattleResyncReq`/`BattleSnapshotPush`。
7. **决斗结束**：battle 下发 `BattleEndPush`，并单向通知 game `BattleResultReq`；game 解绑仍在线的 battle 绑定、清理会话与玩家战斗记录，客户端回城镇重新 `EnterSceneReq`。

### 战斗服房间状态机（battle）

`BattleRoom` 由 `BattleCreateReq` 构造：按 room_id 查询房间配置以解析 `mapKey`；Duel 使用 `WorldSetup.copyId=0`，PartyDungeon 原样保留所选 copyId 并启用 AI，不由房间反查 stage/copy。按 `BattlePlayerSpec` 构造 `WorldSetup`（`class_id → character_class::defaultRoleId` 映射 roleId、槽位/阵营/等级、`isAi=false`、`profession_id → professionId`，`hotbar` 按 `hotbar_slot` 表顺序展开为 `hotbarLeafIds`，`click_run_mode` 原始 int32 经 `PlayerSlot.clickRunModeCode` 准入，仅 0/1 可转 `PlayerSetup.clickRunMode`），每个玩家先过 `mugen::loadout::validate`：栏位 id 越界/重复或装配非法时记录错误（含出错栏位）并拒绝建房，不回退默认装配。`BattleRoom::create` 是建房校验边界，在此之前还拒绝：玩家列表为空、槽位不是 `[0, 人数)` 的排列（越界或重复）、`session_id` / `player_id` 重复、阵营不是单个非中立阵营位（2/4/8/16）、Duel 时只有一方阵营有人、PartyDungeon 时有敌方玩家。`BattleRoomManager::createRoom` 和 `BattleRoom::create` 共用 `validateBattleModeAndCopy` 校验模式与副本关联。之后交给 `LockstepAuthority` 引导权威世界，引导失败（`bootstrapped()==false`）同样拒绝。`BattleRoomManager::createRoom` 另外拒绝：`battle_id` 为 0 或已存在（不复用已有房间）、房间数达 `max_battles`、会话数将超过 `max_sessions`、某会话已在其他战斗中。`BattleCreateResp.code`：0 成功；1 请求解析失败；2 `battle_id` 为 0；3 `battle_id` 已存在；4 房间数满；5 会话数满；6 会话已在其他战斗中；7 创建参数非法（含未知模式、pvp/模式冲突、副本关联错误、组队副本不在正式目录或首房不匹配）；8 来源不是 game。`BattleReadyReq` / `BattleLeaveReq` / `BattleResyncReq` / `BattleInputPush` 的 `battle_id` 与会话所在房间不符时忽略。房间状态：

| 状态 | 行为 |
|---|---|
| `WaitingReady` | 等待各槽位 `BattleReadyReq`；仅此状态接受 game 的 `BattleCancelReq`，直接移除房间与会话路由，不发送 `BattleResultReq`。Duel 全部就绪开始，20s 后有任一人就绪也照常开始，否则 Abort。PartyDungeon 跳过已移除席位，其余活动成员须全部在线且各自显式就绪；不接受新 session rejoin 或新增席位。保留 20s 就绪超时的 ABORTED 启动失败路径 |
| `Running` | 以 30 Hz 墙钟累加器推进目标帧（`target = elapsed / 33ms`，落后时每 tick 最多追赶 5 帧）；每个 tick 把新确认帧与新增服务器哈希打包成一次 `BattleFramesPush` 发给每个已同步且在线的会话（断线或尚未收到开始参数的槽位不发）；不保留已确认帧历史，重同步只发当前帧快照。组队锁胜后仍为 Running，阵亡观战者仍占活动席并接收同步；每次追帧前先核实际期限 |
| `Ended` | Duel 由权威世界 `outcome()` 或主动终结结算。PartyDungeon 启动超时中止；运行中锁前按权威失败、全员离席或回城事实收尾，中间房胜利不结束副本。锁胜后仅到期（含权威时钟故障）或末席离开才按开局原名单和顺序结算一次胜利。立即释放仍持有的会话路由和名额；已有确认帧先发，再向仍在线席位发 20016 并向 Game 上报 60002。`end_frame` 为最后确认帧，无新帧不补造；末席离开时 60002 可先于 60008。房间对象、ID 和房间名额保留 3 秒，期间按旧 ID 重连返回 `Ended`；销毁不影响新局路由 |

关键机制：

- **哈希对账**：客户端在 `BattleInputPush` 里回带 `client_hashes`，battle 每条消息最多比对 `kMaxClientHashesPerPush`(4) 条，只查 `LockstepAuthority::recordedHashAt`（已记录的间隔哈希，不为客户端请求现算世界哈希）。权威侧只保留最近 `kHashHistoryFrames`(900) 帧的哈希。不一致仅记 warn，按槽位限频（`kHashMismatchLogIntervalFrames`=300 帧一条，期间的不一致计数随下一条告警输出）；客户端自行发 `BattleResyncReq`。
- **重同步**：`BattleResyncReq`（`battle_id` 须匹配）→ `BattleSnapshotPush{frame=当前帧, world=serializeWorld, server_time_ms}`；快照即当前状态，组队锁胜后还须核对[锁胜窗口](#victory-window)。同一槽位 `kResyncCooldownFrames`(30) 帧内的重复请求忽略。
- **断线**：Duel 的 gateway `SessionOfflinePush` 标记离线并保留重连宽限，`BattleLeaveReq` 判负 Surrender。PartyDungeon 断线与主动离席通常都在下一确认帧移除英雄，锁胜后末席直接收胜；Game 保留离线 party 槽位和资料，当前副本不允许 rejoin。详见下「断线重连」。

### 断线重连

以下重连宽限、原地待机、BattleRejoin 和 resume 快照流程仅适用于 Duel。PartyDungeon 的掉线英雄从当前地图移除，party 离线资料保留；重连恢复普通在线队员身份，不抢回队长，不重返本次战斗。当前队长离线才按稳定槽位选择最早在线成员；全部离线解散。离线成员须回来或被队长踢出后才能进入下一次副本。

**为什么以前关闭 Duel 客户端会让对手直接获胜**：关闭应用时 `AppContext::destroy → ScreenManager 析构 → GameScreen::onExit → NetBattleMode::onExit` 会调用 `requestLeave()`，把「离开界面」当成投降发出 `BattleLeaveReq`，battle 立即判 `Surrender`（而不是 Duel 的断线重连宽限）。现在 `onExit` 不再发送；只有玩家明确点击 Duel 投降按钮才发。PartyDungeon 胜前退队或胜后个人返城走 Game `PartyLeaveReq`，其直接 `BattleLeaveReq` 被忽略。

**语义**

- Duel：关闭客户端 / 断线 / 切屏**都不是投降**。battle 服收到 `SessionOfflinePush` 后保留席位：战斗照常推进；`LockstepAuthority::releaseSlot` 清空该槽位待处理输入，下一帧注入 direction=Neutral、held=0、released=上次 held，之后缺失输入保持这个已松开的状态——角色原地待机而不会保持断线前的跑动。Duel 重连宽限 `reconnect_grace_seconds`（`battle.toml` 的 `[server]`，默认 60）；宽限耗尽仍未回来才判负 `Disconnect`，对手获胜。重连成功清零计时。
- PartyDungeon：异常掉线按上述离席规则处理，其余成员继续；Game 保留 offline party slot/name/class/profession，重新登录后仅恢复普通 online party 身份，不重返当前战斗。只有当前 captain 离线才按稳定槽位选择最早在线成员接任；全员离线解散。离线槽位须回来或由 captain 踢出后，party 才可发起下一副本。
- Duel 对手不收专门通知；断线者原地待机即可见。PartyDungeon 结果仍按开局冻结 roster 上报；中途离队或掉线不会重算怪物参数或从结果 roster 删除成员。

**game 服（Duel）** 的 `GameShared.domain.battle.player_battles`（`player_id → ActivePlayerBattle{battle_id, battle_instance_id, room_id, character_id, class_ids}`）独立于 session。`start_duel_battle` 成功后写入，接受 `BattleResultReq` 或 battle 实例下线时清除。客户端 session 断开或 game 自身 gateway 断连时**不清**，`active_battles` 同样保留。PartyDungeon 使用独立的 frozen run/roster 记录，不通过 `player_battles` 恢复参战席位。Duel 结果接受后删除 `battle_id` 记录去重，即使玩家没有在线 session，也会清除对应玩家战斗记录。`handle_select_character` 仅对可重返的 Duel 通过 `resolve_select_character` 强制选回参战角色并重连。PartyDungeon 再登录按普通选角/城镇流程处理，不做 BattleRejoin。

1. gateway `BindServiceReq` 把新 session 绑到该 Duel battle 实例；
2. RPC `BattleRejoinReq{battle_id, player_id, session_id}`（60003）通知 battle 改绑槽位；失败则回滚绑定。code≠0（战斗不存在 / 已结束 / 玩家不在其中）视为记录过期，丢弃后按普通选角进城镇；gateway/battle 暂不可用则本次进城镇、记录保留；
3. `bind_battle_session` 记录新 session，`SelectCharacterResp.rejoin = BattleRejoinInfo{battle_id, room_id, class_ids, seat}`（`class_ids` 取自开局时存入 `ActivePlayerBattle` 的参战者职业）。

**battle 服（Duel）**：`BattleRoomManager::rejoin` → `BattleRoom::rejoin(player_id, new_session)` 改绑槽位、清断线计时、标记 `startDelivery = StartDelivery::Resume`，并更新 session→房间路由（旧 session 之后迟到的离线通知不再影响该槽位）。此刻**不推送**：客户端还停在选角界面，没有注册监听，推送会丢。客户端进入战斗界面发 `BattleReadyReq` 后，房间在 `Running` 状态下对等待 `Resume` 的槽位补发 `BattleStartPush{resume=true}`（同一份 setup、`local_slot`、玩家列表与外观），紧接着发 `BattleSnapshotPush{frame=当前帧, world, server_time_ms}`。同一机制也让 Duel 开局超时后才入座的迟到槽位同步进当前帧。未同步的槽位不接收 `BattleFramesPush`。PartyDungeon 始终拒绝 BattleRejoin，包括 WaitingReady；不提供中途重新加入。

**客户端（Duel）**：`SelectionRuntime` 校验 Duel `rejoin` 和当前选角身份后进入 `BattleScreen`。`DuelStartPush` 按槽位顺序将 `class_ids` 转成基础默认装配，决斗重入时本方另用 `FrozenDuelSeat` 的原局职业、技能和武器，供 `BattleScreen::onPrepareLoad` 调 `gameres::addPlayerEffects` 预加载技能特效。实际装配取自战斗开始推送，不使用预热值。`NetBattleMode` 收到 `resume=true` 的开始参数后只引导帧 0 的世界并进入 `NetBattleRecovery` 的等待快照阶段：此期间不推进、不对账、不开 HUD；快照到达后 `NetBattleSync::resync(frame, snapshot, sampler)` 复位到当前帧，丢弃全部待发本地输入，以快照中本地槽位的 direction/held 调用 `InputSampler::resetBaseline`（只改上次发送基线，不改变物理按键状态）。服务端已全松开而物理键仍按住时，下一次采样会补发合法按下边沿。随后用快照的 `server_time_ms` 调 `resetClock` 直接对齐时钟（估计服务器帧立即落在快照帧附近，目标帧 = 服务器帧 + 输入领先量），继续预测/对账，绝不从帧 0 重新模拟。PartyDungeon 登录不走 `rejoin`，进入 Town 后如需再次组队须等待离线槽位返回或 captain 踢出。

### 结束原因（reason）

`BattleEndPush.reason` / `BattleResultReq.reason` 为 `int32`，取值如下（前两项与 `mugen::sim::PvpRoundEndReason` 数值对齐）：

| 值 | 枚举 | 含义 |
|---:|---|---|
| 0 | `Ko` | Duel 一方阵营被清空；PartyDungeon 锁胜留场结束 |
| 1 | `Timeout` | 决斗限时到达（按剩余生命比例判定） |
| 2 | `Surrender` | 仅 Duel：客户端 `BattleLeaveReq` 投降 |
| 3 | `Disconnect` | 仅 Duel：断线后 `reconnect_grace_seconds` 内未重连判负 |
| 4 | `Abort` | 启动失败，或 PartyDungeon 权威失败、锁前全员离席或中止回城；具体结果见 60002 `pve_result` |

## Avatar 模型

- 一个角色 = 一个 `.motion`（动作名 → 串接的 spine 动画 + `.box` 时间轴）。逻辑侧 `MotionPlayer` 与渲染侧 `Avatar` 绑定同一个 `.motion`，时长同源；快照只序列化 `.motion` 路径与播放标量。
- 事件只从逻辑侧 `.box` 收集（`MotionPlayer::step`），渲染不产生游戏事件。
- 共享 Motion 在渲染期间只读；零时长 Spine 动画的适配由渲染实例处理，不改写共享片段。缺失动作名的诊断抑制记录随 avatar 缓存实际清空/重载而清除，普通查询不重置记录。
- `Avatar`（渲染节点）= 一个身体 `SpineBody` + 若干挂件 `AvatarAccessory`（武器/翅膀/光环前后，规则见 `AvatarAccessoryRules.h`）。没有分层：Avatar 持有当前 Motion 与绝对时间，按绝对时间给身体摆 pose；挂件循环动画独立推进。
- 资源描述 `AvatarDesc`（骨架、atlas 列表、皮肤、缩放、`.motion`、挂件 ResSpine id、职业）；外观 `FashionAppearance` 经 `FashionResolver` 解析为 `AvatarDesc`。
- 加载方式 `AvatarLoadMode`：
  - `kSyncShared`：同步 + `SpineSkeletonCache` 共享数据（战斗单位、特效、固定展示），不可换装/嫁接。
  - `kAsyncExclusive`：异步 + 实例私有数据（UI 角色），就绪后浮现；`Avatar::setAppearance` 整体下发外观，身体 atlas/皮肤异步换装（最新请求优先），武器/翅膀数据嫁接到身体插槽。
- 换装原理：身体部位（发型/衣服/皮肤…）= 同一骨架换合并 atlas（attachment 按同名 region 重指）；武器/翅膀/光环 = 独立 spine 挂件，武器/翅膀的 attachment 同时嫁接到身体插槽用于动作表现。
- `AppDelegate` 在启动和重启时初始化 `MgSpineLoadPipeline`。退出或引擎重置时，主线程等正在解析的任务结束投递，再撤销 `SpineSkeletonCache` 的待交付回调。重启后可重新请求同一骨架，旧请求不会向新会话交付。
- 帧动画（纸娃娃）资源的接入方式：离线转换为 spine（每部位一个 slot，attachment 时间轴 + drawOrder；每个部位的区域名一致的 atlas），直接复用 atlas 换装；`AniData`/`MotionEntryType::kAni` 仅保留数据类型，运行时不使用。
- Spine 数据归属在创建时确定（`MgSkeletonData::isExclusive`），不从 `use_count` 推断；共享缓存 key 为骨架 + 规范化 atlas 列表 + scale，切换 View 后 `purgeUnused`：删掉仅被缓存持有的骨架，并对 atlas 页在 `TextureCache` 只剩自身引用时 `removeTextureForKey`（不调用全量 `removeUnusedTextures`）。
- 逻辑文件放 `mugen/avatar/` 根目录（禁止 include axmol/spine）；渲染文件放 `render/` 并整体 `#ifdef RUNTIME_IN_AXMOL`（battle CMake 自动排除）。
- 状态机经 `MotionStateComponent` / `AnimationSystem`（绑定 `MotionPlayer`）推进播放；渲染 `Avatar` 由 `AvatarPresenter` 跟随：每帧 `advance(renderDelta×播放速度)`，仅动作/clip 切换、首次显示、换装、显示时间与 sim `motion.timeMs` 偏差超过 1 逻辑帧时 `seek`。`MotionStateComponent` 是可序列化的播放标量，包含 `.motion` 路径、播放位置和速度。

## 资源加载器（Source/resource, 命名空间 gameres）

- `ResourceLoader` 通过 `state()` 区分准备、运行、成功、失败和取消。启动后根项封闭，派生子项拒绝循环依赖。进度只表示已处理工作量。启动批次用它预热常驻图标，`Screen` 子类在 `onPrepareLoad()` 中声明页面资源。
- `Resource`：资源描述基类，负责“加载什么”和持有加载结果；内置 `TextureResource` / `SpriteFramesResource` / `SpineResource` / `FguiPackageResource` / `AudioResource` / `MapResource`，开发者可以继承它接入自定义类型。`MapResource` 只解析 `.layer` 的 JSON（`mugen::LayerRuntimeLoader::collectResources`，不建节点）再派生出 Spine/纹理/SpriteFrames/背景音乐子资源。`SpineResource` 按 ResSpine id 构造时，id 必须 `> 0` 才会走"按 id 查表"的路径（0 是"未配置"的常见哨兵值）。
- `ResourceLoaderRegistry`：按 `ResourceType` 注册加载函数（签名 `void(std::shared_ptr<T>, const LoadTaskPtr&)`）和进度权重；`ResourceLoader::add<T>(...)` 按“类型 + key”去重，只能在 `start()` 之前调用；`LoadTask::spawn<T>(...)` 可以从一个资源内部派生子资源（受同一并发上限调度，均分计入父资源进度，不计入总权重），用于组合型资源（`FguiPackageResource` 派生图集纹理、`MapResource` 派生地图引用的各类资源）。
- 进度：`Σ(weight_i * progress_i) / Σ(weight_i)`，权重只由注册表按类型配置（默认 FGUI 包 10、Map 10、Spine 3、其余 1）；复杂类型可以调大权重避免进度卡在接近 100% 不动。有任务结束时才触发 `onProgress`；失败的任务也算结束，失败列表可以通过 `getFailedResources()` 轮询。
- 帧预算：主线程上的加载工作（启动任务、`onChildrenDone` 收尾、`runOnWorker` 的 `then`）统一排队，每帧在 `setFrameBudget`（默认 8ms）内执行，超出部分顺延到下一帧，每帧至少执行一项。
- `ResourceLoader` 析构时先取消加载，再对已调用加载函数的资源（含失败项）调用 `releaseHold()`。`Screen` 在 `onPrepareLoad()` 中用 `createResourceLoader()` 创建自有批次，或用 `borrowResourceLoader()` 借用已启动的外部批次。离场会取消尚未结束的自有批次，借用者只解除观察。
- `FGUIPackageManager::load` 按路径计数，逐项取得包，失败时逆序归还本次已取得的引用。首次注册前检查 `.fui` 文件标记、压缩标志、包头长度和声明的包名，并拒绝与现有包名、ID 或路径索引冲突的包，避免覆盖常驻包。包头检查不验证完整载荷，无法保证从任意损坏的二进制文件中恢复。
- FGUI 包始终加载描述文件。`FguiPackageResource(path, preloadTextures=true, preloadSpine=true)` 控制是否预热 ATLAS 纹理（随后 `UIPackage::getItemAsset` 接管）和 SPINE 图集页贴图；骨架只在 `fairygui::UIConfig::useSkeletonCache` 为 true 时写入 `GCache`。`preloadSpine==false` 时不预热 Spine 页贴图也不预热骨架。同一路径只有预热纹理与骨架选项也一致才会去重。`FGUIPackageManager::unload` 引用计数归零时按包内 ATLAS/SPINE 清单从 `TextureCache` / `GCache` 精确释放，不调用全量 `removeUnusedTextures` / `clearSkeletonData`。SOUND 等其他项不处理。
- `gameres::addRoleSpine(loader, roleId)`：按角色 id 预热身体 Spine。路径和缩放只来自 `mugen::AvatarPaths::resolveRoleSpine`（`battle::RoleDef::resSpineId` → `res_spine`），不再猜测城镇 `_city` 骨架，也不再给 `/hero/` 强制 0.25 缩放。
- `gameres::addRoleEffects(loader, roleId, aiDifficulty=0)`：预热怪物 AI 技能会创建的特效 Spine，收集逻辑在 `mugen::sim::view::collectRoleEffectSpineIds`（角色配置与 AI，不含职业装配技能）。职业角色走 `gameres::addPlayerEffects(loader, setup)` / `collectPlayerEffectSpineIds(const PlayerSetup&)`，按玩家实际装配收集（经 `loadoutEntries` 换算的技能 + 已学会被动条目的 buff）。再沿 `nextSkill` / 特效 cue / 命中特效 / 子特效 / 召唤角色展开；每个 `resSpineId` 以 `SpineResource(id)` 加入 loader，和运行时 `MgSkeletonAnimation::createFromCache(id)` 共用缓存 key。

### 启动与常驻资源（Source/app、AppContext、MainScene）

1. `MainScene` 创建 `app/StartupController`。每次尝试先由 `app/ResidentResources` 同步取得 `UI/Res_Backgrounds`、`UI/Res_GeneralIcons`、`UI/Common_Base`，注册字体并检验公共组件。原生启动视图可独立显示失败和退出按钮。
2. 启动批次将 `config.bin`（进程已有有效配置时借用）和 `avatar.bin` 读取到私有对象，同时预热图标。三项成功后，`app/LaunchOptions` 按候选配置区分在线、开发离线和参数错误。指定离线时房间和角色必须完整有效，错误只在启动层显示，无登录请求。在线还需先取得并验证 `UI/Screen_Login`，保留探测引用到首屏接管。
3. 校验成功才在主线程发布配置及动作归档，移交常驻资源并装配 `AppContext`。启动控制器在首屏票据提交后才允许在线连接，`MainScene` 经 `takeRunningApp()` 一次性接管同一实例。`Result::Running` 表示页面已挂接，资源和揭盖可能仍在进行。
4. 配置、动作归档或预热失败可重试。界面、参数或首屏提交失败时提供退出。失败或退出撤销首屏票据，释放本次持有的候选应用、包和批次，等待独立读取完成。退出优先于同帧完成，重试后忽略旧批次按钮。
5. `requestStop()` 立即关闭业务事件和选角外观查询。最外层持有者执行 `shutdown()`，先停网络交付，撤窗口和页面，再释放业务对象、网络和音频，最后归还常驻包及骨架缓存。引擎重置负责回收音频后端。

平台焦点由当前 `MainScene` 投递给启动候选或已运行的实例。页面和窗口构造时显式接收会话、事件或对应编辑器。城镇、选关和战斗页通过 `GameplayServices` 传递相互跳转需要的应用期依赖。子组件按功能接收参数，不能跨角色缓存选角对象。窗口消息由所属 `UIManager` 打开，页面导航只保存原始 `ScreenOrigin` 和操作所需的身份条件。普通页面与决斗使用 `SessionController` 签发的 `SelectionKey`，队伍场次另核队伍和场次身份。

### 角色数据的读取与发布

`AccountSession` 只持有账号及大厅摘要。`SessionGateway` 解码后由 `SelectionBuilder` 核对归属、职业、16 个槽位、背包实例、队伍和决斗授权。`SessionController` 在主线程安装 `SelectedSession`，一次发出 `SelectionReady`。业务按 `SelectionKey` 重读，旧窗口和旧请求不能借同名或同 ID 的新身份继续执行。服务器明确授权的决斗可覆盖冷登录的选角目标，断线恢复还需与原角色及场次一致。

`CharacterSession` 维护确认档与 `CharacterInventory`。`OutfitEditor` 持有试穿草稿和在途目标。提交后关窗不撤请求，成功才更新衣橱和已加载的大厅摘要。切号销毁恢复材料，断线仅保留已确认目标与必要的核对资料。首次技能、宠物和装备在 Game 创角事务中建立。客户端选角不补写。16 个显式空栏保持为空，历史缺行档案需另行核实。

换装提交回执丢失后只允许核对结果。核对期间禁用重复操作，核对失败可再次读取或确认返回登录。离开当前选角时，旧确认框立即失去操作权限。服务端明确拒绝且未写入时，临时场景占用允许手动重试，角色类型变化则需重新登录。组队返城先发布地图，再交付同次入场的快照与缓存增量，完成揭盖后才能进入排队的下一场。

### 事件和偏好

- `core/event/Subscription.h` 的移动式订阅随持有者析构或 `reset()` 撤销。事件派发固定本轮成员，每次执行前复核存活，嵌套派发独立取样。
- `core/preferences/AccountHintStore` 只保存已确认的登录名。设备键位读取和显式修复分开。`session/SelectionKey.h` 组合账号代次、玩家 ID、角色实例 ID 与选角代次，保存或修复移动设置前核对完整身份。改选期间暂停原角色的写入，明确保留原选角后才可继续。同一角色重新选中后，旧页面也失去写入资格。
- `core/audio/AudioManager` 区分逻辑句柄和后端播放 ID。应用每帧末尾核对无完成通知的失效播放，后台暂停与剧情暂停分别维护。

### 网络收发与连接恢复（Source/net）

- 每帧 `AppContext` 先调用 `NetClient::poll()`，再更新 `GatewayConnection`、队伍、场景和窗口。`YasioClient` 将原始分块交给各自通道的 `FrameCodec::Stream`，按网络字节序验证长度并提取完整帧。即使末尾紧跟断开事件，同批完整帧也按接收顺序派发。超时扫描在收包之后执行。
- `GatewayConnection` 独占服务表及连接验证。全量快照按对应请求键替换，增量仅影响指定服务与实例。Game 在线后开放业务请求。连接、重试等待、恢复登录和选角共用 15 秒预算，重试间隔 3 秒，使用每个实例的单调时钟。
- `RpcTraits` 显式登记请求应答配对，单向消息另列。`RpcClient::call` 同步拒绝时返回 `RpcFailure`，没有回调。已受理请求由业务持有 `RequestHandle`，按连接代次和正流水号撤销。`RequestTracker` 使同批失败在交付前仍可取消。是否可能已经发送和服务端是否提交分别判断。
- `PushRouter` 按推送类型订阅，接收者只借用解码值。业务通过 `game::Subscription` 撤销。城镇返场暂存消息保留原始接收时间，队伍监听在确认选角后按该角色身份绑定。

### 账号与角色大厅（Source/session、Source/app）

- `SessionController` 受理登录、注册和选角。一次点击只保留一次尝试，握手完成后重新核对原窗口和输入。发送后超时、回包不可信或取消且无法排除服务端已绑定时，废弃物理连接。注册成功后仍需登录。账号提示只在成功登录后更新。
- `AccountSession` 持有服务端确认的玩家、账号名、昵称、角色上限和 `CharacterRoster`。大厅按账号代次、列表版本和角色实例 ID 绑定预览，重排后仍按 ID 高亮。列表没有装备、技能、宠物或剧情副本。创角回执无法确认时先通知观察者，再按原账号补读一次列表。关窗不取消已受理的创角。
- 每次成功登录都签发新的 `AccountEpoch`。断线撤销旧身份，`RecoveryContext` 仅保留重验所需的登录资料和最后确认的角色。退出、被顶替、维护和停机销毁恢复资料。网关连接就绪时先监听 1400，再发送登录请求。当前选角返回 401 并明确要求重新同步，或当前列表、创角返回会话失效，都会清除恢复资格。旧回包、其他队员的状态码不能让新账号退出。`SessionNavigation` 持有提示和导航票据。大厅资源加载失败只重试切页。

### Screen 加载与导航（Source/screen）

- `Screen` 是应用的逻辑场景。引擎的 `MainScene` 持有应用。`ScreenManager` 先取包并预检候选根和加载层，提交前复核来源与守卫。失败时保留旧页。`Switch` 清栈，`Push` 隐藏原页及所属窗口，`Pop` 还原下层。每次换顶都更新 `ScreenGeneration`，同一页面复顶也不会重新接受旧操作。
- 普通导航用发起时的 `ScreenOrigin` 调用 `switchFrom`、`pushFrom` 或 `popFrom`。`ScreenId` 在页面存续期间稳定，窗口按它归组。`onPrepareLoad()` 在预检通过并提交后才绑定业务。自有加载批次随离场取消，借用批次只解除观察。
- 资源失败默认阻止进入。只有能保证降级展示的具体页面才可覆盖 `onResourceLoadFailed` 继续。失败时按栈状态退回或提示退出。只有执行过 `onEnter()` 才调用 `onExit()`。
- 加载进度收尾后，页面在遮盖下挂载已预检的正式内容并调用 `onEnter()`。后续正常执行 `onUpdate()` 和控件更新后，栈顶页仍未离场且 `isReadyToReveal()` 为真才调用 `onLoadingRevealed()`，再次确认未离场后撤盖。`Switch` 后也要等新页正常更新且未离场才调度 `SpineSkeletonCache::purgeUnused()`。
- `AppContext` 先更新 `PartyNavigation`，再更新 `ScreenManager`。导航请求返回 `NavigationTicket`，在 `Pending` 且尚未开始提交时可取消。普通页面请求校验栈顶代次和会话身份，同轮同动作同目标的重复请求共用首份参数和票据，冲突请求被拒绝。`Loading` 期间普通导航只允许退栈。
- `ScreenManager::update` 在页面、控件和揭盖回调结束后的尾部安全点统一提交。按 `SessionReset > Return > Entry > Page` 排序，同级保持登记顺序，权威请求各自校验有效性。每轮最多执行一次栈操作，结果为 `Committed` 或 `Rejected`，其余待处理票据转为 `Expired`。提交期间新增的请求留到下一轮。
- `UIManager::requestBack()` 优先处理最上层正在显示的控件，只有 `Visible` 且所属页未离场时才调用 `onBack()`。开合动画和连接遮罩都阻止返回穿透。无控件遮挡时才交给可见栈顶页，加载遮盖期间须同时满足 `canPop()` 和 `allowsLoadingBack()` 才能退栈，否则由未遮盖的 `Active` 页处理 `onBack()`。
- `ui/core/UIWindow` 通过 `UIManager::openFor` 指定页面或全局流程归属。`WindowStack` 计算显示与交互顺序，`ComponentBinding` 在挂载前验证关键导出、子控件和控制器。`app/FeatureEntry` 路由功能入口，`SettingsPanel` 继续使用原有 `ClickRunModePanel` 导出名。
- `ui/input/InputFocus` 由应用持有，页面以 `InputLease` 接收输入。旧租约无法释放新页面按键。平台失焦、转后台和会话失效会释放按住状态。
- 离线副本 `LocalBattleMode`、联机决斗与组队副本 `NetBattleMode`、`TownScreen` 都跑在 `mugen::sim` 上。

### 城镇、队伍和战斗入口

- `Source/town/TownEntry` 记录普通入城尝试和错误，城镇被选关页盖住时保留失败。`TownInbox` 负责订阅和排队，`TownSync` 负责快照、远端运动和外观。位置校正单独校验本人已上报的序号。
- `Source/party/PartySession` 复用选角身份。`PartyStore` 管理当前队伍与版本，`PartyActions` 管理邀请和申请，`PartyDungeonLedger` 按场次核对参与和返城。`Source/ui/dungeon/DungeonStart` 对绘制与点击使用同一判定，队伍变化会让旧触点失效。
- `Source/battle/BattleLaunch` 在单人入口冻结已确认的装配、跟随和外观，联网入口接收已授权的场次。页面预检拒绝时，服务器已接受的场次仍保留占用。决斗重入授权在排入导航时一次性消费，原局持有的对手资料须与实际开局匹配。`BattleScreen` 在切页后向对应模式移交一次租约。开发离线使用显式角色，不依赖在线会话。
- `Source/battle/BattleExit` 区分加载期间的离场意图、投降、组队等待返城和本地退出。组队只能由匹配的 1424 返城。单人副本仅在返城时取整来源坐标，正式锁胜走[胜后留场](#pve-victory)，其他允许重开的结算在重开被拒后可再次选择。离线结束回到 `OfflineEntry`。
- `NetBattleStart` 复核冻结的席位，`NetBattleRecovery` 控制等待快照和追帧，`BattleEndingFlow` 等待实际终局画面。`BattleHudPanel` 将操作区和队友显示分别交给 `BattleControls`、`PartyHud`。

### 角色编辑与保存

`Source/session/SessionController` 管理一次登录中的选角和恢复。每次选角发布新的 `SelectionKey`，包含登录代次、玩家、角色和选角代次。角色列表保存摘要，当前角色的 `CharacterSession` 持有详情和唯一的实例背包。窗口读取确认值并向所属业务提交命令，关窗只结束观察。

| 目录 | 职责 |
|---|---|
| `Source/character/inventory`、`outfit` | 管理物品实例、试穿草稿和确认衣橱。外观渲染共用 `ui/progress/SessionFashionAppearance` |
| `Source/character/loadout` | `LoadoutEditor` 串行处理技能、转职和武器，原子确认整组数据 |
| `Source/character/pet` | `PetEditor` 按字段合并后续目标。只在跟随确认值变化时刷新城镇 |
| `Source/character/story` | `StoryProgress` 按剧情 ID 处理提交和读回。播放与恢复由战斗页控制 |
| `Source/battle` | `BattleAdmission` 分配独占的 `BattleLease`。`DuelRecovery` 依据选角授权和原局证据核对重入 |

提交后校验身份、操作序号和响应内容，再通过 `CharacterSession::applyConfirmed` 发布。可能已写入时只回查待核对的域。一个域的旧读回不能覆盖其他域的新确认值。重新登录后按服务端实际内容核对，过期窗口无法继续写入。

## 编码规范

- 注释可中文；运行日志、错误文本等面向运维的输出用英文。
- C++ `class` 非公开数据成员用 `m_` 前缀；`struct` 字段用裸 `camelCase`，不加 `m_`。可反射的组件与配置结构体使用 `MG_REFLECT(...)`；继承 axmol `Object` 的类按「typedef Super → 公开方法 → 私有方法 → 私有成员 → 公开成员」排列。
- UI 代码用 `gameui` 命名空间（避开 `ax::ui`）；战斗代码用 `mugen` 相关命名空间与既有宏。
- Rust 按 `snake_case` / `CamelCase` 惯例。
- 不要对必有指针做空判断（`ECSManager::tryGet<T>()` 返回值可为空，`ensureXxx` 之后不必再判空）。

## 构建入口

外部 Axmol 引擎需要包含独立提交 `f207fb6f5dd0415fd27f9e3cda194cdb00bb8551` 的 FairyGUI 骨骼锚点释放修复。主仓的子模块指针不包含引擎版本，换机时须另行同步引擎并重编 FairyGUI。客户端内的 Spine 3.4 时间轴修复随 Client 一起取得。见[资源释放复测](Reference/客户端架构重构/15-实施结果与验收记录.md#resource-fixes)。

英雄基础属性在 `Config/table/attribute.lua` 直接维护各分段 1..150 级的精确值，修改后重新打包。旧版按分段起始值加百级系数线性插值并向下取整的结果已入表，不再重跑展开。运行期只按 `(profileId, level)` 联合键（`KeyByProfileAndLevel`）查询，不从行 `id` 解码曲线或等级。转换器校验每个英雄分段的全部等级行；游戏服拒绝超范围等级，战斗服继续独立校验属性行。没有房间等级档位的矿类零级角色，直接读取分段起始行并乘角色属性倍率，不执行正等级的怪物插值。历史来源与边界说明见 `Reference/P4-attribute-levels.md`。

| 目标 | 入口 |
|------|------|
| 客户端 | `AxmolFighter-Client/CMakeLists.txt` |
| battle | `AxmolFighter-Server/battle/CMakeLists.txt` |
| 配置转换 | `AxmolFighter-Tools/config_converter/run_config_converter.ps1` |
| 协议生成 | `AxmolFighter-Tools/protoc/run_proto_gen.ps1` |
| 编辑器 | 在 `Source/app/` 下，`BuiltinDocumentFeatures.cpp` 注册文件类型和文档编辑器，`BuiltinPanels.cpp` 维护面板菜单和默认停靠顺序，`BuiltinModules.cpp` 维护模块装配顺序。见[架构与目录](AxmolFighter-Editor/docs/Architecture.md)、[功能扩展](AxmolFighter-Editor/docs/FeatureGuide.md)和[回归验证](AxmolFighter-Editor/docs/Verification.md) |

## 维护要求

修改目录结构、协议常量、帧格式、service_id、配置流水线或 mugen 架构时，同步更新本文件对应章节。

### M24 仿真公共边界
`sim/view/` 仅保留 const 世界事实查询；调试施法写入口位于 `sim/debug/DebugCommands`（`sim::debug`），城镇立即生成/销毁/位置写入口位于 `sim/town/TownCommands`（`sim::town`）。资源依赖闭包位于 `sim/present/ResourcePlanQuery`（`sim::present`）；角色/玩家查询返回 Spine 资源 id，战斗查询返回 EffectDef 配置 id，均升序去重。P-7 只精确放行这三个公共头，不开放 domain 内部组件。无转发兼容入口，不改变快照、哈希或协议布局。
