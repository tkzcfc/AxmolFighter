# C3 归档审计：AxmolFighter-Server（只读）

> 审计时间：2026-12-24。范围仅 `AxmolFighter-Server` 当前未提交工作树差异。除新增本文外，未修改任何文件，未执行 `git add`、提交、推送，未运行 build / cargo / proto / 测试 / pack / verify。本文是归档前只读审计记录，不构成提交授权，不改变 C3 Gate 1 未通过、C4 Gate 0 `BLOCKED` 的状态。

## 0. 结论

1. **当前 `AxmolFighter-Server` 全部差异均属于 C3 单武器、武器选择协议、标准主动校验、旧双槽退场与配套测试/迁移/生成物更新范围。** 共 53 个路径：47 M + 2 D + 4 ??；未发现范围外功能改动、未发现 C4 候选删除批、未发现临时文件混入。
2. **未跟踪的 4 个 weapon / current_weapon 相关路径全部属于当前 C3**：新迁移 `20261223000022_character_current_weapon.sql`、`player/weapon.rs`、`tables/selection.rs`、`protocol/tests/weapon_select.rs`。
3. **历史 SQL 迁移保留**：12 份既有迁移（包括 `20261023000004_character_feature_progress.sql` 与 `20261220000021_character_artifact_slots.sql`）无修改、无删除；仅新增 `20261223000022_character_current_weapon.sql`。
4. **协议 reserved 保留**：消息号 `1502/1503/1514/1515` 永久保留注释仍在；`CharacterInfo` 的 `11/12/19` 与旧字段名、`TownAppearance` 的 `7` / `armament_id` 的 `reserved` 均在；新字段只使用未占用号 `20/8/13`。
5. 审计为静态核对，**未编译、未运行测试、未重新生成协议**；不据此宣称构建或运行验收通过。

## 1. 仓库快照

| 项 | 值 |
|---|---|
| 子仓 | `AxmolFighter-Server` |
| 分支 / HEAD | `main` / `55cb19115abd5a67009bc10cbee91e2019e5875b` |
| 工作树 | 47 M + 2 D + 4 ?? |
| 暂存区 | 空（`git diff --cached --name-status` 无输出） |
| `git diff --stat` | 49 files changed, 932 insertions(+), 1787 deletions(-) |
| `git diff --check` | 无输出 |
| 未跟踪文件 | 4 个，均为 C3 文件，见 §8 |

分类计数：

| 分类 | M | D | ?? | 合计 |
|---|---:|---:|---:|---:|
| C3 协议（`.proto` 与协议测试） | 2 | 0 | 1 | 3 |
| Server Game（`game/game` + `game/town`） | 33 | 2 | 2 | 37 |
| Battle（C++ 源码与测试） | 8 | 0 | 0 | 8 |
| 迁移 | 0 | 0 | 1 | 1 |
| 生成物（协议 Rust） | 3 | 0 | 0 | 3 |
| 仓库说明文档（`AGENTS.md`） | 1 | 0 | 0 | 1 |
| 合计 | 47 | 2 | 4 | 53 |

## 2. C3 协议

| 路径 | 状态 | 核对内容 |
|---|---|---|
| `game/protocol/pb/client_game.proto` | M | 删除旧 `ArmamentSyncReq/Resp`（1502/1503）与 `ArtifactSlotSyncReq/Resp`（1514/1515）；保留 1502/1503/1514/1515 永久保留注释（L665）；新增 `WeaponSelectReq` 1516（L778-784）与 `WeaponSelectResp` 1517（L788-796），`current_weapon_id` 字段为 `optional`，显式 0 与缺失可区分 |
| `game/protocol/pb/game_types.proto` | M | 删除 `ArmamentInfo`、`ArtifactSlotInfo` 及旧字段；`CharacterInfo` 保留 `reserved 11, 12, 19;` 与旧字段名（L119-120），新增 `optional int32 current_weapon_id = 20`（L134）；`TownAppearance` 保留 `reserved 7;` / `reserved "armament_id";`（L217-218），新增 `optional int32 current_weapon_id = 8`（L220）；`BattlePlayerSpec` 新增 `optional int32 current_weapon_id = 13`（L285） |
| `game/protocol/tests/weapon_select.rs` | ??（新） | 验证 `CharacterInfo`/`TownAppearance`/`BattlePlayerSpec`/`WeaponSelectReq`/`WeaponSelectResp` 的缺失与显式 0 在线上编码中可区分；验证 1516/1517 编解码与 1502/1503/1514/1515 已拒绝；确认 1504/1505/1508/1509 仍可解码，未误伤邻近消息 |

