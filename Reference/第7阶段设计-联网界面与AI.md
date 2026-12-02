# 第 7 阶段设计：联网迟到输入、断线重连、手机界面、AI 施放拆分

状态：已实施（2026-12-02）

提交：Client `17dde77`（7a）/ `c19188e`（7b）/ `6350539`（7c）；Server `1f38d81`（7b）；UI `54a697d`。当前世界快照版本 15、`.mgrp` v9，headless Release 453 / Debug 454 个用例。

## 实施差异

- 7b 在 `LockstepAuthority` 增加每槽位严格递增的来源帧提交顺序：拒绝重复/非单调提交、客户端注入的非空 `lateSteps` 以及相对上一份已接受 held 非法的边沿。评审修复将客户端提交链与世界回放前态分开：过期输入仍推进提交 frame/held；消费时无法从世界前态执行的步骤降为电平更新并计入 droppedInputs，不修补边沿或要求客户端重提旧帧。
- 7a 为保持候选失败时的 RNG、检查冷却和次数消耗顺序，AI 实际提交有序 `aiCastCandidates`，由 `SkillRequestSystem` 依次准备/提交，而非只写一个 `presetSkillIndex`；`castSource` 与候选组件布局使快照从 14 升至 15。7b 的 lateSteps 不直接进组件，单独使回放从 v8 升至 v9。
- 翻页截图尚未视觉验收；分页分组、循环切页和切页释放按住键的逻辑由 `HudPagingTest` 覆盖，不据此宣称视觉验收完成。

## 0. 实施前现状与范围

本节保留实施前的问题与当时的代码行号，便于追溯；当前实现契约见 §1–4。

总计划第 7 阶段条目：`LockstepAuthority` 迟到多帧输入合并 → 过期边沿丢弃、按住保留；`RollbackSession` 空预测 ≠ 松开；断线重连；手机界面（designer）；AI 继续直接发技能请求，拆分 `queryCastAvailability`/`prepareCast`/`commitCast`。

6a/6b 和用户自己的服务端加固提交之后，下面几项**已经做到**，第 7 阶段只补测试和文档，不重写：

| 项 | 现状 |
|---|---|
| 迟到 ≥ `kMaxLateCarryFrames`(12) 帧 | 丢掉边沿，保留方向和按住，计入 `droppedInputs`（LockstepAuthority.cpp:84-92） |
| 缺帧 | 视为状态不变（`unchangedInput(lastState)`） |
| 断线 | `releaseSlot` 在下一帧注入“全部松开 + Neutral” |
| 回滚预测 | `unchangedPrediction`：读当前按住状态，不复制边沿；所以不会重复触发按下，也不会被当成松开 |
| 重连 | 保留座位 60 秒，`rejoin` 后补发 `BattleStartPush{resume}` 和快照，客户端 `resync`；有端到端测试（net_duel_sync_test.cpp:885） |

经过排查，还剩下面几个**缺口**，它们就是本阶段的工作：

- **G1 迟到合并会压缩原始序列。** 迟到不足 12 帧的输入并入下一帧时，各帧的 `pressed`/`released` 取并集，方向只取最晚那一帧（cpp:149-186）。后果有三个：
  - 迟到的 `↓` `→` 两帧合并后只剩 `→`，联网时指令搓不出来；
  - 两次点击合并后只算一次；
  - 先按、松开、再按，会变成一个按住状态。
  6b 的指令识别依赖输入历史的顺序，所以这一点必须修。
- **G2 重连后客户端的采样基线不对。** 服务端掉线时已经 `releaseSlot`，权威状态变成全松开。客户端 `InputSampler` 重连前上次发出的状态里还按着键，所以重连后的第一帧要么缺少按下边沿（等于“按住但从没按下”，被边界校验拒绝），要么错误地认为键还按着。
- **G3 手机界面。** 现在固定 9 个按钮（普攻/跳跃/闪避 + 装配栏 0..5），硬编码在 BattleHudPanel.cpp:91-98；没有翻页（`hotbar_slot.page` 有数据但没人读），也没有觉醒/爆气按钮。
- **G4 AI 施放的接口边界。** `prepareSlotCast` 看名字像查询，实际会先触发 `BeforePrepareSkill` buff 再判定（SkillRules.cpp:932-955），违反“查询无副作用”。AI 和玩家共用 `prepareSlotCast` → `commitPreparedCast`，需要拆成三个函数，名字按语义来。

