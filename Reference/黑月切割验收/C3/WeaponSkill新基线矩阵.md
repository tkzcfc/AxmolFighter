# C3 WeaponSkill 新基线输入/场景矩阵（只读整理）

**性质：只读盘点，不运行测试、pack、verify、客户端或游戏，不修改源码、测试、golden、版本或生成物，不扫描 `heiyue/src`。** 本文不是新基线，不是验收通过记录，也不建立 Gate 1 结论。用于回答两件事：旧 37 场景/74 PASS 与新 `WeaponSkill` 输入的边界在哪里；含 `WeaponSkill` 的新基线还需要哪些最小输入/场景和证据。

依据文档：[迁移与拆除方案](迁移与拆除方案.md)、[阶段计划完成总结](../阶段计划完成总结.md)、[最终白话总结](最终白话总结.md)、[61 主动白话方案](61主动白话方案.md)、[待裁定](待裁定.md)、[历史场景对照.tsv](历史场景对照.tsv)。

## 1. 当前读取口径与指纹

### 1.1 文档时点（2026-12-24 只读核对，非冻结输入）

| 项 | 当前值 | 说明 |
|---|---|---|
| 根仓库 HEAD | `5020f0ff846f255a4642452735472f45a3b180de` | 工作区脏；本目录及 C3 文档为未跟踪资料，另有 `README.md`、`scripts/run_server_pg_tests.py` 等修改 |
| Client | `d490c46` | 工作区脏，`TestsHeadless` 有新增/修改/删除，C3 实现大量未提交 |
| Server | `55cb191` | 工作区脏 |
| Config | `6bb9717` | 工作区脏，含 `table/weapon.lua`、`table/skill_cue.lua` 及若干表修改 |
| Tools | `d4d81b8` | 工作区脏 |
| Editor | `a70bc10b` | 工作区未见修改 |
| UI | `b7da549` | 工作区脏 |
| `config.bin` | 21,622,522 bytes；SHA256 `e7e3439bfd391f6e93f0efd03da803d475b8fc930f1b38b2558b9717e77daf76` | README 记录当前 schemaHash `5751911566684968788` |
| `avatar.bin` | 15,696,394 bytes；SHA256 `fb197d46a3007556c0eda184f45edb402219308695fbe7569c7a8641b084bfeb` | 未换 avatar |
| 契约版本 | `setup=4 / snapshot=31 / replay=27` | `Source/mugen/sim/net/NetCodec.h:10`、`World` 快照常量、`Source/mugen/sim/replay/Replay.h:10`；是中间契约，文档说明尚待合流冻结 |
| CLI 版本文案 | `mugen_sim_cli 1.0 (snapshot v24)` | `TestsHeadless/sim_cli/main.cpp:33`；字面量已过期，不能作为指纹，必须记录二进制 SHA256 |

归档中已有结果是**历史/既有证据**，本次未复跑：`compare-scenario --all` 74 PASS；37 场景各 min/max 两轮逐字节一致且与历史一致（`历史场景对照.tsv` 共 74 条数据行）。这些只覆盖旧输入，不能当作含 `WeaponSkill` 的新基线。

### 1.2 新基线统一的输入/配置指纹要求

任何新基线候选摘要、回放或测试证据都必须先冻结并记录下列内容；任何一项变化都使受影响结果失效，不能拼接不同输入的通过结果：

- **源与构建**：根仓及各子仓完整 HEAD（不用短号）；工作区是否干净；不干净时记录 diff/未跟踪文件快照或归档包 SHA256；构建类型、OS/架构、编译器版本。
- **配置输入**：`config.bin` SHA256、字节数、schemaHash；`avatar.bin` SHA256、字节数；Config/Tools 源状态与转换器/降级链状态；涉及生成物时记录 `lower_report.txt` 与 pack/verify 证据路径及自身摘要。
- **工具**：`mugen_sim_cli`、`mugen_sim_tests`（或专项可执行文件）SHA256；命令、工作目录、退出码；脚本/回放/快照原始字节；证据目录绝对路径及索引 SHA256。证据目录遵循仓库约定放在 `/Volumes/Alice/OpencodeTmp/` 下独立子目录。
- **场景输入**：`scenarios.txt` 原始行（名称、脚本相对路径、room、occupation/role、level、seed、frames、copy、professionId），脚本原始字节 SHA256；新场景还必须额外冻结 `currentWeaponId`、`professionId`、十六个 `hotbarLeafIds` 槽位（含 0 空槽）、玩家槽位/阵营/人数、`pvp`/mode、AI 关闭状态、暴击 min/max、`frame buff` 注入行；本项目当前 CLI 还无法表达其中多项，见 §2。
- **回放/恢复**：`setup4 / snapshot31 / replay27` 各自版本、`configSchemaHash`、setup/快照/回放原始字节及 SHA256、逐帧与最终 `finalWorldHash`、输入帧流原始字节；旧版本拒绝的负例也需保留失败前后的目标不变性证据。
- **判定**：逐字节比较，不做归一化；可见差异必须逐条归因（来源、复现输入、首差帧、解释）并经用户审阅批准，不能直接覆盖 golden。

## 2. 旧 37 场景/74 PASS 与 `WeaponSkill` 新输入的边界

### 2.1 旧场景事实

- `AxmolFighter-Client/TestsHeadless/data/golden_summaries/scenarios.txt` 有 **37** 个清单条目；对应 `*.summary` 共 **74** 个（min/max 各一）。
- `data/scenarios/` 有 **39** 个 `.script`，其中 `arena_room_class1.script`、`class3_fighter.script` 不在 37 条清单内，不是旧 74 金样的一部分。
- 对 `data/scenarios/` 搜索 `WeaponSkill`/`Artifact` 均为 0 命中：旧脚本不含 `WeaponSkill`，也不含旧 `Artifact1/2`。
- `历史场景对照.tsv` 74 条记录均为 `first=repeat=historical`；`known_deviations.txt` 是旧对照的已知例外说明，不是新输入许可。

### 2.2 当前 CLI 的 `WeaponSkill` 能力与硬边界

- 解析器已识别键名 `WeaponSkill`：`TestsHeadless/sim_cli/main.cpp:332-352`（`parseKeyName`）把它映射为 `InputKey::WeaponSkill`；脚本加载器 `main.cpp:373-491` 支持 `frame slot dir|press|release|tap ...`、`frame cmd revive|return`、`frame buff ...`，**没有** `lateSteps`、`currentWeaponId`、普通栏覆盖、PvP 开关或变身命令语法。
- `combatWorld`（`main.cpp:99-126`）只通过 `loadout::defaultSetup(roleId[, professionId])` 构造单个 slot 0 玩家，`useScenarioHooks=false`；`setup.pvp` 未设置；`ManifestEntry`（`main.cpp:36-50`）与 `loadManifest`（`main.cpp:494-535`）也没有武器/普通栏/PvP/多玩家字段。`PlayerSetup.currentWeaponId` 默认 `WeaponId::None`（`Source/mugen/sim/WorldSetup.h:42-45`）。
- 因而**当前 CLI 无法构造真实持有武器主动的玩家**：即使新脚本写了 `WeaponSkill`，`currentWeaponId` 仍为 0，没有 `weaponEntryKey()` 绑定，按键只会走无绑定拒绝/诊断，不能代表武器主动的施放、冷却或输入契约。当前 `sim_cli` 也不支持 `pvp=true` 场景。`--version` 字面量仍写 `snapshot v24`（`main.cpp:33`），与代码版本不一致。