核对结果：`.proto`、生成 Rust 与生成 `message_map` 中原旧协议符号无残留；为 C3 武器协议替换，未复用保留号，未修改外层帧头。

## 3. Server Game（`game/game` 与 `game/town`）

### 3.1 武器选择、表加载与旧双槽退场

| 路径 | 状态 | 核对内容 |
|---|---|---|
| `game/game/src/player/weapon.rs` | ??（新） | `handle_weapon_select`（L18）完整处理登录/身份、转场、选角、战斗中、角色与职业匹配、字段存在性、装备合法性、会话镜像一致性；`save_weapon`（L88）在 `lock_profession` 持锁事务内重新核职业/旧武器/新武器后更新 `characters.current_weapon_id`；`confirm_weapon`（L84）与 `confirm_loadout` 保持本地与共享镜像一致；含无数据库前置拒绝、转场/战斗拒绝与过期确认测试 |
| `game/game/src/tables/selection.rs` | ??（新） | 加载 `skill` / `skill_leaf` / `res_spine` / `avatar_class` / `create_role` / `weapon`；`validate_weapon_selection`（L25）按 `(weapon id, baseClassId)` 精确变体、启用职业、有效主动叶和挂件资料校验；`validate_hotbar_leaf`（L55）按技能整体授权（未开放职业独占技能及全部同技别名一起排除）；源表测试核对 `(244, 183, 61, 60)` 及非法加载拒绝 |
| `game/game/src/tables.rs` | M | `GameTables` 新增 `SelectionRules`；`load` 加载并校验默认装配叶；`from_rows` 收窄为内部构建；`validate_hotbar` 只保留栏位与重复结构校验，叶资格移交 `validate_slots`；测试改用真实表 |
| `game/game/src/player/mod.rs` | M | 移除 `artifact_slot` 模块与旧请求分发；注册 `weapon` 模块；新增 `same_selection` 与 `confirm_loadout`（L170）统筹本地/共享镜像确认；分发 `WeaponSelectReq`（L304） |
| `game/game/src/player/character.rs` | M | 创角 `RETURNING` 带入 `current_weapon_id`，校验后映射进 `CharacterInfo` 与城镇/战斗共享创建路径 |
| `game/game/src/player/profession.rs` | M | 转职事务传入 expected weapon，新增错误码 9 `invalid current weapon`；确认改为经 `confirm_loadout` 同时更新两个镜像；测试适配 |
| `game/game/src/repository/skills.rs` | M | `LockedProfession` 读取 `current_weapon_id`；新增 `validate_slots` 组合栏位结构与叶资格；`change_profession_tx` 接收 expected weapon，校验未变化且目标职业仍允许当前武器，对重算/默认槽执行 `validate_slots` |
| `game/game/src/repository/character.rs` | M | `CharacterRow` 与查询列由 `armament_appearance_id` 替换为 `current_weapon_id` |
| `game/game/src/repository/progress.rs` | M | 移除 `character_armaments`、`character_artifact_slots` 及 `armament_appearance_id` 读取、锁与替换 SQL；保留 skill/pet/fashion 进度 |
| `game/game/src/values.rs` | M | `CharacterProgress` 移除 armaments、artifact_slots、appearance 与 active_pet 冗余字段，保留已加载的宠物字段改为从角色行传入 |
| `game/game/src/main.rs` | M | 移除 `mod artifact_slots;` |
| `game/game/src/account/replaced.rs` | M | 401 替换响应由 `ArmamentSyncReq` / `ArtifactSlotSyncReq` 改为 `WeaponSelectReq -> WeaponSelectResp` |
| `game/game/src/artifact_slots.rs` | D | 旧双槽验证实现（C3 旧双槽退场），由 `weapon.rs` + `tables/selection.rs` 取代 |
| `game/game/src/player/artifact_slot.rs` | D | 旧双槽保存 handler 与 SQL 事务（C3 旧双槽退场），由 `weapon.rs::handle_weapon_select/save_weapon` 取代 |

