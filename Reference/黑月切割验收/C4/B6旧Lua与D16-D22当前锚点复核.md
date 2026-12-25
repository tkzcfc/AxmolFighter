# B6 旧 Lua 与 D16、D22 当前锚点复核

**2026-12-25，静态证据增补。生产写入集合 = ∅。C3、C4 均未通过；D22 去留在 C7 另议。** 本次只新增本文，不授权删除、移动、改写、重打包或退役任何表、字段、测试、工具、入口或产物。未执行 Lua、Import、scaffold、导出、转换、构建、测试或游戏；没有新的运行基线。

## 1. 复核坐标与历史口径更正

根仓 `781a564`；Client `ccdeeee`，其 Content `5aaeba5c7`；Config `f0af626`；Server `f5fd683`；Tools `b69b54d`；UI `483978e`；Editor `a70bc10`。以下路径省略 `AxmolFighter-`，转换器指 `Tools/config_converter`。指纹取自现存文件字节，不是重生成结果。

| 文件 | SHA-256 |
|---|---|
| Client/Content/mugen/config/config.bin | `837d9702734c2e5ce9aebd2c15476a4bf353f65863b04cd0ca59ff9eae3ef2d0` |
| 同目录 lower_report.txt | `e8f052c899e5c00911848e5716bcf4c5929d34bf1cd756cadb427ffd60a26ff6` |
| Config/table/item_base.lua | `8382949844a18a66bcf38db48dc96f53b9fe84efabf956ffa85f901f1fa2d5cc` |
| Config/table/armament.lua（3907 行，128389 字节） | `19a5d494640555b3cdea2c495f68de326456eb8bfb69c595f40c2d933ac64704` |
| Config/table/artifact.lua（5403 行，2042254 字节） | `01f2c57acb01ab9656f90eae10bd3a6474c354572feafb2a5d7d61e1fe982d06` |

同目录《旧Lua与D22工具消费者证据表》《D16字段消费者证据表》保留作历史索引。以下按当前源码覆盖旧文的时态，不回写原件：

- `Client/Source/mugen/sim` 下 `net/NetCodec.h`、`World.h`、`replay/Replay.h` 分别为 **setup 4 / snapshot 32 / replay 28**。replay 27 只是历史版本，不能用作本轮保存或兼容性结论。
- 旧上下文、实例、事件中的 `artifactId/artifactIndex` 身份链及 `PredKind::Artifact` / `ArtifactCheck` 已迁移，不再按旧文登记为当前读取者。转换器 `lower/LowerBuffShared.cpp:406–413` 将 232/233 原位降为 `PredKind::Misc` / `MiscCheck::Never`，保留 Self、参数 ids 和 Active；`sim/buff/BuffEval.cpp:648–649` 返回 false。不是旧身份精确匹配，也不是删掉条件放行。
- `lower_report.txt:4,260,262`：`schemaHash: 5751911566684968788`；`battle_buff artifact-trigger [listed] x269`（`BuffLower.cpp:1654`）与 `battle_ability skill-ability [listed] x546`（`AbilityLower.cpp:236`）分桶。546 不属于前桶；listed 不是 noop 数、自然触发数或读取旧 Lua 的证据。

## 2. B6：列、原件和入口分开保护

`Config/table/item_base.lua` 有 **33 行配置，33 个非空 tableName**。第 233–250 行中，id 24（itemType 17，140000–149999）为 `item_artifact_config_type1(-3)`；id 25（itemType 18，150000–159999）为 `item_artifact_skin`。这是两个字符串，不是 `armament.lua`、`artifact.lua` 的文件名。未见按该值动态加载旧表的仓内证据；不能因此填空、删行、规范化字符串或删整列。

| 证据层 | 当前读取及保护理由 |
|---|---|
| 直接：Import 与归档 | `script/migrate/import/TableConvert.lua:78–81` 列出 item_base 源和输出，`run_table_convert.lua:32–40` 的装备组也含该表。全量或装备重导可能覆盖手改。`Client/Source/mugen/conf/ConfigTables.h:207` 注册 `item_base`，`tables/ItemTables.h:18–20` 将字符串列纳入 `MG_REFLECT(ItemBaseConfig, …)`。改值影响内容，删反射列还改变全部行的布局和 schema；两者不可混同。 |
| 未见生产直读：两份原件 | `main.cpp:118–123` 按 `MG_SOURCE_TABLES` / `MG_CONFIG_TABLES` 取表；`source/SourceTables.h`、`ConfigTables.h`、上述 Import 清单及 Server `game/game/src/tables.rs` 显式加载点未列两原件。现用 `weapon` 联合键及标准技能链不是旧表逐字段替代证明。C3《武器初始行》《源初始主动》《主动行为》等 TSV 仍依赖原行号核对武装行和神器星阶元数据。 |
| 潜在：显式入口；外部未证 | `main.cpp:275–314,346–347` 的 `scaffold <ConfigDir> <kind>` 不受两张注册清单限制，拼出 `table/<kind>.lua` 并 `luaL_dofile`，传入任一旧 kind 即可读原件。打印结构和反射模板不等于 Lua 无副作用。未证仓外脚本、发布流程、人工复算或其他工具不消费原件或 33 个字符串。 |

