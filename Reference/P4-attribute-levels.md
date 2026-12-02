# P4 属性等级补全与零级固定属性

## 数据来源与决策

- `heiyue/src/imports/table/other_level_limit.lua:7-10` 的默认行 `lv_max = 150` 是当前英雄上限。
- `heiyue/src/imports/table/entity_attribute.lua` 的 10000/20000/30000/40000 分段只有起始行与 +1/+2 系数行；它们不是完整的逐级属性表。职业分段在 `TableAnnotations.attribute.heroProfiles` 中显式列出，不从 id 位数推断职业。
- `heiyue/src/db/DBEntity.lua:59-90` 给出百级系数的分段插值。按本次用户确认，将这一系数插值用于英雄；英雄列不做怪物的 HP/base_damage 对调、skill_hurt 或怪物命中次数缩放。令 `q=floor(level/100)`、`r=level%100`，每列为 `floor(base + (q==0 ? next*r/100 : current+(next-current)*r/100))`。整数分子计算后向下取整，避免浮点插值边界误差。
- 导入器生成每个职业分段的 1..150 行，运行期仍按 P4 的 `attributeProfileId + level` 精确查找。当前四段相同：1 级 HP/ATK 为 7825/1186；100 级与 150 级为 386560/39460。+1/+2 原为系数，因此这两级也会更正，不保留旧的系数直读行为。
- 游戏服在构造任何参战者描述前拒绝 `level < 1 || level > 150`，英文日志包含角色 id 与等级。沿用决斗创建失败的响应码 -1；不分配战斗 id、不发送 BattleCreateReq。42/37 都在完整支持范围内，现有测试保留这两个合法等级，并增加两端与越界测试。战斗服原有缺属性行拒绝仍保留。

## 零级角色

- `heiyue/src/scene/FightScene.lua:1527-1550` 明确说明只填写小怪/精英/Boss 等级，其余默认 0；Machine/Athena/Crystal 跟随小怪，矿类保留 0。
- `heiyue/src/module/entity/EntityRole.lua:824-830` 将非英雄、非召唤角色的实际等级传给属性读取；`EntityAttribute.lua:123-139` 读取分段并乘属性倍率。
- 原 `DBEntity.lua:72-85` 在等级 0 不创建 nextData、却读取 nextData；其 HP 分支还会查 skill_hurt[0]，base_damage 会除以起始行的零 player_hit_number。因此参考实现没有可执行的零级插值结果，不能声称复现了一个有效结果。
- 本次将所有非英雄角色的零级显式定义为固定属性：读取 `attributeProfileId` 起始行的原始列，再乘 `attributeRate`，不交换 HP/base_damage、不插值、不查询 skill_hurt。配置已经提供该行，无需按矿 id 写分支。全量打包还发现普通怪物等房间记录也存在 347 个零级引用，因此该规则以等级为依据，覆盖全部非英雄零级角色，并保留可由玩法追加等级的源配置。正等级仍使用原有怪物插值；转换器检查所需属性端点、playerHitNumber 与 skill_hurt；零级角色必须有固定属性行。

## 验证

- 配置导入写出 625 行：4 个英雄分段各 151 行（含起始行），加上原来的怪物系数行。配置打包成功，schemaHash=14741921307357814941；转换器 selftest 在 Tools 目录执行全部通过。
- 增加完整 1..150 等级、职业分段偏移、缺失行、零级固定属性与转换器负例覆盖。遍历当前房间配置，实际检查到 84 个含无等级档位角色的房间（不只任务中估计的约 47 个），Debug 无属性读取断言。
- Rust `cargo test --workspace` 通过（2+41+32+21 = 96 项测试，零失败）。决斗 42/37 级用例保留，因为它们现在都在受支持范围。
- `check_rules.ps1` exit 0；战斗服构建与 battle_tests exit 0。使用独立 `build_attr/release` 与 `build_attr/debug`：Release 487/487、258181 条断言通过；Debug 488/488、258182 条断言通过。少数原测试依赖系数直读的英雄属性，已更新数值断言；受击中断用例显式设置足够 HP，保持其非致死受击的测试前提。
- `mugen_sim_cli compare-scenario --all` 在 TestsHeadless 目录执行，重生 74 份 golden 后 exit 0。下表记录重生前的预期差异；CMD/MP/RCD 已先入仓且无摘要差分，因此本表可归于属性等级补全。