### 2.3 边界规则（禁止混淆）

1. **旧 37 场景/74 PASS 只能证明旧输入无回归，不能作为 C3 新基线。** 新基线必须来自含 `WeaponSkill` 且使用明确武器/普通栏装配的新输入。
2. **旧 golden 冻结**：不得改写旧 37 条清单、旧 37 个脚本、旧 74 个 `.summary`、`known_deviations.txt` 或 `历史场景对照.tsv`。若新代码使旧场景输出变化，先按差异流程解释/审批，不得用“复跑结果”覆盖。
3. **新场景必须独立建账**：新脚本、新清单（可另建清单文件并用 `--manifest` 指向）、新候选摘要目录与旧 74 分开归档；旧 `--all` 的 74 口径保持可复现。未获用户批准不得把新基线提升为旧 golden 的替换物。
4. **先补输入能力再谈场景新基线**：CLI 需要能显式表达 `currentWeaponId`、`hotbarLeafIds`（同技别名）、`pvp`/玩家配置等新 setup 字段，并由唯一 owner 串行修改；在此之前只能以 Headless 受控测试作为现有证据，不能宣称“场景级 C3 新基线已建立”。
5. **输入变化即失效**：旧 74、`历史场景对照.tsv` 对应的是旧工作树/旧 `config.bin` 结果；当前子仓和配置工作区已脏，不能把旧通过直接搬家到新输入。
6. **未测风险不因矩阵存在而关闭**：`K33000`/143028 主动释放、寿尽、死亡、转场、职业 2/4、负载仍按用户决定暂缓；缺失证据不得写成通过。

## 3. 新基线矩阵（逐域）

以下“当前证据”只列出仓库现有测试/代码/文档可定位的事实，不等于本次运行结果；行号为源码/测试中的定位。每项的“禁止覆盖旧 golden 边界”均受 §2.3 全局边界约束。

### 3.1 合法按下 / 释放 / 预约 / 按住

- **当前证据**
  - 实包定义：`TestsHeadless/sim_tests/PackedWeaponActiveTest.cpp:279-372` 断言 61 个新叶均为树外 Active/Press、`basicAction=None`、`castWhileHit=false`、`releaseSequences` 空、`pressTimeMs=0`、`charges=-1`、`next=-1`、单空序列列；`PackedWeaponActiveTest.cpp:184-278` 核 244 键/183 开放、普通栏可用性（`K10050` 仅闭源，普通栏 Validate 拒绝）。
  - 实包按下/预约：`PackedWeaponLifecycleTest.cpp:84-113` 用 tap 施放 K10030，`releaseCount` 1→0、`pendingCues` 两项 `150ms`、`castSerial` 递增；`:106-113` 自然结束后的连续普攻只形成 `nextSkill`，`:152-160` 证明排队攻击单独不会取消两项延迟；`PackedWeaponHitTest.cpp:182-259` K30060 自然结束保留两项延迟。
  - 输入语义：`InputTest.cpp:648-687` WeaponSkill 迟到边沿先于主体回放、按住只在按住时逐帧产生 `Held`、释放边沿；`:689-705` 同帧 `Hotbar16|Jump|Skill|WeaponSkill` 的请求顺序；`:707-739` 暂停中最后一次按下（WeaponSkill）覆盖并保留早松；`SkillCueExecutionTest.cpp:815-857` 合成武器槽在 hitstop 后只消费一次。
  - 输入系统实现：`Source/mugen/sim/input/InputSystem.cpp:76-82` 请求顺序把 WeaponSkill 排最后，`:146-163` 非 Skill 键按住按帧产生 `Held`；`Source/mugen/sim/intent/PlayerIntentSystem.cpp:53-105` 暂停缓冲与恢复交付。
- **未测缺口**
  - 缺真实实包绑定下的长按跨冷却重试、长按中释放停止、以及暂停/失控期间“预约”后恢复的实包断言；现有 `InputTest` 的 WeaponSkill 用例使用默认 `currentWeaponId=None`（`InputTest.cpp:157-178` 的 `makeWorld`），只验证输入管线，不验证真实武器绑定。
  - 缺真实实包下“当前招未结束时按 WeaponSkill 预约下一招”及自然结束/强断后的接续；`PackedWeaponLifecycle` 只验证武器自然结束后排队普攻，不是反方向。
  - 61 技都按 Press 无松手段，但释放边沿对当前武器招/排队武器的真实运行行为未在实包专项覆盖；`K33000` 主动释放按用户决定暂缓，不能计为已测。
  - CLI 当前无法输入上述带武器 setup 的脚本。
- **输入/配置指纹要求**
  - 需冻结：§1.2 全部项；新增 setup 的 `currentWeaponId`、`professionId`、`hotbarLeafIds` 精确槽号、角色/职业/等级/槽位/阵营、房间/seed/帧数、脚本逐帧动作字节；配置 SHA/schemaHash；`input_rule.attackRepeatFrames/commandStepFrames`。
- **最小后续动作**
  - 由共享 sim owner 新增独立实包 Headless 用例/夹具（不改旧测试语义）：表达真实非召唤武器（例如 K30060 或 K10030 的既有实包样本）的 `tap`、`press→hold 跨冷却→release`、以及“其他招进行中按 WeaponSkill 预约”；断言 `CastEvent` 次数、`castSerial`、`pendingCues`、`releaseCount`、`nextSkill`、冷却与输入边沿。
  - 由同一 owner 为 `sim_cli` 增加显式 setup 输入字段并证明旧 74 仍逐字节一致后，再建独立新场景清单/脚本；新摘要只进候选目录，不覆盖旧 golden。
- **禁止覆盖旧 golden 边界**：不修改旧 37 脚本/清单/74 摘要；新场景用独立名称和清单；旧 `known_deviations.txt` 不改。
- **owner**：共享 sim（`Source/mugen/sim/{input,intent,skill}`、`TestsHeadless/{sim_tests,sim_cli}`）；设备按键/触按实机项另由 Client 状态与输入、designer/UI 各自负责，不共写共享 sim 文件。

### 3.2 同技普通栏双入口