未来若单独获批，须先分别查清整列消费者、Import 再现、两原件的历史引用及外部调用者，再在隔离副本比较输入清单、归档读回与指纹。列、两原件、scaffold 不能互相代替验收或捆绑退役。

## 3. D16：23 个独立保护项

下表沿用旧表编号。分布按 `Config/table/*.lua` 文本逐字段统计，数组忽略格式空白，计源行而非元素、产出 op 或实包可达数。`-1`、0、空数组分列；#6、#7 无同名源列。定义见 `Client/Source/mugen/conf/battle/*Def.h`，输入见转换器 `source/SourceTables.h`，赋值见 `lower/{Ability,Ai,Buff,Clip,Effect,Hit,Role,Skill}Lower.cpp`。**每行都有反射归档消费者**；除 #7 外均有 Lower 写入。表中列额外消费者及尚须单独证明的行为；未见这些派生成员在 sim 中直接业务读取，不代表没有间接或外部用途。测试名指 `Client/TestsHeadless/sim_tests` 源码，不表示已运行。

| # | 派生成员 | 源表.列及分布（行） | 额外消费者 / 单项门禁 |
|---:|---|---|---|
| 1 | `AbilityPresentation.resSoundId` | special_ability.resSoundId：854 全 -1 | D13；能力音效非默认事件与播放 |
| 2 | `AbilityPresentation.showTips` | special_ability.showTips：0×489，1×365 | 能力提示 UI；#12 的测试不覆盖此项 |
| 3 | `AbilityPresentation.descId` | special_ability.descId：854 正值，364 种 | 能力文本映射；不能拿 skill_leaf 导出作证 |
| 4 | `AbilityDef.paramValue` | special_ability.paramValue：854 全 -1 | 对照能力 op、判定；Buff 同名源值另计 |
| 5 | `AiDef.crazySkillAiIds` | ai.crazySkillAiIds：`{{-1}}`×1265，含正值 627 | `SourceRefs.h` 及 `Lower.cpp:172–177` 校验 skill_ai 引用；保留合法与悬空拒绝两例 |
| 6 | `BuffOp.transformFreeze` | buff_rule 的 BuffAngerAdd 对应 11000，buff.ruleId 命中 13 行 | `BuffLower.cpp:1099–1102` 分支写 true；核变身内外怒气与冻结时间 |
| 7 | `BuffOp.i2` | 无源列，默认 0，未见显式赋值 | 非零归档往返及外部写入排查，不推定包内计数 |
| 8 | `BuffAdmission.destroyType` | buff.destroyType：0×9123，1×206 | 销毁、移除及生命周期差异 |
| 9 | `BuffPresentation.audioId` | buff.audioId：9329 全 -1 | D13；同源 Sound op 与展示成员分验，见下 |
| 10 | `BuffPresentation.iconDescId` | buff.iconDescId：-1×21，0×7363，正值 1945 | 图标描述文本；HUD 读 icon 不等价 |
| 11 | `BuffPresentation.descId` | buff.descId：9329 正值，381 种 | Buff 描述与导出映射独验 |
| 12 | `BuffPresentation.showTips` | buff.showTips：0×8716，1×613 | `PresentationTest:365,427` 断言零；补非零提示行为 |
| 13 | `ClipCue.customVec` | action.customVec：5855 全 `{1,0,1}` | `ClipPlaybackQueryTest:56,98,103,136` 合成深拷贝；另验 SpawnEffect 方向 |
| 14 | `ClipCue.extendRoleVec` | action.extendRoleVec：-1×5852，1×3 | 方向继承与不继承对照 |
| 15 | `ClipPlacement.posType` | action.actionPosType：-1×5847，0×8 | 进入动作时的位置类型 |
| 16 | `ClipPlacement.relativePos` | action.relativeActionPos：`{0.5,0,0.5}`×5851，x/z 各取 0.2 或 0.8 的四组合各 1 | 相对放置；非 EffectDef.relativePosition |
| 17 | `ClipPlacement.orientation` | action.actionOrientation：-1×5851，0×2，1×2 | 进入朝向；非特效朝向轴 |
| 18 | `EffectClipDef.hitSounds` | action_effect.soundId2：`{{-1}}`×14295，`{{2593}}`×6，`{{5303}}`×3，`{{-1},{-1},{-1}}`×2，`{}`×1 | D13；`ClipLower.cpp:250–260,281` 类型拒绝与转写，另验受击选音 |
| 19 | `EffectDef.collision` | effect.collision：0×2625，1×11776，2×94 | `S7ViewerContextViewTest:154` 真实筛样，`GhostPresentationViewTest:125` 夹具写零；另验碰撞行为 |
| 20 | `HitDef.floorDisplacementId` | skill_hit.floorDisplacementId：-1×38，正值 2546 | `SourceRefs.h`；`ConfigLoweringTest:184` **断言 920020，不是零**；`BossWarningActionTest:490` 写 -1；核地面位移选择 |
| 21 | `RoleDef.soundType` | role.soundType：1584 全 1 | D13；受击类型与 #18 关系需实证，仍单独裁定 |
| 22 | `SkillDef.pressTimeMs` | skill.pressTime：2224 全 0 | `ConfigLoweringTest:104`、`PackedWeaponActiveTest:325` 零断言；另验非零按压时序 |
| 23 | `SkillDef.costCrystal` | skill.crystal：2224 全 0 | `PackedWeaponActiveTest:333` 零断言，`BuffSharedConditionTest:200` 写零；另验费用查询与扣费 |

