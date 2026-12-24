# AxmolFighter-Tools 当前差异只读审计（C3 归档）

> **性质声明：** 本文是 2026-12-24 对 `AxmolFighter-Tools` 当前工作树差异的独立只读审计，仅新增本文件；未执行 `git add`、提交、推送，未修改任何源码、配置、测试、生成物或既有资料，未运行构建、converter、测试、pack、verify、Import 或任何生成命令，未扫描 `heiyue/src`。本文不是提交授权，也不改变 C3 Gate 1 未通过、C4 Gate 0 `BLOCKED` 的状态。

依据：[归档提交前指纹与差异清单](归档提交前指纹与差异清单.md)、[归档锚点执行前复核](归档锚点执行前复核.md)、[迁移与拆除方案](迁移与拆除方案.md)、[C4 首批清理候选方案](../C4/首批清理候选方案.md)、[C4 批次可实施性最终检查表](../C4/批次可实施性最终检查表.md)、[C4 旧 Lua 与 D22 工具消费者证据表](../C4/旧Lua与D22工具消费者证据表.md)。

## 0. 结论先行

1. **`AxmolFighter-Tools` 当前差异整体属于 C3 转换器/校验/测试及转换器文档同步。** 共 14 个已跟踪修改 + 1 个未跟踪新增；`git diff --stat` 为 14 files，+556/−209，与既有 C3 差异清单逐项一致。
2. **未发现 D22 工具变更。** `spine_export/`、`gen_battle_tables.lua`、`protoc/`、`config_converter/main.cpp`（含 scaffold 路径）、`README.md`、`run_*.ps1` 均无 diff；D22 入口和脚本未删除、未改写。
3. **未发现 C4 批次式清理。** 没有文件删除；两份旧 Lua 原件（在 Config 仓）、D16 字段、历史 SQL、协议 reserved、旧 CD 负向断言、`removeRows`/`NoopArtifact`/`BuffSealSkill` 等保护标记均未被本仓 diff 删除或削弱。删除旧 artifact 归档校验和两条旧 CD 规则分支属于 C3 已登记的旧双槽退场与旧 CD 限定退役配套，不是新的 C4 清理批。
4. **未跟踪文件 `config_converter/WeaponValidationTest.cpp` 是合法 C3 新增测试，不是临时文件。** 它已登记到 `CMakeLists.txt` 且在 `LowerValidateTest.cpp` 中被调用；获批归档提交时应随 Tools C3 变更纳入，不应删除或忽略。
5. **变更会改变生成物，且相关生成物已登记并处于预期脏状态。** `TableAnnotations.lua` 影响 Config 导入表，`SkillLower`/`Lower`/`BuffLower`/`AbilityLower` 等影响 `config.bin` 与 `lower_report.txt`；这些产物位于 Config 与 Client `Content`，不在 Tools 仓内。当前路径和指纹与 C3 文档登记一致。本审计未重新运行转换器，不证明生成物可由当前输入逐字节复现。
6. **本审计未发现 Tools 中夹带临时/构建产物。** 只有被 `.gitignore` 忽略的 `.DS_Store`、`build/`、`config_converter/build/`，均未跟踪、未暂存；不应纳入提交。

## 1. 当前快照与只读核对

| 项目 | 实测结果 |
|---|---|
| 仓库 | `AxmolFighter-Tools` |
| 分支 / HEAD | `main` / `d4d81b8923f9f491d59ff5eb48d12a8b1ec7c7b1` |
| 工作树 | 脏：14 M + 1 ??（无 D、无 R、无其他未跟踪文件） |
| 暂存区 | 空（无 staged 改动） |
| `git diff --stat` | 14 files changed, 556 insertions(+), 209 deletions(-) |
| `git diff --diff-filter=D --name-status` | 空 |
| `git diff --check` | 无输出，退出码 0 |
| 既有登记一致性 | 文件集合与 `归档提交前指纹与差异清单.md:87-90`、`归档锚点执行前复核.md:28,69` 一致 |

