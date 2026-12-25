# heiyue 战斗运行时基准

> 本文记录黑月（Cocos2d-x Lua）战斗运行时中可从现有参考文档及其明确引用的 Lua 源核实的语义，供后续逐项对照 `mugen`。本文保留原路径以维持现有引用。
> Lua 路径均相对 `heiyue/src/`，行号对应当前参考快照。**未确认**表示 Lua 证据不足，尤其是行为落在 C++ 引擎侧时；不以推测补齐。
> 相关资料：[结构](heiyue-结构.md)、[战斗配置](heiyue-战斗配置.md)、[AI 与行为树](heiyue-AI与行为树.md)。本文关注战斗运行时，不展开 UI/养成系统。

## 1. 范围与阅读规则

- 逻辑帧为 30 Hz，`LOGIC_DT = ENCRYPT_CONST._0_03333332`；时间参数多数以毫秒保存，逻辑更新传入秒制 `delta`。`scene/GameManager.lua:10,128-148`；见[结构 §4](heiyue-结构.md#4-帧循环)。
- 快速定位：帧推进看 §2；输入与技能看 §3；动作时间轴看 §4；命中看 §5；伤害和资源看 §6；受击状态看 §7；Buff、位移、暂停和同步看 §8–10。
- `slot` 是技能槽字符串（如 `A`、`B`、`1+`）；`skillBase` 是当前或已预约的 `SkillBase`。槽位构造见 `module/skill/SkillPool.lua:57-90`，事件映射见 `module/entity/EntityManager.lua:69-99`。

## 2. 帧调度与实体状态

### 2.1 一帧的调用顺序

逻辑帧由 `GameManager:logicUpdate` 驱动：网络前置处理 → 逻辑定时器 → `SceneManagerExternal:afterFixUpdate` → 输入更新 → `LayerManager` → `LayerMap`。本地战斗直接更新地图；联机由 `SyncManager:update` 消费同步帧，再调用 `updateMap`。地图实体层每帧依次更新 `EntityManager`、Scene、Sound，最后执行 C++ `AECollision:update`。因此碰撞回调在这一轮全部实体更新之后发生。`scene/GameManager.lua:128-148`；`module/layer/LayerMap.lua:42-50`；`module/map/MapEntity.lua:76-85`。

`EntityManager:update` 按 Role → Effect → Npc → Model → Obstacle → CityRole → Pet → Goods → Portal 顺序分组更新。遍历开始时固定当轮上界，追加实体不会在追加的这一轮更新。销毁对象在组遍历期间清理，临时下场角色通过 BufferList 暂存。`module/entity/EntityManager.lua:229-436`。

`EntityRole:update` 的先后顺序是：SkillPool/CD → 神器与 AI 技能 → BuffPool → SpecialAbilityPool → 伤害数字/连击 → 资源与召唤、冻结、定身、曝气、狂暴计时 → AI → 表现及状态检查 → `EntityBase:update` → 校验。`module/entity/EntityRole.lua:1049-1129`。Buff、冷却、能量回复和 AI 更新发生在 EntityBase 的冻结短路之前。

### 2.2 冻结与定身

`EntityBase:update` 遇到 `bFreeze` 或 `bStatic` 立即返回，不处理控制事件、行为树或组件更新；角色在此之前执行的 SkillPool、Buff、SpecialAbility、AI 和各计时仍照常推进。故冻结期间攻击动作、位移和碰撞组件暂停，但 Buff/CD 并未整体冻结。`module/entity/EntityBase.lua:167-189`；`module/entity/EntityRole.lua:1052-1127`。

角色冻结和定身计时分别在 `dealWithFreeze`、`dealWithStatic` 中按 `delta*1000` 递减。`module/entity/EntityRole.lua:2436-2444`。特效则先调用 `EntityBase:update`，之后才递减自己的冻结计时；新命中的冻结因此在该特效下一次更新时影响其基础更新。`module/entity/EntityEffect.lua:274-302`。计时用秒还是毫秒在调用处经转换；引擎渲染/相机冻结的完整时序未确认。

### 2.3 角色状态位

`eEntityStatus` 是可组合的位状态。`dealWithStatus` 是外部切换入口：进入 Hit 会重置为 Idle|Hit、写 hit_id、hit_counts=1、清速度并初始化受击保护；Attack 是 OR 入位；Death 覆盖状态；Walk/Run/Patrol/Chase/Alert 受当前状态限制。`module/entity/EntityRole.lua:2055-2123`。

受击状态集合包含 Hit、HitSwitch、HitUp、HitDown、HitFloor、GetUp；可挣脱集合不含 GetUp。`module/entity/EntityRole.lua:1842-1854`。ROLE 行为树按 Death、Wake/GetUp、各受击、Attack、移动、Idle 等优先级选分支，细目见[AI 文档 §A.6](heiyue-AI与行为树.md#a6-role-树生效版本完整子节点顺序)。Condition 离开时清理状态位的规则在 `ConditionBase`/各 `Condition*` 中；C++ 组合节点的抢占时机以[AI 文档 §A.3](heiyue-AI与行为树.md#a3-tick-语义)已核实内容为准。

## 3. 输入与技能管线

### 3.1 输入、事件和预约

`ControlManager:update` 产生摇杆移动和按住普攻连打等事件；`onControlEvent` 先做搓招识别，再调用 `SyncManager:checkSwallowControl`。单机事件交给 `EntityManager:onControlEvent`，联机事件进入输入收集队列。`module/touch/ControlManager.lua:419,711-830`；`module/scene/SceneManagerExternal.lua:46`；`module/sync/SyncManager.lua:490-545`。

`EntityRole:dealWithEvent` 先检查能否控制、可控特效、传送推挤等条件，再将攻击类事件交给 `SkillPool:dealWithButton`。`module/entity/EntityRole.lua:2131-2187,2359-2386`。搓招识别由方向序列进度和等待超时构成；匹配后映射到 `CTR_JOY*` 事件。`ControlManager.lua:711-802`。

`dealWithButton` 处理抬起事件（蓄力标志）、冲刺普攻、搓招槽及曝气槽，然后调用 `presetSkill`。搓招技能不存在或不能施放时回退普攻。`module/skill/SkillPool.lua:268-353`。

### 3.2 预约与 commit 分离

`presetSkill` 先按槽位、连携位置、技能模式和 `next_skill` 找候选，检查 `isAllowCast`，再把候选放到 `pSkillBase` 或当前技能的 `pNextSkillBase`。当前技能不存在时立即设为当前技能；允许打断且优先级足够时可以立即替换；否则缓存为下一招，等待动作到达中断窗口。`module/skill/SkillPool.lua:361-432`；优先级比较 `module/skill/SkillBase.lua:502-510`。

这一步是**预约**，不是扣费和正式施放。真正 commit 发生于 ROLE 攻击子树进入 `ConditionAttackPipe`，调用 `dealWithCastPipeBegan`，再由 `SkillBase:castBegan` 开始冷却、消耗资源、选择方向/pipe 并发出 cast 事件。进入/退出钩子和事件顺序见 `SkillPool.lua:555-623`、`SkillBase:castBegan`（`SkillBase.lua:818-900`）。未能确认的确切状态清理由行为树条件退出负责，参见 AI 文档。

技能池以 slot / 连携索引 / mode / step 建树，挂到 ROLE 的攻击节点；每个 step 可有释放次数 pipe 和按下/抬起分支，方向索引选择动作序列。`module/skill/SkillPool.lua:57-90,672-914`；[AI 文档 §A.7](heiyue-AI与行为树.md#a7-攻击子树注入技能--行为树)。施放准入还包含受击可挣脱限制、沉默/眩晕、槽禁用、冷却、MP/EP/晶体，以及自动释放时的 SkillAi 条件。`module/skill/SkillBase.lua:424-480`；`module/skill/SkillAi.lua:44-137`。

## 4. 动作时间轴与攻击对象

### 4.1 AttackRole 时间轴

`AttackRole` 读取 `action_attack`。动作帧间隔为 `1000*LOGIC_DT/(aciton_scale_time*ActionScale)`，动作累计时间按 `delta*1000` 增长；配置第 N 帧在 `fTime >= fInterval*N` 时触发。`module/behaviortree/actions/AttackRole.lua:36-52,180-269`；`ActionBase.lua:104-109`。

进入动作时设置可打断标志、方向/瞬移位置、Spine 动画和速率，重置并设置位移，添加动作期间 Buff，并处理残影、提示及音效。退出时恢复速率、位移和打断标志，移除动作 Buff。`AttackRole.lua:180-344`。

每次 execute 的顺序固定为：必杀演出冻结 → 动作完成/延时 → 受击保护 → 普通中断 → 扩展中断 → 控制 → 按帧出特效 → 震屏 → 变身 → 定身。`AttackRole.lua:349-371`。普通中断从 `interrupt_frame` 之后开放；缓存下一招满足同槽或优先级时切换，或响应 Run。扩展中断受 `interrupt_extra_frame` 和忽略优先级控制位约束。`AttackRole.lua:390-482`。

### 4.2 攻击对象及特效

角色动作按 `effect_frames` 生成 `EntityEffect`，设置位置/跟随、技能 id/槽/属性来源、创建者类别和方向，再进入特效。技能伤害读取所属角色属性，特效共享所属角色属性对象。`AttackRole.lua:487-534`；`EntityEffect.lua:118,312-317`。

特效自身由 `entity_effect.action_ids` 建成连续 AttackEffect 序列，结束后 ActionDestroy；动作可移动特效、生成子特效、震屏或召唤。`EntityEffect.lua:332-346`；`AttackEffect.lua:81-199`。`auto_release` 决定随动作结束销毁、跟随角色生命周期或按命中条件回收；各配置语义见[战斗配置 §4.2](heiyue-战斗配置.md#42-entity_effect--entity_effect2特效实体)。

## 5. 碰撞与命中

### 5.1 碰撞采样

`ComponentCollision:update` 将 Spine 当前动作/时间及缩放映射为碰撞顶点；投影位置使用 `(x, y+z)`，碰撞框来自 Spine collider attachment。`module/component/ComponentCollision.lua:30-45`；预读来源 `util/engine/SpineManager.lua:135`。C++ `AECollision:update` 在实体更新后执行；C++ 碰撞几何细节及阵营过滤具体规则**未确认**。

Lua 再按深度检查 `abs(z_self-z_other) < radius_self+radius_other`；不满足时，若此前处于接触状态则发 End。按 tag 维护 None/Began/Continue/End，记录接触点。联机时，注册与碰撞处于同一同步帧则丢弃该回调。`ComponentCollision.lua:47-58,73-132`。

### 5.2 命中阶段

特效碰撞分派先判断有效实体、释放者及阵营，再按 `hit_target` 处理敌我、友方 Buff/debuff、障碍和水晶。`module/entity/EntityEffect.lua:348-394`。敌方路径调用 `dealWithHitX`，若目标不在闪避技能中再施 debuff；友方路径可以加 Buff/触发友方碰撞能力。

`dealWithHitX` 的次序：过滤已销毁/间隔/无 hit_id/次数达到/死亡或不可受击 → 单次型按目标 tag 去重 → `iHitCount++` → 技能闪避 → 属性闪避（仅角色且非必中）→ 攻击方 BEFORE_HIT → 受击方 `dealWithBeHitBefore` → 若允许且 `hit_type != -1`，依次攻击方命中开始、计算伤害及受击开始、怒气、受击结束、攻击方命中结束 → 清理临时字段 → 生成命中特效。`module/entity/EntityEffect.lua:721-785`。

`dealWithBeHitBefore` 会拒绝不可受击/部分死亡、起身或状态条件不符的目标，触发 BEFORE_TOBEHIT；`hit_condition` 0/1/2 分别排除地面/浮空/两者。`module/entity/EntityRole.lua:3039-3103`。`hit_type=-1` 不计算伤害或硬直，但命中回调仍可完成前置钩子。

### 5.3 hit_interval 边界

- `hit_interval == -1`：每个目标只处理一次，并受 `hit_counts` 目标数上限限制。
- 正间隔：不按目标去重；`fHitInterval` 在特效更新时递减。`iHitCount` 在下一轮特效更新开始清零，因此一轮碰撞可命中多个对象；`hit_counts` 实际表现为单轮命中上限。该“每轮”语义是否为设计意图**未确认**。
- 命中间隔等于 0 或 nil 时的全体行为组合未确认。命中计数重置及判定见 `EntityEffect.lua:274-278,721-745`；自动回收的 hit_counts 边界见 `EntityEffect.lua:633-652`。

## 6. 伤害、HP 与能量

### 6.1 技能伤害公式

`EntityRole:dealWithBeHitBegan` 先算技能等级加成，再调用 `SkillHurt:calculateDamage`。`SKILL_HURT_DEFAULT_ADDITION` 当前为 0，故该 addition 项在此常量下为零。`module/entity/EntityRole.lua:3129-3166`；`module/skill/SkillHurt.lua:19-28`。

1. `hurt_type` 选物理 ATK/DEF、魔法 MATK/MDEF、自适应较高攻击，或真伤（rate=1）。
2. PVP 对 atk/def 乘各自 PvpATK/PvpDef 后取整；真伤分支没有设置 atk/def，却仍进入 PVP 缩放，因此存在 nil 算术风险，属于源代码可疑缺陷，尚未确认是否由运行场景规避。`SkillHurt.lua:114-149`。
3. 非真伤防御率为 `atk/(atk+def)`，分母为零则 0。标准伤害：英雄 `ATK + skill_hurt[level].hurt`；召唤物递归取最终主人；其它角色 `BasicHurt + skill_hurt[max(1,floor(level/10))].monster_hurt`。`SkillHurt.lua:41-67,212-215`。
4. 乘 hurt_rate 或 PVP hurt_rate、技能等级 addition；暴击率 clamp 到 0.01–1，暴伤倍率 clamp 到 1.5–2.5，使用同步随机数抽取。`SkillHurt.lua:150-191,217-245`。
5. 乘 `(1+ADD_HURT)*(1-AVOID_HURT)`；神器或能力触发再乘 `(1+ADD_ARTIFACT_HIT)`；乘 0.99–1.01 随机浮动，非负后向下取整。`SkillHurt.lua:193-208`。

没有元素克制项，也没有最小伤害；0 伤害仍可进入受击流程。随机调用顺序包括闪避、暴击、浮动，Buff 等触发也可能消耗随机数，联机需保持一致。`EntityEffect.lua:749-765`；`SkillHurt.lua:188-203`。

### 6.2 扣血与恢复

伤害通过 `modifyHp(-hurt,effect)`；受击无效时不扣血，HP 许可不通过时不扣血但可走显示路径。护盾先按 ShieldConsumeScale 吸收，之后 HP 限制在 `[0,maxHp]` 并受 HpLock 约束。死亡前触发 BEFORE_DEATH，免死类规则可以介入。`module/entity/EntityRole.lua:1510-1578`；触发计算见 `EntityRole.lua:3177-3200`。

有 EP/TP 替代 HP 的 Buff 时伤害可转扣对应资源。DOT 的 `calculateBuffDamage` 不计防御、暴击或浮动；`dealBuffDamage` 将其值传给 `modifyHp`，实际符号由参数/实现决定，不能仅凭函数名断言配置必须为负。`SkillHurt.lua:82-97`；`EntityRole.lua:3344-3348`。

非曝气时攻击命中按 effect.energy 与 EPRecoveryScale 回 EP，打 Boss 倍率 1.5；受击方按伤害占最大 HP 比例和常量回 EP。连击经验由 effect.combo_exp 乘 ParameterExp 加到攻击方。`EntityRole.lua:2932-2941,3305-3316`。

## 7. 受击状态机、硬直与浮空

非霸体命中按配置冻结特效/攻击者，并可延迟冻结受击者；受击者朝向攻击来源。硬直时间通常取 `stiff_time*(1+ADD_FLOOR_TM)`；角色 `hit_stiff_time` 配置存在时覆盖。`module/entity/EntityRole.lua:3129-3136,3214-3243`。

霸体路径只处理扣血和受击保护，不执行通常的冻结/朝向/状态切换；地面死亡可转入 Death。非霸体若已处于受击状态，会更新 hit_id；rigidity 耗尽时 hit_counts 增加，并更新受击保护。若尚未受击，先强制打断当前技能，再进入 Hit；死亡则转 Death。`EntityRole.lua:3202-3273`。

`rigidity` 是浮空余量：命中削减后归零会触发浮空保护逻辑；`weight * hit_counts` 下调垂直速度。`EntityRole.lua:2413-2434`。`entity_role.weight`、`skill_hit.hit_rigidity` 的配合见[战斗配置 §4.1/§1.2](heiyue-战斗配置.md#12-skill_hit打击数据)。受击 Action 依据 hit_type、位移及计时推进 Hit → HitUp/HitDown → HitFloor → GetUp → Wake；具体每类 Action 的完整边界见[AI 文档 §A.8](heiyue-AI与行为树.md#a8-叶子动作类全部)。Wake 的免击窗口源自 `dealWithBeHitBefore` 对 Wake 的拒绝（`EntityRole.lua:3064-3065`）。

## 8. Buff 与特殊能力

BuffPool 按逻辑实体更新；`addBuff` 先检查逻辑启用、免疫/CD/状态/区域，再按概率创建或对同 rule/sub_type 实例应用优先级重置。重复概率可按当前层数放大。`module/buff/BuffPool.lua:368-442`。

`BuffBase:update` 处理死亡、监听、激活、结束和间隔/次数；计时采用传入 delta 并以 FixPoint 累加。重复添加 reset_type 0–3 分别不变/重置次数和间隔组合；4–7 叠层并按配置重置次数或间隔。叠层受 repeat_max 限制，移除层数会发 EXIT，归零时退出。`module/buff/BuffBase.lua:217-267,269-325,337-389`。完整字段含义与 rule 分类见[战斗配置 §3](heiyue-战斗配置.md#3-buff)。

技能、动作、命中和受击过程通过 BFEvent 钩子连接 BuffPool；特殊能力池独立更新，并在 cast/hit 等事件点触发。能力钩子入口见 `SkillPool.lua:555-623`、`EntityRole.lua:3291-3326`；完整特殊能力配置见[战斗配置 §3.4](heiyue-战斗配置.md#34-specialability_base特殊能力与-buff-平级)。Buff 的精确计时起点与首 tick 是否立即发生，随分支和配置而异；对所有类统一的起点**未确认**。

## 9. 位移、暂停与房间

`ComponentDisplacement:setDisplacement` 读取 action_displacement，设置 X/Y/Z 初速、各轴持续时间、加速度、重力和反弹；X/Z 方向结合实体朝向。追踪位移会按扇形选目标并据距离/速度构造时长。`module/component/ComponentDisplacement.lua:538-601`。动作进入时设置位移，结束/退出时重置；碰墙、刹车、落地事件由 `ActionAttack`/`AttackRole` 决定继续、停边或结束。`AttackRole.lua:180-269`；`ActionAttack.lua:73-105`。

全屏冻结使用 `CameraManager:startFreeze`；角色定身与受击冻结则分别落在 `bStatic`/`bFreeze` 短路。三者是否共享相同帧时长或覆盖规则**未确认**。

### 9.1 房间状态和胜负

`setExpectRoomState` 将目标状态加入队列；`updateCheckRoom` 等待 `ROOM_STATE_INTERNAL` 并询问 StoryManager，计时完成后才切换状态并调用对应状态函数；已记录的状态不会重复入队。`scene/GameScene.lua:245-267,286-321`。FightScene 通常按 Init → Ready → Enter → Ready_Spine → Tip → Process 推进；Victory/Failure 后经 Balance、Finish、End 到 Room_End。Boss 警告演出期间会暂停角色和输入。`scene/FightScene.lua:1003-1096`。

- 普通房胜利条件是 `checkWipeOutEnemys()`；它检查 RoleGroup 中仍存在的敌方 Monster、Elite、Boss 及指定矿物类型，因此死亡角色在实体移除前仍可能阻止清场。`scene/FightScene.lua:1231-1263`。Process 中满足通关条件则进入 Victory；超时则 Failure。`FightScene.lua:879-904`。
- Clear 的限时来自 `map_stage.open_time`，清场通过；Survive 的时限来自 `battle_rule_param[1]`，到时或清场通过。`scene/game/PlotScene.lua:76-93,432-451`。
- Defense 将 `battle_rule_param` 解释为房间 id 列表，每个房间的怪物构成一波；清完当前波后若尚有后续波，启动倒计时，结束后递增波次并加载怪物，全部完成才通过。`helper/StageHelper.lua:124-146`；`PlotScene.lua:432-451,356-362`；`ui/view/UiFight/UiFightTypePlot.lua:480-495`。
- Chasm 的胜负条件**未确认**：`EnumBattleRule` 有 Chasm=4，但上述 `PlotScene:checkPassRoom` 未见该分支。`global/GlobalExcelEnum.lua:33`；`scene/game/PlotScene.lua:432-451`。
- 非普通房若处于 Process、有 Boss 且不在复活中，会检查 Boss 是否全部死亡；KO 时启动慢放、己方无敌并清理指定敌人。`FightScene.lua:813-838,1297-1310,1473-1514`。KO 慢放期间不进行普通胜负结算。`FightScene.lua:879-904`。

### 9.2 普通房过门

普通房 Victory 进入 Fight_End 后开门并启动自动传送；碰到传送门的条件是已到 Fight_End，且角色倒地（自动战斗可例外）。过门许可随后执行 `GameScene:executiveTransfer`：Room 类型切地图，Stage/Camp 等类型请求服务器转场。`scene/FightScene.lua:1061-1095,906-938,1367-1389`；`scene/GameScene.lua:429-483`。跨房间保留角色由 `is_pass_room` 控制。`scene/FightScene.lua:736-766`。

## 10. 联机与确定性

输入同步收集 `event_type`、`cur_frame`、量化角度、方向/按键类型及对应帧 HP；联机时输入被吞并进入队列。`module/sync/SyncManager.lua:490-545`。`processSyncFrame` 对待处理输入修正帧数，逐条执行帧操作、保存角色 HP、递增同步帧，然后调用地图更新回调；同步暂停计数在回调后处理。`SyncManager.lua:278-309`。

逻辑定时器联机只在新同步帧到达后推进；FixPoint 截断和同步种子随机数用于降低状态分歧。`trigger/LogicTimerTrigger.lua:14-27`；`util` 随机调用参见各命中/伤害位置。碰撞注册与发生同帧时延后一帧/丢弃该次事件的具体设计意图**未确认**；实现行为是 Lua 直接 return（`ComponentCollision.lua:47-57,82-88`）。

## 11. 端到端流程

```text
输入或 AI 决策
  → 控制事件（联机先收集，按同步帧执行）
  → dealWithButton / presetSkill：检查并预约当前技能或下一技能
  → ROLE 状态进入 Attack，行为树匹配技能槽、step、pipe、方向
  → castBegan：commit，扣资源、开 CD、执行技能事件
  → AttackRole 按动作时间轴运行，按帧生成 EntityEffect
  → 特效行为树和碰撞组件更新
  → 地图实体更新结束后 C++ 碰撞检测，Lua 做深度/阵营/目标筛选
  → 闪避与命中门槛 → 伤害/HP/EP → 受击状态与 Buff/能力事件
  → 下一逻辑帧继续动作、冷却、Buff、位移及同步推进
```

关键边界：预约和 commit 分离；实体冻结不等于其 SkillPool/Buff/资源计时冻结；碰撞回调晚于本轮实体更新；命中随机数调用顺序属于同步语义。

## 12. 证据索引与待核实项

| 主题 | 首要证据 | 待核实边界 |
|---|---|---|
| 调度与冻结 | `scene/GameManager.lua:128-148`；`module/map/MapEntity.lua:76-85`；`module/entity/EntityBase.lua:167-189` | 引擎暂停/相机冻结与逻辑冻结的对应关系 |
| 技能预约/提交 | `module/skill/SkillPool.lua:268-432,555-623`；`module/skill/SkillBase.lua:424-480,818-900` | 攻击节点结束时清理的完整 C++ 生命周期 |
| 动作时间轴 | `module/behaviortree/actions/AttackRole.lua:349-534`；`ActionBase.lua:104-109` | Spine 动画事件到逻辑帧的 C++ 细节 |
| 碰撞与深度 | `module/component/ComponentCollision.lua:30-132`；`module/map/MapEntity.lua:76-85` | C++ 碰撞过滤/几何及阵营规则 |
| hit_interval | `module/entity/EntityEffect.lua:274-302,721-745` | 正间隔下 `hit_counts` 按轮限制是否为预期；零值组合边界 |
| 伤害与 HP | `module/skill/SkillHurt.lua:108-208`；`module/entity/EntityRole.lua:3129-3200` | PVP 真伤 nil atk/def 风险是否被上层路径规避 |
| 受击/rigidity/weight | `module/entity/EntityRole.lua:3039-3103,3202-3273,2413-2434` | 特定击倒/保护动作的所有转移条件，参见 AI 文档动作索引 |
| Buff | `module/buff/BuffPool.lua:368-442`；`module/buff/BuffBase.lua:217-389` | 不同 execute_type/子类的统一计时起点与首 tick 细节 |
| 位移 | `module/component/ComponentDisplacement.lua:538-601`；`AttackRole.lua:180-269` | 位移积分和碰撞响应的 C++/组件内部完整细节 |
| 帧同步 | `module/sync/SyncManager.lua:278-309,490-545` | 帧长修正策略及各网络消息的服务端约束，需读协议/服务端材料 |

本轮按既有引用路径核对了上述运行时 Lua。C++ 行为、被引用路径未提供的服务端协议约束，以及表中未逐项核对的数据语义均保持**未确认**；不据此推导额外结论。