### 3.2 进度、映射、进房与城镇外观

| 路径 | 状态 | 核对内容 |
|---|---|---|
| `game/game/src/player/progress.rs` | M | 移除 `handle_armament_sync`；`handle_skill_slots_sync` 改用 `validate_slots`、按角色职业/基础职业核对并在提交后通过 `confirm_loadout` 确认；测试迁移到新接口 |
| `game/game/src/player/progress/validation.rs` | M | 移除 armament 输入校验与“仍装备引用保留”校验及其测试；宠物/时装校验保留 |
| `game/game/src/game_shared/data.rs` | M | 角色行/进度映射切换到 `current_weapon_id` 与行内 `active_pet_id`；加载时统一 `validate_character_loadout`（职业 + 武器选择），非空技能槽增加 `validate_slots` |
| `game/game/src/game_shared/duel_rejoin.rs` | M | 测试夹具补 `current_weapon_id: Some(0)` |
| `game/game/src/game_shared/party_return.rs` | M | 改为 `appearance_from_character`，使外观更新包含已验证的武器投影 |
| `game/game/src/game_shared/tests/party_result.rs` | M | 测试夹具补 `current_weapon_id: Some(0)` |
| `game/game/src/game_shared/tests/party_return.rs` | M | 测试补验证外观更新携带 `current_weapon_id`（含从 0 → 3001 的更新） |
| `game/game/src/mapping/character.rs` | M | `town_appearance_from_character` 改为 `appearance_from_character`；显式校验 `current_weapon_id` 存在且合法并投影进 `TownAppearance`；`character_to_proto` 接收 row 的 `current_weapon_id`/`active_pet_id`；错误由 `ProfessionError` 改为 `(code, message)` 统一承接 |
| `game/game/src/mapping/mod.rs` | M | 导出改名后的 `appearance_from_character` |
| `game/game/src/app/battle_spec.rs` | M | 战斗 spec 用 `appearance_from_character` 统一校验职业与武器并冻结 `current_weapon_id`；默认/手工 hotbar 经 `validate_slots` 校验；新增联测覆盖保存预检与房间 spec 共享规则、显式 0/默认及非法叶拒绝 |
| `game/game/src/app/battle/tests.rs` | M | 测试数据补 `current_weapon_id`，旧 `armament_appearance_id`/`armament_id` 断言改武器投影；热栏示例改用合法叶 |
| `game/game/src/app/party/dungeon.rs` | M | 组队进副本不再用 Town 现场外观覆盖武器 spec；Town 只确认在场/回程位置/移动，武器外观来自已验证角色 |
| `game/game/src/app/party/dungeon/handoff_tests.rs` | M | 测试夹具补 `current_weapon_id` |
| `game/game/src/app/party/tests.rs` | M | 组队 spec 通过 `battle_player_spec` 构造并断言各槽位冻结武器与外观一致 |
| `game/game/src/app/town.rs` | M | 城镇外观构造改用 `appearance_from_character` 与统一错误码；日志与注释改“换武器” |
| `game/game/src/app/town/reply.rs` | M | 进城镇回包检查玩家外观存在且 `current_weapon_id` 为显式非负值，缺失/缺字段即拒绝 |
| `game/game/src/app/town/tests.rs` | M | 测试夹具与回包补 `current_weapon_id` 投影 |
| `game/game/src/player/account_dispatch_tests.rs` | M | 请求清单改为 `WeaponSelectReq`，handled 数 27 → 26，响应码读取 `WeaponSelectResp`；移除旧 artifact 两项 |
| `game/game/src/player/account_pg_tests.rs` | M | PostgreSQL 集成测试迁移到武器选择（成功后角色行更新、重置 0、非法/未拥有/锁定职业/断开连接场景），跳过的 DDL 旧表检查切换到 `characters.current_weapon_id` |
| `game/game/src/player/profession/pg_tests.rs` | M | 转职事务测试传入武器；新增 `weapon_postgres_rejects_invalid_records_and_preserves_manual_slots`，覆盖 0/3001 往返、非法持久值加载失败、转职拒绝且不误改数据库/普通栏 |
| `game/town/src/delegate.rs` | M | 测试里进入/更新外观补 `current_weapon_id: Some(0)` |
| `game/town/src/scene.rs` | M | 新增 `valid_appearance`（要求 `current_weapon_id` 存在且 >= 0）；进场景缺失/非法以 400 拒绝；更新外观时非法直接忽略，不覆盖已接受外观、不广播 |
| `game/town/src/scene/tests.rs` | M | 测试构造改用 `current_weapon_id`；新增非法武器不替换已接受外观/不广播、合法 0 可更新用例 |