- **当前证据**
  - 实包映射与装配：`PackedWeaponActiveTest.cpp:184-278` 验证所有开放组合和 `hotbarLeafIds.front()=leaf` 的 Validation（PvE/PvP 均为 Ok），并验证普通栏可跨职业/不依赖持有；`PackedWeaponActiveTest.cpp:484-493` 对 K10030/K10040 走实包 manual commit 与 alias 两路，断言共享 runtime、alias 入口也报 `Cooldown`。
  - 实包双入口：`PackedWeaponReplayTest.cpp:172-191` 对 141007/90052 断言 weapon 与 Hotbar1 绑定不同、`runtimeIndex` 相同、`runtimes` 中 configId 30060 仅 1 个、两项 cue 均 `180ms`；`:227-378` 两个 subcase 分别由 WeaponSkill 和 Hotbar1 入口驱动，别名在冷却期间（F4/F12）点击不绕过同一 CD。
  - 实包生命周期/HUD：`PackedWeaponLifecycleTest.cpp:59-65` 143001 的 weapon/hotbar 同 runtime；`:162-193` 换房；`WeaponHudViewTest.cpp:15-100` 实包 141007 双入口共享冷却投影（`readSlotCooldown` 与 `readWeaponSkill` 同值）；`SkillOpeningCooldownTest.cpp:115-133` 零开场保留两入口与次数。
  - 合成边界：`SkillEntryKeyTest.cpp:116-220` 验证 shared charges/costs/continuation、stale prepared commit 拒绝、双入口只起一份 CD、跨入口预约和序列化 alias 约束；`LocalAutoFightControllerTest.cpp:182-322` 合成/实配验证自动候选按共享 runtime 去重、hotbar 平手优先、weapon continuation 优先、排队抑制第二次输入。
- **未测缺口**
  - 实包双入口只覆盖 K30060/K10030/K10040 等少数样本；未逐技覆盖 60 开放技的双入口 CD、次数、费用、cue 顺序与 AI 尝试。
  - 实包新技能每技只有唯一新叶，无法在真实 61 技内自然构造“同一 SkillDef 两个不同叶别名”；该边界目前由合成 `WeaponTestArchive` 证明，不能当实包覆盖。
  - 未测普通栏 UI 编辑/恢复/同技同步显示、跨转职保留、PvP 普通栏装配界面；`SkillLocalLogic` 目前只到逻辑/配置层。
  - 未测 CLI 场景中的普通栏 alias 输入（当前 CLI 无 `hotbarLeafIds` 覆盖字段）。
- **输入/配置指纹要求**
  - 冻结 §1.2；明确区分 `default hotbar` 与 `hotbarLeafIds[slot]=weaponLeafId` 的精确槽布局；记录 `currentWeaponId`、`professionId`、角色与职业；记录双入口在两个方向各按一次的脚本；配置 schemaHash 与实包 SHA。
- **最小后续动作**
  - 共享 sim owner 增加实包双入口矩阵样本（至少覆盖延迟 0/100/150/200 与双能力样本），断言“同一 runtime、同一次扣次/扣费、两入口同 CD、冷却中两入口均拒绝、自然结束/续段只处理一次”；补一个多实体同武器各自独立 runtime 的负/正对照。
  - 客户端逻辑/UI owner 补普通栏编辑与 HUD/普通槽共享 CD 显示测试；CLI 支持普通栏覆盖后，新增独立双入口场景脚本与候选摘要。
- **禁止覆盖旧 golden 边界**：不得把旧场景的普通栏脚本改成武器别名；新双入口场景独立建档，不碰旧 74。
- **owner**：共享 sim（LoadoutBook/CastQuery/SkillRules/相关测试与 CLI）；普通栏/HUD 交互与显示由 Client 状态与输入 / designer UI 负责；不共写同一共享 sim 测试或生成物。

### 3.3 CD / 充能

- **当前证据**
  - 实包定义与单次：`PackedWeaponActiveTest.cpp:279-372` 所有 61 技 `cdMs=20000`、`pvpInitialCdMs=30000`、`pvpCdMs=60000`、`charges=-1`、`next=-1`；`SkillDef` 的 `charges=-1` 在 `LoadoutBook.cpp:21-29` 使 `releaseMax=max(1,charges)=1`，即实包单次。
  - 实包施后 CD：`PackedWeaponLifecycleTest.cpp:37-49` PvP 出生 `30000`，`:84-105` 施放后 `60000`/`20000` 且 `releaseCount=0`；`:162-193` 换房保留剩余 CD、`:195-225` 死亡保留 CD、复活重置；`:226-...` PvP 变身不重开开场 CD。
  - 实包别名与倍率：`PackedWeaponReplayTest.cpp:280-330` 每帧 CD 递减、别名冷却期拒绝；`PackedWeaponEffectsTest.cpp:383-407` K10140 本次 CD 先按当前 `CdScale` 固定为 20000ms，之后 −4% 只影响后续起点、双入口同实例不重复应用；`:408-435` K10170/K10180/K10230 +3% 保持 Bound 未绑定，不补绑定/不启用。
  - 合成/实配：`SkillOpeningCooldownTest.cpp:72-113` 多充能+正开场冷却被归档加载原子拒绝；`:115-133` 零开场保留配置次数与两入口；`:135-192` PvP 共享开场计时并恢复精确余量；`:193-225` 变身不重开开场、PvE/零/后进房不启动开场计时；`CooldownRechargeTest.cpp:38-80` 多充能共享 runtime 只有一份冷却、恢复至最后次数停止；`SkillEntryKeyTest.cpp:167-177` 双入口共享同一 CD。
- **未测缺口**
  - 实包 61 技全是单次，**没有真实多充能武器技能数据**；充能/恢复边界只有合成归档证明。若未来配置出现多充能，需重新验证与真实数据一致。
  - 未测实包武器零基础费用起手仍发标准 `UseTp`/`UseEp` 事件及现有 Buff 固定 EP 加项；相关标准零费测试是通用 Buff 用例，不是实包武器专用断言。
  - 未测 PvP 实包完整 30s 开场/60s 施后 CD 精确边界场景（生命周期只到停表/重按的部分帧），也未测所有 61 技的 CD 与双入口组合。
  - 未测真实 PvP 场景下 CLI / 联机的 CD 同步与显示（HUD 只读投影有单测）。
- **输入/配置指纹要求**
  - 冻结 §1.2；记录模式 `pvp`、出生帧/`born.stage`、`pvpInitialCdMs/pvpCdMs/cdMs/charges` 实包值和 schemaHash；多充能合成用例必须记录测试夹具归档字节与测试源状态，不能冒充实包数据；资源场景记录初始 MP/EP、Buff 注入行与 `UseTp/UseEp` 证据。
- **最小后续动作**
  - 共享 sim owner 补实包代表性武器（单次单 CD、双入口、PvP 开场）的精确边界测试，含零费用消耗事件；保留合成多充能测试作为规则测试并与实包数据分账；如 CLI 增加 `pvp`/武器 setup，新增独立 PvP 场景候选并做独立复跑。