### 黄金摘要差异

所有场景的英雄 1 级 HP 均从系数直读的 382560 变为插值后的 7825；ATK/DEF 从 38660 变为 1186。仅移动/状态场景只变最终 HP；命中场景变化包括伤害数值与目标最终 HP；依赖攻击/生命百分比的 Buff 随新基础属性缩放。下表 errors 为比较器的差异计数，不是运行异常。

| 场景 | min/max errors | 变化说明（首个差异） |
|---|---:|---|
| class1_swordman | 53/53 | 帧 41 伤害 13811→695 / 20716→1042；动作行数不变 |
| class1_move | 1/1 | 仅英雄最终 HP 382560→7825 |
| class1_a_dummy | 14/14 | 帧 58 伤害 11838→595 / 17757→893；行数不变 |
| class1_superarmor | 1/1 | 仅英雄最终 HP |
| class2_ranger | 69/69 | 帧 39 伤害 13811→695 / 20716→1042；行数不变 |
| class4_mage | 154/154 | 帧 41 伤害 13811→695 / 20716→1042；行数不变 |
| copy_room_class1 | 5/49 | 帧 416 普攻伤害降低；max 不再在原帧击杀，后续事件随存活变化（638→666 行） |
| buff_dot | 57/57 | 帧 8 周期 HP 变化 -40→-2，按新属性缩放；行数不变 |
| buff_heal_shield | 24/24 | 帧 58 伤害 11838→595 / 17757→893；护盾/治疗结果受 HP 和伤害影响（258→256 行） |
| buff_damagehurt | 7/7 | 12785→643 / 19177→965，伤害倍率作用于新攻击 |
| buff_damagehurt2 | 7/7 | 12429→625 / 18644→938，伤害倍率作用于新攻击 |
| buff_damagecrit | 7/7 | 11838→595 / 20124→1012，暴击倍率作用于新攻击 |
| buff_crit | 7/7 | 11838→595 / 17757→893 |
| buff_fall | 7/7 | 10654→536 / 15981→804 |
| buff_hit | 7/7 | 11838→595 / 17757→893 |
| buff_ghostwalk | 1/1 | 仅英雄最终 HP |
| buff_superblind | 7/7 | 11838→595 / 17757→893 |
| buff_breakarmor | 7/7 | 11838→595 / 17757→893 |
| buff_damagereduction | 7/7 | 9470→476 / 14205→714，减伤作用于新伤害 |
| buff_starshield | 7/7 | 23676→1191 / 35514→1787，倍率作用于新伤害 |
| buff_dodge | 7/7 | 11838→595 / 17757→893 |
| buff_avoidcrit | 7/7 | 11838→595 / 17757→893 |
| buff_invincible | 4/4 | 11838→595 / 17757→893；许可/无敌事件行数不变 |
| buff_hplock | 7/7 | 11838→595 / 17757→893；HP 阈值随基础值变化 |
| buff_damagehploss | 12/12 | 帧 8 周期 HP 变化 -40→-2；行数不变 |
| buff_damagetypegradation | 7/7 | 11838→595 / 17757→893 |
| buff_control | 5/5 | 帧 348 伤害 11838→595 / 17757→893；控制事件行数不变 |
| buff_speed | 1/1 | 仅英雄最终 HP |
| buff_speedstep | 1/1 | 仅英雄最终 HP |
| buff_separate | 1/1 | 仅英雄最终 HP |
| buff_spawn | 41/41 | 帧 95 伤害 11364→571 / 17046→857；召唤/事件行数不变 |
| buff_remove | 4/4 | 帧 68 HP 变化 -3947→-199；行数不变 |
| buff_immune | 5/5 | 帧 8 HP 变化 -3947→-199；行数不变 |
| buff_marker | 1/1 | 仅英雄最终 HP |
| copy101_complete | 319/344 | 帧 26 伤害 13811→695；敌人不再按旧伤害时序死亡，流程继续到更多帧（246/224→445 行） |
| defense_wave | 1/1 | 仅英雄最终 HP |
| command_class1 | 1/1 | 仅英雄最终 HP |

已用 `mugen_sim_cli run-summary --scenario <name> --crit min|max --output data/golden_summaries/<name>.<crit>.summary` 重生全部 74 份 golden，并纳入 ATTR 客户端提交。