本阶段**不做**的事：
- 觉醒系统本身。sim 里 `InputKey::Awaken` 仍然是预留键。
- 删除旧结构。`skill_rock`、`EnumSkillSlot`、槽位字母都留到第 8 阶段。

## 1. G1 迟到输入：保留原始序列（行为修正，只影响联网）

### 1.1 数据
- `PlayerInput{slot, direction, held, pressed, released, lateSteps}` 表示帧末状态、主体边沿和主体之前的有序补发序列。
- `PlayerInput` 新增 `std::vector<InputStep> lateSteps`：`InputStep{direction, pressed, released}`，按原始帧号升序排列，用来补发被并进这一帧的迟到输入；它位于 `FrameInput.players` 的玩家条目内。
- `held` 不在步骤里单独存，按 `inputHeldAfter` 顺序推导。`isValidPlayerInput(input, previousHeld)` 要求每个单边沿只能按下未按住键或松开已按住键，双边沿按前态解释为按放/松按并保持电平；步骤和主体执行后必须等于最终 held。编解码无世界前态时校验可推导的序列矛盾；`isValidFrameInput` 还拒绝重复槽位。主体给出最终方向。违反即拒收，不静默修正；客户端提交不得携带 lateSteps。
- 上限为 `kMaxLateCarryFrames`(12) 步，超过视为越界输入。
- `NetCodec` 通过反射带上这个字段。7b replay 版本 8 → 9，lateSteps 不进组件，因此 7b 不再提升快照；当前快照已由 7a 的 IntentComponent 变化升到 15。

### 1.2 合并规则（`LockstepAuthority::advanceOneFrame`）
- 目标帧已 tick、迟到不足 12 帧：每个迟到帧按原始帧号顺序变成一个 `InputStep`。连续相同、而且没有边沿的步骤合并成一个，这是唯一允许的压缩，因为它不改变序列语义。
- 迟到 ≥ 12 帧：沿用现在的做法，丢掉边沿，只更新方向和按住状态，并计数。
- 本帧自己的输入仍然是 `PlayerInput` 主体。
- 每槽位来源帧严格递增；重复/非单调提交、超前超过 90 帧或相对客户端提交前态不合法的边沿拒绝。超出 64 帧统计窗口的过旧来源帧仍接续提交 frame/held，只保留电平且不计输入质量。`needsInput` 在解码前跳过重发与非递增帧；消费时按世界前态检查步骤，无法执行时丢弃边沿并计数。

### 1.3 sim 消费（`InputSystem`）
- 先按顺序回放 `lateSteps`，再处理本帧主体。
- 各步的方向变化/按下边沿依次写入 `PlayerInputStateComponent` 的历史（帧号都记本帧，顺序保留），然后只产生方向与按放边沿请求；按住重复与普攻连发相位仅在帧主体推进一次。
- 同一帧内同一个键的多次按下，都按顺序进入请求队列。`SkillRequestSystem` 本来就逐个处理，第一个成功施放之后，后面的由现有的取消/连段规则决定。
- 指令识别的步间隔按帧号计算。同帧的多步间隔为 0，满足 `commandStepFrames`。

### 1.4 回滚
- 预测仍然是“状态不变”。确认帧带有 `lateSteps` 时，`samePlayerInput` 需要连步骤一起比较；不同就触发回滚。

## 2. G2 重连后的输入基线（行为修正）

- `NetBattleSync::resync(frame, snapshot, sampler)` 之后，用快照里本地槽位 `PlayerInputStateComponent` 的 `direction`/`held` 重置 `InputSampler` 的“上次发送状态”。
  - 服务端已经 `releaseSlot` 时，这个状态是全松开。物理上仍按着的键会在下一帧补发按下边沿，从而通过边界校验。