- **禁止覆盖旧 golden 边界**：不改旧 74 摘要；冷却/开场差异若改变旧场景输出，按行为差异单独解释，不能用新值直接覆盖旧 golden。
- **owner**：共享 sim（Cooldown/BuffOps/SkillRules/LoadoutBook 与测试）；HUD 冷却/充能显示归 designer UI；联机同步归 Battle owner，文件不共写。

### 3.4 强断 / 自然结束

- **当前证据**
  - 通用共享生命周期（合成）：`SkillCueExecutionTest.cpp:575-586` 空序列已自然结束后强断仍保留未发 cue；`:721-752` 用 `castSerial` 区分同绑定两次施法跨恢复；`:858-888` 强断丢排队招但保留已完成源；`:889-943` 同步强断阻止后续相位和未进入片段；`:944-972` 到期强断取消同帧后缀和未来项；`:973-1004` 旧招强断不误断新招及新队列。
  - 实包自然结束：`PackedWeaponHitTest.cpp:182-259` K30060 F12 自然 `castend` 后仍保留两项延迟，跨受击控制与真实 hitstop 后于 F20 派发，后续不再多派；`PackedWeaponLifecycleTest.cpp:152-160` 排队普攻不取消延迟根；`:162-193` 换房清队列与延迟；`:195-225` 致死清队列与未发项且保留已结算 CD。
  - 实包部分能力顺序：`PackedWeaponEffectsTest.cpp:305-321` K30120 固定 −0.05 HP 先于后续 Kids 尝试；`:349-382` K30110/K30140 保留可走前段、缺参/异常不擅补；`:281-303` K10220 不把 Weapon 误作可听普通入口。
- **未测缺口**
  - 没有实包 WeaponSkill 对 `forceInterrupt`/技能取消的真实用例；强断/同帧后缀/旧招不误断新招只在合成 `SkillCueExecutionTest` 覆盖，且其中 WeaponSkill 仅作为输入/槽位名出现。
  - 实包只覆盖 K10030/K30060 等的延迟/自然结束，未覆盖全部 47 双能力技与 14 单能力技；K33000 主动释放、寿尽/死亡/转场按用户决定暂缓。
  - 未测实包武器在真正起手同步回调中强断、或队列中有另一武器/普通招时的交互；未验证强断后别名入口与 CD 不退的实包组合。
- **输入/配置指纹要求**
  - 冻结 §1.2；记录实包武器/技能 ID、双入口槽位、施放与强断帧、`castSerial`、`pendingCues` 序列化/快照字节、`CastEvent`/`CueEvent` 事实；合成强断用例记录夹具源与“合成”标签，不能算实包。
- **最小后续动作**
  - 共享 sim owner 用实包武器增加自然结束/强断对照用例：自然结束保留延迟、强断清当前未发项与队列但不退 CD、旧招强断不误断新招；至少覆盖一个双能力延迟样本与一个空序列样本。K33000 仍保持停测标记，不新开 tap。
- **禁止覆盖旧 golden 边界**：强断/自然结束时序差异不得通过改旧摘要吸收；如需新场景，走独立脚本/候选 summary，保留旧 74 字节。
- **owner**：共享 sim（`SkillRules/TimelineRules/TimelineSystem` 及测试）；实际服务端强断/房间边界由 Battle owner 另验，不共写共享 sim 文件。

### 3.5 暂停 / hitstop

- **当前证据**
  - 输入缓冲：`InputTest.cpp:447-500` 暂停（hitstop/room pause）只保留最后技能请求并快照；`:502-526` hitstop 保留最近按下序号并只消费一次；`:528-583` Held 不覆盖较新 Pressed；`:585-621` 解冻失控先转发缓冲释放再丢按下；`:707-739` WeaponSkill 赢得暂停最后一次按下并在解冻转发早松。
  - 延迟动作时间：`SkillCueExecutionTest.cpp:775-814` 合成延迟 cue 跨 freeze/static pause/快照恢复仍按剩余时间到期，不补发；`PackedWeaponHitTest.cpp:182-259` 实包 K30060 第二击命中后 F17/F18 两帧 `PauseComponent.paused`，F20 才派发两项延迟。
  - 通用支撑：`HitStopAndCastEndTest.cpp`、`FreezeClockBoundaryTest.cpp`、`HitstopTimingTest.cpp` 覆盖通用顿帧/暂停/恢复时钟，但未使用 WeaponSkill。
- **未测缺口**
  - 实包武器在房间暂停、`PauseComponent.staticMs`、长冻结下按 WeaponSkill / 预约 WeaponSkill 的行为未专项验证；现有实包 K30060 只测受击 hitstop 的两帧。
  - 缺实包“暂停中按 WeaponSkill 后恢复 + 快照恢复剩余延迟”的完整链路；`InputTest` 的 WeaponSkill 暂停用例无真实武器绑定。
  - 未测暂停期间旧延迟/新招 `castSerial`、双入口排队、Buff 自己的时钟不被动作暂停改写的实包对照；未测客户端暂停/顿帧表现与 HUD 冻结。
- **输入/配置指纹要求**
  - 冻结 §1.2；记录暂停源（room pause / `PauseComponent.freezeMs` / `staticMs` / 受击 hitstop）、暂停起止帧、完整 `FrameInput`（含释放/预约）、快照字节与 hash、cue 剩余时间；实包夹具记录武器/技能/房间/seed。
- **最小后续动作**
  - 共享 sim owner 增加实包受控暂停用例（房间暂停与 freeze/static 至少各一），对 WeaponSkill 施放、延迟项、预约输入做恢复前后逐帧比对；再评估是否可由 CLI 现有输入/敌人攻击自然覆盖，否则保留 Headless 受控证据并明确标注不是场景摘要。
- **禁止覆盖旧 golden 边界**：不得把暂停/顿帧新帧序写入旧脚本或旧摘要；新场景独立命名，旧 74 只作回归。
- **owner**：共享 sim（输入/意图/时间轴/暂停系统与 Headless 测试）；真实客户端暂停/表现由 Client 状态与输入 / designer UI 另验。

### 3.6 换房 / 复活 / 变身