## 4. Battle（C++）

| 路径 | 状态 | 核对内容 |
|---|---|---|
| `battle/src/battle/BattleTypes.h` | M | `PlayerSlot` 新增 `std::optional<std::int32_t> currentWeaponId` 保留字段存在性；注明外观必须与冻结职业/武器一致，不作为选装来源 |
| `battle/src/battle/BattleTypes.cpp` | M | `battleRoomConfigFromRequest` 仅在 `has_current_weapon_id()` 时写入 `slot.currentWeaponId`（L76-77），显式 0 与缺失分离 |
| `battle/src/battle/BattleRoom.cpp` | M | 建房拒绝缺失/非法/与外观不一致/与职业不一致的武器与外观（L240-253）；写入 `PlayerSetup.currentWeaponId`（L262）；调用 `mugen::loadout::validate(ps, setup.pvp)`（L273）并区分 `InvalidWeapon` 日志；`invalidHotbarSlot` 按 `pvp` 重新校验精确错误定位（原 `LeafNotLearned` 改为 `UnknownLeaf`） |
| `battle/src/BattleServer.cpp` | M | 建房 `Rejected` code 7 错误文本补全为 `invalid battle setup or player loadout` |
| `battle/tests/test_support.h` | M | 新增 `selectWeapon` 同时设置 spec 与外观投影；`setDefaultLoadout` 补齐外观类/名/等级与显式 0；新增 `createRequest` 按 presence 构造真实 `BattleCreateReq` |
| `battle/tests/battle_room_test.cpp` | M | 重连恢复测试冻结武器 144001 并核对快照 setup/恢复 hash、重复 start 原始 setup bytes 与武器外观；外观转发测试改真实武器 + 显式 0；新增 `testWeaponRequestBoundary` 覆盖缺失 spec/外观字段、非法/未知/不匹配/跨职业拒绝且不发布房间路由；热栏测试改普通叶跨职业可进房、PvP 禁用叶留到施放拒绝、未知叶仍拒绝；desync/resync 测试核对武器与 hash |
| `battle/tests/late_input_test.cpp` | M | 回放版本断言 26 → 27；`InputKey::WeaponSkill` 进入扩展输入域编解码/权威/回放往返；拒绝退役与未知位（6/7/25）且不改变权威状态/源帧；验证合法迟到武器按键进入确认；skill binding 访问改 `binding(cast.skill).leafId` |
| `battle/tests/party_dungeon_test.cpp` | M | 协议相关测试改用 `createRequest`；1-4 人队伍每人冻结武器经真实 wire 解析进房，并核对所有客端 start 的 setup weapon 与外观投影一致 |
| Battle 测试整体（上述 4 个测试文件） | M | 与 Client C3 mugen API/版本常量配套；本仓仅改调用与测试，未改 `mugen` 本体 |