已跟踪修改（14）：

- `AGENTS.md`
- `config_converter/CMakeLists.txt`
- `config_converter/ConfigFoundationLowerTest.cpp`
- `config_converter/LowerValidateTest.cpp`
- `config_converter/LuaReader.h`
- `config_converter/lower/AbilityLower.cpp`
- `config_converter/lower/BuffLower.cpp`
- `config_converter/lower/Lower.cpp`
- `config_converter/lower/LowerBuffShared.cpp`
- `config_converter/lower/SkillLower.cpp`
- `config_converter/script/migrate/import/TableAnnotations.lua`
- `config_converter/source/BuffRules.h`
- `config_converter/source/SourceRefs.h`
- `config_converter/source/SourceTables.h`

未跟踪新增（1）：

- `config_converter/WeaponValidationTest.cpp`

## 2. 逐文件分类

### 2.1 C3 converter / validation 变更

| 文件 | 差异要点 | 分类与判断 |
|---|---|---|
| `config_converter/LuaReader.h` | 拆分 `readTable` / 新增 `readRows`（L23-38），文件输入与内存样例共用字段读取、判重、排序；新增 `WeaponKey` 集合与重复 `id/classId` 报错（L54,L94-96）；dofile 失败时统一清空错误与行 | C3 转换器读取/校验配套；`WeaponValidationTest` 与 `ConfigFoundationLowerTest` 依赖该入口 |
| `config_converter/source/SourceTables.h` | 新增 `SkillCueConfig`（L81-91）及 `skill_cue` 源表注册（L818），不直接进入序列化表，由 `SkillLower` 消费 | C3 标准技能 cue 配置输入 |
| `config_converter/source/SourceRefs.h` | 新增 `skill_cue` 对 `skill` 与 `arenaAiGate`/`autoAiGate` → `skill_ai` 的引用校验（L14-16） | C3 引用完整性校验 |
| `config_converter/lower/SkillLower.cpp` | 新增 `indexCues`（L33 起）：校验扩展 id/重复/`pvpInitialCdMs`/AI gate/有序 phase/kind/target；校验 `normalAiDisabled` 与 `skillAiId` 的互斥和存在性；lower 时写入 `pvpInitialCdMs`、`normalAiDisabled`、`arenaAiGate`、`autoAiGate`、`cues`（L170-178），调用共享 `validateSkillOpening` 并带上源定位信息（L181-187） | C3 skill_cue 降级与开局 CD/充能语义校验 |
| `config_converter/lower/Lower.cpp` | 引入 `WeaponRules.h`；移除旧 `validateArtifacts` 及其调用（原对 `archive.artifact`/`armament` 的旧双槽校验）；`validatePackedTables` 增加 `weapon::validationError` 和 `weapon` lowered 统计（L960-963） | C3 旧 artifact/armament 登记退场 + 新 `weapon` 归档校验；不是删除旧 Lua 文件或 D22 scaffold |
| `config_converter/lower/AbilityLower.cpp` | 事件 14 从 `TriggerPoint::ArtifactButton` 改为 `TriggerPoint::SkillAbility`（L33）；局部命名与 bucket 标签改为 `skill-ability`（L236）；序列化枚举值保持 65（测试断言） | C3 标准技能能力定向触发；不是旧事件/232/233/NoopArtifact 清理 |
| `config_converter/source/BuffRules.h` | 移除旧规则类名 `BuffUpdateArtifactCD` / `BuffResetArtifactCD`，规则名数组断言由 162 改为 160（L187） | C3 已登记的两条旧 CD 规则限定退役；A-1 保护基线的一部分，但该修改是既有 C3 diff，不是新 C4 清理 |
| `config_converter/lower/BuffLower.cpp` | 删除旧规则 `BuffUpdateArtifactCD` / `BuffResetArtifactCD` 的 lowering 分支及 `SkillScope::ArtifactSlots` 映射；保留 `NoopArtifact`、`BuffSealSkill`、`BuffCDArtifact`、`BuffDisableArt` 等保护面（当前仍见 L772,1095-1145,1522 等） | C3 旧 CD 限定退役；未删除 B-3 `NoopArtifact`/B-4 `BuffSealSkill`/RNG 保护内容 |
| `config_converter/lower/LowerBuffShared.cpp` | 仅将旧 artifact 条件注释改为“旧身份条件仍按事件携带标识/槽位降低”，无运行时代码改变 | C3 注释/历史口径同步 |
| `config_converter/script/migrate/import/TableAnnotations.lua` | 结构由直接 `return {...}` 改为 `local annotations = {...}; ...; return annotations`；`buff.removeRows` 8 个旧终点、8 条父节点 `paramValue` 覆盖（L73-91）；`buff_rule.removeRows` 5001/9001（L98）；`skill.whenSource/rows` 对 4 个哨兵 CD 行限定修正（L155-167）；新增 61 组 `skill` + `skill_leaf` 行（`addActive` L298，各 `addActive` 至 61 行） | C3 配置导入输入；旧 CD 终点与旧状态收尾、61 主动/61 新叶生成数据。导入产物见 §4 |
| `config_converter/source/BuffRules.h` / `Lower.cpp` 中仅删除旧代码 | 见上 | 不存在文件级 `D`；不构成 C4 删除批 |