- **当前证据**
  - 实包生命周期（仅 K10030，归档文档明示）：`PackedWeaponLifecycleTest.cpp:162-193` 正式 tick 换房后同实体保留剩余 CD 与 timing、清空排队攻击/延迟根，之后可再次施放；`:195-225` 致死结算清未发/排队并保留 CD，`deathCompleted` 后 `ReviveCommand` 经正式 tick 复活重置 timing/次数并可再次施放；`:226-289` PvP 受控形态 101↔102 双向重建武器绑定，旧实体保留旧 runtime CD，新实体不继承旧 CD、`castSerial=0`、不重开开场 CD。
  - 实包绑定：`SkillTransitionBindingTest.cpp:12-103` 141007/K30060 换房保留同实例 CD/timing/release；复活只重置死亡玩家并清 cast/next，其他时钟不动；受控形态重建绑定、同叶/hotbar 共享 runtime、旧实体保留剩余 CD、新实体 CD 0、清 `castKey`。
  - 合成/通用：`SkillOpeningCooldownTest.cpp:193-225` 帧 0 变身不重复开场 CD、PvE/零/后进房无开场；`SkillCueExecutionTest.cpp:686-720` 致死清 cue/queue、复活重置次数；`:1005-1074` 仅已提交换房清活跃与延迟并保留 CD；`:1075-1135` 变身清旧/新实体待发状态即使旧实体恢复；`WeaponSnapshotTest.cpp:233-270` 死亡/变身旧实体保留 CD 并校验两形态；`HeroDeathTest.cpp`、`TransformTest.cpp` 为通用角色生命/形态测试。
- **未测缺口**
  - 实包生命周期只覆盖 K10030，实包绑定只覆盖 K30060；其余 58 个开放技未逐技验证。
  - K33000/143028 职业 1/2/4 主动释放、寿尽、主人死亡、真正转场、负载分支按用户决定暂缓，结果缺失不得宣称通过；职业 3 K10210 不在开放范围。
  - 未测真实联机换房/重连、真实服务端房间切换、客户端复活/变身 UI、非 PvP 实包变身完整链路（`PackedWeaponLifecycle` 变身为 PvP；`SkillTransitionBinding` 恢复/变身为非 PvP 样本但仅 K30060）。
  - 缺实包“换房/复活/变身同时有 WeaponSkill 队列或悬空 cue”的多技能组合；CLI 无变身表达，复活只有 `cmd revive`，换房需走现有入口/场景配置。
- **输入/配置指纹要求**
  - 冻结 §1.2；记录换房前后 room/copy、传送准入证据、复活命令帧与 `usedRevives`、变身目标 role/configId、旧/新实体身份与叶、旧/新 runtime 字节或 CD/timing/release/`castSerial`、快照 hash；PvP 模式需显式记录。
- **最小后续动作**
  - 保留 K10030/K30060 既有证据，由共享 sim owner 补代表性武器（含非 PvP 形态、延迟双能力）换房/复活/变身正式 tick 用例；K33000 分支继续停测并单独标“暂缓/未验”。如做场景级新基线，需先补 CLI 的换房/变身表达或明确使用 Headless 受控基线。
- **禁止覆盖旧 golden 边界**：不改旧场景的换房/复活结果；新生命周期证据只进独立候选归档，旧 74 不覆盖。
- **owner**：共享 sim（换房/死亡/变身/技能规则与 Headless）；联机 Battle 路径由 Battle owner；客户端表现/UI 由 Client 状态与输入 / designer UI 另验。

### 3.7 恢复 / replay

- **当前证据**
  - 实包回放（仅 K30060）：`PackedWeaponReplayTest.cpp:227-378` 使用 141007、叶 90052、seed 20261223、无地图夹具；WeaponSkill 与 Hotbar1 两 subcase 均验证 v31 快照字节直接恢复、`NetBattleSync(0,1)` resync、逐帧 hash 一致（`hashMatchCount=29`）、Replay v27 往返并重演到同一 `finalWorldHash` 与完整世界字节；两项延迟在 F8 到期，出生效果与直接/网络/回放一致。
  - 版本拒绝：`PackedWeaponReplayTest.cpp:380-...` 在延迟工作未完成时验证 snapshot30/replay26/setup3 拒绝且目标字节/帧/待输入不被改写；同时记录 `resync` 对“包头帧不符”仅告警并以快照内帧为准（`sync.resync(4, ...)`），不是严格包头拒绝。`InputTest.cpp:1078-1131` 验证 Replay v27 拒绝旧头/非法位 6/7/25 并保留有效回放；`:132-134` 断言当前 31/27/4。
  - 快照与条目：`WeaponSnapshotTest.cpp:67-95` 实包 141007 装配与换不同武器拒绝；`:96-131` 共享 runtime/排队绑定/held 键跨克隆恢复；`:132-174` 非法掩码/单键原子拒绝；`:175-232` 非法 setup/alias/runtime/cast 原子拒绝；`:233-270` 死亡/变身两形态；`:272-...` 出生前/参与者移除后 setup 校验；`SkillEntryKeyTest.cpp:61-99` 快照 v31 条目类别与武器 cast 身份（含缺少玩家装配时拒绝伪造 Weapon 条目）；`SkillCueExecutionTest.cpp:519-574` 待发 cue 损坏/缺书/缺目标原子拒绝；`:775-814` 暂停中快照恢复延迟。
  - 恢复边界文档：`迁移与拆除方案.md` §5 与 `阶段计划完成总结.md` C3 缺口明确 `setup4/snapshot31/replay27` 是中间契约，`castSerial` 改变反射布局与哈希，尚待合流冻结；旧 `artifactId/artifactIndex` 反射字段与恢复接受域尚未闭合，最终双端回放/恢复未验。
- **未测缺口**
  - `RollbackTest.cpp`、`RollbackPendingEventsTest.cpp`、`NetBattleSyncTest.cpp`、`LockstepLoopbackTest.cpp` 均未出现 `WeaponSkill`/`weaponEntryKey`（仅 `CooldownRechargeTest` 有武器条目夹具）：缺 WeaponSkill 的预测回滚、2/4 人 lockstep、回滚重模拟、pending events 与 rollback 重同步场景。
  - 实包回放只覆盖 1 个职业/1 把武器/1 个技能、无地图无敌人无碰撞、PvE；未覆盖 PvP、多充能/多形态、召唤 K33000、其他 59 技、多玩家/联机/断线重连/真实服务端。
  - `PackedWeaponReplayTest` 在归档文档中标为“独立交付，待主会话复核”，不能当真实联机或最终冻结契约；`resync` 包头帧不匹配仅告警不是严格拒绝，需纳入恢复接受域审查。
  - 最终版本、旧格式拒绝后的恢复接受域、双端逐帧 hash 与正式客户端恢复尚未闭合。
- **输入/配置指纹要求**
  - 除 §1.2 外，必须冻结 `kWorldSetupCodecVersion=4`、`kWorldSnapshotVersion=31`、`kReplayVersion=27`；setup/snapshot/replay 原始字节 SHA256；逐帧 hash 列表、`finalWorldHash`、`configSchemaHash`、`resync` 输入与目标前后字节、回放文件 SHA、测试二进制 SHA；任何版本升级或反射字段变更都重算，不得混用旧回放。