Battle 层结论：与协议 optional 语义一致——缺失被拒，显式 0 视为默认武器；Game/Town 是前置检查，Battle 仍是建房最终权威。静态核对，未运行 `battle_tests`。

## 5. 迁移

| 路径 | 状态 | 核对内容 |
|---|---|---|
| `game/game/migrations/20261223000022_character_current_weapon.sql` | ??（新） | 先 `LOCK TABLE characters, character_artifact_slots, character_armaments IN ACCESS EXCLUSIVE MODE`；`SET LOCAL row_security = off`；要求 `READ COMMITTED`；旧 `characters.armament_appearance_id` 非 0/NULL、`character_artifact_slots` 非空、`character_armaments` 非空任一存在即 `RAISE EXCEPTION`，不静默转换或丢弃；仅检查通过后 `DROP TABLE ... RESTRICT`、删除旧列并新增 `current_weapon_id INT NOT NULL DEFAULT 0 CHECK (current_weapon_id >= 0)` |

说明：新迁移中的旧表/旧列 DDL 是 C3 单武器 schema 替换的既定部分，并以“有历史数据即中止、等待批准离线处理”为前置；不是删除历史迁移文件，也不是 C4 清理批。实际迁移执行不在本轮审计内。

## 6. 生成物

| 路径 | 状态 | 核对内容 |
|---|---|---|
| `game/protocol/src/game.rs` | M | 文件头 `@generated by prost-build`；删除 `ArmamentSyncReq/Resp`、`ArtifactSlotSyncReq/Resp`；生成 `WeaponSelectReq`（character_id=1, profession_id=2, optional current_weapon_id=3）与 `WeaponSelectResp`（code=1, message=2, character_id=3, profession_id=4, optional current_weapon_id=5），MsgId 1516/1517 |
| `game/protocol/src/types.rs` | M | 文件头 `@generated by prost-build`；移除 `ArmamentInfo`/`ArtifactSlotInfo` 与旧 tag；`CharacterInfo` 新 tag 20 optional，`TownAppearance` 新 tag 8 optional，`BattlePlayerSpec` 新 tag 13 optional；旧 tag 不再出现在结构体 |
| `game/protocol/src/message_map.rs` | M | 由 `game/protocol/build.rs` 生成（L364/430/433）；枚举/From/ID/decode/encode/raw/size/json 全部从旧 1502/1503/1514/1515 切到 1516/1517，旧消息分支全部移除 |

静态核对：生成 Rust 与当前 `.proto` 字段号、optional 标记、消息号一一对应；未运行 `proto` 生成命令，未以构建验证。`game/protocol/tests/weapon_select.rs` 是测试代码，不是生成物。`battle/bin/` 下的旧二进制虽然 grep 命中旧符号，但属于被忽略的本地构建产物，不在本次 diff/提交范围，已排除。

## 7. 历史 SQL 与 reserved 保留核对

### 7.1 历史 SQL

- `game/game/migrations/` 当前 13 份：12 份既有迁移无状态变化，1 份新增 `20261223000022_character_current_weapon.sql`。
- 重点保留：
  - `20261023000004_character_feature_progress.sql`（创建 `armament_appearance_id`、`character_armaments` 等）仍在、未修改；
  - `20261220000021_character_artifact_slots.sql`（创建旧双槽表）仍在、未修改；
  - 其余旧迁移均未被删除、重写或重排。
- 旧表/旧列的删除只发生在新迁移中，且受非空/非默认检查保护。

### 7.2 协议 reserved