### 2.2 C3 测试 / selftest 接入

| 文件 | 差异要点 | 分类与判断 |
|---|---|---|
| `config_converter/CMakeLists.txt` | `APP_SOURCES` 加入 `WeaponValidationTest.cpp`（L108） | C3 新增测试编入 converter selftest |
| `config_converter/ConfigFoundationLowerTest.cpp` | 新增 `checkSkillCues`（L60）与 `checkSkillOpening`（L152），覆盖 cue 读取/校验/降级、AI 策略、重复扩展、CD/充能边界，并在 `runConfigFoundationLowerTests` 调用（L493-494） | C3 转换器测试 |
| `config_converter/LowerValidateTest.cpp` | 声明并调用 `runWeaponValidationTests()`（L317,L327）；将 Ability event 测试从 Artifact 命名改为 `skillAbility` 并断言 `SkillAbility == 65`（L1289 起）；新增 `BuffUpdateArtifactCD`/`BuffResetArtifactCD` 旧类名必须被当作 unknown rule class 拒绝的负向断言（L1090-1100）；保留既有 `NoopArtifact`/旧事件保护测试 | C3 测试同步；A-1 负向断言未被删除，反而显式覆盖 |
| `config_converter/WeaponValidationTest.cpp`（??） | 新增武器联合键、重复键、二进制读写回读、`weapon::resolve` 默认/变体/职业开放与多项非法归档拒绝测试（函数 `runWeaponValidationTests` L47） | C3 新增测试（非临时文件），验证见 §3 |

### 2.3 文档变更

| 文件 | 差异要点 | 分类与判断 |
|---|---|---|
| `AGENTS.md` | 更新 Tables/Import 注册数量与 `weapon`/`skill_cue` 未注册说明、C3 setup4/snapshot31/replay27 与 WeaponSkill bit24、`MG_SOURCE_TABLES` 18 表、`MG_CONFIG_TABLES` 51 表、`weapon.lua`/`skill_cue.lua`/61 主动/`skill_cue` 降级与 K33000、历史 S4 证据边界、Buff 9329/9203/120/6 与 `buff_rule` 160 行口径 | C3 转换器文档同步；文中“959 PASS / pack verify / Content readback”是既有主会话记录文字，本只读审计未运行测试/打包，不能视为本轮复验。`AGENTS.md` 自身 SHA256 `b66a0be78f37fd738cbfec56380f9e1e1b2676d9a65f140d9b232c73e559ba21` |