- `InputSampler` 新增 `resetBaseline(InputDirection, InputKey held)`。它只改基线，不改物理按键状态。
- `NetBattleSync::resync(frame, snapshot, sampler)` 丢弃全部待发本地输入，将 `m_scheduledThrough` 重置到快照帧，以快照中本地槽位 direction/held 重建调度状态并重置采样基线。断线后快照已包含 `releaseSlot` 的全松开结果，旧输入不再补回会话；物理键仍按住时下一次采样补发合法按下边沿。
- 每次服务端发送快照前调用 `authority.rebaseSlot(slot)`：以当前世界 held/帧重建提交基线，清除该槽位未来帧和补发队列。对账重同步与断线重连共用此契约，避免已接受的快照之后帧阻断重新采样。`releaseSlot` 同时将提交帧基线重置为当前已推进帧。

## 3. G3 手机界面（交给 designer）

- 布局遵循决策 7：
  - 右下固定普攻/跳跃/闪避三个按钮；
  - 外圈弧形排 6 个技能按钮；
  - 一个翻页按钮在第 1、2 组之间切换；
  - 上方放觉醒和爆气按钮。
- 数据：
  - 技能按钮绑定 `HudView::hotbarRows` 里当前页的行，页码来自 `hotbar_slot.page`，由 `HotbarPager` 分组。弧形模板提供 6 个节点；当前页不足时隐藏多余节点，绑定使用全局栏位下标对应的 `hotbarKey(index)`。
  - 每个按钮按下/松开时调用 `setKey(hotbarKey(index), down)`。
  - 翻页只是界面状态，不向 sim 提交页码；切页必要的松键仍走普通输入通道。
  - 切页时，正在按住的按钮先发松开，避免键卡住。
- 爆气按钮绑定 `InputKey::Crazy`。觉醒按钮放占位，默认隐藏；等 sim 支持 Awaken 后再显示（见 §7 问题 1）。
- 冷却、可用状态等显示都来自 `HudView`，界面不重算规则（约束 7）。
- 键盘：`KeyBindings::save/load/resetToDefault` 用 `UserDefault` 的 `input.keyBindings` 保存整套 `KEY_NAME=InputName` 文本。GameScreen/TownScreen 启动时加载；空数据、重复物理键、未知物理键或逻辑输入整套拒绝、输出英文日志并保存默认，不部分合并。无引擎依赖的 `KeyBindingsData` 实现默认值/序列化/校验，`KeyBindingsTest` 覆盖；改键界面留待设置界面。
- FairyGUI 资源改动在 `AxmolFighter-UI/assets/Screen_Battle`（BattleHudPanel/SkillPad/SkillButton），由 designer 在编辑器工程里改，并负责导出发布。

## 4. G4 施放接口拆分（行为保持）

`sim/skill/SkillRules` 对外只保留三步：

| 新函数 | 语义 | 来源 |
|---|---|---|
| `queryCastAvailability(const World&, entity, skillIndex, CastSource) -> CastAvailability` | 纯查询，返回可否施放以及失败原因枚举；不触发 Buff、不消耗 RNG/次数或设置检查冷却 | `isAllowCast` + `getFightSkill` 的判定部分 |
| `prepareCast(world, entity, skillIndex, CastSource, key=None) -> std::optional<PreparedCast>` | 有效条目触发 `BeforePrepareSkill` buff 后重查条件；AiDirect 在此设置检查冷却、抽概率并扣减可用次数 | `prepareSlotCast` |
| `commitCast(world, entity, const PreparedCast&)` | 开始施放或排入 nextSkill | `commitPreparedCast` |