- `game/protocol/pb/client_game.proto:665`：1502/1503/1514/1515 永久保留注释在；新消息使用 1516/1517，没有复用保留号。
- `game/protocol/pb/game_types.proto:119-120`：`CharacterInfo` `reserved 11, 12, 19;` 与 `reserved "armaments", "armament_appearance_id", "artifact_slots";` 在；新字段为 20。
- `game/protocol/pb/game_types.proto:217-218`：`TownAppearance` `reserved 7;` 与 `reserved "armament_id";` 在；新字段为 8。
- `BattlePlayerSpec` 新字段为 13，不占用保留号。
- 代码检索 `ArmamentInfo` / `ArtifactSlotInfo` / `ArmamentSync` / `ArtifactSlotSync`：`game/protocol/src`、`game/protocol/pb`、`game/game/src`、`game/town/src`、`battle/src`、`battle/tests` 中均无残留；仅在 `AGENTS.md` 历史/当前说明与被忽略的旧二进制中命中。

## 8. 未跟踪 weapon / current_weapon 文件审计

| 未跟踪路径 | 行数 | 是否属于 C3 | 依据 |
|---|---:|---|---|
| `game/game/migrations/20261223000022_character_current_weapon.sql` | 30 | 是 | C3 单武器持久化列迁移；带旧数据阻断保护；与 `characters.current_weapon_id` 读写一致 |
| `game/game/src/player/weapon.rs` | 264 | 是 | C3 `WeaponSelectReq/Resp` 服务端 handler、锁行更新、双镜像确认与测试；由 `player/mod.rs` 注册分发 |
| `game/game/src/tables/selection.rs` | 451 | 是 | C3 武器/职业/叶/外观加载校验与源表测试；由 `tables.rs` 加载调用 |
| `game/protocol/tests/weapon_select.rs` | 55 | 是 | C3 协议 optional 存在性、1516/1517 路由与保留号拒绝对照测试 |

核对结果：4 个未跟踪文件全部直接属于当前 C3，无临时脚本、调试副本、备份、日志或范围外文件。

## 9. C4 删除与临时文件排除核对

- **C4 删除**：本子仓唯一删除为 `game/game/src/artifact_slots.rs` 与 `game/game/src/player/artifact_slot.rs`，均为 C3 旧双槽服务端实现的替换退场，属于既有 C3 工作树范围；未发现 C4 候选（旧身份/反射/232/233/Watch/GhostColor、`NoopArtifact`、BuffSealSkill/RNG、441 项能力、`item_base.tableName`、旧 Lua 原件等）相关删除或改写。历史 SQL 与 reserved 见 §7。
- **临时/忽略文件**：工作区存在被忽略的 `.DS_Store`、`.run-stack.lock`、`battle/bin/`、`battle/build/`、`battle/logs/battle_server.log`、`game/target/`；另有空目录 `battle/src/storage/`、`battle/tests/boot_admission/`。它们均未进入 `git status --porcelain -uall` 的文件变更、`git diff` 或 4 个未跟踪文件清单，不得纳入归档提交。
- `find` 检查未发现 `.orig` / `.rej` / `.bak` / `*.tmp` / `~` 临时文件。

## 10. 审计边界与结论

- 本轮只读核对范围：`git status --porcelain -uall`、`git diff --stat`、`git diff --check`、各文件 diff、`.proto` / 生成 Rust 静态对照、迁移文件与忽略/未跟踪文件清单；未运行任何构建、测试、cargo、protoc、pack/verify，也未读取或修改其他子仓。
- 根仓 `scripts/run_server_pg_tests.py` 中改名后的 PG 测试与 Server 当前函数名一致（`progress_postgres_replacement_mixed_invalid_and_unowned`、`progress_postgres_weapon_rechecks_locked_profession`、`weapon_postgres_rejects_invalid_records_and_preserves_manual_slots`）；该脚本不属于 `AxmolFighter-Server` 子仓差异，仅作交叉一致性记录。
- 结论：**就 `AxmolFighter-Server` 当前工作树差异而言，分类清晰、全部可归入 C3；未跟踪 weapon/current_weapon 文件均属 C3；历史 SQL 与协议 reserved 均保留；未发现 C4 删除批或临时文件；本审计不改变任何门禁状态，也不构成测试通过或提交授权。**