### 2.4 明确排除项：D22、C4、临时文件

- **D22：** `spine_export/`、`gen_battle_tables.lua`、`protoc/`、`config_converter/main.cpp`、`config_converter/spine_box_export/`、`config_converter/run_*.ps1` 均无 diff；未发现 `setReplayPath`、离线入口、`scaffold`、`gen_battle_tables`、Spine 导出脚本或输出参数被修改。
- **C4：** 无文件删除；未触碰 Config 的 `armament.lua`/`artifact.lua` 原件；未改历史 SQL/protocol；未删 D16 字段或反射；`BuffLower.cpp` 仍保留 `NoopArtifact` 与 `BuffSealSkill`/RNG 保护内容；`TableAnnotations.lua:98` 的 `removeRows` 注解和 `LowerValidateTest.cpp:1090` 的负向断言均保留（后者还被加强）。`BuffLower.cpp`/`LowerValidateTest.cpp`/`TableAnnotations.lua` 是 C4 A-1 相邻保护面文件，但当前差异全部是既有 C3 限定退役和对应测试，不是 C4 新删除。
- **临时/构建：** 仅在 ignored 列表见 `.DS_Store`、`build/`、`config_converter/build/`；没有 `_tmp_*`、`*.log`、`*.bak`、`*.orig` 等未跟踪文件。`config_converter/logs_pack.txt` 等是已跟踪旧文件，未修改。

## 3. 未跟踪 `WeaponValidationTest.cpp` 核对

| 项目 | 结果 |
|---|---|
| 状态 | `?? config_converter/WeaponValidationTest.cpp`（未暂存） |
| 大小 / 行数 / mtime | 6,552 bytes；mtime 2026-12-23 21:45:40 |
| SHA256 | `66dd6d160a017fc7e62a164d98ca9e5159ccd1ffda641a64e7ddd3ad62d3274c` |
| 职责 | 测试 `LuaReader::readRows<KeyByWeaponAndClass>` 的重复 `(id, baseClassId)` 拒绝与合法排序；测试 `weapon` 归档二进制回读和 `validateConfigSemantics`；测试 `weapon::resolve` 选择默认武器/正变体/已开放职业/关闭职业；对重复键、乱序、零 id、未知职业、缺根职业、职业不匹配、禁用职业、缺默认武器、缺资源、缺动画、无主动叶、关闭变体叶、Passive、basicAction、缺技能等 `validationError` 拒绝 |
| 接入关系 | `CMakeLists.txt:108` 编入 `config_converter` 的 `APP_SOURCES`；`LowerValidateTest.cpp:317,327` 声明并调用 `runWeaponValidationTests()`，随 converter selftest 执行 |
| 结论 | 属于 C3 新增测试，必须作为 Tools C3 归档内容审阅并纳入（获批后）；不是临时文件、日志或生成物。当前未编译/未运行，仅做静态内容与接入核对 |

## 4. 会改变的生成物及登记核对

Tools 当前 diff 没有自带生成物文件；但它会改变两个仓库的已生成/导入产物。均为既有 C3 工作树脏项，已登记，不在 Tools 仓内：

### 4.1 Config 导入表

`TableAnnotations.lua` 的改动会改变 Import 输出：

- 既有导入表（当前 `AxmolFighter-Config` 状态）：`table/buff.lua`、`table/buff_rule.lua`、`table/skill.lua`、`table/skill_leaf.lua` 为 M；`table/skill_cue.lua`、`table/weapon.lua` 为 ??（独立维护，非 Import 写入）。
- 与当前 Config diff 观察一致：`buff_rule.lua` 删除了 5001/9001 两条规则（对应 `TableAnnotations.lua:98`）；`skill.lua` +1525 行、`skill_leaf.lua` +1830 行，对应 61 个标准主动与 61 个新叶；`buff.lua` 的 8 个旧终点和 8 个父节点参数覆盖属于 `TableAnnotations.lua` 注记范围。
- 登记：`归档提交前指纹与差异清单.md:17,76-78` 记录 Config 5 M + 2 ??；`归档锚点执行前复核.md:68` 同列；`迁移与拆除方案.md:163-165` 说明 `TableAnnotations.lua` 再生 61 个标准定义与新叶及独立 `skill_cue.lua`。
- 限制：本审计未运行 Import，不能证明 Config 当前 4 个已改表逐字节等于当前 `TableAnnotations.lua` 的再生结果（尤其 `buff.lua` diff 较大），只确认变更范围/路径/登记关系；主会话提交前仍需按 C3 流程核对生成来源。