- `CastSource{PlayerKey, AiDirect, PlayerCommand}` 替代 `bool autoCast`。`checkSkillAi` 只在 `AiDirect` 时生效。`switch` 不写 `default`。
- AI 选技能（`castBest`/`castSpecial`）用 `queryCastAvailability` 做纯筛选：普通技能按优先级降序、原槽索引升序写入 `IntentComponent.aiCastCandidates` / `aiCastCandidateCount`，醒/待机各写一个候选，`castSource=AiDirect`，不模拟按键。`SkillRequestSystem` 按序调用 `prepareCast`，失败继续下一项，首个成功者调用 `completeCastSelection` 更新共享间隔，再 `commitCast`。这样保留 RNG、检查冷却与次数消耗顺序；不把候选压成单个 presetSkillIndex。
- AI 的 `BeforePrepareSkill` 触发点统一在 `SkillRequestSystem`；玩家按键/指令也共用准备与提交入口。`resolveCastSkill` 只解析槽位变体和连段，不触发副作用。
- `resolveKeyPress` 里的玩家路径同样改走这三个函数。
- `checkRules` 增加检查：`prepareSlotCast`/`commitPreparedCast`/`isAllowCast` 这几个旧名不得出现。

## 5. 提交拆分

1. **7a 施放接口拆分**：行为保持，72+ 份场景摘要逐字节一致，ai room 胜利帧 108 不变。
2. **7b 迟到输入序列 + 重连基线**：行为修正。场景摘要应当不变，因为离线时没有迟到。联网测试有新增和修改，replay 升到 v9。
3. **7c 手机界面 + 键位持久化**：designer 负责界面，fixer 负责数据绑定。
4. **文档**：README（迟到规则、replay v9、重连基线、HUD 结构）、各 AGENTS/DESIGN；总计划第 7 阶段标记完成；子仓库按顺序提交，最后在根仓库更新子模块指针。

## 6. 测试关卡

**新增或修改的测试**

7a：
- `CastApiTest`：
  - `queryCastAvailability` 无副作用：调用前后世界哈希相同，buff 触发计数为 0；
  - 每种失败原因各一个用例；
  - `AiDirect` 才检查 `skillAi`。
- 现有 SkillCancel/Ai 测试改用新名字。

7b：
- `NetBattleSyncTest`：
  - 迟到的 `↓` `→` 两帧（< 12）合并后，`lateSteps` 顺序正确，sim 识别出指令；
  - 两次点击合并后产生两次按下请求；
  - 按下、松开、再按下，最终状态是按住，并且产生两次按下请求；
  - 迟到 ≥ 12 帧时，行为与现在一致；
  - 越界或不一致的 `lateSteps` 被拒收。
- `RollbackTest`：
  - 预测帧不重复按下边沿：远端按下一次、之后缺帧，只施放一次；
  - 空预测不等于松开：远端按住的方向在预测期间继续移动；
  - 确认帧带 `lateSteps` 与预测不同时触发回滚，且回滚后哈希与参考一致。
- replay v9 往返测试。
- `InputSamplerTest`：调用 `resetBaseline` 后，仍物理按住的键补发按下边沿。
- net_duel_sync_test 的重连用例扩展：断线时按住方向键和普攻，重连后第一帧输入被接受，角色继续移动和攻击，双方哈希一致。

7c：
- `KeyBindingsTest`：
  - 序列化往返；
  - 重复或未知键被拒绝并回退到默认；
- HUD 翻页逻辑（纯数据部分）：页的行数来自配置；切页时按住的按钮先发松开。

**通用关卡**（原定子提交验收要求；翻页截图项尚未完成，见“实施差异”）

1. 配置转换，以及反例检查；
2. headless Release 和 Debug 全部通过；
3. `check_rules.ps1` 结果为 0；
4. `compare-scenario --all` 74/74，7a 和 7b 都要求逐字节一致；
5. `run-ai-room 2010101 --frames 3000` 胜利帧 108；
6. `cmake --build AxmolFighter-Server/battle/build` 通过，`battle_tests` 全部通过；
7. 在 `AxmolFighter-Server/game` 运行 `cargo test --workspace`；
8. 客户端 `pwsh build.ps1 -Platform osx` 构建通过；
9. 协议不改，不需要重新生成 proto；
10. 7c 额外要求：手机界面的 designer 截图检查。

## 7. 已实施选择

1. **觉醒按钮**：sim 暂不支持 Awaken，放占位、默认隐藏。
2. **改键界面**：本阶段只做持久化和读取校验，改键界面留到设置界面统一做。
3. **断线期间的待发输入**：全部丢弃，以快照为准（§2）。