- **最小后续动作**
  - 共享 sim owner 在实包 K30060 回放基础上增加 WeaponSkill 的 RollbackSession/RollbackTest 与 2 人 Lockstep 场景，并补 PvP/双入口样本；Battle owner 在合流版本上做服务端权威/双端逐帧 hash 与恢复负例（含真包头严格性、旧版本/旧身份拒绝），由主会话汇合冻结最终 setup/snapshot/replay 契约后再生成独立新基线回放归档。不得在版本/接受域未冻结前宣称最终 replay 基线通过。
- **禁止覆盖旧 golden 边界**：不得用新版本回放覆盖旧 74 摘要或旧历史证据；旧 `setup3/snapshot30/replay26` 只作拒绝负例保留，不做兼容转换或改旧文件名。
- **owner**：共享 sim（版本/快照/回放/恢复接受域与 Headless）；Battle（服务端权威、联机/回滚/双端 hash、BattleRoom/late_input）；主会话汇合（冻结版本、归档、差异审阅）；协议/Game 仅在协议/存档边界需要时加入，均不得并发改同一共享文件。

### 3.8 PvP 禁用叶

- **当前证据**
  - 规则实现：`Source/mugen/sim/skill/CastQuery.cpp:333-337` 在 `pvp` 时扫描同一 runtime 的所有 alias 叶，任一 `pvpForbidden` 即拒绝所有入口；`LoadoutRules.cpp:16-49` 已移除装配阶段 PvP 预拒（`pvp` 参数未使用），只校验叶存在/主动/非基础/技能与武器资格。
  - 实包/配置/装配：`PackedWeaponActiveTest.cpp:299-331` 断言 61 个新叶 `pvpForbidden=false`，且 183 开放键在 `pvp=true` 时 loadout Validation 为 Ok；`LoadoutValidateTest.cpp:127-200` 用实包配置 + `LeafGuard` 把普通叶和武器叶临时设为 `pvpForbidden=true`，`validate(..., true)` 仍为 Ok，覆盖“能装、施放时拦”的装配边界；`:152-200` 还覆盖武器选择/重复叶/非 Battle/Town 拒绝。
  - 施放拦截：`SkillLocalLogicTest.cpp:36-168` 合成归档中武器 3 的武器叶 71 被设 `pvpForbidden=true`、普通栏 slot1 为同技能 81 的非禁用叶 74；断言两入口共享 runtime 且 `queryCastAvailability` 均为 `PvpForbidden`、`prepareCast` 均失败（换入口不能绕过）；武器 4/0 的普通/武器路径对照可用。`CastApiTest.cpp:265-283` 合成单绑定 PvP 拒绝且 query 不改 hash；`InputTest.cpp:1025-1036` 实包普通栏 PvP 禁用叶拒绝、其他叶允许。
  - 实包 PvP 生命周期：`PackedWeaponLifecycleTest.cpp:226-289` 使用 K10030 PvP 开场/形态，但其叶本身不禁 PvP；`SkillOpeningCooldownTest.cpp:135-192` PvP 共享开场计时。
- **未测缺口**
  - 真实 61 个新叶全部不禁 PvP 且每技仅一个实包新叶，因此当前实包内不存在“一个 alias 叶禁用、另一个允许”的天然数据；该规则仅由合成归档/配置 Guard 证明，不能宣称为实包场景覆盖。
  - 未测真实实包 PvP 场景（CLI 无 `pvp` 字段）下的禁用叶装配→进战→施放拒绝→另一入口仍拒绝；未测本地练习 `pvp=true` 的正式入口。
  - 未测 HUD `readWeaponSkill` 对 `PvpForbidden` 的可用原因/提示显示；`WeaponHudViewTest` 只测共享冷却投影；未测客户端武器/普通栏 UI 不预拒、施放失败反馈。
  - 未测 “任一绑定叶禁用时所有别名都拒绝”在真实多实体/多玩家/续段/抗性/资源失败组合下的快照恢复与回放。
- **输入/配置指纹要求**
  - 冻结 §1.2；必须明确记录配置模式（是否使用合成归档/`ScopedConfigOverride`/`LeafGuard`，不能当实包数据）、被修改叶 ID/原值/恢复值、`pvp=true`、共享 runtime 的绑定叶集合、`CastAvailability`、hash 前后不变；若以新配置候选产生真实禁用叶，则记录 Config/Tools 改动与 pack 指纹并在用户批准后另立基线。
- **最小后续动作**
  - 共享 sim owner 保留/固化“一允许叶 + 一禁用叶共享 runtime，两个入口均拒绝”的合成或受控配置用例，并补快照恢复/双入口断言；协议/Game 与 Battle 按 §7 在隔离范围内对照 PvP 房间装配/施放；客户端/UI owner 补本地练习 `pvp=true`、HUD 拒绝原因与普通栏编辑不预拒的测试。不得为了让实包产生禁用叶而修改 61 个新叶定义。
- **禁止覆盖旧 golden 边界**：不得通过修改旧场景/旧摘要或放宽 compare 规则吸收 PvP 结果；新 PvP 证据独列，旧 74 保持不动。
- **owner**：共享 sim（CastQuery/LoadoutRules/测试）；协议/Game 负责跨端 PvP 资格核对（独立写域）；Client 状态与输入 / designer UI 负责客户端入口、本地练习与显示；不共写共享配置、测试或生成物。

### 3.9 输入边沿

- **当前证据**
  - 位域与映射：`Source/mugen/sim/input/InputTypes.h:56` `WeaponSkill=1u<<24`，`Any=0x01FFFF3Fu`，16 个普通栏键位 8–23；`Source/mugen/sim/skill/SkillEntryKey.cpp:23-24` 映射为 `weaponEntryKey()`；`Source/mugen/sim/input/InputHistory.cpp:14` 将 WeaponSkill 纳入历史键序；`Source/mugen/sim/view/AutoFightSkillView.cpp:140` 纳入自动候选采集。
  - 编解码/边沿：`InputTest.cpp:242-276` 非法位 6/7/25/31 在所有 mask 及迟到步中拒绝且目标原子不变；`:278-308` WeaponSkill 与 16 栏独立、sampler 按下/松开、迟到步、`isValidPlayerInput` 前态；`:648-687` 迟到边沿先于主体、重复仅按住、释放停止；`:689-705` 同帧动作顺序；`:707-739` 暂停最后一次按下/早松；`:741-829` 历史环绕含 WeaponSkill 的序号与快照恢复；`:1078-1131` Replay v27 旧头/非法嵌套键原子拒绝；`:1133-1230` resetBaseline/releaseAll/键盘触按聚合/非法迟到步；`:1292-...` 迟到步 replay hash（通用输入）。
  - 绑定/配置：`KeyBindingsTest.cpp:30-60` 默认 `KEY_N=WeaponSkill`、无 `KEY_M`；`:62-87` 可改名、拒绝旧 `Artifact1/2`、小写 `weaponSkill`、数字码及位 6/7；`InputTest.cpp:1175-1217` 汇聚键盘/触按来源为通用行为。
  - 实包回放输入：`PackedWeaponReplayTest.cpp:140-150` 只构造普通帧主体 tap（无迟到步），`InputTest` 的 WeaponSkill 迟到用例又非真实武器绑定。