**D13 保护 #1、#9、#18、#21，不纳入清理。** #9 在 `BuffLower.cpp:1418` 写展示字段，另由 `addSound`（328–333、455、469、508）把同源值写入 `op.i0`；`BuffOps.cpp:1092` 起仅在 `i0 > 0` 时发 Sound cue。后者不是直接读展示成员，静态分支不证明现表有正值或已播放。

**每项独立门禁，当前 0/23 获准。** `MG_REFLECT` 决定顺序，`core/reflect/SchemaHash.h` 纳入字段名和类型，`core/serialize/BinaryArchive.h` 递归读写；`conf/ConfigFormat.h`、`ReflectedConfig.cpp` 及 `sim/replay/Replay.cpp` 约束包和回放，Server `battle/src/battle/BattleContent.cpp` 同样加载共享配置。删反射字段会变更 schema；只断赋值也可能静默改变内容。禁止整批删、单断赋值或删测试消除引用。

未来须先通过 C3 Gate 1、复审与 C4 前置并逐项获批；每项单独冻结提交、指纹、消费者、预期差异及回退点。除上表专属正反例外，均须验证非默认值源→Lower→pack/verify→读回、外部和动态读取、schema 与三项版本影响、Client/battle 双端重建、Headless Debug/Release、battle_tests 及场景摘要。测试迁移须等价；差异未解释即按该项批前提交和产物整体回退。D13 另待用户安排。

## 4. D22：入口存在不等于已调用

| 对象 | 直接证据 | 潜在路径与外部未证 |
|---|---|---|
| LocalBattle 录制 | `Client/Source/ui/battle/LocalBattleMode.h:61,136` 暴露 `setReplayPath`；`.cpp:351–352,383–388` 路径非空才追加，退出还要求有帧才保存 | 默认空，未见仓内 setter 调用；测试直接用 Replay 不等于启动录制。外部调用、保存失败及 v28 读回未证。 |
| LaunchOptions / offline | `LaunchOptions.cpp:97–131` 以 `--offline-room` 为门，校验 `--offline-role`、`--offline-pet`、`--autotest-frames`；`StartupController.cpp:301–315` 设置 offlineLaunch，经 GameScreen 进入 LocalBattleMode；`StartupFlowTest` 有解析用例 | 非默认但有直接调用；缺房间或校验失败无离线参数。`run.ps1` 转发，`BattleHudPanel.cpp:363` 共享 `--hud-page` 解析。外部脚本、各平台传参与实机流程未证。 |
| `Tools/spine_export` | `run_spine_export.ps1` 直接调用 `publish_spine.py`；`audit_res_spine.py` 另读 res_spine 并写审计日志 | 人工触发，默认非 DryRun，可能覆盖 Content/mugen/spine；外部源工程、CLI、调用者及再生等价性未证。不同于生产转换器 `spine_box_export` 的 `spine_export` 命名空间。 |
| `Tools/gen_battle_tables.lua:57–83` | 9 个映射，`loadfile` 后以 `w` 覆盖目标，失败可跳过；不含两旧表 | 未见自动调用；人工运行可能部分覆盖 Config，仓外源目录、调用者及替代性未证。 |
| `scaffold` | 转换器 CLI 直接分派，按 kind 执行 Lua 并输出模板，见 §2 | 两旧表是潜在输入，非已证调用；外部调用与 Lua 副作用未证。 |

C7 须逐入口确认实际使用人、替代方案、隔离输出和回退清单；未见调用不是退役依据。本文没有关闭任何动态、仓外或验收缺口，也不放行相邻发布工具、协议保留号或历史迁移。