### 4.2 `Content/mugen/config` 产物

`SkillLower`/`Lower`/`BuffLower`/`AbilityLower` 等修改会改变 lowering/打包结果，当前 `AxmolFighter-Client/Content` 的已登记状态如下（本审计只读复核，未重跑）：

| 产物 | 当前状态 | 大小 | SHA256 | 登记 |
|---|---|---:|---|---|
| `mugen/config/config.bin` | M（仅两个 M 之一） | 21,622,522 | `e7e3439bfd391f6e93f0efd03da803d475b8fc930f1b38b2558b9717e77daf76` | 与 `归档提交前指纹与差异清单.md:31`、`归档锚点执行前复核.md:38` 一致 |
| `mugen/config/lower_report.txt` | M（仅两个 M 之一） | 43,569 | `6247acbbc8a475c9bda31c781ccb4007cf12e70538b48a727c01afca8ede43ce` | 与两文件登记一致；第 4 行 `schemaHash: 5751911566684968788` |
| `mugen/config/avatar.bin` | 未修改 | 15,696,394 | `fb197d46a3007556c0eda184f45edb402219308695fbe7569c7a8641b084bfeb` | 与 C3 登记一致（未换 avatar） |

只读观察 `lower_report.txt` 当前包含 `battle_buff: 9203 lowered`、`weapon: 244 lowered` 等行，未见 `BuffUpdateArtifactCD`/`BuffResetArtifactCD`、`scope=7` 或 `cdTarget=5` 字面命中；这与 Tools 移除旧规则/旧 artifact 校验的 C3 口径一致，但不代替重新 pack/verify 的结果。生成时间（config.bin/lower_report mtime 2026-12-23 21:56:51）晚于最近一次功能性 Tools 源码改动（`TableAnnotations.lua` 21:46:58；AGENTS 仅文档 22:06），只作为一致性线索，不证明输入-产物闭环。

### 4.3 结论

- **会改变生成物：是。** 影响 Config 导入表与 Client Content 的 `config.bin`/`lower_report.txt`。
- **是否已登记：是。** 相关路径和产物指纹已在 C3 归档资料中登记，当前状态与之相符。
- **Tools 仓内暂无未登记生成物。** Tools diff 中唯一非跟踪项是源码测试 `WeaponValidationTest.cpp`，已在 CMake/测试调用链登记。

## 5. 对归档提交的只读意见

1. `AxmolFighter-Tools` 当前差异可归入 C3 转换器/校验/测试/文档范围；没有发现需要回退的 D22、C4 清理或临时文件。
2. 归档提交获批后，Tools 需纳入 14 个已修改文件 + `config_converter/WeaponValidationTest.cpp` 这一个新增文件；不得遗漏该新增测试，也不得把 `build/`、`.DS_Store`、`config_converter/build/` 纳入。
3. 本审计没有发现 Tools 内存在新的文件删除、旧保护内容删除或未登记生成物；但仍需主会话按 C3 Gate 1 流程确认最终 staged diff、生成物与输入的一致性及测试结果。
4. 本审计未运行任何 converter/测试/pack/verify，不构成 C3 Gate 1 通过、C4 放行或提交授权；C3 Gate 1 未通过、C4 Gate 0 `BLOCKED` 状态不变。