- **未测缺口**
  - CLI 脚本/回放不表达 `lateSteps`、同帧多次 press/release/press 或帧外迟到输入；当前无法用场景脚本产生迟到边沿，只能 Headless 构造。
  - 缺真实实包绑定 + 迟到步 WeaponSkill 的用例；缺实包输入按住/释放/预约与 `commandStepFrames`/`attackRepeatFrames` 实际交互（武器无指令，但需证明不误触命令）。
  - 缺真实客户端物理/多指/键鼠并用、`InputFocus` 失焦/后台释放、翻页释放、销毁不粘键、`KeyBindings` Axmol `UserDefault` 持久化（现有 `KeyBindingsTest` 只测无引擎数据层）；缺 HUD `weaponSkill` 视觉与触按验收。
  - 缺 WeaponSkill 在 2/4 玩家网络迟到批处理/重排/rollback 中的输入边沿（现有通用 NetBattleSync 测试未包含 WeaponSkill）。
- **输入/配置指纹要求**
  - 冻结 §1.2；对 Headless 输入用例记录 `FrameInput`/`PlayerInput` 原始字节（含 `lateSteps` 顺序与最大 12 步）、`held/pressed/released`、`InputKeyMask`/`Any` 常量、前后 `history` 序号；对场景记录脚本字节与生成的每帧输入；对客户端绑定记录 `input.keyBindings` 原始文本与 `KEY_N=WeaponSkill`；不允许把旧 Artifact 位作为别名输入。
- **最小后续动作**
  - 共享 sim owner 增补实包武器绑定下的迟到步/暂停预约/按住释放用例，并补 NetBattleSync/Lockstep 的 WeaponSkill 迟到提交/拒绝边沿；`sim_cli` 若支持迟到脚本语法需单 owner 并保持旧 74 字节不变。Client 状态与输入 / designer UI owner 按清单补真实按钮、多源采样、失焦释放、翻页和 HUD 触按实机证据；实机结果记“未验”直至真正执行。
- **禁止覆盖旧 golden 边界**：不改旧脚本按键名/旧 `known_deviations`；旧场景不含 WeaponSkill，不能用旧输入推测新输入；新脚本新摘要独立保存。
- **owner**：Headless 码域/边沿 = 共享 sim；`KeyBindings`、本地/网络输入采样、焦点与失焦 = Client 状态与输入；`BattleHudPanel`/虚拟按钮/FairyGUI = designer UI；联机权威输入 = Battle。各处文件分离，不共写。

### 3.10 共享实例

- **当前证据**
  - 结构与入口：`Source/mugen/sim/skill/LoadoutBook.cpp:21-29` 按 `SkillDef.id` 保证每实体每配置一个 `SkillRuntime`；`:154-266` 条目顺序固定动作→普通栏→已学栏外指令→Weapon，`Weapon` 使用 `weaponEntryKey()` 且不占普通槽；`Source/mugen/conf/SkillEntryKey.h:63` 定义 kind 6/value 0；`Source/mugen/sim/view/HudView.cpp:246-270` HUD 读同一入口/叶/可用性与共享冷却充能。
  - 逻辑/夹具：`SkillEntryKeyTest.cpp:116-220` 合成归档验证双入口共享 charges/costs/continuation、CD 单计时、stale prepared commit 拒绝、alias 序列化一致性；`PackedWeaponActiveTest.cpp:484-493` 实包 K10030/K10040 手动与自动候选共享实包 runtime；`PackedWeaponReplayTest.cpp:172-191, 227-378` 实包 K30060 两入口同 runtime、每帧同 CD、别名不绕过；`PackedWeaponLifecycleTest.cpp:59-65` 实包 K10030 同 runtime；`SkillOpeningCooldownTest.cpp:115-192` 双入口共享开场计时与恢复；`CooldownRechargeTest.cpp:38-80` 共享充能计时；`PackedWeaponEffectsTest.cpp:383-407` K10140 倍率挂共享实例不重复应用；`LocalAutoFightControllerTest.cpp:182-322` 自动候选按共享 runtime 去重、同入口只提交一次；`WeaponHudViewTest.cpp:15-100` HUD 共享冷却投影。
- **未测缺口**
  - 实包双入口/共享 runtime 仅覆盖少数技能（K30060、K10030、K10040 等）；未覆盖全部 60 开放技的 runtime 数量、次数/费用只扣一次、cue 顺序只派发一次、AI 尝试/指令不授予。
  - 实包每技只有唯一新叶，缺少“同 SkillDef 不同叶”实包数据；该部分依托合成夹具，不能与实包结论合并计数。
  - 未测多实体同武器/同队玩家各自独立 runtime 的完整实包对照（`PackedWeaponLifecycle` PvP 双玩家样本主要验证受控变身路径，未逐项比较两名玩家的 CD/次数/AI 计数独立性）。
  - 未测共享实例在回滚/网络重放中的全部边界（仅 `PackedWeaponReplay` 单技能覆盖）；未测真实客户端普通栏与独立武器槽 UI 同技能显示同步。
- **输入/配置指纹要求**
  - 冻结 §1.2；每个样本必须记录实体/玩家槽、`currentWeaponId`、`professionId`、普通栏完整 16 槽、武器叶和配置 ID、`SkillRuntime` 数量与序列化字节、CD/次数/费用/cue 事件事实；合成夹具记录归档字节与“合成”标记，不与实包取证混计。
- **最小后续动作**
  - 共享 sim owner 建立代表性实包共享实例矩阵（覆盖单/双 cue、延迟 0/100/150/200、带/不带普通栏别名），逐项断言一个 runtime、一次消耗、一次 cue 派发、双入口同冷却与 AI 去重；补两实体同武器独立 runtime 对照；客户端/UI owner 补普通栏与武器槽 UI 同技同步显示/刷新测试。新场景/新摘要独立归档，不覆盖旧 74。
- **禁止覆盖旧 golden 边界**：共享实例合并/去重不得改变旧场景的既有摘要；若导致旧输出差异先解释归因并走审批，不直接覆盖。
- **owner**：共享 sim（LoadoutBook/SkillEntryKey/CastQuery/Cooldown/AI/视图与 Headless）；普通栏/武器槽 UI 同步显示由 designer UI（必要时 Client 状态与输入）负责；联机共享实例同步由 Battle owner 另验，不共写共享源。

## 4. 建议的新基线输入族（草案，尚未创建）

以下只是最小矩阵草案，不是已存在文件；任何场景/夹具创建都必须由对应 owner 在独立路径/独立清单中进行，先冻结 §1.2 指纹，并先确认 CLI 新的 setup 输入能力（目前 §2.2 表明多个字段缺失）。

| 建议族（草案） | 最小输入/夹具 | 核心断言 | 当前阻塞/前置 |
|---|---|---|---|
| `weapon_edges` | 实包非召唤武器 + 明确 `currentWeaponId`/普通栏（可无 alias）；脚本 tap / hold 跨 CD / release / 另招进行中按 WeaponSkill | Press 无松手段；一次起手一次消耗/事件；按住重试与释放停止；预约在自然结束后处理 | CLI 无武器/普通栏字段；需 Headless 先补实包绑定用例 |
| `weapon_dual_entry` | 同叶放普通栏 slot + 武器入口；两入口交替按，冷却中按别名 | 两绑定一 runtime；同 CD/次数/费用；别名不能绕过冷却；普通栏不重复查重 | CLI 无热栏覆盖；实包仅少量技能样本 |
| `weapon_cooldown_charges` | PvE 与 PvP 开场/施后精确边界；零费用事件；合成多充能仅作规则对照 | 20000/30000/60000、单次恢复、零费 UseTp、共享开场余量；合成多充能共享计时 | CLI 无 PvP 字段；实包全单次，无真实多充能 |
| `weapon_natural_interrupt` | 延迟双能力实包 + 自然结束/强断/排队对照；空序列强断 | 自然结束保留延迟；强断清未发/队列不退 CD；旧招不误断新招 | 实包强断/同绑定两招证据缺；K33000 暂缓不得计入 |
| `weapon_pause_hitstop` | 实包施放/延迟/预约跨 room pause、freezeMs/staticMs、hitstop、快照恢复 | 动作延迟冻结、恢复消费一次、不补发/不改 Buff 时钟、hash 一致 | CLI 无暂停控制；需 Headless 受控 |
| `weapon_room_revive_form` | K10030/K30060 代表性实包；正式 tick 换房/复活/双向变身；旧/新 runtime CD 对照 | 同实体换房保 CD、清队列/延迟；复活按标准重置；新形态新实例/不复制旧 CD/不重开开场 | 仅少量实包技能；K33000 寿尽/死亡/转场暂缓；CLI 无变身 |
| `weapon_recover_replay` | K30060 实包回放 + RollbackSession/2 人 Lockstep + PvP/多入口；旧版本/旧身份负例 | snapshot31/replay27/setup4 字节、逐帧/final hash、回滚重模拟、旧版原子拒绝 | 版本/接受域未最终冻结；Rollback/lockstep 未含 WeaponSkill；非真实联机 |
| `weapon_pvp_forbidden` | 合成/受控配置：一允许叶 + 一禁用叶同 SkillDef、`pvp=true`、双入口 | 装配允许；施放时两入口均 `PvpForbidden`；不能换入口绕过；hash 不变 | 实包 61 新叶均不禁且唯一；无 CLI PvP；无真实练习/HUD 证据 |
| `weapon_input_edges` | Headless `lateSteps`/暂停预约/同帧顺序/非法位；客户端 `KeyBindings`/焦点/HUD 触按 | 边沿顺序、历史序号、旧位拒绝、`KEY_N` 重映射、迟到步重放、不粘键 | CLI 脚本无 lateSteps；实包绑定迟到用例缺；实机 UI 未测 |
| `weapon_shared_instance` | 上述代表技能 + 双入口/多实体同武器；自动候选与手动同实例 | 每实体每 SkillDef 一 runtime；一次扣次/费/cue；AI 去重；HUD 读同一实例 | 实包样本少；同技双叶仅合成；多实体实包对照缺 |

## 5. 禁止覆盖边界与 owner 汇总

### 5.1 旧 golden 冻结清单（不得由任何单项任务改写）

- `AxmolFighter-Client/TestsHeadless/data/golden_summaries/scenarios.txt` 旧 37 条；
- `data/golden_summaries/*.summary` 的旧 74 份（min/max）；
- `data/golden_summaries/known_deviations.txt`；
- 旧 37 个 `data/scenarios/*.script`（含未进清单的另外 2 个旧脚本也不属于新矩阵，不改名/不改内容代替新场景）；
- `Reference/黑月切割验收/C3/历史场景对照.tsv` 及 C0/C2 历史归档。

新场景/回放/摘要只能写独立新文件、独立清单/目录并标注“候选（未获批）”；可见差异先逐条解释、附来源/复现输入/首差帧/审批，旧 golden 更新必须用户批准并备份旧值，禁止直接覆盖或做归一化比较。

### 5.2 唯一写域与 owner（沿用 `迁移与拆除方案.md` §7）

| 写域/owner | 本矩阵中负责的产物 | 约束 |
|---|---|---|
| 配置 / 转换 | 若未来需新增配置候选或修正武器/技能行的转换输入、`config.bin`/`lower_report.txt` | 配置表、schema、Lower、pack 产物单 writer；任何变更重新核源和指纹；不得用矩阵名义暗改 61 定义 |
| 协议 / Game | PvP/武器选择/存档/协议与 Game/Town 跨端资格核对（仅确需时） | 协议源及两端生成物串行独占；不得与 sim/golden 混改 |
| 共享 sim | 输入、装配、施法、cue、AI、视图、版本、Headless 测试与 `sim_cli` 场景输入能力 | 共享 sim 头文件/测试/CLI 单 owner；新测试优先独立文件；修改共享源需串行 |
| Battle | 服务端权威、BattleRoom/BattleTypes、`battle_room_test/late_input_test`、联机/回滚/双端 hash 与恢复 | 与共享 sim 分文件/串行汇合；不得以离线 Headless 代替联机证据 |
| Client 状态与输入 | `KeyBindings`、本地/网络输入/控制器、`SkillLocalLogic`、焦点/失焦/断线重选等 | 同文件只一个 owner；不与 designer/UI 共写 UI 资源或生成物 |
| designer / UI | `BattleHudPanel` 武器槽与非普通槽 HUD、普通栏/武器面板、FairyGUI 包与实机视觉/触按验收 | 三包/发布单 writer；不得以 Headless 视图/无引擎测试冒充图形验收 |
| 主会话汇合 | 冻结 §1.2 指纹、指定唯一 writer、合并顺序、建立独立新基线候选、差异审查、Gate 1 复审、旧 golden 保管 | 共享配置/协议/SkillDef/生成物交叉立即串行；未冻结不得宣称新基线通过 |

**最终口径：** 截至本次只读整理，旧 37 场景/74 PASS 仍是旧输入的无回归证据；`WeaponSkill` 的实包专项、合成规则测试、快照/回放和受控生命周期证据已存在但覆盖有限，CLI 尚不能表达真实武器/PvP/普通栏 setup，且 `setup4/snapshot31/replay27` 未最终冻结、`K33000` 主动释放按用户决定暂缓、双端/真实联机/图形 UI 未验。因此 **C3 新基线尚未建立，Gate 1 仍未通过；本矩阵只给出后续最小取证与禁止覆盖边界，不构成通过声明。**
