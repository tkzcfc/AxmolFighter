# 全项目精简实施 · 已完结（2026-12-30）

## 当前阶段摘要 · 2026-12-30 · 已完结

- **状态：已完结。按用户最终调整的范围结束本计划，无剩余执行项，也无必须进入的下一阶段。** PV12 写回及完整规则已签收，SV1／HD9／WP1 写回均已独立签收；以下早期阶段表及历次交接是历史记录，不代表当前待办。
- 用户明确不再执行剩余五项：最终四组定向无头实跑、图形最终构建与客户端定向回归、转换器最终构建／回归、Game／Battle／CLI 最终证据闭合、DX5 四套真实无头验收。五项从本计划待办移除，不重试，不以构建成功、合成验证或历史成绩补算最终验收通过；已有失败及未验边界保留。
- 用户明确移出本计划：Android 大包、Spine 真实导出、Copy 101 完整败局路线、跨平台实机验证。四项不再记作本计划的延期待办或收尾门槛；未来确有需要时由用户另起独立计划。
- 资源／第三方／地图等只做过候选试排而未获正式提升的范围继续保留原状，不因收尾而自动删除。G8 143028/K33000 暂不处理，保留现状及未实发记录，不解除测试守卫。
- 用户最新授权提交并推送全部修改；按仓库由内到外核对后执行，结果以实际 Git 与远端核验为准。此授权替代下文历史阶段的禁止提交／推送限制，不授权上传凭据、机器私有状态或被忽略的临时产物。不启动测试、构建、服务或发布，不清理证据。计划完结不代表全量回归通过或取得发布资格。
- 用户随后授权：提交并推送核验成功后，清理本计划在 `/Volumes/Alice/OpencodeTmp/AF-prune.qY9u6XeP` 创建的全部临时副本、构建缓存及证据文件，并清理本轮独占 Git 审计根；替代上述和历史“不清理证据”限制。清理前保存计划总结和 Git 结果，核对目录归属、卷挂载及无活动使用方；不清理只读参考根 `AF-audit.OtCKrq82`、其他任务目录或正式工作区。当前仅记录授权，尚未执行删除。
- Git 收尾范围已经用户确认排除 Godot 工作树、提交及主仓 Godot gitlink；运行日志和机器私有状态也不纳入。其余有效修改包含本计划以外原有的自主数值文档／试算及联网移动计划，按“全部修改”授权一并保留提交。409 个普通候选、2 份本计划文档及 5 个后续子仓引用按精确清单处理；不强制加入整棵被忽略目录。
- 临时原件按清理授权删除后，下文 `/Volumes/Alice/OpencodeTmp/AF-prune.qY9u6XeP` 路径和详细封存摘要仅作历史来源记录，不再保证对应文件可访问；被取消的最终测试不补记通过。正式留存范围限本计划记录及实际 Git 提交／推送摘要。

### Git 收尾首批结果 · 2026-12-30

- Config `09a639d24398e2272adc764ef8a3acc637d6abb5` 已推送并核对远端 main；Content `bc0597c916832ebe5e99c9462c24c7d7f207a671` 已推送并核对远端 main。Content 本次仅两份既有批准产物，配置包 21,493,719 B、SHA-256 `9b3dae69a115e553f1bebb2c52b39df326410fca9683616c5418b937950e2292`。
- 首批隔离重构提交保留，Tools／Client／Server 尚有未提交的相互依赖行为变更。后续按实际行为组提交支撑性抽取，不为拆分历史重写工作树，也不将混合行为变更标为纯保行为或声称最终回归通过。

### Git 子仓收尾完成 · 2026-12-30

| 仓库 | 最终提交（已联网独立核对 origin/main） | 状态 |
|---|---|---|
| Client | `1cb695fc7f16a79fc5e17921d19395a2d8935742` | 索引空、工作树干净 |
| Client/Content | `bc0597c916832ebe5e99c9462c24c7d7f207a671` | 索引空、工作树干净 |
| Config | `09a639d24398e2272adc764ef8a3acc637d6abb5` | 索引空、工作树干净 |
| Server | `d137707a36f9c132f43bd910926863260f04a21b` | 索引空、工作树干净 |
| Tools | `68d3ba3b94d2436c86589d9b4a9ef70b444eb33c` | 索引空、工作树干净 |

- 共 28 笔新子仓提交（Client 10、Content 1、Config 4、Server 7、Tools 6），既有未推送历史完整保留并一并正常推送；未强推、未重写历史。305 个子仓普通候选最终 HEAD blob 与原审计后像一致，没有因拆分提交改写源文件。
- Godot 的主仓引用仍保持 `ef80941af53e9b091aecdd77bddd2196cfd4b19a`，其工作树、分支和未推历史均不处理；Editor、UI、protobuf 及其嵌套依赖没有改动，不新建空提交。日志、本机锁及被忽略缓存不入库。
- root 另一份联网移动计划在提交期间按独立任务更新，未覆盖；其余非重叠文档在主仓提交前复核。主仓完成提交及推送后，以该集成提交保存的子仓引用和 Git 历史为准。本次仅核对提交内容和远端，不运行已取消的最终回归或 G8。

### 最终结案记录 · 2026-12-30

- 主仓集成提交 `0707de1f22fc8071ac8f1f552f49e3c936dcef4d` 已正常推送，主审联网核对 `origin/main` 与本地 HEAD 一致；四笔新主仓提交及两笔既有提交完整保留。104 个普通路径、两份本计划和四个子仓引用已入库，Godot 引用保持原值。
- 主仓索引为空，仅余用户明确排除的 Godot 状态及 `logs/battle_server.log`；五个有改动子仓均已推送、索引空且工作树干净。本节作为后续小型结案文档提交留存，不改动上述集成代码或子仓引用。
- 下一步只执行已授权的临时文件清理：在本节入库并推送核验后，核对无活动使用者、目录实址与同卷范围，再删除 `AF-prune.qY9u6XeP` 和 `AF-prune-git-closeout-20261230` 两个专属根。详细原始证据随之删除，本文件仅留历史摘要；实际删除结果以最终交付回执为准，不提前记作成功。不触碰只读参考根 `AF-audit.OtCKrq82` 或其他任务目录。

用户在分批删除清单后授权“开始执行”。仅本地实施，不提交、不推送，不动数据库、私有配置、第三方原件、金样、原版或 Godot。G8 143028/K33000 继续冻结，禁止主动实发、绕过 guard。产品变更与保行为重构分列；终房留场等另案，不在删除清单中混改。

起点：根 159a630b，Client 53095a98，Content 88267a12，Config 55c59def，Tools ffe0a4b4，Server 75de6bd5，Editor 02fe86c6，UI 99cdf7ab。D=/Volumes/Alice/OpencodeTmp/AF-prune.qY9u6XeP（start.txt 为起始状态），B=/Volumes/Alice/OpencodeTmp/AF-audit.OtCKrq82（只读，delivery/审核清单.md 为审核依据）。根仓已有自主数值五文件、联网移动计划、日志及 Server 运行注册表不属于此任务。已复算 41,775 项子仓输入均同审核副本，保留 B/HD/actual 和 B/HD/first 作为变更前的摘要。

|阶段和验收条件|负责人及独占路径|状态与证据|下一步|
|---|---|---|---|
|1 AX-1 三条过期过滤|主会话 Client/CMakeLists.txt|已删 59–61 行，和基线逐字节重核恰三行、三个源路径仍不存在|重建桌面程序和测试目标|
|2A 归档三表、目录导出、协议只读、减少重复状态与投影|分域独占，根 README、共享输出和检查点由主会话协调|进行中|按域查差异，导出对照，独立验证|
|体验：收起公开的三个空标签|des-2 选关和专项测试|已审代码，主线／狩猎可切换，另三类直入保留，未建验|复核 44/150/19、新门字段和三组选关套件|
|2B 配置字段、战斗布局、资源和工程链|按依赖处理，禁止同时打包|待处理|先验证替代与读回，再决定删减；版本变更须分别验收|
|3 候选试排|只在 D 隔离试验|未授权直接删|外部依赖未核实不改判|

所有子任务执行现有工作树变更，禁止覆盖他人修改。所有临时产物在 D 各任务各自独占子目录，先确认 Alice 实际挂载可写，每条 shell 显式设置 TMPDIR、TMP、TEMP 同指子目录；不得修改 B。根和各级 AGENTS.md 生效。未明确分配的文件仅报告，不要自行扩大写范围。禁止启动服务、实机游戏或联网操作，不另委派。主会话统一调度共享双端构建、Headless、Rust 和规则检查；验证者只运行明确获分配的检查。

### 独占分工与待验收

- 归档（ses_d448af7e7ffepaEUV5inififwx）：Config 三原件、archive/legacy 与归档说明，D/arch；导出（ses_d448a9df7ffeEajyetlcqzpCq3）：Tools 副本导出及测试，D/export。
- des-2 选关及 PartyTransitionTest，D/ui；des-3 技能卡，D/bind。协议（ses_d448a57ecffedDQoc6BViUy5i3）独占 build.rs 及生成专项验证，D/pr；fix-12 Game 队伍，D/rs；fix-17 网关通信，D/rust。
- fix-13 Battle 结算/启动及 LoadoutRules，D/battle；fix-14 LoadoutBook 和 RollbackSession，D/skill。
- 武器（ses_d448a9df9ffe41d7tUNJOL9hI1）weapon、图标和读取，D/cfg；fix-15 Stage/Town 及门读取，D/stage；fix-16 AI 优先级，D/ai。三路均禁写生成件，合并后唯一生成者打包。变更前 config.bin 6c418a88…、avatar.bin d2e713cd…、lower_report.txt 365d3e51…。保持正式 B。
- ora-1 仅分析世界布局风险；AX（ses_d4489c915ffeNDKAMj2USWHQiS）预热依赖，D/ax；RES（ses_d448a57eeffewKbyjSl2ddflld）仅试排，D/xp。
- 后续依赖：Stage/Town 落稳后再处理同文件的 Presenter 持有、NPC/外观；HUD 轨迹需要核对并行移动任务。快照瘦身与涉及反射的首批修改分开验证。地图重新发布和工具/第三方处理先核源、目标与原件边界。任何验证未达标逐项记录，不宣称已删。

### 复核与移交 · 08:19 UTC

- 已核正式差异（非建验）：三份 Lua 原件等字节移出 table/，55 张正式输入；SV-4 Game 在线和占用事实、SV-6 网关完整帧切片、BT-1/4/6、FG-2 两页共用技能卡、MG-3 及 MG-5 的核心调用和新测试。独立重算 AI 两列各 1,892 行、8,178 项仅去单值嵌套，12 短／14 长均保留。MG-4 审查发现旧怪物入口未接，AiRules.cpp 已由 fix-16 释放给 fix-14 接入。已请求 fix-15 独占补 AI 归档错误和 PartyTransitionTest 门字段，待查。
- fix-13 转 CL-06 正式装配与 FrozenDuel、D/loadout；fix-17 转 CL-05 时装写回执、D/outfit；fix-16 准备 Headless、规则和摘要 D/sim，仅准备。AX D/ax/logs/preheat2.exit=0，仅预热依赖；归档原执行者为 D/config 唯一生成验证者，尚不准提升。正式 Content 仍为起始状态。
- 候选：地图 D/map（ses_d4492b80fffe0UVxmx1KhNdyga）、VFS/Spine D/tool（ses_d444dc443ffeOh4vSD1vOhKRxm）、资源 D/xp 均仅试验。ToolRegistry 有现行扩展规范且无退役授权，保留。快照仍 32，回放仍 28，不为瘦身暗改存量接受域。外部子模块指针和用户工作树变化均不纳入本轮。

### 格式决定与第二次交接 · 08:29 UTC

- 用户明确选择「不需要，分批升级」：无需新版读取旧回放或承接旧局。先验改表后的 setup4 / snapshot32 / replay28；再单独改 MG-1/2 和升 snapshot33 / replay29，保持 setup4 和协议不变。旧日志及代码/配置基线保留；当 schema 已不同，不能仅凭回放拒绝证明版本检查。禁止兼容层、改金样或放开 G8。
- 第一批需 74+12 和基线字节对照；第二批 74 不变，12 只许逐一解释终局 hash 的变化，新版两轮须相同。真实旧格式自读、同 schema 跨版拒绝且失败不覆盖、恢复/回滚/重同步/同版回放、双端重建另核。fix-15 在 D/format 只做隔离对照样本，先前的 Stage/Town 已交付。
- 已复核 MG-4 怪物入口接线、AI 归档配对错误、Stage/Town 反射和门字段、CL-05 时装回执及测试。D/map/maps.tsv 已独立复算 924 对原件和正文摘要，仍须对照新生成，未写正式地图。des-2 接 CL-01 及 Holder，独占 TownScreen、WorldPresenter 等相关源码，D/presentation；fix-19（ses_d443e6fb9ffeCJDzFP8b3ArlG8）独占根 README、Tools 两文档，D/doc。
- 准备验证分工：fix-14 D/bt 战斗服、fix-12 D/rp Rust、fix-16 D/sim Headless + 规则、AX D/ax 客户端；各自只在独立副本验证，同阶段最终输入须钉住且可复核，待发运行指令。

### 集成验证 1 · 08:42 UTC

- DX-3：`D/pr/verify-final.log` 14 个输入与故障场景均符合预期（含 6 例非法输入及 1 例落盘回滚），9 件生成结果、123 条映射一致；旧注释拒绝是显式收窄，不宣称跨文件原子发布。正式 build.rs `fba62f408f02adc7e107131d4c477af98702bb5b3d7e1785f8addc32e80f2454`。
- Rust `D/rp/run-1`：隔离 `cargo test --workspace --offline --locked -j2` 退出 0，505 通过、0 失败、15 PostgreSQL ignored、0 filtered。主会话重算 215 项输入一致、测试名称和状态相对 B/RP 仅新增共享接收缓冲区测试，8 proto 和 10 Rust 协议源前后不变。包括真实 Lua 读取，不代表真实服务/数据库验证。
- 导出 `D/export`：目录专项与 158 例脚本通过，单选/联合/十份全量 JSON 逐件同当前 Content。严格失败未写输出，56 处诊断按域/源/目标/次数和 B/GN 三组完全相同（D/verify/strict-expected.json）；631 个可选阶段名独立。工具和根说明已初更，CL-06 完整槽构造已复核，待建验。
- 资源隔离 `D/xp`：18 节点预览与图集摘要保持，主会话确认 219 视频 + 10 PNG 仅在副本排除、229 正式件均仍与原件一致，285,922,834 B 不是正式减包。实播、重导、平台与历史依赖未证。`D/tool`：129 件同源候选及 12 适配器、1,235 条构建目标投影复算一致。许可/分发通知和 Editor 完整构建未证，正式第三方不改。
- 导出原执行者（ses_d448a9df7ffeEajyetlcqzpCq3）转 D/readback 独立归档逐表对照，D/config 仍为唯一生成者；打包后必须分析旧 AI 表与新结构直接比较失败及原包差异，不得改写原始结果。

### 集成验证 2 · 09:01 UTC

- 首轮四表、转换器和源码已冻结，`D/verify/round1-prebuild.json` 的 104 路径复算无漂移；根与子仓起点未变，无本轮暂存，Content 仍为旧包。已审 CL-01、244 个武器变体等价投影及 6 份文档补充。正式工作树版本未升级。
- `D/readback/old`：用原版反射读写旧包，51 表、83,455 行。主会话核原包 51 个切片和行数、完整 21,610,344 B 有效负载指纹 `5548297e48ae3473ee510cce20e277b63a339ff1b8106e3b2efc617b3c7e1f39`；4 表按保留数据复原原字节。待给出新包复验，现不能宣称新版等价。
- `D/format/baseline`（ses_d445318d5ffe9pReSpCw6Z8GdM）：旧配置、setup4/snapshot32/replay28，无武器、空普通栏、关闭 AI、仅方向输入；72 帧回放和帧 12、39 恢复后逐帧快照与哈希相同，终局 6148596392825072812。主会话复核 14 件输出、73 状态、每状态 6 字段合计 416 B。人工非零属性与双预约仅存读回证据，不续推。仍须用首轮新配置另存真实旧格式样本。
- 生成者 `D/config` 已获准执行首轮；D/data（ses_d448a9df9ffe41d7tUNJOL9hI1）独占完整 Content 副本准备，不使用任何试排或干净地图树；D/ax 按此调整同步来源。正式 Content 在隔离验证合流前不改。待 `D/readback` 新包对照、地图复比和副本核对后，分别通知 D/sim、D/bt、D/ax 建验；G8 禁令不变。

### 集成验证 3 · r04 配置交验

- `D/config/r01–03` 隔离配置/构建未成功，留现场；`r04/status.tsv` configure/build/selftest/allow/verify/tables/layers/ai-equivalence 退出 0，strict/ai/comparison 各 1，整轮退出 1。1,060 PASS、0 FAIL；两次生成均保留 182 条饱和提示。主会话复核 1,959 份当前输入、19 份关键证据及 1,271 件生成 Content 的指纹，11 JSON 与正式件一致。严格 56 项全同 `D/verify/strict-expected.json`，631 可选阶段名另计；旧 AI 逐项比较因首行优先级 CD 从 table 变为 integer 200 失败，仅展开旧两列后 1,892 + 3,803 行通过。与 B/GN/C 相比 2,196/2,198 件逐字节相同。
- 新旧大端 MGCF v1，`r04/allow/data/Content/mugen/config/config.bin` 21,493,719 B，schema `7905952562687231088`，SHA-256 `9b3dae69a115e553f1bebb2c52b39df326410fca9683616c5418b937950e2292`，`lower_report.txt` 仅 schemaHash 行变更，`188c3c3797031620731956eb21ec2b638288f5e7a5498d87a8655e94b0fc5cc0`，与 strict 同名产物字节相同；正式 B `avatar.bin` 不变。D/data 收到限定两件的隔离替换指令，非正式提升。
- 主会话实跑独立探针 `D/readback/new.log`，50 项项目依赖与 r04 输入相同。新包 51 表、83,455 行原生往返、EOF 通过；47 表原样，Stage/Town/Weapon/battle_ai 分别减少 18,031/244/32,942/65,424 B，合计 116,641 B，逐字段重组后与旧有效负载逐字节相同。`readback/reject/` 两真实异版包互读均于 schema 检查失败（退出 1）。此为归档结构验证，不替代运行加载、恢复或 G8。已核默认栏及 143028/144001 绑定未变。

### 集成验证 4 · r01 完整输入

- `D/map/r04`：独立复比和主会话按字节复算一致。924 个旧件各自在两棵正式树仍同字节，去第 2–45 行元数据后与两组新生成逐件一致。每树差 1,328,551 B；没有提升，保留旧元数据原件。编辑、运行及发布未验。
- `D/data/r01/Content` 10,548 件/2,920,738,754 B 已冻结，清单摘要 `c89ee19af934eacffb1514c5cf5468bb124493c152c89244681cbf9bbd0fd994`，`maps.sha256` 摘要 `f95cd64cd39ce8aba5f902a4969cb7a1bdfd14a26e9cd86c82448b9f83edef54`。主会话逐件重算完整正式源和副本及两旧件备份，10,546 件相同，只换 r04 config.bin 和 lower_report.txt。无试排或地图替换。D/data、D/ax 两路连接错误已按原任务恢复；正式树 104 项指纹不变。
- D/sim（ses_d4453182effeEPobDajLKjZzCy）与 D/bt（ses_d4454786affe595rbhnbQ9YqkL）仅授权首轮 sync。先复核来源与 G8，构建及测试阶段分开确认。D/ax 仍须核对同步脚本、测试清单和正式源预览令牌。

### 集成验证 5 · 建验放行

- `D/sim/rounds/r01`：核 14,684 项副本和来源，原金样和脚本、G8 准备后返回未改；`sync/review.sha256` 为 `5fe404cee0b00e000f732e6c724e0ecef348c168df06742cb7c7503c8714f28d`。已授权 rules/build/list，须复核实际用例才可 tests/cli。保留 32/28，D/format 新配置样本须等同轮对象建成。
- `D/bt/r01` 2,117 项，configure 与 battle_server 退出 0，battle_tests 退出 2，隔离切片漏取 net_duel_sync_test.cpp:9 依赖的 PoseTrack.h；未运行边界目标。`r02` 与原输入逐件相同，仅补已审头文件。主会话复核 2,118 项 `c7a349ded8f14a280b7076ea5267222e491b2945f659e5478d2adaf40b5bd42d`；授权重建及成功后同令牌双套验证，不启服务。
- `D/ax` 初次预览因本地嵌套 build 退出 1，仅在同步脚本精确剔除核实名为 mugen_headless、0 跟踪件的 TestsHeadless/build 与 golden-build。主会话复算预览与 14,617 件输入 `645e9d7bf1b6001c6cae573026360330ff1c6f045704cfba4bf152f8a69a3d07`，55 修改、2 新增、0 删除，无三方差异。通过脚本显式 Python 路径修正后授权同步、重配和构建主程序及测试包。12 套 181 个静态用例宏（含 UIBack 技能卡），不代表通过数；未授权启动。

### 集成验证 6 · Battle 与 Headless 分流

- `D/bt/r02`：Release 配置、三个目标、主套及重入边界均退出 0，主会话重新核对 2,118 项与三二进制、Content 挂载及完整日志。7 组主套 1,829 PASS、0 FAIL、0 SKIP（对 B 的 1,814，有 6 条原断言文案退场、21 条新增或增强）；重入 35 PASS，去时间戳后正文全同。数字为断言，不是场次数。未启动服务。
- `D/sim/rounds/r01` 规则 0、Debug configure 0、默认构建 2：`LoadoutBookTest.cpp:49` 枚举比较被 doctest 拆分，ADL 命中返回 string_view 的 toString，无法拼接。主会话仅增加一层括号令宏检查相同布尔条件，静态确认该行是唯一变化，保留原证据并记录 `D/verify/round1-retry1.json`。新测试 SHA `c382de89f757fa8b4a73db214db67a6ad2c9e1abfcc2624c39c298e8b901f597`，通知 D/sim r02 重新 sync。此文件不在 Battle 输入；已通知 D/ax 其超集清单差异须核实是否为实际编译依赖，不能忽略或静默改指纹。

### 集成验证 7 · macOS 双包

- Headless r02 复算 14,684 件，仅字面一处括号与 r01 不同，输入摘要 `5ffe7f34a381abcdb75c6a0a9554b34ece0b23f2510632616fee6b628e367b4c`；外部 143 项、G8 预审与清单同原轮，审查令牌 `74b370ca4f9a562c7c127fb8af32509b02069a651a36d36fb029872913ab136f` 已放行 rules/build/list。
- `D/ax/logs/r01-*`：首次应用因只读暂存目录换入失败，恢复后同步、建前复查、Release arm64 配置、主程序及 _test 构建、包核对、本地复查全部退出 0。主会话重算两包 10,610 件均一致，含 10,548 件锁定 Content 和 61 个着色器、1 图标。主程序 SHA `210be4d33207cc5e6dc5ef09a451e7678a22aeaf8287fa1275a55622cd664626`，测试包二进制 SHA `1967fd5b48754432402b80bde0c10cd86ec18cde26339102ac03626a99687ff2`。建后外部 --verify 退出 1，唯一差异为上述无头测试括号，主会话复核 2,322 份 .d 均无此依赖，不影响两包。仅授权 _test 精确过滤列用例，不能将编译当实跑。

### 集成验证 8 · 首轮同格式恢复

- `D/sim/rounds/r02` rules、Debug 五目标及 list 退出 0，复核 5 件二进制和四套名单，1,421+8+42+63 条注册记录，令牌 `f63ff4467df6474eca9f8352c3b81d6d6adc5926410f3112cc18545ea1398433` 已授权 tests、cli、finish。仅准备的冻结项不算主动释放通过。
- `D/format/r02-format32` 新配置、同 setup4/snapshot32/replay28，`outputs.json` SHA `394207b833fb06e19d487ea179b423e9961452ecd2bc3e6fce27f48b483483f1`。主会话逐件复核：72 帧方向输入回放和帧12/39恢复完全一致，73 帧摘要及投影、两份正常与两份合成快照、setup 与 `baseline` 同字节；3,122 B 回放仅偏移 8–15 的配置指纹不同。保留为新版同 schema 异版拒绝样本，非新版验证。
- `D/ax/logs/r01-list.DO12Iij2` 原包试列举退出 134，无 stdout，dyld 在 main 前未找到 `@rpath/soft_oal.framework/Versions/C/soft_oal`。两个 Makefiles 生成包均无 Frameworks，均链接此动态库。只授权在隔离装配副本补入本次构建产物、同沙盒精确过滤列举，不改原包或正式工程；不可据此判定原始包可启动。

### 集成验证 9 · r02 无头实跑与客户端副本

- `D/ax/r01-embed.gVMvRgeY/evidence`：旧 B/AX/after 双包均缺框架，为 Unix Makefiles 既有装配缺口。副本仅增加同构建 OpenAL 框架，测试二进制未变。主会话核 49 项证据、原及补装包差异、VFS 指向和 XML：12 套 181 条全部匹配，已授权补装副本原名单实际执行，不代表原包可运行。
- `D/sim/rounds/r02`：tests 1、cli 0、finish 1。主会话复核 XML：1,534 条减重复 27，另排除 G8 准备 1 例/73 断言，1,505 成功、1 失败；2,345,258 断言成功、1 失败。唯一失败是 AttributeCurveKeyTest.cpp:92 固定旧归档指纹。同用例其余 26 条（含原字节往返）通过。未改金样：100 条 CLI 退出 0，184 项字节对照全同，74 份各同金样及 B 实跑，12 份候选两轮各同 B 且互同。
- 主会话已依据新包大端头、两版独立读取器、全旧载荷复原和受控 schema 变化，把该测试唯一全库指纹固定为 `7905952562687231088ULL` 并同步注释，不接受双值或从被测函数动态取得期望。仅此测试变化，macOS 依赖 0 命中；`D/verify/round1-retry2.json` 记录 105 项。D/sim r03 先同步复核，保留 r02 失败原件和专项样本。

### 集成验证 10 · 客户端定向实跑

- `D/ax/logs/r01-execution.E1fTJrSI` 仅补装副本、禁网、一次实跑，退出 0。主会话核 32+49 证据指纹和 XML，逐套件、名称、文件、行号与批准名单多重集相符。12 套 181/181 成功，47,686 条断言成功，名单内 0 跳过，名单外 723 条均过滤。UIBack 新卡片回归 46 条通过。负例日志单列，另有 5 条 `UIConfig.tooltipsWin not defined` 提示，不据此宣称视觉、实机、音频或原包启动验证通过。
- r03 已核同批 14,684 项，仅上述 schema 测试与 r02 不同。输入摘要 `26935feb89bd77337221c2d338db864c5342411404eddeb5026071cb50d97d8e`、SOURCE_REVIEW `bab57b573d0a872fd4107e27e78fa83ee923514ffc596edfaa77d1c5c7fce23f`。rules、build、list 授权已排队，须收到执行证据后再放行实际测试，不能以消息入队代替执行。

### 集成验证 11 · 跨端构建输入复核

- `D/verify/round1-cross-check.json`：主会话复算 `round1-retry2.json` 105 项、r04 生成输入 1,959 件、Rust 215 件、Battle 2,118 件和无头 14,684 件无漂移。首次复算错误地将 119 份 spdlog 相对路径按主仓寻址，已按 `D/bt/r02/sources.json` 的 `B/BT/spdlog` 逐件复核。与无头共同输入分别为 592、181、1,894 件，逐字节相同。
- macOS 14,617 项超集与当前源、与无头交集（14,426 项）均仅差 `LoadoutBookTest.cpp` 和 `AttributeCurveKeyTest.cpp`。复扫 2,322 份 .d 零命中，Battle 两件均未收录。保留当时外部校验退出 1 和原包缺框架的边界。正式 Content 无差异，各仓无暂存；根仓另有自主数值与移动计划等外部工作，保持隔离。
- 原 D/sim 执行者（ses_d4453182effeEPobDajLKjZzCy）sync 完成后任务板状态不确定，尚未确认后续执行；向同一会话澄清仅一次授权，不并发另起。D/data 原执行者（ses_d448a9df9ffe41d7tUNJOL9hI1）只做两件提升的预检及干跑，正式写入另待主会话核定。

### 集成验证 12 · 写入前预检

- 旧交接滞留，已核 r03 只有 sync 成功、无 `.busy`、无阶段进程。关闭已过期的交接并在原会话恢复，沿用原核定令牌继续 rules/build/list，不重复同步。未授权实际用例。
- 主会话审读 `D/promote/promote.py`、`review.md`，复算脚本 SHA `644e58e126c91de3aaf8a9fc2ee77850368ad2efbeea7acadeafcad5eb3144f5` 和 `dry-run.json` SHA `a91fdd1a34705a10ab00af28187d7338a136fad1fe2d013a8c02264acf40c537`。两次双扫描凭据一致，备份与正式旧件、新件与 r04 输出逐一匹配。仅授权 Alice 夹具演练写入与故障恢复。两件非原子切换，须验收合流、排除使用方及写入方、重新核定旧状态后才可操作正式目录。

### 集成验证 13 · r03 注册与写入演练

- r03 规则、五个 Debug 目标和列举全为 0。主会话按 `lane.py:88–100` 还原三类外部路径（绝对路径、工具名=路径、lane/脚本），复核 143 个外部依赖、14,684 项输入及 5 个二进制，清单 SHA `86eb63c299765d07efc96c2ea9809d6ddee1fd6496e4d46bb62b4d03231f36e6`。四个列表 1,421+8+42+63 项与 r02 名称、顺序和文件字节一致；`PackedWeaponActiveTest.cpp` 与 B 同字节，保护分支仍为准备后返回。CASE_REVIEW `6b8239e6b364704e9273c9c7e5e7ef6e9682432ed7fca234f602c7eef5e4ae3a` 已核定，授权一次 tests/cli/finish。
- `D/promote/rehearsal` 禁止正式树读写，主会话重算 45 个独立文件及三组终态。成功例两件同新件，第二件短写 1 MiB 后中断能同时恢复两旧件；偏移 1,048,637 插入外来字节后成功拒绝覆盖异常 bin，仅还原报告并留未完成记录。未验断电、强杀或无锁并发写入。正式写入尚未执行。

### 集成验证 14 · 首轮无头验收合流

- `D/sim/rounds/r03/review-xml/evidence.sha256` SHA `393ca9a3dbe2616fb2b11da2d1aea462123515ca8b2375f35e471026d5a43cc9`。主会话复核 533 件证据、四套 XML 名称顺序及断言、五个二进制和 finish 实时来源，tests、cli、finish 均退出 0。1,534 条记录、2,345,982 次断言，扣除 PartyState 27 例/650 断言及 G8 准备 1 例/73 断言，**1,506 例、2,345,259 条断言通过，零失败、零跳过**。唯一 r02→r03 结果差异是固定 schema 断言恢复通过。相对 B 新增 6 条错误日志来自 AI 配对与技能链环负例，不计作正常行为。
- 100 条 CLI 命令退出 0。独立对照 74 份摘要各同金样及 B 实跑（573,140 B），12 份候选两轮各同 B 且互同（每轮 14,384 B），184 次字节比较全部一致。仍是 setup4/snapshot32/replay28，未改变金样。G8 实发不在验收内，原严格导出、客户端原包及实机边界不变。
- 已复核跨端各清单和 105 项受控输入，正式 Content HEAD `88267a124b5ed85bdde6f75a01de741faef190a6`、无暂存或修改。独占者 ses_d448a9df9ffe41d7tUNJOL9hI1 获准仅以已审凭据执行一次两件提升，主会话收到完成凭据后独立执行只读 `verify` 并最终逐件对照。MG-1/2 尚未开始。

### 集成验证 15 · 首轮正式配置完成、独立格式批启动

- `D/promote/apply-evidence/exit.json` 唯一写入退出 0，`done.json` SHA `b7d4968bef1ca753429b7e17c226ca30bf9060c3505d9584fe164fedc8c853dc`。主会话核凭据、原 inode、权限、扩展属性、两份旧备份及 Git 差集。仅正式 `mugen/config/config.bin` 21,493,719 B 和 `lower_report.txt` 19,800 B 为未暂存修改。报告只改第 4 行；资源总数 10,548 件/2,920,738,754 B 与冻结清单逐件相同，另 10,546 件原样，含 924 地图与正式 B 动作包。
- 主会话执行 `D/config/r04/build/config_converter verify <正式 Content>`，禁网禁写且仅准读此二进制与正式 config.bin，退出 0、stderr 空，stdout 与隔离 verify 同字节；见 `D/verify/official-readback.json`。`D/verify/round1-official.json` 记录 105 项与 10 份文档，SHA `40ce71eb088afbadaae2a8d58ac934291c45c34337254480950d46d942acb6de`。首轮基线为 r03 的 setup4/snapshot32/replay28 + 新 schema；不得将旧金样或候选改为新值。
- 第二批现行合流目标：setup4/snapshot33/replay29，无历史局兼容，帧与协议不动。MG-1 属性与 Health（ses_d4454786affe595rbhnbQ9YqkL，D/mg1）；MG-2 AI 预约及工具技能槽边界（ses_d4453182effeEPobDajLKjZzCy，D/mg2）；版本常数及拒绝测试（ses_d448a9df9ffe41d7tUNJOL9hI1，D/versions）；现行契约（ses_d443e6fb9ffeCJDzFP8b3ArlG8，D/doc）；同 schema 跨版探针仅准备（ses_d445318d5ffe9pReSpCw6Z8GdM，D/format）；macOS 仅准备（ses_d4489c915ffeNDKAMj2USWHQiS，D/ax2）。合流前不建验。
- 下一步：复审版本及字段、工具和测试差集。新无头验证须单独审查 `SkillRules.cpp` 中唯一必要的预约清空等价替换，Battle 重核 `late_input_test.cpp`，不能放宽 G8 或改写旧脚本/清单。转换器独立重建验证自测与 config.bin 逐字节不变，双端重建；74 金样原字节、12 候选仅准逐一解释终局哈希差异且新两轮完全相同。保留 r03 证据及 r02 真实旧 writer，仍须新版拒绝且失败不覆盖。

### 集成验证 16 · 格式批代码冻结与重建

- 已核 MG-1 五件、MG-2 十九件、版本十一件及十份当前文档。新增 `StatsSnapshotTest.cpp` 和 `SkillIndices.h` 必须带入构建。十个版本拒绝循环保留历史常数，未来错版改为当前版本+1；`D/versions/future/new.sha256` 为最终文件清单，10 个用例更名。`SkillRules.cpp` 对 B 原字节仅 `clearCastForTransition` 一处清空语句变更，SHA `f16c3322350388c8ab69728f74523c5b2af8345e73c309ba5556cdf942b2ee85`。`D/verify/round2-freeze.json` 共 144 项，SHA `ab9d321b975952870a76f0ec03bf36ae2e9d259d212b6ddb1691efe1d77c4d46`。未触发 G8，判定仍待实跑。
- 原配置执行者会话无法恢复，未重复委派。主会话仅运行已核固定 `D/config/pipeline.py run r05` 一次（sh_2bc5bb9ba001Typ9PJ1JUJk33L），`D/verify/r05-validation.json`。1,960 份输入逐件一致，10 改 1 增。Release 构建、自测 1,060 PASS、容缺、verify、表/地图、AI 展开对照均 0。严格、旧 AI 直接比较及对审核基线比较仍为 1，整轮 1；严格 56/56 缺项、631 个可选、182 饱和与前轮同，旧 AI 表维度和相对审核 B 的配置包及报告两件差异不变。主会话逐件重算对 r04：容缺 2,198/2,198、严格已产 2,187/2,187 同字节，正式配置包、报告和 avatar 全同；没有再写正式 Content。
- `D/bt2/r03` 已独立核对来源及副本 2,119 件，12 改加 `SkillIndices.h`，G8 静态复审清单中仅 `late_input_test.cpp` 变更（`70854159d95f2c16f37f91a42543eb35ccc41366fcba57f3e58d23f9e9cc8533`）。授权以 `715aa2dd97529f7c77a940206bf4a93c3945e179a17f2c80181ef8c87e05d7de` 独立构建及两套离线实跑。`D/sim/rounds/r04` 仅授权新脚本与 sync。`D/ax2` 核 23 份准备证据、5,499 份引擎/依赖和全量 Content 参考指纹，授权预览，不沿用原成包。`D/format/format33-prep` 尚待审脚本，必须使用新目录已验 OBJECT，禁止改旧样本或改头替代跨版。

### 集成验证 17 · 格式批战斗服、无头名单与客户端预览

- `D/bt2/run.zsh build r03`、`test r03`：9 个阶段及子步骤退出均 0，Release 三目标、主套 1,834 PASS、重入边界 35 PASS，零失败、零跳过。主会话复算 2,119 个输入、3 个二进制与 47 项证据（`verification.sha256` 摘要 `f5b61f645a3645ff38eb53061b57c7e19f805bac9dd9cf97f6b7f33190af8111`）。较 r02 主套 1,824 条原序同文、4 条描述更新、旧一条拒绝扩为 v27/28/30 各验证错误与保留原回放两条，净增 5。边界去时间后全文相同。仍有 12 条编译警告及 240 条沙盒缓存拒写，不作联网或实机结论。
- `D/sim/lane33.zsh r04` 的 sync、rules、build、list 全为 0；主会话复核 `SOURCE_REVIEW=c7d23d15e2aa308c2e1bf78bde4bb4e27686e8c3a6c58da812770f623ea58bc3`，14,686 项 `6492f139e7395caaa26d66caa6ee8fe36499e9ead1953d32895934b4cc26bbd6`，143 外部 `bd2f500a5ca051d6ae3f6a67a0af356c47719cbe0eaa1a086b588a7605df0a1f`，Debug arm64 五目标 `dfca1583a313e43e5687cfc2ba27c96277153c64473163d74581ea0e5ddda60c`。473 条 error 均为 xcrun 系统缓存被沙盒拒写。核 68 项名单证据，默认 1,423，原序 10 更名、两新增在 1,305/1,409；另三套 8/42/63 和 r03 原字节一致。G8 保护与 B 原字节一致，不算验收。核定 `CASE_REVIEW=1db6b0ce199e302bcff19de350846ce048043f0e466690319932516c00bfe446` 后授权原执行者 tests、cli、finish，原严格退出码保留。同批只读对象授权 `D/format/format33-prep/validate33.py` 独立 `--round r04 --tag first`；只跑 72 帧方向样本。
- `D/ax2` 预览退出 0，14,619 件 `0700bc5329794a3b6bbccd10d81495b7483a84eec08158085a01ed8a42f766d0`。33 改 2 新增全在冻结范围；无资源或第三方变化。预览令牌 `206506e610853080f5e2c0a75b533584cbcaa93b83f28e89826ea7c7178ee5ae`。已向原执行者交接同一轮唯一一次 apply 至双目标构建和包复核，任务板未确认消费，不能另起重复命令。原 12 套 181 例和另 4 个恢复候选须两组分别列名、复核、实跑，非全套授权。
- 恢复后复核根及相关子仓 HEAD 和暂存状态，受控 144 项（含 3 个应不存在的旧表路径）均吻合，正式 Content 仅配置包和报告两件未暂存。后续精简不与当前轮并改输入。

### 集成验证 18 · 同配置的跨版拒绝与新版续推

- `D/format/format33-prep/{outer-r04-first,run-r04-first}`：禁网沙盒 `validate33.py --round r04 --tag first` 唯一执行，退出 0。主会话复核旧 14 件、新 17 件输出、1,604 个依赖指纹（含 136 个本轮 CLI 链接对象）、脚本与原始运行日志。新输出清单 SHA `0e9d6d22b4a6b4251241b6c0f2d2b5bd4f9b53e7bbed92eb444a92ddbedce040`。与旧 `r02-format32` 同 schema、setup4 原字节相同；两个正常方向快照、两个旧 writer 人工快照在读完版本 4 B 后均拒绝，旧回放文件和内存均因版本头拒绝（内存游标 8），均未覆盖既有状态。
- 房间 20001、单人、无武器/AI、仅方向。72 个 41 B 输入逐帧一致，3,122 B 回放仅偏移 7 的版本和 3,114–3,121 的终局 hash 变化（6148596392825072812 → 15083255054744647005）。73 个状态剔除版本和变更字段后投影逐字节相同，投影清单文件 SHA `8d3671763892d0fcff8567676dadcdbdf7bf248c94611f25713f0881ed489e56`。每状态净减 412 B 仅指该样本；帧 12、39 原片各由 5,259 B 减至 4,847 B；另 71 份旧状态只有原始投影、布局和 hash，探针仅在内存复算旧 hash。
- 新版逐帧克隆、读回、文件回放、从 12/39 恢复及重同步、20/46 延迟确认各实际回滚一次并重推一帧，纠正后至 72 帧与直推字节及 hash 一致。两条 `[E] resync snapshot deserialize failed` 是读取旧快照的预期负例，复核旧历史和会话保留。不代表真实联网、多人恢复或 G8。
- 后批只读依赖核查：CF-2（ses_d4393865affejpZe2nlqOPe6Gw）、WP-4（ses_d4393865affdysfMYlFydB66yq）、CL-02/03（ses_d4454792dffeOUFn1U8kEeNXNX）；均无代码写权限。

### 集成验证 19 · macOS 配置失败与独立后批候选

- 原预览已完成但交接滞留，清理失效交接并恢复同一任务时才发现原授权已执行至 config。以文件为准：`A=D/ax2` 的 `round2-apply` 和 `round2-verify-pre` 均 0，`round2-config` 为 1（日志 SHA `430ca73934d8f1f4fc20ad084e4fbffae2c376c0f71728d3f3ff4e7358b1fede`）；恢复者未重跑。核对 14,619 项副本和工作树、5,499 件引擎及 144 项冻结内容无漂移，无 app。`engine/core/CMakeLists.txt:180,324` 两次 configure_file 写头文件临时件及 `3rdparty/lua/plainlua/CMakeLists.txt:44` 写 plainlua.def 被引擎只读沙盒拒绝。
- 原任务 ses_d4489c915ffeNDKAMj2USWHQiS 独占全新 `A/r02/ax2`。保留 A 全部失败证据，复用已核只读输入复制新树，不复用失败 build 或系统缓存；仅新副本允许这三件引擎生成件和两件对应临时文件的精确写权限，必须重新核对所有引擎文件、源码和资源。复核后方可继续双目标及包检查；未授权启动。
- CF-2 两端共用 35 条归档引用，工具按字段全报一基、共享加载按行首错零基，不能合并调度；WP-4 仅闭源 skillId 由候选归档派生，不缓存可变叶属性，不增 setup 正号限制。已派独立 Alice 候选：`D/cf2-src`（ses_d438c214dffeUTXNuWP3eDu7Nw）、`D/cf2-tests`（ses_d445318d5ffe9pReSpCw6Z8GdM）、`D/wp4-index`（ses_d448a9df9ffe41d7tUNJOL9hI1）。不能写工作树，未授权构建或打包。去掉无效 PvP 透传另核，尤其 `PackedWeaponActiveTest.cpp` 必须保护实发前返回，不能跳过来源复审。
- CL-02 HUD 插值与已发布身体在候选期间可能不同，CL-03 首次 NPC 装配在进城请求前、首次地图正式发布时再创建，后一次 bool 被忽略。两者不能直接按无损合并处理；贴身出生、纠偏及返城快照触发时序必须分别保留。移动计划文档不等于当前写权限。

### 集成验证 20 · 无头实跑与后批候选冻结

- **用户明确选择：城镇首次显示时 NPC 正式创建失败，阻止进入并提示重试。** 保留已显示场景及未消费的返城数据，不能允许无 NPC 揭盖。单列 CL-03 行为修正，尚未实施；不改变贴身出生、纠偏触发规则。
- **用户随后单独选择：技能按钮避让跟随画面里实际显示的人物。** CL-02 使用已发布、已插值的本机角色原点，与相机矩形同批发布；新画面尚未就绪保留旧投影，不跟随受击抖动或骨架偏移，不改点击和施法。单列行为修正，尚未实施；与 CL-03、移动计划共用的文件必须串行。
- `D/sim/rounds/r04` 的 `tests=0 / cli=1 / finish=1`。主会话复核 585 项证据（清单 SHA `8afd2e3171390bcf5e1d05c91e4b9d90437f5cc0d89c2c4018041b879d299226`）、14,686 项来源/副本、143 外部、5 二进制及末态清单。`D/verify/r04-headless-validation.json` SHA `518d839ca3f864d59723763a5e6de78bb0ad4a35bbf72d3e44ddaa6d85f4d45e`。四 XML 共 1,536 例、2,346,089 断言，扣重复 27/650 与 G8 仅准备 1/73，验收 1,508 例、2,345,366 断言，零失败/零跳过，较 r03 多 2 例、107 断言。逐例净差见 `review/xml-changes.tsv`：版本、单一绑定和新增快照覆盖；仅增加两条预期的 resync 错版错误日志。
- 原 100 条子命令全部为 0。74 份金样同正式、B 金样及 B 实跑和 r03，未修改。12 份非召唤候选新版两轮全同；对 B 及 r03 仅第 2 行末的唯一 16 位终局 hash 变化，其他原字节相同。严格 184 项为 160 同、24 不同，因而 cli=1，finish 仅因此非零，不重跑或放宽。`review/candidates.md`、`candidates.tsv` 逐一对应 min/max 的空武器、仅武器、两个不同入口先手、长按及双人 PvP。`sim_cli/main.cpp:683–724` 只给命名字段场景附加终局 `World::hash()`；`World.cpp:228–235,287–291` 包含快照版本和新反射布局。满足本次单独约定的跨版摘要条件，不代表传统场景有 hash 对照或全部隐藏状态等价。下一轮同版须与本轮候选完整字节一致。
- `N=A/r02/ax2` 独立副本配置成功，原 14,619 + 5,499 件及三个生成件哈希复核相同，arm64 Release、依赖关系正确。首次 build=2，depend 时 `/bin/sh` 绝对路径 cd 报 Not a directory，尚无成包结论。已授权原执行者只读对照，限实证系两个祖先目录 stat 不可见、只加两条精确元数据权限能解决且仍禁止读目录内容，方可续建一次。
- 三个隔离候选共 15 件，14 改 1 增。主会话复核原件、脚本和差异、35 条规则顺序及边界。`D/verify/round3-proposed-1.json` SHA `3a82a44081df2c502129dd8e4e030d655643ca6d25a5bfb3d9b889137dbf8100`。CF-2 同一作者转 `D/cf2-run` 仅 Release 转换器自测（八改一增）；WP-4 同一作者转 `D/wp4-signature` 基于前批索引候选准备无效参数清理，保护 G8 及真实 PvP 路径。本阶段不提升到工程，不复写以前证据。

### 集成验证 21 · 第二轮来源合流与第三轮隔离输入

- `D/verify/round2-cross-check.json` SHA `ac92cc2b77501e505adf49757e651c972e7ee85c697e5619e792a4844008323c`。五路与冻结清单去重共 16,515 路径（含三个应不存在的旧表）；同路径均同 SHA，逐件核当前来源一致。与无头交集：Mac 14,428、Battle 1,895、转换器 593、Rust 181、冻结表 113。首次扫描另计了 7 个 Finder 文件，已核 `D/data/excluded.json` 原八件（含 .git）精确一致；正式 10,548 项 2,920,738,754 B 均匹配，定域 diff --check 通过、无暂存。仅验证输入，不代表 Mac 成包或测试通过。
- `D/cf2-run/one` 核新清单 `360c6673a736fd47aa14e1e8af4ef0156c5b46d85b4cd040366a9abe3a5386e7` 1,961 项、39 头及 Release 二进制 `f0232a042671d3a74d645d2b043e15e3a9cb198f52543b601d4a09062397edf5`。configure / build / selftest 全 0，原序 1,060 PASS 加两个诊断检查共 1,062 PASS。仅授权同一任务在新的 export 目录生成、核对及破坏单一归档引用的失败不覆盖检查，不可和战斗实跑重叠。
- `D/wp4-signature` 22 对文件，3 件接 WP-4 索引版，19 件接工作树。主会话复核全差异和 G8 原文件唯一精确替换：B `11ab9e709b2d87c09d9a7c3a7b302a95212da1db5e6457ea1202aebbbd5752cb` 仅 240/273/382/385 去 `, false`、去 241/274 重复 true 检查，候选 `f90b0b2d24aacae7d1499bba4ba1db409636eb59c41680375302e0755cfd2925`。原 433–444 移至 431–442，调用表及整个保护分支原字节，准备例仍不计通过。准入真实双模式由 `validateWorldSetup` 覆盖。此步预计单独净减 367 断言，与新加测试增量分开核。
- 只读候选清单 `D/verify/round3-proposed-2.json` SHA `224b946cffdf938f0bb54b1ba93f25916c82770a36c91090ec067575acb73d54`，34 件（33 改，新增 PackedRefs.h），未写工程。相对现清单预期无头 29 改 1 增、Battle 12 改 1 增、Mac 28 改 1 增。无头、Battle 原会话无法由宿主恢复，两个准备请求均明确未送达，未重派或执行。`D/hud2` 另交原 des-2 仅隔离准备 CL-02，不能纳入 34 件保行为候选。

### 集成验证 22 · 原包、故障对照与统一候选树

- `N=D/ax2/r02/ax2`：确认 `/bin/sh` 的 cd 在原沙盒下两次失败，父路径 D 和 A 的 stat 被拒，仅给这两处目录本身增加 metadata 权限即可通过，未开放目录内容。`recover-build` 退出 0，主目标及测试目标成功。首次验包包装器错误拦截输入清单；直接验包因禁启动策略下 `os.access(X_OK)` 为假而失败。主会话复核两个程序都是本人所有、独立 0700 普通文件，外部 X_OK 为真，策略内为假。未放开执行；仅静态脚本改查所属者与权限位，原失败保留。`pkg-static`、`local`、`compare`、`external` 及动态库核验均为 0。
- 主会话独立核对两包各 10,610 文件、2,921,467,421 B（10,548 Content + 61 着色器 + 1 图标）与来源全同，清单 `1be213c2fa76564f4096d930854901e0eed7151cde050771620b000d56a8402d`。主程序 `991c981ccaee5db0d90d40b68cc6f1d59d9aeb9371f53e66a4aae68902617fdb`、测试程序 `189ae3f23b63ffd2ffd09b50f2b1f637194909e26a7871894a6db5517435648a` 均缺 @rpath/soft_oal.framework/Versions/C/soft_oal。`pkg-static-tests` 的 .d 断言 1：42 处含 `../` 的不同路径拼写，主会话以规范路径逐条重查 11 件测试源的对象、依赖和链接，真实差异为 0，见 `D/verify/ax2-deps.json`。仅允许独立 `D/ax2-play` 测试副本补同轮框架及 A/B 分列两份 XML，实际测试另批。
- `D/cf2-run/export` 对 r05 严格已产 2,187/2,187、容缺 2,198/2,198 逐字节相同，严格 1 保留 56 处缺失；容缺、verify、表及地图 0。去除工作目录和命令两行后验证输出一致。隔离将 `skill_hit[id=1].floorDisplacementId` 从 -1 改成 2147483647，返回 1，源、降级和共享加载三道诊断，396 件故障清单仅报告改变，原包字节及 inode 不变。`fault-result.json` SHA `ef4eb3b4d6a546e774b8d7a582e8c3e33ff51d51e4a6511ff83850f529b4ed73`。34 件最终候选相较此前 15 件，转换器收集超集多改 `sim/skill/LoadoutRules.h`；210 份有效对象 .d 未引用该头，两件无 .d 的均是 CompilerId。三表、归档和脚本未变，不把来源超集说成完全相同。
- 主会话完成统一验证树 `D/integration3/tree`，34 件候选和其它已核输入合并，16,469 项逐件复算，文件 0444、目录 0555。来源 `inputs.tsv` SHA `74df97e34933a11eff4b4ad042656aeb8fb7ca6a9bbdf33c78eaebe2ce9d7f99`，`D/verify/r3-projections/merged.sha256` 摘要 `e95b327a0d7d6e3273daddb4cc0ed24c0d45f36cba874f590347a7cf08cbf34e`。构建者只读本树，不再执行此前未送达的两份同步。loader 回归作者（ses_d445318d5ffe9pReSpCw6Z8GdM）负责 `integration3/headless` 规则、Debug 五目标和实际列名，WP-4B 作者（ses_d448a9df9ffe41d7tUNJOL9hI1）负责 `integration3/battle` Release 三目标及离线两套。均待证据。
- `D/hud2` 11 件基准匹配，CL-02 候选变更 9 件，`CL-02.patch` SHA `9e5af142671022d1d1859c736e4d0cf3bb2b7517d633012fce92b8b31036a1db`，新增候选跨帧、同帧纠偏及变身处理的测试，尚不作实测结论。原设计者继续 `D/npc3` 候选，按用户选择阻止失败揭盖，与 HUD 共用文件以上述副本为基础。两批均不在本次保行为树。

### 集成验证 23 · 构建后核验与无头执行范围

- `D/ax2-play` 原独立测试包及同轮框架各复制一次。`evidence/assemble.exit=1`：`verify.py:140` 复核原件时以 `xb` 重建已存在的原件清单失败。仅委托原作者为现有副本补验字节、权限、独立 inode、内链、运行库解析及两份实际名单。不得重装、重签或改原件与已有记录；此时尚无实跑结果。
- `D/integration3/battle` 实际配置和三目标各自退出 0；`build.exit=1` 在编译后检查：主会话复现沙盒外三件 X_OK 均为真，原策略内仅服务为假，均为本人独立单链 0700 普通 arm64 可执行文件。保持禁止启动服务。2,120 份来源及 21 份审核件复查一致；`postbuild.exit=0`，凭据 SHA `7d04b6993d9c792241f456f712fed7c272df5ae5403e2632ae98cafa524290b3`。`check.exit=1`：原 Mach-O 头 tuple 与读回的 JSON 数组直接比较；主会话独立复算三件，每件仅此类型不同，8 个整数及其余字段逐项全同。原作者仅追加独立核验，链接、依赖、符号通过方可离线实跑。
- `D/integration3/headless` 主会话核 `evidence.sha256` 80 项（清单 SHA `9268a37816a146d93ed4ac08249c85c02d63814f6df6f17c41ef2497b73b83c4`）、14,687 项输入和 143 外部，五件 Debug arm64 二进制清单 `6c271612c45ff571d46e3fcfb21220430037f44565ec2eeb7fbfa4fa5efabee6`，四份名单清单 `bf1213d0ccecb99dde24ede16706e8df61eb70ddbee418417b58481bdbd90044`。规则、配置、构建和列名退出均为 0，463 份 .d 中 836 件树内、23 件引擎来源，无非清单依赖。警告仍有并行交错。主套 1,423→1,427（4 新 1 改名），其余 8/42/63，新旧共同名称同序。已核 G8 保护至文件末尾与 r04 原字节相同。原作者仅在 `headless/run` 使用现有二进制，先四套 XML、后 100 条 CLI，冻结和金样不变；以 r04 同版逐字节等价为准，另留旧版差异。预测主套较 r04 净增 3,734 断言：CF-2 370+283，WP-4 11×305+63+19+11，WP-4B −367，非实测。
- 主会话复核 `D/verify/r3-projections/ax.sha256`（`6152b5cd1259eacec5777513a977ff1968b088dfe95299510edd0a76387e145a`）与只读合流树 Client 的 14,620 件逐件一致。相较 N，28 改 1 增；唯一 `Tests/` 变化为 `PartyTransitionTest.cpp:2751` 去掉无效的 `false` 参数，非新增用例。尚未执行第三轮 Mac 构建。跨仓只读复盘见起点，相关 HEAD、gitlink 无变，无暂存；Content 仍仅两件配置产物变化。

### 集成验证 24 · 战斗服同版结果与客户端名单

- 第三轮 `D/integration3/battle/verification.sha256`（`1ca26638770efb661d59ef9ac2d6b88c06c276c40467e7844b0a721a7ea23be9`）99 件复核通过。`check2`、两套实跑及 `test` 退出均 0，未重复编译，未启动服务。重核 2,120+21 项输入、225 份 .d、598 个树内依赖、12 件链接相关文件、三个目标各五个本轮静态库；`BattleRoom` 和 `battle_room_test` 引用的 `(PlayerSetup const&, HotbarSlotId*)` 与 `LoadoutRules` 定义同符号。12 条编译警告同 r03，另有 241 行 xcrun_db 缓存写入被拒，未放开。主套 1,834/1,834、重入 35/35，0 失败、0 跳过，逐行复核同序，去时间戳后主套 112 行负例（102 `[error]`、10 `[E]`）一致，其余差异仅 15 行耗时及 1 行挂载路径；重入无差异。
- 第二轮 `D/ax2-play/evidence/listing-evidence.sha256`（`55ef47ab4be97e4adfe84165098d48fbf08f658a92e2b7ba29dde1fa503a66b6`）88 件及两组各 26 个启动指纹全核。`recover`、两份列名及核验退出均 0。主会话逐件比对现有副本 10,619 文件、176 目录、4 条框架内链，其中资源 10,610 件；核原件与副本独立 inode、权限及内容、运行库路径。原包仍缺库。名单 A 12 套 181 项、B 3 套中 4 个指定项，套件、名称、文件、行号与静态表逐一相同。只授权此副本用原沙盒和分别全新运行目录各实跑一次；`ses_d4489c915ffeNDKAMj2USWHQiS` 负责，未作通过结论。
- 无头 `headless/run/tests.exit=1`：Homebrew 启动器在进入核验前派生的 Python.app 被禁；未执行用例或 CLI。仅核准同一版本精确解释器路径（SHA `619a54258d9057844c176bfb41b56501ee8d00966929c899c2aae73c7ddac506`），保留已失败的启动记录。第三轮客户端另由 `ses_d448a9df9ffe41d7tUNJOL9hI1` 在 `D/integration3/mac` 独占，以合流树原目录只读构建，单独复制 5,499 件引擎输入，限构建与静态验包。
- 后批 Rust 候选仅在独立目录，`D/rp/run-1/inputs.json` SHA `27480c63f4cb23769eb56aed228b21f917d5ad780f989c94389f53cda9434af0`，215 项与当前正式输入一致。SV-3（`ses_d4357c8b0ffeh5gaIuPLZGVPAY`）在 `D/sv3` 独占 player 的三处写入收尾；SV-5（`ses_d4357c8b0ffdTy49O1D6V1l6PC`）在 `D/sv5` 独占 Game 的 61013 读取与请求共用。只做保行为版本与测试候选，未授权改协议、服务生命周期、准入规则、数据库或正式工程。

### 集成验证 25 · 断言次数与后批候选交接

- `D/ax2-play/execution/stopped-A.sha256` 76 项 SHA `d2ac453df77e07c1e86ca72d5e5e2f087c1bec72e0d10e8e2c58535683122edb`，应用及前后核验 0，`results-A.exit=1` 在固定 47,686 次断言核对处。主会话实查两轮 XML：名单内 181/181 成功、名单外 723 个均仅过滤，执行顺序、子例名称/行号/次序完全一致；本轮 48,249 次成功断言，失败 0，XML SHA `223aa2b3789089f8d3f1f0b49e7e6f536bbef610bd89b59a861c52cc671a1166`。62 行 stderr 原字节一致；归一来源路径后另 54 条负例及 5 条提示同序相同。38 例合计 +563：MapLifecycle +288（13 例均为 6 的倍数，complete 每轮 Preparing 多 6 次检查）、AvatarAppearanceReadiness +151、Delivery +121、DungeonTownRouting +3。四文件和 SyntheticPresentationFixture.h 未改，资源轮询内有断言。已要求提供逐例调用依据，不重跑 A，不推断日志没记录的等待轮次；相符后才可独立运行 B 四例。
- 静态审完 `D/sv3/sv3.patch`（`4b132594ad8415544a39d5c9bbd7e487388d22df10350f9944a6c0c58a926657`）、`D/sv5/sv5.diff`（`ab68ca181ea288e0412fc2650038c43042d11049c704b5df048b465588cb69fc`）。六种写入三处收尾共用，保留确认、重读和重读后各业务投影；61013 的精确缺席、常规进城、入本预约前后、返城对账分别保留原本不同的接纳条件，未混入畸形消息收紧。主会话复核 215 份正式及首轮隔离原件，12 改 2 增互不覆盖，合流 217 项预期 JSON SHA `e5b8017a6d9e52aa5a7fc2953972e09fe729b7191ea4843f4ad4be581eef0aa8`。仅授权 SV-3 作者独占 `D/rs-check` 按原离线方式验证，不动数据库及真实服务。
- 主会话静态复核 `D/npc3/CL-03.patch`（`f27accf5968ce049e72ad8cfed830da6dad8d1bbe9e97a5eb09b0f8c15c714b0`），原 14 件、12 件变化。候选在发布前装配，不拆旧树或消费未交付的 1424，失败走重建。叠加顺序 T → hud2 → npc3，4 件共用，两件 AvatarPresenter 无二次改动；相对 T 最终 19 件不同，投影 SHA `9cb7b036c6bd09a25def0deb3e456e14a78021600486a1d6ae75b3cf04e55f9e`。未见已移除 API 残留。原回归用程序化重建代替了按钮回调，故仅在新增 `D/presentation` 交原设计者补实际确认回调的回归与语法检查；尚未作行为验收或正式写回。

### 集成验证 26 · 第三轮无头及场景复核

- `D/integration3/headless/run`：原 `tests` Python.app 启动限制、`reportpre` 禁执行下 which 失败、`reportcases` 误找 cwd 而非 TMP 的 VFS、`reportgate` 未匹配 ECS 耗时等号后空格均保留退出 1。精确解释器许可、静态核工具路径和权限后 `reportpre3`、`tests2`、`reportcases2`、`reportgate2`、`cli2`、`reportfinal` 均 0。实跑四套及 CLI 共 104 条产品命令各一次，均 0。主会话复算 `reportfinal/evidence.sha256` 755 项（清单 SHA `c7700a675f32d2b7d7a1c36c672516ad4ce948b9d4a618983ed6c57c41dafc08`）、14,687 输入、143 外部、5 程序与 4 份名单未漂移。
- 四套 XML 1,427/2,331,164 + 8/13,315 + 42/915 + 63/4,431，均无失败或跳过。合计 1,540/2,349,825，扣 27/650 重复及 1/73 G8 仅准备例后净 1,512 例、2,349,102 断言。相对 r04 +4/+3,736，较静态预测多 2：新增两个用例都执行 `support/SkillClientConfig.h:111` 构造断言。逐例核十项计数变化，原序未变。新增 16 行 `[E]` 为故障拒绝，旧日志除三条耗时全同，四个 VFS 文件原字节。G8 仍未实发或验收。
- 100 条 CLI 命令归一目录后与 r04 相同，日志原字节一致。74 份摘要分别与原金样、B/HD/actual、r04 实跑原字节一致，12 份非召唤候选两轮分别与 r04 对应结果及彼此原字节一致。对 B/HD/first 另保留两轮共 24 个严格不同，逐件核仅第二行结尾的终局 hash，未改金样。主会话复核 `D/verify/r3-headless-check.json` SHA `7525d712af9239729c1a22b27b5e2430c4436ce32e8c58c4387bb6702b935edf`。
- 第二轮 144 项冻结内容与正式来源仍一致。第三轮 34 路径原 SHA 和候选 SHA 均对应 `round3-proposed-2.json`；原 14 路径已有本任务未提交差异（含未跟踪 LoadoutBookTest.cpp），无暂存。`Source/mugen/{AGENTS.md,DESIGN.md}` 是客户端和无头清单中仅有的两份现行契约文档；验收回填时须对这两件的纯文档差异单列，不冒称完整输入清单仍相同。未执行写回。

### 集成验证 27 · 第二轮定向验收结论与后批分工

- 主会话复核 `D/ax2-play/execution/execution-evidence.sha256` 195 件（`e649845942d22fe78dd104202480573175aa16f1d54dd0061e05d6b18c3baa1a`）。A 组 38 例调用行及差值均与各自的异步轮询步长相容，242 个子例同序；未记录轮次，不能据此声称唯一原因。`results-A.exit=1` 仍保留，`adjudicate-A.exit=0`。普通信息日志另有时间戳及 `npcOverlayPresent` 遮挡去重提示数量差异。B 组单独应用退出 0，4/4、56,186 条成功断言（147、147、20、55,872），0 失败，900 个名单外过滤，与 A 无重叠。B 的轮廓例通过普通及空事件两路实际像素读回、恢复与身份复用检查；不是物理触摸、视觉或音频验收。原 macOS 包仍缺框架，Xcode 未测。
- 第二轮结论为 **setup4/snapshot33/replay29 通过约定的离线与定向引擎验收**。主会话在回填及后批落地前复核六路 16,515 个来源路径、正式 10,548 个 Content 文件，无漂移；`D/verify/round2-accepted-inputs.json` SHA `ac643e9226e4df3e7b7f75f18c468aadd7bd7656d4a497ae28ef61a3981e8460`。旧跨版严格候选差异、严格文案缺项、原包与实机限制及 G8 冻结见前。原作者 `ses_d443e6fb9ffeCJDzFP8b3ArlG8` 仅回填十件指定文档中的现行待验收表述。
- `D/rs-check` 30 件清单 SHA `938b118f58486927c8ee8fb829caf73edf22562be7e0337b98f193593febb5bf`，217 项和协议前后核对通过。主会话初次仅按名称统计遇到 4 个跨套同名，补用 suite + 名称 + 状态（含忽略原因）核对 13 套，原 505 通过、15 忽略不变，SV-3 +2、SV-5 +6 共 513 通过，无失败/过滤，未连接数据库。只授权 `ses_d4357c8b0ffeh5gaIuPLZGVPAY` 将 14 件经测 Rust 字节写回正式工程，备份至 `D/rs-applied`，并重跑含 Rust 注释的规则检查；其中 12 件命中无头来源超集，但不编入 C++。后批 `ses_d445318d5ffe9pReSpCw6Z8GdM` 只在 `D/mg6` 准备 Ability 拒绝路径优化，保持同版。
- `D/presentation` 38 件证据指纹、14,620 件投影及 17 个建议精确名称核过。追加仅 TownNavigationTest.cpp，保留程序化路径，另从可见提示 `confirmButton` 派发 Click 走真实重建，检查原号、快照一次消费和 RPC 序号。现投影 SHA `696f4d9873675ebe81d721365eca25c67702e23129191e8f1ee40fd7f03f1870`，19 件变化（13 cpp、6 h）源码同预期，13 次 `-fsyntax-only` 全 0，有引擎既有弃用警告。另由 `ses_d4489c915ffeNDKAMj2USWHQiS` 独占 `D/visual-build` 进行干净双目标构建和静态核验，不启动。仍待验证，非正式工程内容。

### 集成验证 28 · 文档与 Rust 正式工作树

- MG-1/2 指定十份文档核毕，九份已更新，Config/AI.md 无待验收措辞未改。`D/doc/accepted33/accepted33.patch` SHA `86554b1851b7eb0692847f66ebe1a517202b64d184387c0e4267c4b7dbac2777`。主会话核过九个链接与根 README 唯一 `mg12-validation` 锚点、十份旧新字节及验收文字，保留既有严格失败和未验项。
- 正式 Rust SV-3/SV-5 落地，12 改 2 新；主会话核 12 备份、14 份权限、217 项正式字节均和已验树相同、18 件协议 SHA 与 mtime 未变。`D/rs-applied/rules.exit=1`：独立环境没传 AX_ROOT，`check_rules.ps1:531` 提前停止。核原指纹与前提后由主会话沿用原禁网限写规则，在全新 `rs-applied/rules-with-ax` 独立 HOME 和临时目录补 `AX_ROOT=/Users/fangcheng/work/ax_engine`，项目根按原命令完整实跑退出 0，输出空；命令记录 SHA `6394df16f2129777e493638107678702f5fdde41ed846946e5fa943b94648f97`。未重跑 Cargo。
- 主会话全量核 `D/verify/post-sv35-doc33.json` SHA `910a5e1f7032d147aa379c806d479ac87d77287544eeebd1d70e087541a49494`，16,517 个路径（含 119 个隔离 spdlog 和 3 个应不存在旧表）。相对冻结恰 23 个已知变化，仅上述文档及 Rust，与待写回 34 项候选无重叠；相关仓库无暂存，定域 diff --check 通过，Content 仍仅首轮两件。无头检查采集 Rust 注释，不将 12 改 2 增视作原无头输入字节未变，C++ 二进制和场景不读取这些 .rs；第三轮落地仍需复跑规则。
- BT-7 原证据及共享房间调用核毕，`ses_d4357c8b0ffdTy49O1D6V1l6PC` 独占新 `D/bt7`，只准备抽取复活与 Collect 尾段只读事实，严禁改胜利留场、返城或复活扣费时序，不与 MG-6 写域重合。

### 集成验证 29 · 第三轮 macOS 静态复核与后批边界

- 主会话复核 `D/integration3/mac/verification.sha256`（`7b36d8c15e25cbe652e18074c072c75a7739dfa4a01d62f31a59fca43b728d25`）115 件、70 项产物及 14,620 客户端、5,499 引擎输入。arm64 Release 生产 / 测试 382 / 467 个对象在链接序列中逐一匹配，规范化 .d 依赖并集 2,564 / 2,671；测试目标含 85 源，含 11 个指定源。`inventory.exit=1` 是误禁 TestsHeadless 支持头，保留原错误；`inventory2=0`，生产 0、测试 15 个消费者。1,113 条警告，旧日志两条并发穿插归一后无新增。双包各 10,610 件资源、2,921,467,421 B，逐件与来源相符。生产 SHA `a7169b1101cfe2a24e00987044d2d20950bef431eb594b6e51753f5635d25780`，测试 SHA `72d3a023f024f6b259a995b8e6023e13a8cf5effd2dbdb870b1ba3fd2a459362`，同轮框架 `aca95c8446a0930968384ede8c951618b0feb14e3c41c0b41182631839b929de`，两原包均未嵌入。
- `D/verify/r3-mac-review.json` SHA `ae2fc6bd8e4e232074536bb65ccaf0053a50b1c7456b6f51448b7a53ac19fe8d`。已核第二轮列名证据 88 件，静态名单 A 181、B 4 的源码行与名称同 T。`ses_d4333fcafffeiMhhdhwlP6VPeF` 只在 `D/mac3-play` 创建独立测试副本、补同轮框架及分别列名，尚未授权实跑。`ses_d443e6fb9ffeCJDzFP8b3ArlG8` 仅在 `D/doc/r3-contract` 准备契约候选。34 件仍未写回。相对 T，拟正式来源在该清单上另有两件 mugen 文档和 12 件 Rust 变化，另两件新增 Rust 未在 T 内；落地须复验规则，不宣称全输入未变。
- `D/bt7/bt7.diff` SHA `499842b54c7102c34fed596b0bfdc868d870f6d3380787773f5ce897784bf62d`，主会话核 8 件原新及 29 件定点依赖。复活等待与预算分开，保留 Collect 文件、完成脉冲、循环及实体状态判定、倒计时负值与胜负优先级；新增无动作拾取末帧、复活与移除同帧及预算重验。与第三轮 34 件仅 BattleRoom.cpp 重合，必须基于 T 顺序叠加，不能从正式旧树直接覆盖。与 MG-6 两件无重合，均未合流、未实跑。
- `D/mg6` 已核 11 件交付，清单 SHA `48ed4a45b332b872ce68b3c084971f27fdd9d1c1160ab0887ee81f1f66055580`。`D/mg6-check/build.exit=1`：版本预期误写，系统代理尝试创建 xcrun 缓存被拒。未到候选编译。主会话从原 AbilityRules.cpp.o 实查 `clang-1700.4.4.1`、依赖及 SDK，原作者 `ses_d445318d5ffe9pReSpCw6Z8GdM` 只在 `D/mg6-check2` 直接调用同版 Xcode clang++ 与原 CLT SDK 做分配和行为对照。保留原失败。
- CL-02 控件补验另案：`BattleHudControlsTest.cpp:31–55` 的共同夹具按枚举顺序给槽 2 装备武器，测试采样未接实际模拟推进，但不依赖目录顺序决定冻结边界；不追加这 8 例。`ses_d4454792dffeOUFn1U8kEeNXNX` 仅在 `D/hud-unarmed` 为原 :351、:443 两个普通控件用例准备无武器夹具。`D/presentation` 原 17 项、独立构建及 G8 冻结范围不变。

### 集成验证 30 · 第三轮名单静态边界

- `D/mac3-play/evidence/assemble.exit=1`，主会话核 16 项清单 `af7d31aa1ad26386967b831accd017f095d911544727c7192521fe73f2ee8923`。原静态解析未退出 `PartyTransitionTest.cpp:2943–3091` 的 DungeonLocalStart，误纳 :3094 起 12 个全局用例。未产生 app 副本、未列名或运行。只按顶格右括号清空会误少 `WorldPresenterDeliveryTest.cpp` 的 23 例。按套件花括号深度重新核对，A 181、B 4 的静态四元组均与原表完全一致。原会话只在新 `D/mac3-play2` 继续组装、核验及列名，未放开实跑或扩大范围。

### 集成验证 31 · 引擎列名、表现静态与能力测量

- `D/mac3-play2/evidence/listing-evidence.sha256` SHA `724c4c6618120e12e97b0b65ca44d1a0760088ae66c518d51bc814d7b48d4e2c`。主会话复核 91 项、各 25 项启动指纹、独立副本 10,619 件文件、176 目录及 4 内链；两份实际列名 XML 与旧表按套件、文件、行号、名称逐项一致。仅授权原会话 `ses_d4333fcafffeiMhhdhwlP6VPeF` 在 `mac3-play2/execution` 依次定向实跑 A 181、B 4 各一次，未作通过结论。
- `D/doc/r3-contract/r3-contract.patch` SHA `ec26da1132eb0406f37d6bc637ee7b385c79f4bf2b979ca9c4f532d4b1454eaa`。主会话核十件原新字节、两条新增引用、单叶资格/诊断、三索引与归档引用契约。8 份候选，Config/AGENTS.md 和 AI.md 不改；尚未写回。
- 表现树 `D/visual-build/evidence.sha256` SHA `5ad47145298a81b9288516bf3b925d51afbe6c7530af6e771ae6d17b913a9a25`。主会话复核 142 项、20 产物、14,620 件客户端与 5,499 引擎、382 / 467 对象、1,499 个树内依赖、库和双包各 10,610 件资源，变更 13 个 cpp、6 个头，原包仍缺 OpenAL。`D/verify/visual-static-review.json` SHA `57d8056e422a163123aedea53083e311813453ebb16cb32dd1424f779a37851d`。`D/hud-unarmed` 8 件核过，只替换测试侧装配，八个用例正文不变；新 :387、479 全席位无武器且初始帧与施法序号均应为 0，Hotbar1 仅采样不提交。`ses_d4489c915ffeNDKAMj2USWHQiS` 只在 `D/visual-play` 重编这一个测试对象、同顺序重链、独立补框架及分 N 13、P 4、H 2 精确列名。暂未实跑。
- `D/mg6-check2/final/delivery.sha256` SHA `b00849d6e6b3211df427a584314ab8faac0a7018539654295643c1ae9e778863`。主会话复核 208 项、410 输入、334 原对象前后指纹，旧新同一测试各 22 例、3,521 断言成功。六轮 30 组每组 192 对共 5,760 对，逐行核对前后世界/RNG/能力列表及状态一致。重行 16 op 的单次概率或冷却拒绝由 22 次 / 9,732 B 降到 0，绑定拒绝 23 / 9,736 → 1 / 4，优先级拒绝 23 / 9,736 → 18 / 8,836，成功 22 / 9,732 → 17 / 8,832。合成 Debug 仅计窗口内 C++ new 请求，非耗时、峰值或正式流量；不是整入口零分配。尚待共享双端合流，未落地。
- 只读核实下一批：CL-07/FG-1 原 des-2，CL-04 `ses_d4328e28affe6U5W4Z8YHV0ZAZ`，BT-2 `ses_d4328e245ffe92NfzQQSfPsphd`。不授权改资格、离场、终局或重入政策。BT-2 需区分原席位排列、当前会话、路由归属、离场已准入与 F+1 实际移除，不能以在线位替代。

### 集成验证 32 · 客户端后续两项静态候选范围

- 主会话查 `UIWidgetExportTest.cpp:133–139` 原局部 UIManager 无初始化，`UIManager.cpp:135–138` 可先拒绝 StaleOwner，仅空弱引用不能证明进入 `_create()`。`ses_d4454792dffeOUFn1U8kEeNXNX` 独占 `D/ui-preflight`，先独立补有效 owner 的真实根绑定负例，再准备 CL-07/FG-1 A 批规则共源。保留每个实际实例预检、包所有权、启动必需/页面可缺进度条以及登录容器差异。暂不改窗口创建契约、直接工厂或新增拒绝。规则共源不等于十处窗口重复查询次数均已消除。
- `ses_d4357c8b0ffeh5gaIuPLZGVPAY` 独占 `D/party-delivery`，仅 CL-04 待导航参数与 launch 配对，保留请求预留、账本、场次参与、租约、导航票及返城凭据。接管失败的同步恢复和切角阻挡是等价性核查重点，不先验认为可改。九件允许文件与表现候选 19 件无交集，PartyTransitionTest.cpp 必须基于已有 WP-4B 调整。两项都未授权正式写回或启动。

### 集成验证 33 · 第三轮引擎实跑验收与写回授权

- 主会话复核 `D/mac3-play2/execution/execution-evidence.sha256` 208 项（`615fbf6425094b5ec07272ac8ae5ba0c500a7199e060a6d6fa431ef0d56029d2`），输入清单 A 38、B 44、原失败 97 项和上轮 195 项。使用测试副本，A、B 实跑各一次，应用退出均 0。两轮 XML 对比 904 个注册项、过滤状态、选中项与有序子例一致。A 12 套 181/181、242 子例，723 过滤，49,017 成功断言。`review-A.exit=1`、`driver-A.exit=1`：初次离线步长核算漏计 `WorldPresenterMapLifecycleTest.cpp:885` 的外层等待；内层 6、外层 9，差 15 相容。独立 `adjudicate-A.exit=0`，32 例合计 +768。stderr 同字节，负例一致，普通输出有时间戳和遮挡去重提示数量变化。
- B 精确 4/4、900 过滤、217,786 成功断言，其中两条警告各 147、受击 20、轮廓 217,472。仅轮廓差 +161,600，与 `ProtectionOutlineRenderTest.cpp:896–901` 和 `support/SyntheticPresentationFixture.h:402–409` 每次未就绪 2 条相容，不是像素数量，未观测实际循环次数。实际恢复及普通/空批画布读回均覆盖；不代表跨设备、音频或实际触控。原双包仍缺框架。
- 综合前述转换器、双端、无头与 CLI 证据，第三轮 CF-2/WP-4/WP-4B 通过约定的同版验收。主会话再核正式 16,517 个路径无漂移、34 个目标及原 14 处已有修改、十份文档和六仓 HEAD/暂存。仅 `ses_d443e6fb9ffeCJDzFP8b3ArlG8` 获准按已验来源写回 34 项 + 8 份文档、备份至 `D/r3-applied` 和跑正式规则，未作写回成功结论。后批、Content、金样及 G8 均不在内。

### 集成验证 34 · 表现测试重链与后批席位候选

- `D/visual-play/evidence/listing-evidence.sha256` SHA `1592b08b2dda00ac1d80341f7e7db59217b32d28320df07ba157526806fbfb7d`，主会话核 249 项、原 87 项停止记录和三路各 41 个启动指纹。只重编 BattleHudControlsTest.cpp，除源外 1,671 条依赖同序。原 467 对象及 .d 哈希相符，链接仅参数 398 替换该对象、478 改输出。初核把 libraries.tsv 总行数当作 48，实际为 48 静态库参数和 1 同轮 OpenAL；49 条均与原参数和哈希相符。新程序 `8ccd5dd64e3fb4127592771dd0e824509b6844187ad0e9003036b93e7ec5d285`，`assemble.exit=1` 因框架相对路径与包相对路径错比，`verify.exit=0` 独立核准，主会话逐件复核副本 10,619 件、176 目录、4 条内链文字及相对框架的真实目标，未重装。列名 XML 三组 13+4+2 四元组同来源，逗号已转义。只授权原会话在 `D/visual-play/execution` 依次三组各一次实跑，尚无行为结论。
- BT-2 原始实现和调用已查，`ses_d4357c8b0ffdTy49O1D6V1l6PC` 仅在 `D/bt2-seats` 基于 T → BT-7 做席位分离及定点回归候选；冻结名单顺序与运行会话、离场与路由、资格与投递不混用，终局、留场及重入政策不变。未授权修改正式树或实跑。

### 集成验证 35 · 写回前校验中止

- `D/r3-applied` dry=0、apply=1。主会话核 42 个目标仍为原态、41 份备份 SHA 正确；原 `plan.json` SHA `934b48039adb871a40b1505eb68bac369de81f4370440832bc80634a0887d124`。`writes.jsonl` 仅首件 `Source/character/loadout/LoadoutRules.cpp` begin，`project.py:157` 在文件已打开、内容已核 SHA 但首次写入前停止。只有该文件 `ctime_ns` 在 begin 后 202632 ns 变为 `1798465546532079632`，其余八项元数据（含 mtime、inode、权限）相同，尚不能断言系统变更原因。未执行规则。
- 仅原作者获准在 `D/r3-applied2` 重做前置全量核验与原范围写回。开前逐件含 ctime；打开后仅记录限定时间窗内孤立 ctime 差异，仍须验文件描述符和路径的身份、权限、大小、mtime、内容、稳定性。新文件独占创建；遇其他漂移先停，不重复写已完成文件。

### 集成验证 36 · 第三轮正式工作树完成

- `D/r3-applied2` dry / apply / rules 均 0。主会话核原清单叠经测 34 项与 8 份契约，恰 42 项：根 1、Client 32、Server 3、Tools 5、Config 1。两处备份各 41 件原字节相同；本次 42 项 begin/opened/ready/done 各一次，元数据/权限与回读无误，仅 SkillLocalLogicTest.cpp 在打开窗口内 ctime 单项变化，原内容/mtime 与身份未变。六仓 HEAD 不变、无暂存、定域空白检查通过，Content 仍仅首轮两件。`D/r3-applied2/final.json` SHA `01c45da027bf15f97fd61c5a3ca92b0231b49c7c6318a98d2aaa43de17eb575c`，正式基线 16,518 个路径全部符合。115 个本地链接，正式完整规则退出 0、双流空。与验收投影逐件复查，转换器及 Battle 一致，Mac 仅两份 .md，无头另有 12 件 .rs 已修改、另两件新增 Rust 不在旧清单，实际 C++ 输入不变。未重写资源、金样或协议，未提交推送。
- `D/ui-preflight` 已核 11 项证据及 9 旧 10 新。01 独立测试修正 SHA `b35757213b40d0698fea6a946adf91bcf3261b0c51394f04435b6a65fa26baf3`，02 规则共源候选 SHA `06618a392579aadb9dec9eed03098dbd0a71e3e2471a695a052d00d338996a9e`。`ses_d4333fcafffeiMhhdhwlP6VPeF` 只在 `D/ui-baseline` 以未改预检生产逻辑的表现树和 01 重编单测试、核验精确列名后实跑两例。不得混入 02，后者改变 ComponentBinding 实例布局，需覆盖全部实际消费者重编。两个候选都未写回。

### 集成验证 37 · 表现实跑复核与后批分层

- `D/visual-play/execution/execution-evidence.sha256` SHA `1a06a3da43ee12f6c1ed018611581c2865ccb5878c2a249bf94a52c8981158e2`。主会话核 235 件、历史列名 249 件、三组各 41 个启动指纹与 7 项输入；启动前逐件核输入的是 pins，post 再核 inputs 清单，非 pre 已含 inputs 总表（初查误判已纠正）。原始输出拆分、各阶段退出 0、程序 SHA、列名去查询参数、三份 911 注册表、精确四元组、过滤空节点及源/对象/框架/资源前后封存结果均相符。N 13/13、2591 断言、19 子例节点；P 4/4、847；H 2/2、158。共 19/19、3596，三次授权均已用，未重跑。
- N 覆盖快慢回包、可见确认按钮 Click 后重建真实 TownScreen、保留 1424 仅消费一次、原请求序号、同图与异图失败不替换旧树/音乐/句柄或确认事件、贴身与纠偏。P 覆盖身体/视口同步、同帧纠偏衰减、重建与变身退役。H 仅无武器两例，透明度变化与 Hotbar1 按下释放采样、冷却层独立。N/P 24/2 行 stderr 对应负例，H 空。未验证远程 RPC、物理触控、实机观感和音频播放；原包缺框架问题未改。19 项正式旧件已对 `provenance-19.tsv` 的 T 列、baseline-19、T、正式清单；`before-19` 是回调测试前、已叠 npc3 的中间态，不是正式基线。19 项与第三轮 Battle 投影无交集。
- `D/bt2-seats/new.sha256` SHA `3a67bdb18003569cc24816394447dc7dc595130e88b96ac4ed67e9befa1895b4`，5 件在 BT-7 后叠加，重叠 BattleRoom.cpp / party_dungeon_test.cpp。`D/party-delivery/new.sha256` SHA `98a6bde4801ac1356c96b671bf17dec955aea88a60dd253c84165135866d06a6`，9 件。核候选旧新字节和关键调用；未建验。第四轮准备：`ses_d430a73baffezu2KFtg1Wzodmp` 仅 `D/integration4` 独立冻结 visual（表现 19）与 tech（再叠 MG-6、BT-7、BT-2、CL-04 净 22）及各投影，不混入 UI 预检；`ses_d430a7308fferuHo6mt8NH9j6d` 只读筛 CL-04 安全名单。原契约与 Battle 两个旧会话无法续接，两条请求均未送达；契约、战斗服复建、正式规则和表现写回仍待完成。未授权修改正式树或启动新用例。

### 集成验证 38 · 缺导出基线与第四轮建验

- `D/ui-baseline/evidence.sha256` SHA `5563b7dbb9e5e7a0c129149c2e2c71d789afa56ed6b6e43b0e7ac29f88d776d0`，主会话核 213 项、原停点 196 项。01 单测独立重链程序 `4d09a1ef6935ee32b714aeffbbd9ca0bcfe69d633861d4c60557d9fc3a3da9a7`；原 467 个源/对象/.d、49 个库参数符合，链接仅换 470 和 478。初查把源 SHA 当 .d，实为第 4/5 列；两份 .d 除入口外 1755 项同序（1733 个唯一路径，22 个映射至首次下标）。未用 02 的头。列名与原始 XML 四元组相同，UIWidgetExport:282/288 两例 52+51 通过，909 空过滤节点。原 result、test-driver=1 来自假定 904 注册项，recheck=0，实为 911 项，未重跑。四行错误对应两次缺导出与两次窗口绑定失败。有效 owner、BindingFailure、失败前后原窗顺序与点击、包身份和最终卸载均有通过断言。02 共源候选仍隔离，保留窗口前检和各自阶段，非窗口双查已消除；后续须重编 ComponentBinding 全部消费者及复验 01/02 和安全回归。
- `I=D/integration4` 总清单 SHA `345777262d71bd7faa583582873cf255bbc5fe3aff7bebc6fdaebc024876478d`，visual / tech merged 分别 `41202c3a02e0c30ea2375f621d3a3f58fae6a2a8493f68c1d82dc9596623dd2b` / `5d404a0a8dad364b562d86ac5215e1d79b2243db94a8fb45d27f90de489ae0f6`。主会话从第三轮正式清单与各层候选独立重算，新增两件 town_snapshot Rust 归入 hd，分别核 16471 件，共 32942 个独立 inode、权限、字节、各投影、守卫和金样不变。visual 的 Battle 2120 件与上轮完全相同。tech 相对 visual 的 22 件改动分属 ax 17、bt 11、hd 20（有交集）。
- 只读 `I/tech` 独立建验：`ses_d43053e7dffe9kMAvgcs1pUg1d` 在 `D/r4-battle` 做技术层 Release 三目标与安全审查后主套和重入各一次；`ses_d43053e5cffe9pVmVaLHWH07Cv` 在 `D/r4-headless` 做完整规则、Debug 五目标及四套列名；`ses_d43053d80ffeyaV7OuHdBJJg1M` 在 `D/r4-mac` 做 macOS Release 双目标和依赖清点。尚无本轮构建结论，未批准无头用例、CLI 或引擎启动。不包含 CL-07/FG-1、终房留场、组队准入或 MG-7。

### 集成验证 39 · 组队导航回归边界

- `D/verify/r4-party-static16.tsv` SHA `887750f7447f0d5cada91964fa7a429fdd25947523795e7a65ddeeab5a1c3833`。按 tech 的原声明、行号及文件 SHA 核出 16 个完整用例：无 suite 的 9 例只用精确名称，PartyDisconnect 1、DungeonPartyStart 4、BattleScreenFailure 1、NetBattleRecovery 1。四个新增用例核接纳冲突及同步换代、stop 同 key 重绑、Rejected 实际弹窗选择、ButtonBack 工厂回调中的 1424。第二次旧按钮点击可能被 MessageDialog 的一次消费拦截，不能据此声称执行了过期回调。名单不是运行结果；列名必须重新逐四元组对齐，且核 _AX_TESTS=1、RUNTIME_IN_AXMOL、禁网沙盒、独立临时 HOME/偏好。`BattleScreenFailureTest.cpp:831` **不在名单内**，:866 另一个分支的恒真 epoch 不能当真实收件路径；:849 只有独立证明能精确过滤后才考虑，当前不批。不以其他模式的 init 结果替代此处二次 take 断言。
- 只读后续取证：`ses_d430a7308fferuHo6mt8NH9j6d` 续核预检 01/02 及必要安全回归；`ses_d4301b172ffeqz8v8G5LCFsWNS` 核 SV-4 预登记退出和移交；`ses_d4301b0e6ffeAp9TBqlOcp3ABL` 核 SV-6 Game 路由原子操作和 Town 解绑。无新实跑或写回授权。

### 集成验证 40 · 预留与路由保行为范围

- 核 `game/game/src/app/party/dungeon.rs:88–236,358–410` 与 `game_shared/{party_dungeon,party_membership,party_recovery}.rs`。11 处为同一精确令牌释放的 7+2+2 个出口。`ses_d42febf2affedvPOeuRZRzZAVd` 仅在 `D/sv4-release` 准备成员与 ID、回程编号、预选与登记拒绝三段收口；不提前返城编号检查，不延后或提前放掉切换权。真实试绑后失败按释放账户许可 → 等原会话解绑 → 释放预留；登记成功后离线/结果接管不得走此前出口。没有批准 Drop、另起任务或修改取消语义。Future 被主动丢弃的资源风险仅静态可能性，未证实生产触发。
- 核 `domain/battle.rs:93–121`、`game_shared/{duel_rejoin,party_entry,town_presence}.rs` 和 `domain/town.rs:51–97`。`ses_d42fdf784ffeAOk6IVFf4Emex8` 仅在 `D/sv6-routes` 复用持锁双表写入、共用 Town 锁内清理，保留空路由校验、已绑定前缀、尝试与代次归属及锁序。两路均只准备候选，均不改正式树、准入规则或恢复逻辑，未授权构建/运行。
- 独立待验证：`town_presence.rs:118–139,174–195` 先按原登录/epoch/绑定代次清索引，Gateway 回执后 `app/party/dungeon.rs:333–336` 再按 sid 无条件清理。若期间同 sid 重新绑定，后一次可能删新绑定；切换权和恢复等待限制并发，实际可达性未证实。保留原调用，不能把注入重绑下的行为变化算作等价精简；后续单独验证 ACK 时序。

### 集成验证 41 · 战斗服验收、无头列名与测试盲区

- `D/r4-battle/verification.sha256` SHA `971406fe256218db9c63de662dc67d71a8bb61e22e64692ea4dcde263c0c0d5f`，主会话核 137 证据、225 对象及 .d、17 项链接、三程序、598 实依赖、2120 输入，tech 11 项变化均为依赖。binaries 清单相对 bin/，前后各阶段清单相对 r4-battle/，按正确根核对一致。Release 三目标构建，主套 1884/1884，原 1834 条原序保留，新增 11+1+1+18+5+14；重入 35/35 原序一致。负例 102 条 [error]、10 条 [E]、主套/边界 13/3 警告均原序相同；新增预期 23 行、计时 15、资源根 1。原 audit=1 将 libyasio.a 三个消费者也算作生产者，audit2=0 限定 ar qc；未重跑。仅 tech 建验，非独立 visual 实跑。
- `D/r4-headless/evidence.sha256` SHA `da4c1855f5b406e091afc45d7b8f0a19a9d4ee1d49115747a04cecfe6b62ced0`，已核 125 件与五程序，规则退出 0 空日志；XML 列名与 R3 实跑 XML 按身份对齐（R3 list 日志是纯文本），1430/8/42/63，净增 MG-6 两项、BT-7 一项，共同项原序。1543 注册减重 27，另扣 G8 与 Fixed 两例，1514 只是潜在可验数。已授权 `ses_d43053e5cffe9pVmVaLHWH07Cv` 在 `D/r4-headless/run` 四套各一次、符合前置条件后同版 CLI 100 条。不得重跑或改原 guard/基准。
- **历史覆盖更正**：`TestsHeadless/sim_tests/FixedTest.cpp:106–114` 仅检查 system 非零，`EcsTestTypes.h:7` 是空路径，无赋值且 `main.cpp` 直接交 doctest，无任何探针分派，Windows EcsPerfTest 也有同源问题。R3 的 XML 一条通过断言不证明触发断言；历史运行记录不改，按新口径 R3 净 1511 例、2349101 断言。禁止给旧程序传未识别探针参数。`ses_d42f88208ffeU6Txtzs3QxYx7k` 只在 `D/assert-probes` 准备独立测试修正，不混入 tech。
- `D/sv4-release` 三件和 `D/sv6-routes` 六件补丁 SHA `d3cbcd29e5bb3360201801ec41f5623775f9e95e0d9d935dd79a4b05d62bdf41` / `15fb8ac3748f2ad8de0dcdec9a5b563a710793c81aeafec324d296e6345eb1a9`。逐件旧新及原 217 输入已复核，静态确认退出顺序、登记后边界与双表操作。`ses_d42f64588ffeYr3Ews3OnyakyV` 仅在 `D/rs46-check` 做离线合流 Cargo，禁真实数据库及协议漂移。
- UI A 批后续静态候选核心 5 + 既有 17，需核测试网络宏，排除 StartupFlow:286 及有效战斗、动态装配等。外部引擎 `GRoot.cpp:68–83,551–570` 初始化只在空时设 `_inst`，析构与退出分管 `_forceRefInst` 和 `_inst`。01 当时两例通过不能证明下一例根正确。`ses_d42f5478affeYrwqPRTcwssaXY` 仅在 `D/ui-root-lifetime` 修正未进出场景的两个测试夹具，后续先单独复验 01。未授权修改生产或启动 UI 用例。

### 集成验证 42 · 测试修订与 Rust 验收

- `D/ui-root-lifetime/new.sha256` SHA `aa1b1e2dd46746ba4d5e18a580a5ea3e194b767b0e5ba06fe1ba3d78f87f81ca`，两份原新与增量补丁已核，复用 Subscription 先退出场景再拆管理器。`ses_d4333fcafffeiMhhdhwlP6VPeF` 只在 `D/ui-baseline-root` 沿用原 V 未改生产条件重链新 01、列名及单次执行 UIWidgetExport:292/298。`D/verify/r4-ui-static22.tsv` SHA `d9e0a1a682a5cc703da6757a1cf1f7d1d829a1403abfe435d6b73cd639e9429a` 对 tech + ui-preflight + ui-root-lifetime 叠层的源码静态名单，非 02 建验结果。
- `D/assert-probes/candidate.patch` SHA `acccd6754ec23bea551e52589a6810a28198cdaec9ce89b453be6e18551482b7` 仅静态，未采用；共享 main 对任意 probe 子串过度匹配、Windows 进程处理及跨翻译单元注册偏重。原作者仅在 `D/assert-probes-v2` 复审缩减，不能给旧二进制传探针参数。
- `D/rs46-check/evidence.sha256` SHA `cfe253d0914f81d8b2b244fd219056409c211e54df97353c59dbeb611c383041`，35项及 217 件前后来源、9项差异、两套18件协议指纹已核。Cargo 离线锁定整工作区，按13套原始日志逐名称状态及忽略原因对齐，旧 513 通过和 15 PostgreSQL 忽略不变，新增4项均通过，517/0/15，0过滤。诊断按原标准一致。正式 16518 路径写前无漂移，9项中6件已含前轮修改。仅 `ses_d42f64588ffeYr3Ews3OnyakyV` 获准精确写回九件 Rust、备份及规则复核至 `D/rs46-applied`，未作已写回结论。后续正式验收须采用成功复核后的新基线，不能覆盖回第三轮 Rust 字节。

### 集成验证 43 · Rust 正式落地、第四轮无头与 Mac 静态验收

- 正式最新 `D/rs46-applied/final.json` SHA `847eb8906ec87a7d28261b749ae07d8df7ec00b391e2463c12a08f2baa36445f`。主会话核 68 件证据、旧清单叠九件新字节、16518 路径均符合，9份备份独立，九件 begin/opened/ready/done 各一次；仅 duel_start.rs、duel_rejoin.rs 出现获准窗口内 ctime 单项变化。217 输入与经测一致，18协议项前后不变，正式规则 0 双流空，Server HEAD 不变无暂存，定域空白通过。I 两冻结树仍为旧 Rust，后续只提升明确的客户端/Battle 候选，禁止整树覆盖。
- `D/r4-headless/run/reportfinal/evidence.sha256` SHA `f4cd6ed73491f151a7cf2c2cd7c2f1f65df34b44cd0f0347e04f43686c5c7529`。已核742项及四套原始 XML 名单/状态/子例，1430/2331232、8/13315、42/918、63/4431，合计1543/2349896，1358子例；减共享27/653、G8准备1/73、Fixed假阳性1/1，净1514/2349169，较修正口径第三轮+3/+68（MG-6 +41，BT-7 +24，CL-04 +3）。4套及100条CLI均退出0，100日志与第三轮一致，74金样+12候选两轮共98件与第三轮及 r04 字节相同，74与原金样同。跨版 B/HD/first 24件只变第二行末尾hash，未改金样，未实发G8。
- `D/r4-mac/logs/evidence.sha256` SHA `ce96dbdd32456242c6bd510307f54ab295cbdb722085b11b60ed223f4fe8f0ca`，已核195证据、248产物、客户端14620件、引擎5499件、两包各10610资源、直接对象及源和 .d 各382/467。原 after=1 是后验静态调度问题，配置构建和后验单项成功；原包仍缺 OpenAL。测试程序 `9309c8f3a241900cbfc019c411636d6afeee80a356d1dd02739a3ae2de7ac57c`。`ses_d43053d80ffeyaV7OuHdBJJg1M` 仅在 `D/r4-party-play` 独立补同轮框架、列名16例，未批实跑。
- `D/ui-baseline-root/evidence.sha256` SHA `84eda9f0d8e3c808883f64605cdace8baf6a33f4e37798a0379299c47084d748`，210证据，原始列名和实跑911注册中仅选 :292/298，55/54通过，四条预期诊断与旧基线相同，新增根身份与退出检查已通过。`ses_d42e7c7c2ffeCZjaceMVuhCna3` 在 `D/ui-a-build` 按 tech 的 ax 投影叠 UI A 10件（两测试用最终根修订），独立全量构建，须核原27/30及新增消费者。无运行授权。
- `D/assert-probes-v2/candidate.patch` SHA `347a34330a928d1a7b48c09b1bea022f6020cc6b306e56d66c9c90700fa1555e`，静态核明确选项和成功对照、真实乘法与 SIGABRT 及诊断，Windows 仍未实测。`ses_d42f88208ffeU6Txtzs3QxYx7k` 仅在 `D/assert-probes-v3` 用专用目标宏替代借用 CONTENT 宏，独立 Debug 构建与精确列名，不运行用例或探针。

### 集成验证 44 · 表现批次复用边界与探针中断

- 主会话复查九仓 HEAD 和暂存，Content 仍仅两件配置。核 I 的 13 项清单和第三轮 Battle 的 99 项证据；`visual-projections/bt.sha256` SHA `da6fdd95b9c327dbcfe6ec64314078bda6a30f4bbdc88b524ac99d8892be350f`，2,120 项与第三轮建验输入逐件相同，含 598 项实际依赖，拟写 19+4 项均不在其中。仅可复用第三轮 1,834+35，非 visual 独立重跑。ax/hd 各包含两份 mugen 说明，hd 另有已落地 Rust 差异，须区分说明与编译输入。
- `ses_d42f64588ffeYr3Ews3OnyakyV` 仅在 `D/visual-dry` 预检以 rs46-applied 为基线的 19 件 visual 及四件指定契约修订；旧件据 provenance-19 的 T，HUD 测试取最终无武器版。无正式写入授权。
- `D/assert-probes-v3/build.py:64` 生成差异时因系统 Git 的 xcrun 缓存被沙盒拒绝停止，前两步退出 0 但也有同一诊断。主会话核 14,690 项及 V2→V3 仅三处能力宏相关文件，原 build 为空，new.sha256 SHA `039b8f067c3f6d5cba8704f8daecfc5ebb1dd92364e0c695b0af08812e681229`。原负责人仅从差异步继续，直用工具链 Git，不放宽沙盒或改候选；未批实跑。
- `D/r4-party-play/evidence/listing-evidence.sha256` SHA `a99965f27096e09f33e3d9e5614b7c47f3a2d2f995042da428ef1046adb27fd1`，主会话核 231 件、18 个退出码、M 的 248 件产物、6 项守卫对象、测试宏和沙盒。副本 10,619 文件含 10,610 资源，独立 inode、模式、同轮框架及 4 内链均符合。A/B/C/D/E 实参和原始 XML 各 9/1/4/1/1，A 无 suite，D 仅 626。仅原负责人 `ses_d43053d80ffeyaV7OuHdBJJg1M` 在 `D/r4-party-play/execution` 获准同名单各组独立禁网实跑一次。列名不计通过；PartyTransitionTest:3271 只观察旧按钮再次派发后的状态，不能证明其回调进入。
- `D/visual-dry/evidence.sha256` SHA `2cf751aa354119e89a6bc3adfefeb82318aa22bac99615add204d475ab6ecfd7`。主会话核 73 件、原 16518 路径、23 件备份与变更源、四份说明逐行、前后 217/18/14 清单、9 个已有未暂存状态；复验表现 235 件证据，N/P/H 各 2591/847/158，7 份测试源都是拟写版本。原负责人仅获准 23 件写回和完整规则至 `D/visual-applied`，预期清单 SHA `89a035812c61c554c45ddbcc206305b126e199c118946f15328864dcd8c05d38`，未确认落地。下批净 22 件为 Client 17 + Server 5，对预期清单检查后，tech merged 尚有 9 个旧 Rust 和 2 件旧 mugen 说明，严禁覆盖。
- `D/assert-probes-v3` 候选补丁 SHA `d82a83f0c97664bd56324653f40dd024fba3ed8c4219af2c7691f019e9445bb6`；`continue-build-evidence.sha256` SHA `7ed3c79f0423e126dd413e508052a4fd9118bfe9c2c8c0ffefdc59247b956705`。主会话核 48 证据、825 产物、14690 输入、双向补丁/规则/配置/四目标构建通过；429 条 error 均为 xcrun_db 写缓存被拒，880 条 warning 无直接指向变更文件。原 X_OK 受沙盒禁执行影响，外部 0700、X_OK、Mach-O arm64 均核实；仅模拟目标有能力宏及5个符号。原负责人仅获准 `execution` 中先精确列名新版 Fixed:187，通过后单例实跑，再核六项参数拒绝。Windows 缺组件路径依赖 Debug 断言在无效引用形成前终止，CRT 3 非唯一证据，不做关闭断言实验，Windows、Release 均未实测。

### 集成验证 45 · 表现落地、断言单测与预检测试编译错误

- `D/visual-applied/final.json` SHA `89a035812c61c554c45ddbcc206305b126e199c118946f15328864dcd8c05d38` 是最新正式基线；`evidence.sha256` SHA `0be8e9cc7a07f1c39b9ba6e1f6f12e6ac2ee10cc0bcdf075f1a1316572c2f26f`。主会话核 92 证据、16518 路径、原清单只叠 19 表现与测试和 4 现行契约。23 件逐件写回与两批独立备份、权限、Git 未暂存状态和空白核验通过，7 件仅打开窗口内 ctime 单项变化；10548 资源、217 Rust、18 协议、14 C++ 协议及链接记录无漂移，完整规则 0 双流空。
- `D/assert-probes-v3/execution/execution.sha256` SHA `1ef9b79cbb93bb527aa64fda574a8f3350105dfa891f311c1dc7cb533fc247b8`，63 项及逐命令参数、隔离和程序指纹已核。仅新 macOS Debug arm64 Fixed:187 精确列名及单跑，1/1、16 条通过，正常子进程退出 0，溢出进程信号 6 和指定来源/诊断成立。三非模拟目标及未知、非 Windows ECS、混用共六次退出 2，无输出，无超时或残组。未回填旧统计，不代表 Windows/Release 或完整新四套实跑。
- `D/ui-a-build/logs/evidence.sha256` SHA `bc0e430350f183c704b6128e5b0df49a72338c41d3d577c22c2f5268bff30178`。主会话核66项、14621+5499输入。配置0，生产链接成功，测试目标编译错误仅 `ScreenNavigationTest.cpp:1414` 调用不存在的 `LoadingLayer::getDisplayProgress()`，构建2，驱动1，未运行。`ses_d42e7c7c2ffeCZjaceMVuhCna3` 仅在 `D/ui-a2-build` 以已有 `finish/isDone` 检验无可用进度条仍能完成，不增加生产访问器；须更新静态名单的行号和文件指纹，独立全量重建，不列名不实跑。
- `ses_d42f64588ffeYr3Ews3OnyakyV` 只在 `D/tech-dry` 按最新正式基线预演 22 件；`probe/` 独立准备后续 5 改 1 新计划，不混写。技术层仍需组队引擎实跑证据，没有后续正式写入授权。

### 集成验证 46 · 组队精确实跑

- `D/r4-party-play/execution/execution-evidence.sha256` SHA `7664503d242c9cdd7070dc487e208bfed9ea2bea1a5b0797ab1032260b0a24c2`。主会话核 386 项、列名 231 项、程序和同轮 OpenAL，`exact/` 五组 30 阶段均 0。执行命令逐参数核对仅删除列名开关、替换隔离路径，XML 各 915 注册同序，无选中跳过、额外或漏跑，`:831` 均为空体过滤。A/B/C/D/E 为 9/1040、1/313、4/691、1/24、1/74，共 16/2142、10 子例；A/D 四加一行 stderr 为 ButtonBack 和城镇包破坏负例。原 compare-A=1 参数顺序及生成器错误均在启动前保留，未重复启动。实测覆盖 1423 冲突及同步换代、同 key 重绑、显式重试、预检中 1424、旧票/交付失效；未证实旧按钮第二次进入旧回调。不代表真实联网。
- 窗口 A 修改涉及消息框、加载层和窗口绑定，另根据上述成功 XML、表现 N/H 和 tech 源码生成 `D/verify/ui-a2-cross5.tsv` SHA `f4b360a71b875ecb0cd9305f7db924972957ff6e96ab256f3dfae0f1d07ec720`，为拟在新输入上交叉验证的 2+1+2 例（X1 空 suite），独立于原 22 条窗口预检，尚未列名或执行。
- `D/tech-dry`、`probe/` 两层 66/38 证据均已独立核，前后正式 16518 和 10548/217/18/14 清单相符。24 项记录中 `BattleRoom.cpp` 与 `party_dungeon_test.cpp` 均按 bt7→bt2-seats 逐字节衔接，22 净项均有独立备份。第一层预计 SHA `9e3b79696445100049a645c1d366e293d0826048fbb3b3149218def2491a005b`，仅原负责人获准精确写回及正式规则至 `D/tech-applied`。第二层条件清单 SHA `d88417e7c33b530c1c0f1155cbae542a4d495d34c6b3a9d704b0567514eb18d8`，尚未授权。首次交叉核对错用第二层比第一层 ax 导致断言失败；按层复核，第一层 ax 仅 2 文档，bt 完全相同，hd 仅 9 Rust 与 2 文档，第二层比探针 input 同样仅 9 Rust 与 2 文档。探针 5 旧件也落在 ax 拷贝域内，但 M 的真实依赖及对象、构建脚本均不含探针 6 路径，不可宣称第二层 ax 全清单相同。
- 独立产品案只读取证：`ses_d42c8c8ceffeLFjyptaNq2giw4` PV-3 正式组队目录；`ses_d42c8c80fffeGeU17bVR3J1up0` PV-1/2 胜后留场。仅读取现行路径及验证边界，不实施产品变更，不混入技术写回。

### 集成验证 47 · 第四轮技术精简落地

- 最新正式 `D/tech-applied/final.json` SHA `9e3b79696445100049a645c1d366e293d0826048fbb3b3149218def2491a005b`，证据 SHA `d157d49be686502adb5d55a0e5d7a684bc45a230a7a65d09ada7477c39461665`。主会话核 97 项、16518 路径、22 件 begin/opened/ready/done 各一次，逐件旧字节同 visual 且两批独立备份一致、新字节同 tech，8 件打开窗口内孤立 ctime 变化复核通过。Client 17 + Server 5 均 0644、未暂存，六仓 HEAD/索引不变，定域空白检查通过。10548 资源、217 Rust、18 协议、14 C++ 协议不变，正式完整规则 0 双流空。未混入 UI 或断言探针。
- `D/tech-dry/probe/` 条件清单重新对齐最新基线，5 旧字节相同，`AssertProbe.h` 仍不存在。仅 `ses_d42f64588ffeYr3Ews3OnyakyV` 获准单独写回 6 件无头测试修订并留证于 `D/probe-applied`，须核独占新件、5 备份、16519 路径和正式完整规则。未作落地结论。

### 独立产品案 · PV-3 与 PV-1/2 取证

- PV-3 对应审核清单 93、101、161 和逐项证据 751–759。已核 `dungeon.rs:24–56,241–263`、`tables.rs:74–143,514–572`、`BattleTypes.cpp:8–46`、`WorldSetup.cpp:65–89`、`ConfigSemantics.cpp:257–292` 与 `export_skill_text.lua:437–503`。定为 Game 读 chapter/copy/stage 三表，在离线成员校验后、首个 Town RPC 前校验可见归属和首房 ID；不加载 UI，Room 实体和地图仍由 Pack/Battle 保证。Battle 只在 PartyDungeon 建房入口复核可见章，保留原首房校验。保留 106 及共房、开发直进、Duel、等级及晚拒回滚。`ses_d42c309fdffeCDKPi6o2W06q56` 独占 `D/pv3-game`，`ses_d42c309fdffdJQF7aXXDTmc831` 独占 `D/pv3-battle`，只准备源码测试补丁，不能正式写入或运行。后续需对齐真实 640 项、错误及无副作用、Game 16 张表另读故事等说明。
- PV-1/2 仅核实现状：`LocalBattleMode.cpp:190–261` 本地 30Hz 最多追4帧；`BattleRoom.cpp:603–669,817–865` 追帧按整数33ms，现终胜受拾取完成门控且空席先判中止；`party_dungeon.rs:64–87` 原主动离场会退队，`battle_result.rs:47–97` 结果按原名单校验并在 await 前认领。胜后留场必须分开锁胜、持续模拟、个人不退队返城、关房和认领。实逝与模拟 60 秒并不等价，计时口径待确认，未批准改协议或版本。
- 用户已选择按实际时间计算锁胜后 60 秒，切后台、掉帧与卡顿不延长，超期恢复处理时立即返城；组队由 Battle 统一截止点，个人先返不重置。未实施。
- PV-3 Game 原会话因上游错误中断，核 101 来源及两个局部修改后原会话续做；Battle 三文件补丁 SHA `155b73ab3ba10892d962123b858ac182cc777730c2ba7a14226afa5f7258d474`，已核差异、427 来源和新旧清单，仅授权原负责人在 `D/pv3-bt-check` 无插桩隔离建验。UI A2 已收到构建报告，待核 211 件、22+5 列名与实跑，未写回。

### 集成验证 48 · 断言探针落地

- `D/probe-applied/final.json` SHA `d88417e7c33b530c1c0f1155cbae542a4d495d34c6b3a9d704b0567514eb18d8` 为最新正式基线。主会话核 86 件证据、16519 路径、5 件两批独立备份和 1 件 O_EXCL/O_NOFOLLOW 新建，只有 CMakeLists.txt 孤立 ctime 变化在打开窗口内，6 件正式字节与 V3 经测相同。完整规则 0 双流空，Content、Rust、协议、保护清单不变，六仓 HEAD 无变无暂存。仍无 Windows 或 Release 实跑结论。

### 集成验证 49 · UI A2 建验和 PV-3 Game 候选

- 主会话核 `D/ui-a2-build/logs/evidence.sha256`（`26dd225c0f2b38ad11cbb45652e66e1a7b3f07ed346d117e084fe72ad2b412b4`）211 件、248 产物记录、14621+5499 输入、双包各 10610 资源及逐件来源、382/467 对象与实际依赖和链接；原 27/30 个 ComponentBinding 消费者全部在，新总数 29/33，WidgetPreflight 4/5。1113 警告归一后无增减。相对 tech 9 改 1 新，早于最新正式的两份说明和探针 5 改 1 新均不在实际依赖中。核静态 22+5 名单和文件指纹，`ses_d42e7c7c2ffeCZjaceMVuhCna3` 独占 `D/ui-a2-play` 补同轮库到测试副本、12 组精确列名后分组运行，原包缺库未修。尚无运行或写回结论。
- `D/pv3-game/game.patch` SHA `e222bbf63b1fafb75ed31a50fa1eca0bed4c11ab0a335a2f231f1bac2af2bfdb`。已核 101 来源、四件差异与独立测试导出补丁，`ses_d42c309fdffeCDKPi6o2W06q56` 独占 `D/pv3-game-check`，按 rs46 既有离线锁定工作区 517+15 忽略对照、查新增五项；仅整套成功且输入无漂移后才可在独立副本导出单例。未批准写回。
- 正式 `Content/UI/dungeon_entries.json` SHA `81c240c4dd7e720e319c00d3cca0043c61304a8e775e06be728f90c2e4059dc6` 与最新基线一致，直接读取 Stage/Copy 得 53 章、640 唯一 Copy、363 首房。无 106，2010601 只对应 10106/20106；按数字排序的 `copyId<TAB>roomId<LF>` SHA `b186059b81786ed4d694d07eb3f2fef3f54d5f26b6918ece10a966a380023ffc`，待与 Game/Battle 各自准入结果双向实比。此为 UI 数据核验，不是实机或联机验收。

### 集成验证 50 · PV-3 Battle 无插桩

- 主会话核 `D/pv3-bt-check/delivery.sha256` SHA `29179e04bff6f842dba35c863ba288d1fc24a5a17e3e97220839d921b0ce7083`、144 项主证据、2120 来源与正式基线相同，仅叠三件候选，598 工程依赖、225 对象及依赖文件、3 个程序等均匹配。Release 三目标成功，警告数量同第四轮；首审统计异常为构建原日志 256–257 两条被沙盒拒绝的缓存写入诊断交错，已核原文，未重建。
- 原日志主套 1910 PASS（第四轮 1884 原序保留，新增 26），重入 35 不变，退出 0、完成标记符合；新增 9 条预期拒绝日志。640 项为真实 packed 准入集合，不是逐一建房；106 基础有效、两个正式入口拒绝，10106/20106 共享首房且保留不同加成。仅 `ses_d42c309fdffdJQF7aXXDTmc831` 在 `D/pv3-bt-pairs` 独立重编一测试单元并仅调配对导出，不计入无插桩结果。待验三端、Game 和现行说明（README:373,541,688、Server/AGENTS:14 及组队段、Config/AGENTS:11），未写回。
- `D/pv3-game-check/evidence.sha256` SHA `97b7118c4b8a799d4969e855e6faaaa98eafb9e272a83b25ba82d36dd232dc3b`，已核 4+13 证据和隔离原件 220 未变。`/usr/bin/git apply --check` 返回 0 但启动器尝试写系统 xcrun 缓存被沙盒拒绝，非空诊断导致 stage=1，补丁未应用，Cargo 及导出运行 0 次。保留原失败，原执行者仅在新 `D/pv3-game-check2` 改用 Xcode 真 Git（SHA `ea511383e8616c161a5c257bb682f1620b5eed2d573cbac30fd2e321581d42c4`），保持限写、断网和零输出要求，后续验收条件不变。
- `D/ui-a2-play/evidence/stopped.sha256` SHA `e5406ab52429ab52a82ed1327de41f7198f1cb90af7e1ee918efffde7995b0db`，主会话核 14 证据。assemble 1，未组包、未列名、未运行；`verify.py:87` 把 Party 对 mugen 头的要求用于所有测试。核 11 份 `.d`：10 件实际依赖 mugen/core/StdC.h，唯一 StartupViewTest.cpp 仅依赖引擎同名头，无 mugen 依赖且项目和引擎相关依赖未引用 RUNTIME_IN_AXMOL。原执行者只在新 `D/ui-a2-play2` 区分并校验这两类，其他条件不变。

### 集成验证 51 · PV-3 Battle 导出与正式 UI 双向比较

- `D/pv3-bt-pairs/verification.sha256` SHA `d8a5c85242014c1f6ccc3cb1be44e76d1fdbc9ccf34d9c54e30dc1080283d462`。主会话核 55 项证据、单元差异只加配对打印和调度缩减、复用 16 对象和 5 库、除翻译单元外 1154 依赖同序。单独配对日志 2 PASS、106 预期拒绝，未合计入无插桩结果。由原始日志提取逐字节核 `pairs.tsv`（8516 B，SHA 同第49节 UI 配对），与正式 UI 数据 640 对双向差集均空，363 首房，2010601 仅 10106/20106。尚待 Game。
- PV-1/2：`ses_d42c8c80fffeGeU17bVR3J1up0` 仅补查原始门图与结构出口投影、锁胜排队及同帧冲突。未改模拟、版本或协议。

### 集成验证 52 · 组队三端配对与 UI 运行复核

- 主会话核 `D/pv3-game-check2/evidence.sha256` SHA `28c8f646e5cfbfa5246de57d57a2fdc55b9d60e821092959c860cf36a431c112`，7+41+37 项，主套与导出各 221 输入，后者仅测试单元不同。首个只读复核误将协议记录当扁平 18 件并跨树比较时间戳，断言失败；改核 baseline/slice 各 18 件本树前后 SHA 与时间戳完全一致，跨树及正式只比 SHA 全符，未重跑。离线工作区原 532 项状态和忽略原因保留，新增 5 项，13 套 522 通过、0 失败、15 PostgreSQL 忽略。独立导出 1 通过、314 过滤；原始日志→TSV→Battle→正式 UI 全部 640 对逐项一致。无数据库或实服结论。`ses_d42c309fdffeCDKPi6o2W06q56` 仅在 `D/pv3-docs` 准备三件现行说明候选。
- 主会话核 `D/ui-a2-play2/evidence.sha256` SHA `ad40d3d1634a173ad57d486069b468536ff48334aff01e3e4932845a14381d85`，984 项、程序与框架和 10610 资源，12 组列名与原始运行 XML，918 注册相同，精确 27/27、3010 断言、59 子例节点 50 叶，58 行诊断。A1 55+54，A2 52/32/49 及 5/2/3 叶，核进出 GRoot。D2 +1、X1 +5 符合冷启额外检查；X2 +35 有可变轮询，未跟踪实际次数不归为唯一原因。仅补库测试副本，原包仍缺框架。`ses_d42f64588ffeYr3Ews3OnyakyV` 在 `D/ui-a2-dry` 仅预演 10 件，不覆盖正式说明、Rust 和探针。两批尚未正式写回。
- PV-1/2 补查：B/PV/check.log:99–109 在结构出口投影下 910 房、363 终点，每正式 Copy 一个，均为 FinalBoss；原门图另含两个波次模板。不是全程实跑。`RoomDirectorSystem.cpp:510–541,645–709` 现先推进状态队列后消费死亡和超时。用户已裁定单人/组队终房在锁胜前及同帧先按原规则判失败或复活：防守目标死亡、清怪超时失败，团灭有预算等复活并重查通关，无预算失败；锁后不再改判。单纯排入胜利不算锁胜。未实施。
- 用户进一步裁定：锁胜时已阵亡或留场期间阵亡的玩家只可观战或返城，不可操作角色、复活、消耗复活次数或弹复活提示，存活角色继续；名单、时限、胜利不变。`ses_d4258a015ffePlqM21ETpMlXMy` 只读裁核个人返城、截止及结果交付竞态。
- `D/ui-a2-dry/evidence.sha256` SHA `ea152a8a535128423a4f21d9ce15316ff53303384bd05739a8a2636aee94881e`，主会话核89件、16519正式基线无漂移、9备份、10件差异与经测源一致，预演 `preview.json` SHA `ef583768f76116b9cb691eac533f281ba232bf9e2c0caed37dee799dd5c97883`。仅原负责人获准按预演逐件提升 UI 并在 `D/ui-a2-applied` 留证，未作已写入结论。
- `D/pv3-docs/evidence.sha256` SHA `d2fb7c70d44298f7e67852881f8acc9dd175b4675a520ef592e8721827928420`，已核10件证据、三件说明候选。对 UI 预演的条件核对：PV-3 Game 4 + Battle 3 + 说明 3，源码同主套经测字节，不含插桩；仅新增 `game/game/src/tables/dungeon.rs`。正式预演须待 UI 终核后以新基线为准，未授权 PV-3 正式写入。
- 用户授权后续在既定范围内自主采用推荐选项，不再逐项询问；每次决策追加至同目录 `decisions.md`，最终统一汇报。原有明确限制仍有效。
- `ses_d42576a40ffeiY23cPEcqo1nOC` 仅在 `D/pv12-sim` 准备终房共享模拟与房间测试隔离候选，按 PV-D01–05，不改正式工程、协议或版本，未批建验。

### 集成验证 53 · UI A2 正式写回及 PV-3 条件提升

- 主会话核 `D/ui-a2-applied/evidence.sha256` SHA `7169daa9d83f81e97426dbd6e9b3bbe022eff7473b78fd3ce6e8d5624f936ea7` 91 件，正式 `final.json` SHA `ef583768f76116b9cb691eac533f281ba232bf9e2c0caed37dee799dd5c97883` 的 16520 项与预演一致。10 件与 A2 同字节，9 件两批备份独立，新增 WidgetPreflight.h 独占；8 件打开窗口内孤立 ctime 变化核实。规则退出 0 双流空，Content、Rust、协议、保护项及索引保留，六仓无暂存。此为 A 批共源，不是取消实例检查或收紧登录行为。
- 已核 PV-3 10 路径新字节紧凑排序 JSON 指纹 `c6382f24bf0cbe141b9bee492f8d871f5a836531ee6718c4b1ffd16dd08de663`。仅 `ses_d42f64588ffeYr3Ews3OnyakyV` 在 `D/pv3-dry` 验预演与实际主套输入，全满足才允许在 `D/pv3-applied` 逐件留证正式提升 4 Game、3 Battle、3 说明。未作写回结论。
- PV-1/2 复核 `app/party/leave.rs:27–62,114–222` 普通退队降级与恢复抢先、`party_membership.rs:461–471` 和 `party_dungeon.rs:176–207` 未推占用、`BattleRoom.cpp:403–440` 离席原因未区分，核三份现有 wire 及 1421/1423/1424。已记 PV-D06–09。`ses_d448a57ecffedDQoc6BViUy5i3` 独占 `D/pv12-wire` 仅隔离协议候选与串行生成验证，`ses_d4251eabbffey1OxhqjDzt1dYC` 独占 `D/pv12-clock` 仅外层时钟与窄探针。未授权改正式协议或版本；消费者待核 API 后合流。
- `D/pv12-clock` 已核输入 9 项、证据 6 项（清单 `9f82d610957223dd1435e81e16ab99ec375d0afee632f7632e807c97f7c24e6d`）、新增 VictoryDeadline.h/.cpp 和 Battle CMake，Apple 独立探针编译/运行 0，59999/60000、重复启动、跳时与长 uptime、65537 次实际非递减采样；未测真实睡眠及其它平台。失败处理见 PV-D10。`ses_d4454792dffeOUFn1U8kEeNXNX` 仅只读分析非阻断 UI 与现有成绩展示的保留方式。

### 集成验证 54 · PV-3 正式终核

- 主会话核 `D/pv3-dry` 99 证据和 `D/pv3-applied` 113 证据，后者 `evidence.sha256` SHA `aac9cc4e97270b39946d5d956aea10544d6a835dd75b46de90083027ec4388fb`。新正式基线 `D/pv3-applied/final.json` SHA `5d93a7b6b21eb692c9c4c1ad5f1757ce659f3c3b348dd98d8c7913ac0c5b158d` 16521 项与预演、上轮叠 10 件一致，Game 221 和 Battle 2120 项逐件对齐未插桩主套。9 件两批独立备份，1 件独占创建，40 条日志，仅 tables.rs 打开时孤立 ctime 变化符合约束。规则 0 双流空，Content/协议/保护项及六仓 HEAD 与索引无漂移，定域空白通过。仅本地未暂存，未实际联网或持久化验收。
- PV-D11：已核 BattleHudPanel、原成绩、PartyMotionPlayback 等 UI 约束，`ses_d4454792dffeOUFn1U8kEeNXNX` 仅在 `D/pv12-hud` 做非模态 HUD 与组件测试候选。尚未接入模式/屏幕，`PartyMotionPlayback.h:142` 胜利无条件断轨须在联网模式接入时处理。

### 集成验证 55 · PV-1/2 协议与消费者

- 主会话核 `D/pv12-wire` 155 证据（清单 SHA `d33e827b6ea3119a12195080916f9b449e55364ae17807be9187d99c2839aed9`），`new.json` SHA `357c403bb0aa96ceb63864f2d44853c3f30f741cf9fd9698ecb8780ae494b160`，4 proto、8 C++、4 Rust 旧件同 PV-3 正式，新件同生成树，17 新字段、4 枚举值、123 路由不变。正规生成及离线协议检查各一次退出 0，xcrun 缓存写入被拒警告保留，排除 client_town.pb.h 五处空白差异。未作业务、全套或正式落地结论。
- PV-D12 已记。`ses_d42c309fdffeCDKPi6o2W06q56` 独占 `D/pv12-game` 负责三种离席、结果佐证、占用与个人恢复；`ses_d4247188affePEHzYYVvJJx2IM` 独占 `D/pv12-party` 负责客户端非 UI 离席、回执与参与账本，均仅隔离候选与测试源码。模拟候选已收到，待复核。
- 主会话核 `D/pv12-sim` v1：证据 12 项 SHA `6ce7dca2591e18a713a7498ae3059d3b670120bbc144e4ed0bec0e0db778cc64`，68 份输入与 PV-3 正式基线一致，13 改 1 新，补丁 `b5e4040c0445217443f53d16e600ac7e3b9885c45c363741a04b0f5d6eeb382f`。审了判序、传送、拾取、退场、派生视图与五个测试单元；`ses_d42576a40ffeiY23cPEcqo1nOC` 独占 `D/pv12-sim2`，按 PV-D13 去首次加载的下标提示、提取存活事实，另要求保留原未锁时转场成功重置倒计时的正例。核七仓 HEAD 与索引，零暂存。未建验。
- `ses_d42c309fdffdJQF7aXXDTmc831` 独占 `D/pv12-battle`（Battle 权威、离席与关房测试），`ses_d4251eabbffey1OxhqjDzt1dYC` 独占 `D/pv12-local`（单人计时与成绩），`ses_d42e7c7c2ffeCZjaceMVuhCna3` 独占 `D/pv12-net`（联网模式、权威窗口与 PartyMotionPlayback）。按 PV-D13/14 采用已确认世界和共享存活判据。拟两模式均暴露 finalVictoryLocked/victoryRemainingMs/victorySpectator，联网 requestVictoryReturn，PartyCommands 显式传 battleId、runId、回调；待核实最终签名及接入。只批准静态候选。下一步依次核各域改动与接口、屏幕接线，冻结合流输入后分域建验：Game 离线锁定工作区，Battle Release 三目标与原 1910+35、无头 Debug/规则及 CLI 原始对照，Mac 双目标与引擎专项；保留 G8 禁令、旧失败和原始金样，不让组队预估代替实际联机结果。

### 集成验证 56 · PV-1/2 静态接口与专项边界

- 已核 `D/pv12-hud` 9 证据、26 正式源和基线清单本身、7 件差异（另 BattleTextPresentation.h 未变），补丁 `aaabe81cb563cc9d93eed86c5d1d474866dfd8307426dae27f994ce00b62ee62`。首次主审脚本误将 final.json 本身当清单内路径，KeyError 后单验外层 SHA 和 26 项，未重生成。新增 PostVictoryHud 六例，错型用例须串行。按 PV-D15 原 des-2 独占 `D/pv12-screen` 接入 BattleScreen/BattleExit、失败夹具和独立 HUD 文案 overlay。已另告知 Party 与 Local 确切接口，需核结果。
- 已核 `D/pv12-sim2` 13 证据、68 输入、13 改 1 增、对 v1 的 7 项差异；`new.sha256` SHA `9c6013723a45045b1ce32d9548f7f5ec3ff99d578644554a36feed34bf3976e0`，已恢复成功转场正例及新增剧情恢复帧团灭后复活。核 DeathSystem:21–29,73–80、PlayerIntentSystem:25–48,113–138、RoleFsmSystem:191–205,799–828 和 LocomotionSystem:21–48，空中霸体可推迟 deathRequested，PV-D16 仅授权原 fix-36 在 `D/pv12-air` 建验隔离同快照方向反例，不动业务源。
- 已核 `D/pv12-party` 51 正式源、14 件差异，`new.json` SHA `653225bb576233ead2ffb5656b3c22001cbf78b8477ab89168ac5a881d2c922a`。1327 需与 Game 各分支再对齐，尤其待定/无证不得按明确拒绝处理。核 `TeamPanel.cpp:187–199,550` 当前只用 conflict 控制离队按钮，命令新增 canLeaveParty；待接线复查。`D/pv12-local` 已核 61 正式输入和 9 参考、7 证据、模式两件及 LocalVictory 测试，`candidate.patch` SHA `74d9caba4473b60df0399b95ede649e2cd79f991d1f3fa21882241f467134bc7`。refreshVictoryDeadline() 检查的是持续到期事实，页面需做一次性导航。以上尚无工程编译或测试结果，未写回。
- 主会话核 `D/pv12-net` 10 证据、51 输入和 5 改 2 新摘要，`candidate.patch` SHA `430f90bbcfd4a0f27377987125933f61e91d33a87dddd5fa7091fe009521c651`。静审 20013 窗口、20015 候选提交、独立离席与权威角色、队友运动及 10+5 新例。20016 后仍保留锁胜事实，屏幕不能仅凭该位开放返城。已向 des-2 排队补充此约束及独立 TeamPanel 权限对齐，待核实际交付。确认缺口转为存活、复位后首次 Neutral 与已发基线仍需实测。未建验。

### 集成验证 57 · PV-1/2 跨端首轮建验范围

- 主会话核 `D/pv12-battle` 14 证据、35+13 正式及 38+17 参考摘要、8 旧新，`candidate.patch` SHA `bd8cca21a7cf115e575795001b661c29ece4110803000880afbee86715302e79`。审了锁胜与截止、末席同步结算、重入时路由和批次、离席回显及名单证据。`ses_d42c309fdffdJQF7aXXDTmc831` 仅在 `D/pv12-bt-check` 以 PV3 2120 + wire C++ + clock + sim2 + Battle 建验 Release 三目标及两套无网测试。`ses_d43053e5cffe9pVmVaLHWH07Cv` 仅在 `D/pv12-hd-build` 按 PV3 正式与 sim2、Party、Net、wire Client 和 clock 投影构建 Debug 五目标与四套列名，尚未批准测试与 CLI。若共享模拟有后续变更须重验。
- `D/pv12-air` 51 证据 SHA `8ade51501b5a76c2641a3da0dea63788be365efd8fdf9c19dff1daa58052526f`。原预检误取 r4 两旧源、补丁摘要打印类型错误均保留；正式预检通过，configure 和 138 个 OBJECT 成功，专项编译 2，S6 追加段 1676 的 LoadoutError 枚举比较被 doctest 字符串化时无法拼接 string_view 与 const char*。未列名、未执行。仅原 fix-36 独占 `D/pv12-air2` 将该表达式双括号包裹后复验。
- `D/pv12-game` 8 项 SHA256SUMS、21 旧新、`new.json` SHA `c34d8eb15c2d5ec22c3dacb262a7d766c6c6cf8d0304d31c06904d0b96b92ec2`；110/113 两次来源清单只差追加决策记录。核三种意图、单次认领、离席证明、预约发布与原会话恢复。确认跨端差异：Game 的 1327=202 是未确认，Party v1 将其当明确拒绝，PV-D17 要求改正，`ses_d4247188affePEHzYYVvJJx2IM` 独占 `D/pv12-party2` 两件网关和引擎测试增量，不入无头目标。`ses_d42c309fdffeCDKPi6o2W06q56` 独占 `D/pv12-game-check` 以 221 输入叠 4 proto+4 Rust 和 21 Game 候选，批准一次离线锁定工作区测试。以上未提升正式工程。
- Game 首次预检将父目录 W_OK 放在仅允许写入新子目录的沙盒内，被拒而停止，未创建目标，Cargo 0 次。主会话只读核实 Alice 挂载、专用目录和 D 设备号 16777259、父目录可写、目标不存在且非软链；两版 decisions.md 旧摘要均匹配当前完整行前缀。仅授权同一执行者改为沙盒外只读核父目录、沙盒内排他创建和核目标，限写范围及一次离线验证要求不变。

### 集成验证 58 · PV-D17 客户端回执与跨端静审

- 主会话复核 `D/pv12-party2` 的 `static.log` 四项、限定新旧路径及从正式 → party v1 → party2 的两件字节。`new.json` SHA `6aeaaae2baab8e7181935e86fd3bb2ec1ad09730caf02fe2b3efe3dc2d7790ab`，补丁 `657972ee4d1a07dec35f5ad5c526f2fccb4a7695a20b2b71126d3e6a72836e46`。仅替换 v1 的 `PartyGateway.cpp` 和 `PartyTransitionTest.cpp`，不直接套正式文件。按完整回显限定 0 和五种拒绝，202、502、负数及冒用本地码均为未知。核子例预置计数、跨意图阻断、503 手动重试、1424 先到及后续旧局回调检查，尚未实跑。
- 对照 BattleRoom.h:20–31、BattleRoom.cpp:426–454、Game leave.rs:27–116、party_dungeon.rs:21–183、battle_result.rs:105–146、party_recovery.rs:110–170。60008 的 1/3 不能证明未执行，2/4/5 映射 503，6/7/8 映射 409；60002 只把原局 Removing(WithdrawDungeon) 提升为 WithdrawalConfirmed。Game 认领与首发由 lifecycle 串行，结果分支在标记前已释放路由临时锁；个人回城后整局恢复跳过 Returned。该检查不是异步竞态实测。另核 PartyNavigation.cpp:74 的 ready 依赖 session.busy()，TeamPanel 仍须核无 sequence 变化即可重新启用。

### 集成验证 59 · 空中反例与普通退队补核

- `D/pv12-air2` 90 证据 SHA `aebddc8a8069392cbdda530a1e8a402e5e5bd5f81ffb77afdb3e34d8e6f80c0d`；主会话首次误找 air/new，改查 air/src 后确认仅 1676 双括号。相对 sim2/new 的 10 项、实际 364 输入、141 对象及依赖文件、1455 实际依赖、程序和列名核对成功。精确执行一例退出 1，5197 断言、75 失败。140 条原日志采样全有一个攻击框，判死分支 70 次空框误判，castSerial 全为 0。另五条主动操控断言实败，跑动反向 159 帧 x=581959573，中立 601183432，缺槽仍走到 620407290；静止历史 159 帧进入 Run，160 帧有横移，下落较慢。两组中立对照真实触钥匙时存活可拾，判死未拾。不能据此判断全部攻击或平台表现。
- PV-D18：原 fix-36 独占 `D/pv12-sim3`，仅玩家意图入口和 S6 正式回归，先在 sim2 和新源上各一次同例隔离红绿验证；原失败全保留。sim2 建验证据仅代表旧版本，最终 Battle、无头、客户端须取经核 sim3 重验。PV-D19：检查普通退队二次发起及旧回调后，`ses_d4247188affePEHzYYVvJJx2IM` 独占 `D/pv12-party3`，只在 party+party2 上叠 PartyCommands 两件和 PartyTransitionTest.cpp。尚无新候选验收。
- 恢复时复核根、Client、Content、protobuf、Config、Tools 和 Server HEAD 与此前一致、各仓无暂存，Content 仅既有两件变化；87 项候选相关正式源、资产与预期新增空位对 PV3 无差异。尚无 PV-1/2 正式写入。
- PV-D20：Game 第二次预检成功，独占目标已建；下一步只读工具工作路径多一个尾空格，未启动，Cargo 仍为 0 次。主会话复核 `pv12-game-check/preflight.log` SHA `6381b8ddec7f81db4714c9b8e2f357521c0a45ff811023c8d73d6e6cc1d7ac2d`、`limit.sb` SHA `f61d128e59c92995461297402a718d4ce050f25b872eae1230a108a653ba5e9d`、`pv3-game-check2/main/test.sb` SHA `ea463f8fddfea2afc199327f7a664a83b39009c7d810b6717a34cf8fd847eeeb` 和 PV3 同字节的 `game/base/src/net/tcp_server.rs:226–249`。原执行者获准修正路径，限单次工作区测试用 PV3 本机回环绑定与入站例外，禁所有出站；原沙盒、既有用例与证据不动。
- Game 恢复预检后执行会话流异常中断，非工程失败。主会话核 `resume.log` SHA `0723f1669e20f124eacc5c429672fd03dc2391490816345606b4e3631797259d`，三份记录、五个空子目录，未见本目录相关运行进程或 Cargo 起跑标记。已向原 `ses_d42c309fdffeCDKPi6o2W06q56` 发送恢复请求，要求先复核未启动再执行，保留原记录且运行前写 started；若已启动只取证。尚无构建或测试结论。
- 原执行者沙盒内调用 ps 被拒，`resume-process-failure.log` SHA `3d24a534f009ae3812ba4b2075d261947e605523ca5888f47036b1753bf7e551`。主会话 2026-12-29 04:02:43 +08 在沙盒外只读核查 `/bin/ps -axww -o pid=,command=` 退出 0，无对应目录进程、无 Cargo 进程，四件记录摘要一致、五目录空、无 started。由主会话承担该项核验，原执行者直接接续准备及一次性测试，准备脚本或路径问题可留痕自行修正，禁止重复进程检查、放宽沙盒、忽略来源差异或重跑 Cargo。

### 集成验证 60 · 普通退队与无头五目标首轮核验

- 主会话实核 `pv12-party3` static.log 五项、v1 14 项 → v2 2 项 → v3 3 项逐件新旧值，合成输入一致。`new.json` SHA `f40e93b4ffd76de77e3a7e762026b0473600459dd7513aecc256940fe51aa816`，补丁 `7ed43009c6a62422312dcdc0d43df8ac508a5cfc9f4f58876353c6d7bb77dae4`。按选角与队伍版本比较值，指针区分同版本手动重试，明确拒绝先释放再交付。核 PartyDeparture 原 23 个用例/子例名称均保留，新清单 33 名同源码，含 5 用例。复核测试传输重开及重选辅助方法；仍待引擎实跑。
- `D/pv12-hd-build` 129 证据 SHA `d9f9333c37ab31edd525736e9734475c7458269ad205e95a5054885323c3785e`，核 14488 正式、41 叠加、14493 合流、950 构建记录、1191 SDK、864 已用工程及引擎依赖，五程序、四 XML、77 金样、资产及 G8 保护无漂移。前置解析三次失败（差异前缀、glob 误命中自身、缺 XML import）原日志保留。独立解析 R4 与新 XML：原有顺序无删除，1445/8/44/64 共 1561，去跨套重复 28 后 1533；新增注册 18、去重后 17。仅构建与列名，无用例或 CLI 通过声明。
- 34/41 叠加项参与编译，未参与的两件 PartyGateway、两件 PartyCommands、两件 NetBattleMode 和 VictoryDeadline.cpp 由客户端另验。对象记录确认 PlayerIntentSystem.cpp 进入 Sim、Skill、CLI，S6 进入 Sim；这三目标不得用 sim2 的程序作最终实跑。原 `ses_d43053e5cffe9pVmVaLHWH07Cv` 仅获准在新 `D/pv12-hd-independent` 复核独立依赖后各运行一次 Party 和 Spine。其他目标待 sim3 后再建验。

### 集成验证 61 · 首轮 Rust 失败、Battle 通过与空中专项红绿

- Game `D/pv12-game-check` 57 件证据 SHA `2399471888dfa70eb4a2e936e828ed8ba7e3bae33c20a85751cc99b6ed5cb82c`，实核首次 221 件正式及投影、29 项叠加、三组各 18 协议前后一致。唯一 Cargo 退出 101；原始 `test.log` SHA `520c4a3ee8b96df277ff885c845aaaa3baf12ed7a5276192868021106c847486`，378 通过（原 370+新增 8）、1 失败、15 忽略，151 未跑。旧 captain_transfer_and_dungeon_reservation_require_current_captain 在 domain/party.rs:1195 直接断言预留后离线公开占用，未执行 publish_reservation。核 515–523、mapping/party.rs:43,59 和 game_shared/party_dungeon.rs:277–330，公开状态只在全员交接完成后递增发布。PV-D21：原 `ses_d42c309fdffeCDKPi6o2W06q56` 独占 `D/pv12-game-check2`，只补该测试真实阶段并在新副本全量验收一次，业务不动。
- Battle `D/pv12-bt-check` 226 证据 SHA `cd1e1eb9eeb791c8abfb7b258a97fa827ac6b4b5eae037b6194107cda1a6a21d`，实核 2120→2123 输入、28 叠加、169 保护、2287 来源、601 工程依赖、226 对象和依赖文件、三程序。Release 三目标及两套退出 0，原始主套 2064、重入 35。主套 PV3 1910 条映射同序，1896 原文、14 替换（离席原因 2、实际锁胜/拾取与结算分离 5、防守生存 5、101 重放与截止 2）、154 新增。124 条预期错误诊断含 114 条 [error] 和 10 条 [E]，较 PV3 多三次时钟故障；警告多直接退出一次及容量拒绝两次。核 640 目录、观战、59999/60000、重入与重放输出。**仅代表 sim2**，未实网或实机睡眠。
- `D/pv12-sim3` 140 项 SHA `7f8d66ee103065ec85ce424cd4e69665b62b4fafd5c28c774f20f54b1d3bdf51`，68 份正式源、14 改 1 新，较 sim2 仅两件变化。红绿各 364 输入仅意图入口不同；两套 artifacts 清单初审多拼树名前缀，按 sim3 根寻址复核各 289（含 141 对象）、1455 依赖、列名、退出和原日志。S6 同源用例 1572：旧源 3455 断言 493 预期失败，新源 3450 全通过，差五次为按实际按钮数遍历；新增对照攻击框与中立同帧、旧方向及缓存恢复、真实接触钥匙。审出 lockedDeadPlayer 与 isLivingPartyMember 重复身份判断，按 PV-D22 原 fix-36 独占 `D/pv12-sim4` 仅合并身份事实，保留不同生死条件及所有测试原字节。最终编译与实跑取核准 sim4，不直接提升 sim3。
- `D/pv12-hd-independent` 91 项证据 SHA `4f9611271807a44df56d3c9ceaf9feeffc251a57dbba858f7af140bc70d05105`，主会话复核前后 31,444 路径同字节、两套实际依赖均不含 sim3/4 变化源和 PartyGateway、PartyCommands。预检归档对象预估错误在执行前纠正。Party 44/44、55 子例、1075 断言；Spine 8/8、13315 断言，两程序各退出 0、无失败跳过、双流均空。主审初读 XML 将运行时套名误取为用例属性，按运行 XML 父 TestSuite 和列名 testsuite 属性复核全部名称、文件、行号、原子例次序一致，未重复执行。Party 两新增 68/79，原两例各增 7/3；Spine 正规化程序目录和 integration4/tech 源路径后同 R4 XML 原字节。此结果不覆盖引擎命令或战斗模拟。

### 集成验证 62 · Game 第二轮通过、共源模拟冻结

- `D/pv12-game-check2` 62 证据 SHA `f3ddc6a49ad45c4bbf8f77c82665685089badec2fc4b76006fe2c6fae2b577a1`，`new.json` SHA `b3dd1d06c0ac4a40c1e71ebcd4ec1a4b9ff30bb9c478a9096b9870cad8902d3c`，在 pv12-game 上仅叠 domain/party.rs，最终文件 SHA `6987972d77a3ae880af07c6e63c4e391ff41b75fd448882ba46dfe92b122d6cc`。实核 221 项只差此一测试函数、三组各 18 协议前后不变，原日志 `6d3c6d175f9c89e7dfac033121fdf1c4f0bae9d40a32e30e6a5e504346f7eb70`。三轮原始日志独立比较：PV3 全 537 条不变，首轮唯一失败恢复、其余实跑 393 不变、未跑 151 全部通过，8 新例均通过。13 套 530 通过、0 失败、15 PostgreSQL 原因相同的忽略项。非真实数据库或联网结果。
- `D/pv12-sim4` 69 证据 SHA `9c2957685711d2d1f587a942be5a97f34de1e2cbf59beb9f002ec744ece499c5`，`new.sha256` SHA `e3f16a0d208bfaa6857de0385dfb8ea82894e788eca3cda5f0484e5a5a495c28`，正式完整补丁 SHA `cfd08ac9c247b1c94b6c59c7daa0d3fe227307acd9aa34a3f53663aa3303820f`。复核 201 输入、359 来源、14 改 1 新。对 sim3 仅 RoomRules.h/.cpp 和 PlayerIntentSystem.cpp 变化，五个测试及红绿 S6 同字节。`isCurrentPartyMember` 保留有效实体、非退场、当前槽与代际、非 AI 身份；存活和控制判死仍分开。初审脚本子例计数误估 92，实际 90，未改测。
- `ses_d42c309fdffdJQF7aXXDTmc831` 独占 `D/pv12-bt-check2` 按 sim4 新字节复验三目标双套。`ses_d43053e5cffe9pVmVaLHWH07Cv` 独占 `D/pv12-hd-final` 只重建 Sim/Skill/CLI 和两套列名，新输入叠 sim4 与 Party2/3，未批运行。`ses_d42c309fdffeCDKPi6o2W06q56` 独占 `D/pv12-docs`，仅候选现行说明。原 des-2 已发送 PV-D19 追加约束，未假定已交付。均未正式写回。

### 集成验证 63 · sim4 无头建验与 Battle 终核

- `D/pv12-hd-final/evidence.sha256` SHA `3cca1695668d491b6c0e58ff60ce6f9d60b7e538e30de9fe7af6ff728c6b0da9`，实核 113 项、14,488 正式源、14,493 合流源、846 构建记录、412 对象及依赖、3 程序、2 原名单。合流 SHA `6e781ac1668db9c2d86b94891d6fa48d50faf972b2e95e289ecf0062c291709f`，首轮仅七处变化。Debug 三目标及列名 13 阶段退出 0。Sim 1446，仅增第 1213 例 S6:1572；Skill 64，旧例身份、行号和次序不变。Fixed:187 第 606 例须核 16 条真实断言；G8:465 第 896 例准备项单扣，431–442 守卫原字节。37 金样场景、6 个非召唤候选脚本及 100 条命令参数、顺序和输出路径已逐项核实，非执行结论。
- `ses_d43053e5cffe9pVmVaLHWH07Cv` 独占 `D/pv12-hd-tests` 按 tests-plan.tsv SHA `0b0ac3abcc5f3e6ea4e2b3ac2088bd8d8a16f68bb565d6ab8a990cf4d9c26808` 仅 Sim、Skill 各一次；`ses_d445318d5ffe9pReSpCw6Z8GdM` 独占 `D/pv12-hd-cli` 按 cli-plan.tsv SHA `3c9cfadd3405cca1986854c0867be3a069d039c6097e77de18c54eb4d7e8229c` 单独执行 100 命令，待核。Party、Spine 不重跑，不单跑探针，不改金样。
- `D/pv12-bt-check2/verification.sha256` SHA `dba75140254da4c4fb6e5ab14a81d44ad16d5817963db10d0f27ba317d0a9c12`，核 261 证据、2287 来源、2120 基线、2123 投影、169 保护、601 工程依赖、226 对象与依赖文件及 3 程序。初查把 spdlog 和两件候选审阅文件都按工程相对路径寻址，按 B/BT/spdlog（另与本地 spdlog-src 一致）和投影重核无差异；两轮仅 PlayerIntentSystem.cpp 与 RoomRules.cpp/.h 三件源码变化，前者多三条头依赖。204 对象同字节，另 2 实现、1 test_main 和 19 protobuf 的根路径/源码差异已定位。Release arm64 三目标退出 0；主套 2064、重入 35 条 PASS 同序，无失败或跳过。独立核 5146/39 行日志仅时间戳、挂载路径与 15 行性能计时不同，编译警告和运行诊断同首轮。首轮无单独 terminal 文件，直接对两份原日志逐行核 27 Settlement、5 Defense、4 Survive。覆盖 59999/60000、观战、末席、原名单和路由回收；仅同轮权威与重放哈希断言，不推断跨轮未打印的哈希、实网或真实设备睡眠。

### 集成验证 64 · 现行契约与屏幕写域拆分

- `D/pv12-docs/evidence.sha256` SHA `363101eb008e0ee76f6302051ddba3c9d2edf4a3c7c0c617fb5b61aed14031c4`，26 证据、237 来源、五份正式前像和候选已核。补丁 `5adf9bc46231359ff110ea5e22b02f782aa27f9cac8ec6a46c9ff152a1ee8f46`。已对照留场、时钟、观战、三意图与回显、退队佐证、占用发布和原预留释放，HUD 描述仍待最终页面核准。`layers.json` SHA `b724d11e89cd83c8a2fd9428e3fe818128ace7a7c89ec17a4befeb211e9b3b76`，逐行复算 12 层 101 项，95 路径中 BattleTextPresentation.h 未改，6 新。Game 和 Battle 最终投影各 29 条与候选一致，无头投影内 7 条 Local/HUD 尚未叠加且三目标依赖均无交集。根、Client、Content、protobuf、Config、Server、Tools、Editor、UI 无暂存；未授权覆盖外部改动。
- 原 `D/pv12-screen` 只读保留：四件源码及 HUD 两件文案草稿前像分别吻合 PV3 和 pv12-hud，BattleScreenFailureTest.cpp 未改，无 TeamPanel。审阅初次对 overlay 误按顶层 new 寻址，已分层复核。原混合写域作废，取消后沿用 `ses_d4454792dffeOUFn1U8kEeNXNX` 仅在新 `D/pv12-screen2` 审校上述六件，恢复调用反馈未确认，不视作交付。`ses_d4251eabbffey1OxhqjDzt1dYC` 独占 `D/pv12-page-tests` 仅以草稿四件固定指纹为参考补页面回归，终版接口须再核；`ses_d44547851ffeyGypqwsdXl7nuv` 独占 `D/pv12-team` 对齐 TeamPanel 权限及独立测试。待合流再做完整规则与 Mac 双目标。不使用原混合目录直接写回。

### 集成验证 65 · 四套无头及 CLI 实跑终核

- `D/pv12-hd-cli/evidence.sha256` SHA `35c7b70da11e952fcea424ddaba10d70ef31faef5eef52bcb9e0fed2e07c42f5`，941 证据和 46,475 前后冻结项全部复核，无漂移。独立比对 cli-plan 与 runs、argv、退出码、两流及 R4 合流原日志，100 条同序各一次退出 0。金样/候选 compare 分别 74/12 PASS。直读 98 份原始导出逐份与 R4 同字节，另 74 份与正式及合流金样一致，12 份候选重复一致，184 项对照无差异。不代表 101 完整通关或 G8 行为。
- `D/pv12-hd-tests/evidence.sha256` SHA `13ead55ec39980c11a95ded5f3f07439dae02464a5f27794bfa734e3485878be`，核106证据及前后46,388冻结项。Sim 1446/1248/2340643、Skill 64/86/4459（用例/子例/成功断言），各退出 0，零失败跳过。独立核四套 XML 与列名、R4 原序，19 新注册（18 唯一）、15 旧注册断言数变化，仅 S6:1131 原子例结构变动。Sim stderr 4840 行同 R4，stdout 68 行仅三行微秒变化。Fixed:187 实际16；G8:465 仅准备73全扣；S6:1572 实际3448。sim-review.log 首个分析退出1误用冷启动3450，核 S6:35–49、1371、1575 已加载时不执行40、43两项条件断言，吻合差值，非逐条诊断跟踪。原件保留，未重跑。复用 Party、Spine 后共 1562/1389/2359492，核重复项28/34/728同断言同子例，扣重复与G8后 **1533/1355/2358691**，不回填旧 Fixed。
- `D/pv12-team` 15 证据 SHA `c27c1cbf0066eb0ffbf9ff479740f7c68199002dae3ea9aad9e03b729419da6b`，53 正式、20 参考、2 改 1 新实核。按钮与点击均读 canLeaveParty，未换序号只更新按钮；5 个 TeamDeparturePanel 测试含 4 个子例尚未编译。另核 docs 改动行 24 处本地链接。屏幕旧目录该两件实际漂移：BattleScreen.cpp/.h 由 85b6e05f/cfc307c4 变为 10d0899e/bb23fe42，未推断写入者；正式前像均同 PV3。`D/pv12-page-tests` 按约停在夹具草稿 fa151cdc，非交付。原负责人仅在 `D/pv12-page-tests2` 固化只读参考后续做，不用漂移路径直接合流；已告知屏幕负责人保持原稿，最终只收独立提交的完整前像和候选。
- 后续独立批：`ses_d417e3f1affe3vpDte3VfTT6Em`、`ses_d417e3eecffesuWKJP7Pqx7uOx` 只读 SV-1、WP-1，`ses_d42576a40ffeiY23cPEcqo1nOC` 仅 `D/hd1-scope` 核真实 Copy 覆盖，`ses_d4247188affePEHzYYVvJJx2IM` 仅 `D/hd9-wire` 准备单缺陷测试。均不得叠入当前 PV12 版本或修改正式资源。
- SV1-D01/02 已追加 decisions.md。主审独立从正式 pet.lua、res_spine.lua 读出 86 个不同键、2294 个不同注册键，零骨架 12 个，非零 74 个各有唯一注册。核 Game tables.rs:120、selection.rs:132、tables/pets.rs:22,83、player/progress/pets.rs:19,80、app/battle_spec.rs:62 与 Client PetRules.cpp:55、NetBattleStart.cpp:20、PetEditor.cpp:157，确认跟随资格缺口。仅策略和静态事实，尚未改配置、工程、存档或数据库。后续以独立候选和统一配置读取验证，不混入本轮终房合流。

### 集成验证 66 · 页面六件候选静审

- `D/pv12-screen2` 23 项证据 SHA `35fccde4380eef0c0bfd3143a4917cdb713b65bc4913caff48d9892b77fbe83d`，53 来源无漂移，已核决策原 33 行。`new.sha256` SHA `ab97bf4992270af9923898cf6d94cd19c9abc08f362902041c50d01dfef66e9d`，四件对 PV3；`overlay/new.sha256` SHA `59008786d067373cfb3c44ff11574e547b8a06891baf9f1450f8e6dd2045a54b`，两件对 HUD v1。初查 draft 目录层级不符，改按 draft/{,overlay/}new 重核六件，较 10d0899e/bb23fe42 草稿仅 BattleScreen.cpp 变为 `2785ae172594fc181d1267df58a1c4e35b35069c7ac0be9adc1888c13eeddfad`。已向页面测试原负责人发送接口更新，需以实际交付再核。
- 核屏幕推进前、主动返城及输入前刷新单人期限，旧选择与 HUD 返回分开，先发 Pending 后在释放输入后复查，收 20016 或移交不再提交；单人自动停止由 LocalBattleMode.cpp:366 持有。尚未实跑。正式 16,521 项按 B/BT/spdlog 重新寻址后与 PV3 全符。原 12 层有效差异 94 件，另 docs 5、Team 3、screen 4，覆盖 HUD 文案 2 件后暂计 106 件（含 7 新），按路径排序紧凑 JSON SHA `1ba52ad6707c3ef4a51eb137f9001f9f15ffda2c9eda6b45a789661553c53e95`。不含 Content、client_town 及待交的 BattleScreenFailureTest.cpp，不能作为最终提升清单。下一步先核页面夹具、冻结完整输入，再验规则、Mac 双目标和精确套件。

### 集成验证 67 · HD-1 既有覆盖界限

- `D/hd1-scope/delivery.sha256` SHA `ce6073ebf492507822413243691879834d582e7550b5c2d3e5db73068b311406`。主审初查误读逻辑根、将 JSON 路径当作带行号清单，按 B/D/F 和 JSON 路径键重核 5 份交付、182 项来源、363 项绑定均一致。独立核 74 份实际摘要与正式金样一致；101 两档各有四名活敌。LocalAutoFightRoomTest.cpp:868 的两房实战 copyId=0，不能与正式 101 人工清敌过门拼为全程。已记 HD1-D01；尚无正式单人全程、自然耗尽复活、逐帧重推或实机返城结论。

### 集成验证 68 · 独立后批 HD-9 静审与 WP-1 说明边界

- HD1 原负责人 `ses_d42576a40ffeiY23cPEcqo1nOC` 仅在 `D/hd1-solo` 核装配、AI 及输入可达链，证据充分才可写静态候选，未批执行。G8 继续冻结。
- `D/hd9-wire/SHA256SUMS` SHA `d8230bb8dd5db329b2ff2cb299fef77e508977de51f88b8ca53d8cb9932c8d84`，主审核 10 项交付、五份来源清单、18 件实跑树输入、两份 PartyWireTest.cpp 的前后像与补丁范围。`new.json` SHA `05b6304b50e9e6bb721208a20e5feee43a96e1e212d4cc1235ea7114ce054c56`。前像均来自 pv12-party，不能直接套正式树。原用例和子例名保留，Sim 侧 16→17、Skill 侧 9→10。已对照 PartyWire.cpp:208–225、PartyState.cpp:20–35 及早到通知、名单和职业的断言。仍须独立编译、实跑和核引擎层，不能把候选计入 PV12 数据或宣称发现线上放行。
- WP-1 主审定点核当前 text_content.lua、skill_text.json、skill_cue.lua、BuffEval.cpp:331–342、BuffOps.cpp:584–590、PackedWeaponEffectsTest.cpp:303–379。确认源说明与现有导出都写有不符收益，负 0.05 不按最大生命值缩放；已有 30120 断言仅证固定 HP、子实例与主体，不证合格命中后的增伤持续时间。HD9-D01、WP1-D01 已记录。未生成、发布或更改配置、金样或玩法。

### 集成验证 69 · 页面夹具静审与跨端候选冻结

- `D/pv12-page-tests2/evidence.sha256` SHA `7f4f1d1412058f335243092a54e92d5acb5d055eafc9d50ab93ef721f703f616`，实核 24 件证据、27 接口、6 初取、终版 Screen 四件和 HUD 两件。初审清单根目录不统一，按 old/new 与 readonly-final 下文件重核。BattleScreenFailureTest.cpp SHA `a520093cd0f717990c83799afb7a55633be05ed0ea1465e2b547f86c1545af99`，保留原20例同序，新增10例；实核单次取租、readyEpoch、1327 真收件、1424 交付与重复请求检查，移除直接放行输入和空更新替身。单人锁胜缓存和组队待确认窗口为夹具输入，不能代替自然通关、实机时钟、真正连服或城镇揭盖。未运行。
- 主审逐件复核 PV3 16521 正式来源、12 层及附加件前后像，冻结 `D/verify/pv12-source-freeze-01/{changed,merged,sources}.json` SHA 依次为 `065a5a8c24d86358af2f9988bdbe6d496ea03cbb593cade1cea8f0ad3805f8dd`、`e0bc9cea1fe25f1d0314acb9ec3e0fc1d84fa3c7c8e084ef993a930975d57fc6`、`546b733d559df0e8ba7cf29692fb46577ca31a5a5a4447e487406a2c11006205`。107 件含 7 新，Client 65、Server 41、根 README 1；合流 16528 件。无 Content 或 client_town 变化。与 Battle 2123、Game 221 投影逐件一致，CLI/Sim/Skill/Spine/Party 各 352/604/532/75/109 工程依赖均与冻结值相同，不含后批专题。清单不是正式写回。
- 原 PV3 来源会话无法恢复，请求未送达，未建 pv12-merge。`ses_d42e7c7c2ffeCZjaceMVuhCna3` 独占 `D/pv12-mac-build`，仅以固定客户端投影做完整规则、arm64 Release 双目标构建及包与依赖审计，不启动或补包。待核规则和实际依赖后另行列名、实跑。

### 集成验证 70 · 首次 Mac 规则检查未通过

- `D/pv12-mac-build/logs/evidence.sha256` SHA `907acd9fcc9229201b733765fa558b4a631867b0f6b61b77138121913cf3a1be`。复核63证据、14630客户端投影（含10548正式资源、65件差异）与冻结值一致，5499引擎项按 `[SHA,字节数,模式]` 记录重核 SHA 与长度一致。无筛选规则仅一次，退出1，stderr 空，stdout SHA `b95299f4bf1f053a6a289b2c85282df460902561ac576aa308e1fc75d66600b0`，仅报 VictoryDeadline.cpp:4,5,9 三个未审 SDK 头。未生成构建系统、未编译或启动。核 check_rules.ps1:638–654 仅为 LaunchOptions 与 VfsFileUtils 列平台头，Apple SDK 两头存在，时钟代码需含睡眠的单调时间。已记 PV-D23，下一批仅增规则及夹具，不改产品，须再冻结新增候选。
- `ses_d42e7c7c2ffeCZjaceMVuhCna3` 独占 `D/pv12-mac-build2`，在首轮基础上只改 check_rules.ps1 及内置边界夹具，规则通过后才可构建两目标。另批 `ses_d42c309fdffeCDKPi6o2W06q56` 独占 `D/sv1-game`（Rust 原表、跟随保存及装配约束），`ses_d438c214dffeUTXNuWP3eDu7Nw` 独占 `D/sv1-refs`（转换器引用与自测），后两者只准静态候选，均不进 PV12。

### 集成验证 71 · SV-1 引用边界静审与 PV12 第二版冻结

- `D/sv1-refs/sv1.patch` SHA `bdf9de54af6c2ccf0e06c422b4b0eb4995a20a4ab14f845fece468bcd018360c`。核两件前后像、Tools 372 项、Config 998 项（含 3 项应缺席）、额外工具文件 8 件同 HEAD。新 SourceRefs.h `5382643cea9c0f340fa58d7498e997044afa70572b178279d5d990a6c51376b8`，LowerValidateTest.cpp `2b0fb5f84b8e7f18316f57a9b09d00c72f6ad7b8c7c4b2beb16c4eb8573fa1e4`。现表 86 行，零 12、已注册正值 74。对照 LuaReader.h:40,74,119–121、LuaReader.cpp:90–96、LuaNumeric.h:8–44、ReferenceCheck.h:35,74,81，读取错误为 pet[id=41].spineId: 前缀，引用错误是 pet 族 id/field/value 和目标，层次不同。十个新增检查尚未实跑；不改 PackedRefs 或格式，待正常包字节和单缺陷拒绝替包验证。
- `D/pv12-mac-build2/candidate.patch` SHA `ee4a1346ed10aed524278a09c802faa470472cfb3538b62876746356baa4f460`，规则新 SHA `007ecfec837078dceb2feb895764bfec7c3774baf1436a7f7c31921363881928`。核原始 operand、区分大小写、限定翻译单元、3 正 17 负（含同名项目文件优先及歧义拒绝）。rules.argv.json 无过滤，退出 0、双流空，规则前后输入清单同字节；首轮失败保留。尚不据配置模型判定编译、链接或运行通过。
- 主审实核 PV3 基线 16521、七新增仍缺席、108 候选源及 14630 项客户端投影，较 01 仅增加规则脚本；Client 66、Server 41、README 1。`D/verify/pv12-source-freeze-02/{changed,merged,sources}.json` SHA 依次 `adfc7f240275867b3b9a85f04988fb42d9b4afd4c4439349c99aafc19caa3319`、`6459cb21cbba568f365c209a1d6f7b0a9d568474ef8d7495dc160bfb00f4f3d3`、`055d822105f9db466197bf0032eba36216747a99e9850f11e0deac31f30b07a1`。合流 16528，无 Content、client_town 或后批变更。根、Client、Content、protobuf、Server、Config、Tools 版本同前，未暂存。本次仅冻结清单，不写回正式工程。
- `ses_d438c214dffeUTXNuWP3eDu7Nw` 独占 `D/sv1-refs-check` 建验两件转换器候选；`ses_d4154b7e7ffexritG5DYE4JWp0` 独占 `D/sv1-cpp` 仅做共享纯资格、Client 与 Battle 入场及对应测试源码。均为后批隔离投影。
- PV-D24：按 02 版源码静计六份修改的引擎测试 178 例及 BattleEndingFlow 13，预计 191，须以列名复核。BattleHudControlsTest.cpp:721 的 `an unusable optional return skin keeps a clickable local exit` 独立。PartyMotionPlaybackTest.cpp SHA `c4b48af2bca8e7224387298312148df7210d0f9182cba5092e6616a38476e4a4` 属无头 Sim。第一次只读解析误用 OverallAsserts，改取原 XML 的 OverallResultsAsserts，重核 13 例同名同序、26222 条成功、零失败未跳过，已包含于 Sim，不重跑、不另计。

### 集成验证 72 · HD-1 单人纯输入候选静审

- `D/hd1-solo/delivery.sha256` SHA `3d0ceb1038001e66335d266e70d7636dec0431695e4a3166cb2e04f83194c4ef`，主审核 13 交付、16 外部来源、337 参考输入、14488 正式与 14493 旧无头投影。初查 sim4 对 new/ 重复拼接，按清单自身前缀复核 15 件与 02 版、实测树同字节。无头投影相对 02 已有路径 16 处差异；337 参考仅 LocalBattleMode.cpp/.h 不同，复核新版本 seed、AI、装配、输入和自动停止分支；旧 Sim 604 工程依赖与 02 一致。不可将引擎参考断言为实跑依赖。
- 核 51 表区间、计数和表体摘要，389 节点和 8 排除行逐个匹配归档区间 SHA；555 边目标均在集合，setup/combat/drop 三根可达全体，26 技能无 cue，角色动作 68 与效果动作 3 个正效果引用，未发现冻结键。仅限此装配。逐段审核前置门槛、输入、过门、拾取、复活及逐帧重放，唯一新增 Copy101SoloInputTest.cpp `af0960718e8109a5b70d5bf247eefb9575e448ee1ced19a9f590305f9a6731e9` 与补丁一致。HD1-D02 已记，未编译未实跑，未证明自然通关或返城。
- `ses_d42576a40ffeiY23cPEcqo1nOC` 独占 `D/hd1-build`，仅按 02 来源叠一件测试，构建与精确列名，不准执行任何测试体。`ses_d4154b7e7ffexritG5DYE4JWp0` 传输中断时 `D/sv1-cpp` 只有准备文件，无 old/new，已从原会话恢复，原静态范围不变。

### 集成验证 73 · SV-1 Game 选择与建房候选静审

- `D/sv1-game/evidence.sha256` SHA `319f094df9bb4ae72d1de6b3aa78ac4ae3d35f5d92a2af74269501526e9aa7de`，补丁 `d280ed60fed94463fa790e58a3779b87880fb0beb854b08f78915843190845e1`，new.json `44b1f2448c2392f5ca6c85832ca070a7e0d6711dc68d4b375cd592cd190dd36f`。主审核 20 证据、14 前后像、100 来源（决策按原前缀）、Game 221 输入均与 02 对应相同。7 件仅限 Game；核临时复用注册集合、严格数字、预检和锁内资格、全席建房及测试边界。先加载 selection 可能改变多表同时错误时的首条诊断。旧档、Town 映射和原局冻结不收紧，双席夹具不代表真实组队或重连。
- `ses_d42c309fdffeCDKPi6o2W06q56` 独占 `D/sv1-game-check`，仅叠七件做离线 Rust 回归；须核原 545 项状态和新增 7 项，PostgreSQL 持续忽略。当前尚无本批动态通过结论。

### 集成验证 74 · SV-1 转换器验证与 PV12 Mac 双目标

- `D/sv1-refs-check/evidence.sha256` SHA `0307bd2a75452590d43f180510d36dc258d7cd2e6c3b6b054002156d9066d4a4`，实核 423 证据、698 输入仅叠两件、39 RapidJSON、210 依赖清单项。主审最初只数 PASS 行尾漏五条带 `(1 errors collected)` 负例，且三件资源在 assets/ 不在 source/，按实路径和原双流复核。Release 配置、构建、自测、正常 pack、verify 均 0；原 1062 同名同序，新增十项，合计 1072，22 条诊断多重集不变，构建告警 124。正常包和报告均与正式同字节，schema 7905952562687231088。86 行全在，12 零、74 注册。隔离只改 pet[17102].spineId 13001→2147483647，pack 退出 1，报告仅一项 missing target=res_spine 及状态变化，旧包 SHA、inode 和时间戳不变。原 182 条饱和不变。不代表动画实播，未替换正式资源。
- `D/pv12-mac-build2/logs/evidence.sha256` SHA `9ed949b485663fbbd3fdee591dcecf92dae2215e2df4decc90b35ed3f080f41a`。核 265 证据、4830 编译产物、21292 包件、5499 引擎、02 版清单及前后输入。fixture/rules/config/build 各一次退出 0，空构建树起步；外层退出 1 是 drive.py:52 与 build.py 共用 name 覆盖收尾文件名，保留缺失的外层退出与结束记录，未重跑或回填。实际 arm64 Release 383/469 对象逐件核针对应源码、链接、54 个变更编译项、22 头双端消费、4 条 SDK 记录，测试宏仅测试目标。1114 告警与编译器汇总一致，较 A2 仅已有引擎弃用位置 715→716；两条交错按原始诊断归并，Metal 两处 return-type 未修。
- 两原包分别 10610 资源、2921467421 字节，含 10548 正式资源，逐件同 A2。核两包 otool 的 @rpath/soft_oal.framework/Versions/C/soft_oal、搜寻目录和 Frameworks 缺失。生产 SHA `3fb20993fddd267a6bfd9a31d3d38b184b9ed1ed909fa5d295d6d367b95deae7`，测试 `f0bd50eaf663f3931c4640253ecceeead01e4ad997f69c72f93dd06bd93c1204`，同轮库 `aca95c8446a0930968384ede8c951618b0feb14e3c41c0b41182631839b929de`。`ses_d42e7c7c2ffeCZjaceMVuhCna3` 独占 `D/pv12-mac-play`，只给独立测试副本补库，先审冻结风险、精确列名再分组串行运行。原包未补、未启动；尚无本轮引擎测试通过结论。

### 集成验证 75 · SV-1 Game 离线实跑

- `D/sv1-game-check/evidence.sha256` SHA `586eefb9c5f7dd5c0a9c4a0d55c0e8b404819c456ed3284fa27988e54381d947`。主审核 51 证据、221 输入仅叠七件、18 协议记录含 mtime 前后一致。一次 `cargo test --workspace --offline --locked -j1` 退出 0。逐项复算 13 套原始结果 537 成功、0 失败、15 PostgreSQL 忽略；552 项匹配 stdout，原 545 项按套件和用例名逐一同状态，忽略原因未变，新增 7 项与候选清单精确一致且全部通过。两项 TCP 回环与 PV-D21 仍通过；归一诊断无变动，仍有 11 次 xcrun 系统缓存写入被拒，未解除限制。只证配置与离线内存路径，未验实际旧档事务、Town 投递、联网恢复或动画，未将候选提升到正式树。

### 集成验证 76 · SV-1 C++ 边界静审与 HD-1 编译阻断

- `D/sv1-cpp/SHA256SUMS` SHA `cb49d47ae9ea1e48184452ac5a57383752585c77acd52fcb6a842e3920cc1a8a`，候选补丁 `8288a56c44242c1dd3db3549b435322acd9d954e779564ba0617f8d6f731da90`，八件增量 merged.json SHA `891619cc51c70f7c0c35b417f3c8051e591369c9485d81f1375a829134c0d1a3`。核 22 证据、40 参考、7 前像 8 新像；共用零值取消、正配置主键及已注册正骨架，持有与养成分开。NetBattleRecoveryTest 与 BattleRoom 均基于 02 而非正式旧版。核逐席准入前后、旧外观回读、合法对照及失败分层。尚未编译，不能以静态夹具代替同号复用、恢复或启动证据。
- `D/hd1-build/evidence.sha256` SHA `5aeaf2fc2a0188bac593b06675e16e15506f3aa25f78469e050ba533072fc25e`，实核 61 证据。配置 0、Debug 构建 2，build-sim.stderr:3517–3528 唯一编译错误为 Copy101SoloInputTest.cpp:96:40 的 LoadoutError 触发 doctest stringifyBinaryExpr 对 string_view 与 const char* 相加，非实际装配拒绝。未链接、列名、实跑或改原件。HD1-D03 已记。
- `ses_d42576a40ffeiY23cPEcqo1nOC` 仅在 `D/hd1-build2` 改两个括号，重建列名。`ses_d4154b7e7ffexritG5DYE4JWp0` 仅在 `D/sv1-bt-check` 验 Battle 三目标双套。`ses_d43053e5cffe9pVmVaLHWH07Cv` 仅在 `D/sv1-hd-check` 验消费 NetBattleStart.cpp 的 Sim 和消费 PetRules.cpp 的 Skill，原 5+10+11 例。CLI/Party/Spine 原工程依赖未消费上述文件。Mac 静态三文件 39→41、11→14、9→11，原名同序。

### 集成验证 77 · PV12 Mac 静态预检边界

- `D/pv12-mac-play/logs/catalog2.log` SHA `ed1d7216eb79e5f2c508a173d832c13334fd8ed5eab8b7f27654318c3cc3e35b`，首次预检误要求整个目录不存在冻结技能，停止时未复制、列名或运行。核 WeaponSelection.cpp:23–49、WeaponRules.cpp:24–79、BattleHudControlsTest.cpp:39–61,356–375，查询仅解析配置与展示元数据，不调用 prepareCast。主审按归档表区间独立解读 305 叶和有序 244 变体，职业 1/2/4 的 143028→90061→33000 真实保留，目录首个非空项和独立夹具均非冻结技能。已记 PV-D25。原预检失败保留，后续须另核入选和派生可达性，不更改产品、夹具和 guard。

### 集成验证 78 · Copy 101 第二轮构建与唯一列名

- `D/hd1-build2/evidence.sha256` SHA `0c8a17eecdc64d29a961e8ce910d06bce9cf2f0a692015fad5bcd799dfe2e5c4`，主核 92 证据、14495 项输入、741 构建文件、336 对象、1777 依赖、605 工程项和 349934 行依赖记录。四阶段来源清单同字节，工程仅增该测试；新源码 `496fdda6c36578b873c96c47152f7950daa926710cdee9b8ac64a981c4d8d8ee` 实核仅两括号，原始守卫 431–442 SHA 不变。Debug `mugen_sim_tests` SHA `6ecb08677f882c98682d8fc98a5571a7c5a82889e4efb2cea7e02a9d922d3679`；逐读三组原始列名命令和 XML，行 876、881、886 各唯一命中未跳过，退出 0、stderr 空。已记 HD1-D04。仅允许 `ses_d42576a40ffeiY23cPEcqo1nOC` 在新 `D/hd1-run` 按原精确选例串行执行，不代表已有通关结果。

### 集成验证 79 · SV-1 Battle 与客户端无头专项

- `D/sv1-bt-check/verification.sha256` SHA `3e1b796c7eacf484f07a0c7fafb5dff5e801f80df0042b6d30e2cac684e946fa`。主核 180 证据、2124 实际输入仅增改三件、602 工程依赖、226 对象及 226 .d。Release 三目标与两套运行均退出 0。实读新旧原始输出逐条映射：主套 2291 PASS（原 2064 同名同序，新增 227 条含重复，不是独立函数数），边界 35 同前。主核脚本首次误写模式为 Party，按 matrix.tsv 实值 PartyDungeon 更正后，全 18 组两类模式所有席位 × 三种非法值：36 条直建及管理器拒绝、无残留、60 次无路由、18 组原房号会话复用及取消逐行核实。385、412 行无宠和有宠重入外观字节一致。未启动服务，不代证真实跨进程重入。
- `D/sv1-hd-check/evidence.sha256` SHA `61b2ad0a7812a88ed0f1641a869fdd88602a31e33bb27a5b8add8fd24562ec3b`。核 185 证据、14494 输入仅叠三件、838 构建件；依赖仅两个对象新增共用头。保留 stage.exit 1（预检遗漏 screen2/overlay/new），新脚本准备和两目标 Debug 构建、列名、实跑均 0。主核列名和原始新旧 XML，Sim 5/18/165、Skill 21/36/1200，合计 26 例、54 子例、1365 断言同前，仅证明专项旧例。SV-1 引擎新增矩阵仍待 PV12 最终前像，未提升。

### 集成验证 80 · PV12 首次引擎实跑崩溃

- `D/pv12-mac-play/evidence.sha256` SHA `e082c35107c83a2c7eb59cd9039d54bb301d7eb2cdb8a4069fe387a96a488ee6`，主核 1194 证据，独立副本 10619 文件含 10610 资源、同轮程序与 OpenAL，复制、列名、停报清单相同。核七文件、G8 实际装配预检、46 组原始 XML、191 唯一名称与源行。仅 P01 实跑；XML `ad3cf1abbb0532104638a531e52eab06970d20a05a1c8ba53bee9fb3523ca0dc`，退出 139，前三例 94/94/68 成功断言，第四例 :758 的 53 成功断言后 SIGSEGV；3 通过、1 崩溃、187 未执行，:721 错型项明确跳过且 P02 未运行。未用全局跳过数或断言数推断实际指令。
- `D/pv12-hud-crash/evidence.sha256` SHA `15d9329ce8f34ad14184b34d2d1c4485f195d0678e8e0b17baff18d07f053c93`，核 52 项及静态调用表，指定秒窗无匹配报告，不能以符号偏移代替实际栈。PV-D26/27：`ses_d4454792dffeOUFn1U8kEeNXNX` 仅 `D/pv12-hud-fix1` 核输入契约与测试候选；`ses_d42e7c7c2ffeCZjaceMVuhCna3` 仅 `D/pv12-hud-trace` 允许隔离单对象标记诊断，原始现场不改，正式写回阻断。复核根/Client/Content/protobuf/Config/Tools/Server HEAD 同前、无暂存。

### 集成验证 81 · Copy 101 实收胜局与控制脚本停报

- `D/hd1-run/evidence.sha256` SHA `a3c96deb1d35aebf5e44b68a0cd0dd0356a861059b715f4addb67af619a59f53`。主核 50 证据、31132 前后指纹、精确命令及双流，注册 :876 唯一执行，退出 0，60491 断言全部成功，1448 筛选外。七次退场均玩家击杀，门激活 458、提交过门 504、终房 510、物理实收 521、Boss 退场 1315、锁胜 1316、终帧 1389，hash `16254756628318760458`。核实 XML 13 个指针相对地址、二进制字面量和源调用行，12 个快照起点，v29 全程及 v33 恢复后缀共 6936 后缀 tick 的逐帧核对来自无条件 verify，不是另存回放或实际返城。
- 事后 control.py:57 误将 AvatarAssetCache.cpp:150 唯一一条正常信息判错，退出 1，未走标签文本判定。保留 STOP，不补写 PASS。已记 HD1-D05，`ses_d42576a40ffeiY23cPEcqo1nOC` 仅在新 `D/hd1-run23` 续第 2、3 例。HD9-D02 `ses_d4247188affePEHzYYVvJJx2IM` 独占 `D/hd9-wire-check` 建验两份协议测试；WP1-D02 `ses_d412fcad2ffeVOIA6sKgqAxBFL` 独占 `D/wp1-hit` 仅准备 30120 实击测试与冻结闭包，不执行。

### 集成验证 82 · 返城输入契约与第三版冻结

- `D/pv12-hud-fix1/evidence.sha256` SHA `b263f4a3c978b4e47bf124f71cb2d48daaf3bcae299c35cb31e8d9758f2121eb`，实核 10 件、49 来源、34 依赖边、旧新单件、原 14 例同序。核 EventContext.cpp:9、UIEventDispatcher.cpp:174–187、GButton.cpp:400–406、InputProcessor.cpp:215–245 及应用交互权。仅原 :758 用例改动，触点 66–70 验遮挡、短暂遮挡、焦点丢失、换绑、正控与退役；原 793 移至 862。PV-D28 已记。未代证崩溃 PC 或运行结果。
- 新 `D/verify/pv12-source-freeze-03` 对 02 只替换 BattleHudControlsTest.cpp `ce9e4716…`→`3798ac1bb53a16b95908d6f23317e3cf09352516e858b7d5399276f217efe409`，核 108 个来源、全表等于 PV3 叠增量，16528 项。merged.json `7035b630eed060fa4aaa04c3de64dc4abb0fdbb74e42da4f2bd2d0eb2c4e5216`、sources.json `df61d566639cf6942971d7827ce16dd027d0876f080fbe15635d664eedc551e5`、changed.json `082536a4be19aee9b738a82c0638fc3162131acb38ac8da78269ae685f5f8d7c`。诊断件不入表，未写正式。

### 集成验证 83 · 自动拾取胜局与败局首次致死超时

- `D/hd1-run23/evidence.sha256` SHA `7fd6d3ff1419dcb366178876b367da0571ab60af06fbd9c2d548a141650bc9e3`，主核 89 证据、31186 和 31221 前后指纹、命令及原始双流，各唯一执行一例。第 2 例退出 0，63647 断言通过。13 个检查点按同一进程地址差、二进制字面量、源码和原 XML 复核，12 个快照起点，恢复后缀共 7008 tick。1329 锁胜、1390 远距自动收取放置物 14（非重叠、collector 和唯一释放成立，但未授予物理拾取的 buff 402）、1402 终帧 hash `15216680147414091295`，v29 全程重放、v33 恢复通过。
- 第 3 例退出 1，97309 成功、1 失败，:782 的 `5400 < 5400`，首房 x=68 z=130 hp=3003、spent=0、四敌各 18540；没有死亡检查点。不能将其认作败局通过，三次复活、第四次死亡、失败及重放仍未证。已记 HD1-D06，`ses_d42576a40ffeiY23cPEcqo1nOC` 仅新 `D/hd1-loss-trace` 允许诊断原路径，不修改验收件。

### 集成验证 84 · 返城测试单次诊断复现

- `D/pv12-hud-trace/evidence.sha256` SHA `ef8c8f4e4012ebf9b93e412486e42e868ee8767b5dce6743b04b3b51640a41d1`，核 272 项证据及原 P01 五例同名同序同注册行。仅诊断重链，前三例通过，第四例同样 53 成功后 SIGSEGV、进程 139。stderr 13 条标记，760–765 前后齐，止于 `L766 BEFORE`，首次裸发 TouchBegin 调用区间与静审的输入前提冲突吻合；无原始故障 PC 结论。PV-D29 仅 `ses_d42e7c7c2ffeCZjaceMVuhCna3` 在新 `D/pv12-mac-play3` 重编 03、重验名单，禁止带入插桩或后批。

### 集成验证 85 · HD-9 组队消息独立验证

- `D/hd9-wire-check/evidence.sha256` SHA `4b198bb5b55b6f92274ad0b4b577853f7b1229bfd0de1ec6e7b42db776204808`，主核 192 证据、14493 输入、581 构建件、1703 依赖、30614 前后指纹。相对 03 投影仍只变两份 PartyWireTest。保留 deps.exit 1 的对象路径误拼，纠正后未重建/重跑。主核初查 Party 旧 XML 目录错误，按已钉 `pv12-hd-independent` 取 Party，`pv12-hd-tests` 取 Skill。两次精确列名及两次执行均退出 0，双流空。Party 16/21/347→17/27/627，Skill 9/3/93→10/5/186，逐名核原例及子例全部保留。新增短长数组、缺 run、同类异职业、附近人状态、确认前结果等。只证模型与解码，不代证真实订阅和水位。HD9-D03 由 `ses_d4247188affePEHzYYVvJJx2IM` 仅在新 `D/hd9-engine` 准备引擎测试候选。

### 集成验证 86 · 未致死轨迹与武器候选

- `D/hd1-loss-trace/evidence.sha256` SHA `9bbaca08fae3d44a00ae6ad38a54d63e1d5d1abfa207d0055bf4a4f741627f5c`，核 92 项、31298 前后指纹、只读插入和原 XML。主审逐帧重算：四敌第 11、15、26、27 帧先后锁定后均未丢目标；29 帧右移其余中立，敌方累计 131 次起手，128 条接触伤害（114×37、10×38、4×56）在 124 帧扣 4822，逐帧与 HP 差吻合，7825→3003。5400 帧仍未死亡，原失败复现，不是脱战或净回血；不作死亡帧外推。HD1-D07 另审终房自然失败可能性。
- `D/wp1-hit/SHA256SUMS` SHA `3b57d22335e323587697ad1a1b64527441a848906f43536bdb660116d2e1ac5c`，核三件及 03 同域 754 来源。新增源 SHA `b036ad73c7f71af54c74d057535c9ace199672768bd8279f06811664cf01a10a`，核 141013→90058→30120 与 10050、普通攻击、空装对手、双入口和派生记录。主审发现与 HD1 首次失败相同的 LoadoutError 分解，记 WP1-D03。HD9-D03 响应流错误，核目录已有部分文件后原会话发起 revive，未认作交付。

### 集成验证 87 · PV12 第三版 HUD 通过，联网控制专项失败

- `D/pv12-mac-play3/evidence.sha256` SHA `dcbb8f1a0bc87b1f133f682b0e3a4061763f38b101f14b8df3b03e994247cf4f`。主核 1529 证据、7467 依赖、469 消费对象及来源、48 库、10619 副本文件含 10610 资源。链接参数仅改 HUD 对象与输出，前置取证 link.exit 1 保留，实际单次链接成功。46 组 191 注册逐项吻合，P01 原 :758 已过 112 断言，P02 :721 独立过 75 断言。P01–06 合计 57 例、106 子例，55 过、2 失败，20311 成功断言、3 失败，134 未运行。P06 XML `6cca314ff73eb106f93cd3ce4b333abae28c1498092c584f087059e2a3452908`，NetBattleRecoveryTest.cpp:740、805 两例 :770、820、831 的 canSubmitInput() 都为 false。PV-D30 仅由 `ses_d42e7c7c2ffeCZjaceMVuhCna3` 在新 `D/pv12-net-trace` 诊断，不改候选。HD1-D07 静审响应流错误，已见 prefix、config-facts 等部分件，原会话续办，未视作结论。

### 集成验证 88 · 30120 独立测试构建与精确注册

- `D/wp1-hit-build/evidence.sha256` SHA `e31d51746c9dd1ff96d6de9c22e6c5defa4fa82824147bd61b7a4afb7c82f87e`，主核 103 证据、14494 投影、741 构建件、1777 依赖、336 对象与 .d、605 工程输入。保留预检路径错误，实际配置、编译和链接一次通过。新源 `79e893e053e876d0547802087139a8fdbc61aed0248626af553510a02b2c8e82` 仅多两括号，原守卫不变。程序 `7e41ba71b11a91a487a90c5b67a7cd04d0f74f51c423d9f2347393b177e9e027`；:304、314 各按套件全名和用例全名唯一列出，退出 0，未跳过。WP1-D04 仅 `ses_d412fcad2ffeVOIA6sKgqAxBFL` 于新 `D/wp1-hit-run` 执行两例。HD9-D03 再报流错误，已见新副本单段 +438 行，按原会话仅请求收存交付，不重复追加。

### 集成验证 89 · 终房自然败局静审边界

- `D/hd1-loss-route/evidence.sha256` SHA `8dd963d0aaf4f10ef123d7e08e887e5ef3369c9b9762e386385f0d64d6ea6178`。主核 18 件、14785 输入和 26 锚点。既有远距胜局第 540 帧到达绕行点，不证明此后停手受击的结果。按每命 5400 帧、地面单次命中、普通伤害取上端的静态估算 6426，距满血 7825 差 1399；极端暴击可越线，非全局上限或不可败证明。未制作或执行终房败局候选，原首房真实超时及证据保留。已记 HD1-D08。

### 集成验证 90 · HD-9 引擎订阅候选归档

- `D/hd9-engine/evidence.sha256` SHA `1bc35ff41af5733e2c7d921ffe26c185636f62223934cfef75e3a83d1f2cd6f6`，复核 17 项及 03、Mac 原构建树同一前像。`PartyTransitionTest.cpp` 新 SHA `e4635615b7cd18eb4ac045230e2a4ae47afd48123fc9f5f6e6afcee9bad8f6d3`，原 73 条声明均保留、顺序未变，单段新增 438 行，静态共 78 条。仅收存独立后批候选，不计引擎实跑或实际联网验证，不叠入 PV12 诊断。

### 集成验证 91 · 30120 实跑前预检停报

- `D/wp1-hit-run/evidence.sha256` SHA `b50e8aa752ce97e80e4d3c28ff76e6983f2d962ef853a1e973f3dc9e8f007d37`，核全 11 件、STOP、脚本、审计策略及实际目录。before 退出 1 于 check.py:44 的 X_OK 与 nlink 联合检查，未执行产品；不能由此确定原时刻失败分量。主审独立查原程序常规文件、非符号链接、本人所有、0700、单链接、原 SHA 不变，外层 X_OK 为真。WP1-D05 由 `ses_d412fcad2ffeVOIA6sKgqAxBFL` 仅在新 `D/wp1-hit-run2` 重做审计与原先未启动的两例。

### 集成验证 92 · NetBattleRecovery 控制与表现交付诊断

- `D/pv12-net-trace/evidence.sha256` SHA `1aaf19cbdca9000cab2d8b7dcc7859ab72dacdcd9e644c3aff44701756f75c88`，复核 242 项、25 个观察点与 XML。主审首次校验未计 point 标签列，实为标签加 70 字段。两例共 219 成功、3 失败，诊断不计回归。:767 为 Waiting，:770、820、831 头帧分别 10、8、9，确认身份均为 Living、canSendInput 为真，但 HUD 仍冻结在帧 2，前两处同时等待发布；:831 回滚后候选清零仍未解冻；:835 已转 Spectator。不能推断具体资源失败。PV-D31 由 `ses_d42e7c7c2ffeCZjaceMVuhCna3` 仅在 `D/pv12-net-ready` 独立修正并验证两例的表现发布前提。不得带入诊断件、SV1 或放宽产品门禁。

### 集成验证 93 · WP1 实击、独立到期与组队订阅验证计划

- `D/wp1-hit-run2/evidence.sha256` SHA `386a87e8f36135941b9818c6b7a8b49ecc34562a0f41f56bc476c9d5b5048900`。主核 63 件、四次 31086 项指纹一致并复算无差；命令各只去掉列名开关，逐例唯一执行，退出 0，stderr 均仅原资产信息。主审首检误从执行 XML 的 TestCase 而非父 TestSuite 读取套件，按原 XML 复核无重跑。:304 成功 88317，:314 成功 4019。武器键及热栏 2 开启，同条件 1000/4000 上限半血变化均 −52429 raw；普通首击 297→312，含延后 210 帧，子效果到期后再击 297。相同技能在 3 槽首击 397→417，4 槽 397 不变。仅固定抽样，不代表自然随机、其他入口或所有职业。WP1-D06 由 `ses_d412fcad2ffeVOIA6sKgqAxBFL` 独占 `D/wp1-text`。核 HD9 matrix、G8 与 filters；HD9-D04 由 `ses_d4247188affePEHzYYVvJJx2IM` 独占 `D/hd9-engine-build`，先仅编译重链，图形进程待 PV-D31 释放后串行。

### 集成验证 94 · PV-D31 两例通过及第四版冻结

- `D/pv12-net-ready/evidence.sha256` SHA `2ec802552dd14929f4f12bdaa17b6a7751b3aa4ad169a0074c2010a92c01f321`。主核 233 件、完整差异、真实来源及 469 对象、1761 依赖项、此前 7467 依赖和 48 库，副本 10799 节点，程序 `5d5f8ab8e80cb7af11e532093c6492a17e28c266dbe06aaf9634201d03cfd483`。仅替换第 417 对象，保留 03 HUD。原 2308 行和 39 例保留，新增 155 行。列名、实跑双流及退出均核，XML `399f67992ce6f1bd51dc9e25115989dfbe6117e8c04641609e6270dfff85a97a`，859、930 分别通过 10151、8739 断言。冻结模拟及确认水位等待当前分支交付；回滚增 1、重推增 2，原三处正向成立，Left 有效按下后随确认死亡释放。不是全套验收。
- `D/verify/pv12-source-freeze-04` 仅替换上述测试，新 SHA `bea1d8505b707c2110c2cfe3cd6698b32c31a0affe2274496ad07aa46ff6f152`。复算 108 来源、7 新、16528 项，merged `a0a6a29b1de16467eb9185cb2da4e48bec37c5ba5ec9c2561e5cdfdb3506a321`，changed `8a19e1b4f58e3ee467597b26c4947786763e03b8014e9f0a030891cea4a44a67`，sources `c8ea7e84909bb274149997d325315db7223ee23174e35989913ba78909ab0771`。`ses_d42e7c7c2ffeCZjaceMVuhCna3` 独占 `D/pv12-mac-play4` 及图形运行；`ses_d4154b7e7ffexritG5DYE4JWp0` 只在 `D/sv1-cpp4` 静态合并后批。HD9 图形进程仍不得启动。

### 集成验证 95 · 正式前像复查、HD9 独立构建及 WP1 文案首版

- 正式 pv3-applied 16521 项：16518 文件同字节；首次按文件通查标出三个缺失项，逐键确认均为 null 且无链接，archive/legacy 三件完整。04 七条新增无碰撞。此为只读时点验证，不替代写回前复查。
- `D/hd9-engine-build/evidence.sha256` SHA `b8b468d67c786c077543b47d2e3088a5c3f1edb5d458c36254e2e336dcdb1d76`。主核 142 件、14630 投影、7467 依赖、1758 新对象依赖项、469 对象、48 库和 10799 副本节点。相对 play3 仅零基 422 对象变化，编译、重链退出 0，原弃用警告 1，程序 `bf6ffa46872695a648589c2e47c988b81c501f3188b990e23d0b760a313bff07`。六条计划参数同原筛选，不是列名或运行结果。等 PV-D32 让出图形进程。
- `D/wp1-text/evidence.sha256` SHA `efd6a299f2737cfea08254c58fd45b94a6f17f099458ec4cb61f8b3bc919fadb`。主核 57 项、三次 33482 项清单同字节并复算相符，保留首次预检失败。原文和候选严格仅导出技能 JSON 各一次，退出 0，无 stderr。原导出同正式，候选 Lua `87077e8fe5e2c9f571278498567cbcd4665a8e889c24cb4f1def431b89fa92c9`、JSON `d58cb511c0a45d79b6fa0d047de57ddaa224d860cedcaf0b82d0d2bdb1f924ec` 各仅六行，304 名称不变，其余 298 项不变。仅作首版，WP1-D07 交 `ses_d412fcad2ffeVOIA6sKgqAxBFL` 独占 `D/wp1-text2`，不改正式或 D06。
- DX5-D01 由 `ses_d43053e5cffe9pVmVaLHWH07Cv` 在 `D/dx5-baseline` 离线核对已有 04 相关目标证据与独立 HD9 增量。不得启动构建和测试。此记录不授权修改工程。

### 集成验证 96 · SV1-D03 三方合并

- `D/sv1-cpp4/SHA256SUMS` SHA `65b4b373c350401ae29af7f1563c98c0b525544c866a59ac25c9ca96c0450e61`。主核 45 件、7 前像和 8 新像、59 件 04 源和 6 件候选、保护段 431–442 独立核。增量 `merged.json` SHA `f260cb48f0230f6c5c1647c109db84412bdf746177e0917c25f541255ef12e7e`；仅联网测试不同于上版，SHA `e9c58635d40f08869de6661518ce8dcdc66747f0e0ff313e7ccfca1ec9807db3`。按 27 段分别撤回还原 2463、2445、2308 行三份原件。三文件原 59 例与 188 子例声明同序保留，静态共 66 例、208 子例声明；不作实跑结论。`ses_d4154b7e7ffexritG5DYE4JWp0` 独占 `D/sv1-mac-build` 做 SV1-D04 规则及双目标，禁止列名和图形启动。

### 集成验证 97 · PV12 第四版回归 P11 停止

- `D/pv12-mac-play4/evidence.sha256` SHA `0fc09e84d1d6aa20c3a83967949448c1a601f9daead6cd0948080d5e8f00a295`。复核 1696 件、10799 程序副本节点、57 进程的 XML 与原 stdout 逐字重组、退出及名单。主审首次比对 P38 缺省套名读为 None，按空串复核，无重跑。46 组 191 例列名、执行 76 例，75 通过、1 失败、115 未执行；131 子例，40242 成功、1 失败断言。P06 全 39 例通过。P11 XML `99fa06db357c6265c112bea856a997892548ce7b10833da8436bdf884006f9a0`，BattleScreenFailureTest.cpp:1356 在 :1364 进入等待，:737 读到 2（Failed）而非 1（Presented），60 成功断言，未到到期和返城验证。stderr 仅 Screen_Battle 包冲突，尚不能解释模式失败。`ses_d42e7c7c2ffeCZjaceMVuhCna3` 独占 `D/pv12-p11-trace` 与图形进程；`ses_d4251eabbffey1OxhqjDzt1dYC` 仅在 `D/pv12-p11-review` 离线检查夹具及故障范围。HD9 继续排在图形诊断之后。

### 集成验证 98 · WP1-D07 修订候选核验

- `D/wp1-text2/evidence.sha256` SHA `f3cfb723e84a672aab7693763bdf3633f099a1d5375e4c14f9115c10092b6fc0`，核 35 项、33577 输入前后同字节并复算、六组各三开放职业映射。新 Lua `48c8aa8326932f60cc977b0ac0bff25a784593aa53cd4cee2970be8f523e72a8`，单次严格技能导出 JSON `71334ebb5279b2959568609d7d7bde0c8c07bee6c918fc2775e4f10f52bf9c49`，退出 0、stderr 空。逐项核相对原文各六处、相对 D06 各五处，304 个名称及非指定字段均保留。双入口共用冷却的历史实跑为 30060，30120 双入口增伤另验，18 组为配置对照而非全部实放。仅隔离候选，未写正式资源、未运行全域导出。

### 集成验证 99 · P11/P14 故障注入范围静审

- `D/pv12-p11-review/evidence.sha256` SHA `93f2be093b04d23881499c5de286a3ae0591d8ee15a1c8d7bee12014e634fafc`，主核 9 项、71 输入、包声明、头顶条及首次发布分支。整包预占可使 OverheadHpPresenter 获取 Screen_Battle 失败，WorldPresenter.cpp:525–530 先返回 Failed，BattleScreen.cpp:712 此时未满足 HUD 创建条件。静态充分条件不代替原进程调用栈；P14 还未执行。04 客户端自有源码仅 BattleHudPanel.h:43 显式依赖 Res_BuffIcons，资源存在。PV-D34 由 `ses_d4251eabbffey1OxhqjDzt1dYC` 独占 `D/pv12-p11-fixture` 仅制作隔离测试候选，不修改产品或启动图形。

### 集成验证 100 · P11 首次失败复现与两例候选

- `D/pv12-p11-trace/evidence.sha256` SHA `be980639fe30ed53d64daa629a2a0dc237d36943c5a6857dd95bcad316325ab5`。主核 274 件、136 输入、10799 副本节点、四对象与输出链接差异、命令和原始双流、单例 XML。列名 0、实跑 1，60 成功、1 失败，仍在 :737 展开 2 == 1。诊断副本 29 条记录中第 7–9 条头顶条取包失败，16 首批未就绪返回 Failed，18 未发布未打开 HUD，22 原模式仍有效、frame 0、candidate 4、batch 5，两 ack=2、hudFailed=0。仅定位，不计通过。
- `D/pv12-p11-fixture/evidence.sha256` SHA `05363f9090b34b82fd8d84651a3cd16c84498a26a55d87290fa46382d8cf3682`。主核 14 件、825 输入、包链及逆退、预期诊断。2189 行仅 :1359、1715 改占 Res_BuffIcons，前像 a520093c，新像 `bcf2543ba6cd4f745c2d6512e4e710749cf428649616228ede87e7b4d01eabd7`。30 例、37 子例，648 行首断言加 :1563、1793 内联两条共 650 行。PV-D35 由 `ses_d42e7c7c2ffeCZjaceMVuhCna3` 独占新 `D/pv12-p11-check` 及图形进程，尚未验收。

### 集成验证 101 · DX5-D01 覆盖基线与分工

- `D/dx5-baseline/evidence.sha256` SHA `2b66ac5ce6799585da1196e640ee6f60dc9a941dff6ab909d29761f971e0f8ae`。核 153 件、49525 输入。只采 audit4，04 对 PV12 八目标实际工程依赖差异均 0。原 1562/1389/2359492，扣 PartyState 28/34/728 及冻结准备例 1/0/73 后为 1533/1355/2358691。Sim 外 88/107/18121。Battle 2064+35 为检查条目。HD9 两份协议测试 27/32/813 单列，不叠加旧版。独立 town_crowd_selection_tests 未实跑，图形未包含。七仓 HEAD 同前，暂存均空，未写工程。
- `ses_d43053e5cffe9pVmVaLHWH07Cv` 仅在新 `D/dx5-entry` 做运行入口与离线模拟校验；`ses_d4247188affePEHzYYVvJJx2IM` 仅在新 `D/hd8-fixture` 核对 HD9 两目标重复准备与静态候选。均不得启动工程、改正式文件或进入在制目录。

### 集成验证 102 · DX-1 / RES-1 发布前置边界

- 已核 Tools 维护说明、PowerShell 入口、audit_res_spine.py 和 publish_spine.py 的清理/发布入口。说明默认 map，实际空分类转全量；对账绝对虚路径会丢指定根。`ses_d444dc443ffeOh4vSD1vOhKRxm` 仅在新 `D/spine-scope` 核对实际边界，不运行导出、打包或修改产品、资源。

### 集成验证 103 · SV1-D04 双目标构建与 HD8-D02

- `D/sv1-mac-build/logs/evidence.sha256` SHA `4e79911dadf1e7eed88ef06d235268c2d91853b4e367e88c557ebcd70cea44b8`，核 328 件、20334 输入、26936 构建文件、7468 依赖和 2325 组对象/PCH 与 .d。主审初将 delta 误读为仅客户端六件，实为六件 Client 与两件 Server；按完整 04 + 八件复核，Server 在规则树而非双目标编译。复比资源时首次通配误含 a2 历史表，按实际两个目标名复核通过。未重新构建。25 条阶段/命令均 0，未过滤规则双流空，arm64 Release 两目标直编 383/469。共享头 5 消费者。1114 条告警含并发交错的两条弃用告警，归一同基线。每包 10610 件资源 2921467421 B，逐条同 build2。
- 程序 SHA `d22e8fc1068719e9dd2c4e865c2f8bb50e420331763def0a56503ad320384edc`、测试 `d06eae6436d390cd2b20a190b59e4fb7799d27a204461742a26c2aa183b24b6e`。同轮 OpenAL `aca95c8446a0930968384ede8c951618b0feb14e3c41c0b41182631839b929de` 未嵌入原包。核配置前 38 表段、三职业首武器 141001 和存档 141002、66 声明及对象/程序字面值、237 静态路径，不代证动态注册。页面测试对象仍对应 a520093c。SV1-D05 待 PV12 冻结，未启动 App。
- `D/hd8-fixture/evidence.sha256` SHA `885e3815be53b885ae445e1c2a0328eabc0afd7c0a1aac1b56936314c679d045`，核 17 件、790 输入、四份 HD9 原 XML、两份 1424 载荷和共同语句。17/27/627、10/5/186，筛除 28+55。无新代码或实跑，保留 HD9 后批原候选。

### 集成验证 104 · PV-D35 返城两例及第五版冻结

- `D/pv12-p11-check/evidence.sha256` SHA `f8a7915527b26b5492544577abf87a874ac5577e2d518f1ce910e46406251dc8`，核 310 件、136+26 输入、10799 副本节点、469 对象及源，较 play4 仅索引 392 变化。四进程退出 0，双流及 stdout 重组、唯一实际路径/套件/名称、两例 XML 符合。P11 93、P14 167 成功；仅预期图标拒绝、P11 Town 拒绝和 P14 503。真实发布、HUD 失败、撤旧窗、拒绝、手动重试及 P14 等待和 1424 去重分别成立，非真实服务或完成导航。测试程序 `c9d81f6f22ecc8f07976b4e5993449b1e91356dd90134e035ccf1959d8450258`。
- 复核 `pv3-applied` 正式 16521 项同前，7 新无冲突；04 的 108 件来源均匹配。`D/verify/pv12-source-freeze-05` 仅替换页面测试，merged.json `1dfa33a67163ce82b023257de7cc91c1dd57d514dac3a6bf557c4762c988e342` 16528 项，changed.json `eb2b286974b4b8e84365f4b7b9936edbcea51014d6a3a9122a098d5a30ee2a84`、sources.json `9fc9a50bb8753bc397da0a68afbfee85b596c6e028451ca6c370b8317dc0b12d` 各 108 项。`ses_d42e7c7c2ffeCZjaceMVuhCna3` 独占 `D/pv12-mac-play5` 与图形执行；`ses_d4154b7e7ffexritG5DYE4JWp0` 独占 `D/sv1-mac-link5` 仅核 05、构建与准备后续命令。

### 集成验证 105 · Spine 现状与来源

- `D/spine-scope/evidence.sha256` SHA `ef70dac6268f0159f70636a0c37aec0bd8e84b43a69a398aefc397781a9308b8`，核 18 件、46 输入和 8314 资源，独立重建 2983 图集、3006 边、2999 页路径、6 共享页、9 缺页。缺页涉及 1174、1175、1519、1733、1753、1787。旧清理模拟 112 条跨主关系、111 张图，不是实际丢件。工具八件不在 04，另锁前像。`ses_d444dc443ffeOh4vSD1vOhKRxm` 独占 `D/spine-audit` 的只读工具隔离候选，不执行旧发布或真实 CLI。

### 集成验证 106 · DX5-D02 入口初核

- `D/dx5-entry/evidence.sha256` SHA `ac51406cb1fa353d031dabf517c7f94a2fc1df336185072c3143d257b130bfaf`，核 48 件、29 输入及四件候选。离线桩 19/19，28 次 PowerShell 调用，不代表产品结果。按 audit4/xml-inputs.tsv 的 PV-D22 复查四套 XML 名单顺序与执行、Battle 主套 2064 和重入 35 条结尾标记。发现测试体仍从调用者临时目录读取 user 根并写固定回放名（ContentVfs.h:23、ViewAndTownTest.cpp:125），独立构建并未隔离测试写入。`ses_d43053e5cffe9pVmVaLHWH07Cv` 仅在新 `D/dx5-entry2` 修订候选，增加 05 的规则脚本前像与静态边界覆盖；不合入 PV12 验证。

### 集成验证 107 · DX1-D02 只读对账及发布边界

- `D/spine-audit/evidence.sha256` SHA `9d17c057ee4c624137be37f47140b6b6b92f5f9223fe8417420d84f21c5aa669`，核 61 件、三件候选和前像、14 单测结果、6 项退出 2。两轮实表 JSON 同 SHA `f11c0a56c6d7b8552f299d816585e0a6c96502a3d0de2573d1a0aa7a3760cda2`；核对 D01 的 2294 条 ID/行/路径、3006 页边和全部反向页主。2152 路，2147 路页齐，未提供源根均为 unchecked。报告完成不代表完整或可发布。`ses_d444dc443ffeOh4vSD1vOhKRxm` 仅在新 `D/spine-stage` 作发布入口隔离候选和模拟试验。
- DX2-D01 `ses_d40a68ce9ffeOl0zSJ5Nj466MT` 只读 Android 非私有工程源，核不同变体的归档和散件消费；无写域、无打包。主核 build.gradle:101–254、pack_content_vfs.ps1:75–95、MakeStoredAssetJar.java:14–35，明确 AGP 8.8.1 与 Gradle 本身的版本区别，尚不认定 AAB 已包含压缩任务追加项。

### 集成验证 108 · Android 输入与挂载边界

- 核 Gradle wrapper 8.10.2、AGP 8.8.1、CONTENT_VFS_PACK=true、共享 build/assets 和 vfs-staging、VfsFileUtils.cpp:219–248 仅缺包时走 AssetManager。归档之外 native 265 文件；05 的 10548 项无 .gz、.vfs 或 axslc。八件 Android 构建输入和工具与 B/base 一致，均在 05 清单外。当前 PATH 未见 gradle，未验证 JDK、SDK 或实际 APK/AAB。`ses_d445318d5ffe9pReSpCw6Z8GdM` 在新 `D/dx2-pack` 独占 PS 候选与离线桩，禁止实际生成归档或接触签名。

### 集成验证 109 · PV12 第五版指定图形回归通过

- `D/pv12-mac-play5/evidence.sha256` SHA `94f5ec5218b78d5a1c86e21ec45e78ff15ed61fd5c7b7539f4f373ab7c4676c7`。核 3183 项、10799 副本节点、469 个实际对象及源、2731 直接依赖、G8 闭包同 play4。92 个进程均 0，按原输出复组 stdout、核双流和 XML，46 组逐名及行号同 play4，仅页面 30 例源码路径变化，956 项总注册顺序在 46 份执行 XML 内相同。七文件 191/191，210 子例、59566 成功断言，失败和未执行均 0。97 行 stderr 为夹具诊断；P11/P14 93/167，P17 原整包造成终帧失败控制 132，P19 未提前进 Town，P44/46 共享助手、P45 无子例。P06 39/39，D31 两例本次 9280/8178。复制前辅助脚本名称、全局顺序假设和输出遗漏分别留档，非测试重试。仅该范围通过，非所有引擎注册或真实联机。
- `ses_d4247188affePEHzYYVvJJx2IM` 独占 `D/hd9-engine-run` 与图形进程，按原已核 03 组合及六命令计划列名和 E01–05 实测；`ses_d42f64588ffeYr3Ews3OnyakyV` 拟独占 `D/pv12-dry` 预演 05，正式写回另行放行。

### 集成验证 110 · 05 正式前像对照及 SV1-D05

- 前次写回会话无法从宿主恢复，预演指令未送达，`D/pv12-dry` 未创建。主会话直接复核 05 三表：正式 16521 项零漂移、逐键叠 108 件来源恰为 16528；根/Client/Server 已跟踪 1/59/41，其中已有本地修改 1/17/23，均为计划前像；Client 七新增无碰撞。六仓 HEAD、真实 index 文件 SHA 均同 pv3-applied，暂存空（最初将 ls-files 输出摘要与 index 文件混比，已改按原口径复核）。PartyMotionPlayback.h 和 PartyMotionPlaybackTest.cpp 前像权限 0600，须保留。仅八件生成 C++ 含行尾空白。pv12-wire/new.json 原 16 件、已验 Game 221、Battle 2123 与 05 一致；audit4 八目标实际项目依赖逐一一致，早期 hd-build 总表的四处变化不属于所复用的 Party/Spine。Mac 14630 项仅三测试变化，均对应 play5 实物索引 389/392/416。`ses_d42e7c7c2ffeCZjaceMVuhCna3` 接续第五版验证，独占 `D/pv12-rules5` 仅核当前 Mac 双目标与规则文件范围并在完整 05 来源上执行规则，不做写回。
- `D/sv1-mac-link5/logs/evidence.sha256` SHA `57414612bba5915765e586052c8e41cb1dfd2e5ade613f5753ff841b1442e094`。核 261 件、10619 包件及 10799 节点、469 个母版与实际对象、2732 测试依赖、49 库和三件固定产物。有效 Client 14631 与 05 加 D03 一致，变更仅测试第 392 对象，cc 和 ld 各 0。保留 phase-pre 的 null 误断言及 phase-link 的禁执行沙盒 X_OK 失败，实际测试程序 `17fe9cea9ddff163ba1e8395915e0bf3777b75ed63c4f11f320e9500f46f5cac`。2224 技能边无 next 或变体指向冻结目标，职业 1/2 闭包 23/20。重核六条计划中 41/14/11 名称、转义、筛选及原静态路径；未执行。等待 HD9 释放图形进程。

### 集成验证 111 · 写回前最后门禁

- `D/pv12-rules5/evidence.sha256` SHA `3de87d9ea7a9f3acec67044de5b5af8f6e2022e43894beac95862c904f73a560`，核 22108 项、16525 文件副本、108 来源优先、119 spdlog 映射和 3 null。原 check_rules.ps1 以 05 树无过滤运行一次，退出 0、stdout/stderr 空；直接扫描 961 件（Client 757、Battle 34、Game 170），05 来源及 D36 实际三测试对象索引 389/392/416 一致。Mac 生产 383/383、测试 469/469，未运行其他测试或编译。`ses_d42e7c7c2ffeCZjaceMVuhCna3` 终核通过，进入 PV12 写回。
- `D/hd9-engine-run/evidence.sha256` SHA `2422157e69e38b4faaeaa16e9cb6b021898b00edee0f7c33f07bf2fbe8c6e93c`，HD9 E01–E05 五例各一次通过，1,360 断言、2 子例、六进程 0，31,299 输入及 10,799 节点无漂移。引擎专项仍只证明 PartySubscription 五例，不等于真实服务/数据库/战斗服。

### 集成验证 112 · PV-D38 预检停止，正式零写入

- `D/pv12-writeback/writeback.json` SHA `8613e4641d98e2e6bdf66b911cb8a9edaf9850007d18fc4985d70eb1ffb7c4bf`。旧保护清单与本轮交集只有规则一件；沙盒内 inputs.json 创建失败，未备份、未写工程。主审复查 101 前像和 7 缺席、原规则与 D23 差异、15+6 交集原字节、两设备号及 PV3 写入方法。`ses_d405729f5ffeXdT3ie4dWuGp9w` 独占新 `D/pv12-prewrite2` 仅离线预演备份；`ses_d4154b7e7ffexritG5DYE4JWp0` 拟独占 `D/sv1-mac-play5` 与图形，仅列名。

### 集成验证 113 · PV-D39 预演完成，写回仍待 SV1

- `D/pv12-prewrite2/evidence.sha256` SHA `45a30753cf446e00dce153cc9bb2c64194cb0c2b8ca62a923d1a51ec11381688`，核 370 件；`backups.sha256` `4027ab5056c51f9ef31f4605bb973de604a32f5956861da84c1109067f4ec746`，独立备份 101 件。`rehearsal.json` SHA `2d76e19dbcca578266e9432331b88e3dd37253798ccb835d0c0bebf419bdfd24`：108/108 正向、101/101 反向覆盖、7 件新增反向移除、ctime 0、原 inode/权限保留、正式写入 0；前后 7 仓 HEAD/index/staged/保护范围一致。生成 C++ 8 件保持源字节，3 件生成空白单独诊断，手写空白 100 件通过。正式规则、构建、测试均未运行。
- DX2、DX1、DX5 终核完成但均保持候选：DX2 47/47 是假工具离线桩，未有 vfstool/JDK/SDK/Gradle/zipflinger 真实条件；DX1 585 件审阅模拟未调用真实 Spine CLI；DX5 23/23 是离线入口桩且历史 Sim 日志含 G8，不得冒充实跑。

### 集成验证 114 · SV1 三组列名通过，放行实跑

- `D/sv1-mac-play5/evidence.sha256` SHA `c52720d92087ddd3eed6cb5686ddefb3c6eef39fc9f32584dc93346aee65a3bd`，核 131 件证据。01/02/03 三个全新独立进程退出 0，stderr 空，XML 精确匹配 NetBattleRecovery 41、SelectionBuilder 14、SessionSeed 9、AppearanceSave 2，共 66 注册元组；未执行测试体，04–06 目录不存在。D05 程序、261 件证据和计划 SHA 均一致，正式前像未变。

### 集成验证 115 · SV1-D07 首组路径验收停止

- `D/sv1-mac-play5/evidence.sha256` SHA `f74a6752c47b9faa3e39cb3844c14fa74b7d31e11fce2da9e68accce32de49a0`。04-run-Net 在新隔离进程中退出 0，41 案例、0 失败/异常、16,719 条成功断言；但 `expected-paths.json` 要求 113 条静态叶路径，XML 仅 111 条，缺 `queued input rechecks participation at dispatch and disconnect cancels both directions` 下的 `generation changed before delivery`（2547）与 `explicit invalidation`（2551）。按预定门禁判定未通过；未重跑，05/06 未启动，正式前像未变。

### 集成验证 116 · SV1 Net 路径归因完成，隔离修复候选

- 独立只读复核确认 `NetBattleRecoveryTest.cpp:2541–2545` 首个 `SUBCASE` 的 `return` 使 doctest 在首次叶路径结束，后续 2547/2551 分支没有进入；XML 无两节点，非断言失败或合法条件未触发。113 条静态路径正确，不能删减期望。按 SV1-D10 建立独立修复候选，正式工作树、05 证据及旧失败证据均不改。
- `D/sv1-repair` 候选差异仅移除早退，并将“参与失效”尾部断言置于两个对应叶共同执行，首叶保留 sent==1。候选初始未编译；依据 SV1-D11，独立重编和 Net 单组实跑正在新隔离目录进行，旧程序不得冒充修复证据。
- SV1-D11 前置静核已确认候选修复仅一份测试源；D05 的 48 项 link-input manifest 全部 SHA 匹配。但原 helper 假定输出位于 D05 且对对象/二进制身份设门，未证明可安全重定向，因此未编译未实跑。当前只读复核 link recipe 是否能在不碰 D05/正式树的前提下等价改写到 sv1-repair；若不能则保持未验收。

## 2026-12-29 · SV1-D12 · fix-42 构建与静核（待终核）

- 交接：`/Volumes/Alice/OpencodeTmp/AF-prune.qY9u6XeP/sv1-repair-build12/HANDOFF.md`，仅 `sealed/` 为候选。根 `evidence.sha256` 共 21375 条，SHA `062edc0d2594ae2317132ff817e3c3e520d016d10ec7614f747e13274cfa95c9`。
- `sealed/logs/`：27737 路径前后 SHA 一致；母版 Net 1765 项有序依赖仅换首源。按实链 469 对象保留 392，替换 416 及 -o，49 库/框架；cc/ld 均 0，仅引擎弃用警告。独立 arm64 测试程序 SHA `30d2ac6104548c6e133d78c5adc17e3938bcd6df89ef56115ae74bf705e2a9b0`，非主程序 10618 文件一致、4 框架内相对链接。
- `case-map.json`、`declarations.tsv`、`path-map.json` 对原 Net 41 例、91 子例声明、113 完整链逐项映射，含 D31 两例及 4×3。三叶 2541/2547/2551→2542/2547/2552，末例 2571→2576。仅静态，未启动、列名、实跑或产生 XML。
- 偏差须单独裁定：试做首轮误复制旧主程序，链接前拦停，修正后的试做包不交付；诊断误写授权域外 `/tmp/check.py`，运行失败，未再接触，部分早期诊断未显式设三 TMP。终核从空 sealed/ 在独立禁网限写沙盒重新执行，未消费试做产物；详见 HANDOFF。

### 集成验证 117 · D12 独立重建终核

- 复算 21375 项封存及 27737 项输入，未见试做或系统临时目录输入。核 D05 实链只变 argv 426、480，469 项对象顺序及摘要，10619 件包清单只主程序不同。逐条复算原 113 条与候选绝对路径和行号，未删减。D07 失败现场 158 项、PV-D39 预演 370 项复哈希一致。D13 仅列名 `ses_d4247188affePEHzYYVvJJx2IM` 独占 `D/sv1-play13`；`ses_d405729f5ffeXdT3ie4dWuGp9w` 独占 `D/sv1-overlay13` 做跨批次静态核对。
- 历史范围补正：正式源 :1798、05 :2394、宠物修正前 :2531 的整段旧用例同 SHA `674406a34362da327caf4bde857b6d962685b1a224d560b768b6c02d51dc43da`。`pv12-mac-play5/logs/test-P06.xml` 确认该例 97 次断言只有 `current generation delivers`，191 个案例的原统计不等于两失效分支已经覆盖。另复核预演 864 条操作记录，正反向各 108 条完成状态匹配计划、101 份独立备份及 7 缺席、108 份候选与来源匹配。
- `sv1-play13/D13-STOP.sha256`（`96a5211f3a2e06597693279c0c448dff56400adca23d9323effe1c6a99c95ad6`）核 9 件。`lock.py:13` 在禁执行审计箱要求 X_OK，主核只读 A/B 复现权限视图差异；未启动应用。原负责人转 `D/sv1-play14`，先列名。

### 集成验证 118 · SV1 跨端输入核对

- `sv1-overlay13/evidence.sha256` `87e306f081550d05300d44ebd8903dd29aed9209e9ee84639123d845e0ece602`，核 37 项、1129 直接输入，`repair17/merged.json` `0a220c038cdc584df002539e715483bc46435eea6308f6d65a84cc15380686ee`。05 加 16 改 1 新；与 05 相交仅 Net 测试及 BattleRoom.cpp。两版互斥，只差一份 Net 测试。转换器及 Game 原验证分别 698 和 221 输入对应。
- `coverage.json` 仅覆盖选取范围。另核 `sv1-bt-check` 180 项、2124 输入与 602 工程依赖全部匹配 repair17，核 226 对象、226 depfile、3 个 bin 下产物及运行前后摘要；BattleRoom.cpp.o 实际消费新头，两套原始 2291/35 PASS。`sv1-hd-check` 185 项，Sim、Skill 工程依赖 605/533 匹配，仅复用 26 例专项。`sv1-mac-build` 383 生产对象与 .d、7468 依赖及两程序和框架复核，归一 `..` 后生产工程依赖 933 项同新版，母版只差两个测试源。未重新构建或实跑。`ses_d42e7c7c2ffeCZjaceMVuhCna3` 拟独占 `D/sv1-rules15` 验隔离完整规则。

### 集成验证 119 · 修复版列名及计划终核

- `D/sv1-play14/D14-LIST.sha256` `6fb91c6496cfa69a518000ef7e44a02c7f3be9e364b584888912888a6fd0e18c`，核 155 件，七轮 55105 条输入和 10799 节点相同，输入现值复核零漂移。独立解析列名 XML 41/14/11，未运行案例。核六项命令、箱规及 237 路预期与 D05 和 D12 映射完全相符；`plan/jobs.json` `5172cccc8c31a1f6485783c709d6590dc2a10bb39c7cc66b978197603d1200f9`。D16 原图形负责人独占本根的后半段。

### 集成验证 120 · 修复版隔离规则通过

- `sv1-rules15/evidence.sha256` `48a519623fc7af036805bf42b877fd30718d23a38914eace31bb449cce5d040d` 已核 22099 项。16526 件实体与 repair17 非空键逐一一致，原 3 项仍缺席，10548 Content 和 77 金样不变。十对前后清单、22025 输入一致。原 05 规则无过滤退出 0、双流空；按规则范围 962 项（950 同、11 改、1 新），3 个客户端测试及 2 个转换器源不属直接扫描。DX5-D05 `ses_d43053e5cffe9pVmVaLHWH07Cv` 拟独占 `D/dx5-battle5`，只验 Battle 入口。

### 集成验证 121 · 原三叶实达；选角报告格式阻断

- `sv1-play14/D16/D16-RUN.sha256` `0c311f67b49c38b61cd7041c1e4ac671b318f8826e48359849478466ac1571c7` 核 104 件及四轮指纹。独立核 Net 41 例、113 完整链、108 子例节点、17398 成功表达式。三叶 :2542/2547/2552 分别送达一次／换代拒绝／显式失效，两个失效尾部各 5 项均有，4×3 实达。05 退出 0 但原始 XML `ce6b3aa40ef3637b70c567bce7e5298faac49564b6941f71f540602c7c4f85d0` 第 1200 行解析失败；字节 174156/174166 为 :191 的 Expanded 非法字符。原 05 不计通过，06 未启动。`ses_d3ffd46f2ffeX9SZCy17hIId1g` 独占 `D/sv1-xml17` 仅重建并静核。

### 集成验证 122 · Battle 双套真实入口通过

- `dx5-battle5/evidence.sha256` `234750034aeb488b7421e787257f07b0231433b23581e21a2b08bc95136a3afe` 核 127 件，2125 实体逐一相符，4354 外部输入及 20 令牌前后清单一致。单次 `--battle-acceptance` 退出 0。核 226 条 Release 编译、三个链接和双套独立工作目录；5519 行按原双流顺序复核，主套 2291、边界 35 条 PASS 与 SV1 均同序，差异限时间戳、Content 路径及 15 行计时。子进程双流由入口合并，临时产物已由入口删除；服务未启动。恢复时八仓 HEAD 同前、无暂存，Content 两件既有修改。`ses_d43053e5cffe9pVmVaLHWH07Cv` 仅在 `D/dx5-plan6` 独占无头联合静核。

### 集成验证 123 · D17 新包静核

- `sv1-xml17/evidence.sha256` `36c17344875b3a18d3960e8ad2223d0a30375211a2734d85911cab7baac500a3` 核 10783 件和 13992 输入。独立从原件推导六对括号恰为两新源。两个编译命令仅变 MT/MF/o/c，1765/1484 依赖仅换首项，真实链接仅换 416、437 及主程序路径，392、442 与 49 库保留；编译链接均 0。10619 包件只差主程序 `c3106610317ec0249b2642f09196d1dd31500634a66e6b6c3f15ec20bf134314`。237 路仅两个源名变化，`logs/expected-paths.json` `885aed1c098054613d9f9622c100cad041cbdca64a56253ae3ae5f7b6e5f2ed3`。`ses_d4247188affePEHzYYVvJJx2IM` 独占 `D/sv1-play18` 和图形进程，仅列名。
- DX1-D05：主审单行候选 `D/verify/DX1-D05.patch` SHA `70fb520c1e957daad0f3ee50d44b47422324bbbc70bc808663ada589cb287721`。核 Tools/AGENTS.md 第 15 行唯一前像、链接和七种入口参数，文件由 `5d6cd7118e54fb8b1ec6e063e8ca87d4cc182a0a75d245f1f30d0156386d6f32` 推导 `a209bb1e07c865835521a5b64dc554cad9603e165eb99a075d9778a36196f3be`，未改正式说明。

### 集成验证 124 · D18 新包列名终核

- `sv1-play18/D18-LIST.sha256` `01e42cc9a07653b5649c95f58f5365ac35d1e78aa4784f345c3683d1d8e2c079` 核 157 件、七轮 66046 输入及 10799 节点一致，复算全部输入现值匹配。按原始 XML 核 41/14/9+2 注册四元组与 D17 预期一致，未运行测试体；六项 jobs、commands、outer-argv 仅替换四个路径，D19 由 `ses_d4247188affePEHzYYVvJJx2IM` 在原根独占后半段和图形进程。

### 集成验证 125 · 并行准备，正式写回仍关闭

- `dx5-plan6/evidence.sha256` `3dc67a3543f6ffe9b962cf98506cbb1e89446b2664c9892541891f7d5b40cd88` 核 36 件及 29139 输入，1566 注册，唯一排除 Sim 第 898 项。原入口会删 XML。D19 报告称 04、05 已运行，辅助说明越出分配子目录，06 未启动，待终核。D05 说明曾误写正式文件，随即按单行原文撤销，不能声称元数据未变。

### 集成验证 126 · 两组通过，06 独立补验

- 复算 `sv1-play18/D19/D19-RUN.sha256` `93d66b63686377c69b462f915b1cde07bf88cee83274652c68c29a8376dade57` 的 119 件及 D18 157 件，四次 66046 输入及 10799 节点清单一致。原 XML 核 04 41/113/17397，三叶及两个尾部齐，D31 88/74/1；05 14/96/1647。六行共 32 个布尔比较宏和原文相符，Expanded 全 true。辅助工具误写 D/D19/logs/05-approve-selection-note.md，不采信、不删除。06 尚未计通过。Tools/AGENTS.md 已原字节恢复。
- 并行独占：`ses_d4247188affePEHzYYVvJJx2IM` sv1-session21，`ses_d405729f5ffeXdT3ie4dWuGp9w` sv1-overlay20，`ses_d43053e5cffe9pVmVaLHWH07Cv` dx5-entry7，`ses_d412fcad2ffeVOIA6sKgqAxBFL` wp1-ready，`ses_d3f7f8891ffeNdJqO8Fq8jvLkl` dx2-vfs6。Android 变体静查明确 APK 与 AAB 分验，axslc 生产者仍待定位。

### 集成验证 127 · SV1 最终合并表及异步差异

- `sv1-overlay20/evidence.sha256` `b70ff3cd383b55669a89b677cccaa9750db413606f0bbda7eef5ac63cfc6f0b1` 核 23 件、78 输入、17 源及 05 全前像。`merged.json` `db0eb0274ff149c287369df6d33ecac02801117cf0ca4099e6741b3490a88845` 是 05 叠 16 改 1 新；与 repair17 仅两份测试源不同，D15 962 项直接扫描投影完全相同，12 项命中。未提升。D19 Net 与 D16 逐例逐行比对：:817 等待多一轮 +17，:524 终帧等待两例分别 −14、−10，:1680 重同步等待多两轮 +6，净 −1；非用例消失。
- `ses_d42e7c7c2ffeCZjaceMVuhCna3` 独占 pv12-refresh41 只读核正式前像；`ses_d42c309fdffeCDKPi6o2W06q56` 未读文件，改由 `ses_d3f62cb5cffeiBu3YMhfT2WbOO` 定位组队清理与取消调用链，`ses_d40a68ce9ffeOl0zSJ5Nj466MT` 定位 axslc 生产者。

### 集成验证 128 · 图形门禁闭合，D41 非目标时间变化单列

- `sv1-session21/D21-RUN.sha256` `432054f24393880512be89fcbbe6c73642a005307cad5f47c16261ab204ba442` 核 66 件，计划反向还原、argv 仅第 8 项输出不同，前后 66046 输入及 10799 包节点相同。原始 XML 11/28/15697，两个嵌套分支合计五链齐，四条未匹配回包为负例。合计 66 例/237 路/34741 成功断言，目标失败和异常 0，过滤外另计，非实机联网。
- `pv12-refresh41/evidence.sha256` `9cc096592e4d614e4d9cf98c729cdb5a43110c7f8ed68de70c2a0be8b374a942` 核 58 件、20 对前后采集，保留退出 1。16521 字节表、35 父目录、10 缺席、7 仓、13723 索引、226 状态与 D39 同，两个非目标时间按 D42 固定。`ses_d405729f5ffeXdT3ie4dWuGp9w` 拟独占正式 108 件及 pv12-apply42，禁止混入其他候选。
- `wp1-ready/evidence.sha256` `101efd5c50013b0d3e1d3d90da553a7d3348c2d0a59b47b424edbfc5dd8acf8f` 核 19 件、263 输入、两件补丁、前后像。`dx2-vfs6/evidence.sha256` `89674a2def1ca28ff71e45068cab57b6f0e5b57fe568315b7690cdaa94656a77` 核 144 件；独立读回程序已链接，尚无归档。首次帮助请求 137、部分命令未完整隔离或捕获，不能称全程合规。`ses_d3f7f8891ffeNdJqO8Fq8jvLkl` 仅在合成副本中验证。

### 集成验证 129 · DX5 外部精确名单与原始报告候选

- `dx5-entry7/evidence.sha256` `389823f1872ecef9c955783fe0b00fc2b1a80351755139ad7e2562ef0118d027` 核 1044 件及 11 项输入现值。相对 D03 仅 Python、PS 和测试桩三件改变；64 次 PowerShell 桩、7/7 单测，全表合成 fresh 0、repeat 2，九份原件。有证据模式检查四套实际注册和 Sim 过滤全序后才运行；九份 XML 由 doctest 直接写入新外部目录。尚无真实构建或测试成绩。`ses_d43053e5cffe9pVmVaLHWH07Cv` 仅在 `dx5-headless8` 准备隔离树及验收方案。
- 组队只读复核：普通会话停止只在下一轮 select 生效，实际业务 Future 的强制取消仅见于全服务关闭超时；正常 Town 写入持 transition guard，尚无生产重绑反例。两个疑点不列为已复现，不改代码。DX1 合并 D02/D03 与配套说明的续派 `ses_d444dc443ffeOh4vSD1vOhKRxm` 被宿主拒绝且未送达，旧候选保留，不重派同一目标。

### 集成验证 130 · VFS 真实小样通过，写回仍零改动

- `dx2-vfs6/run06/index.sha256` `9ecb2b24a945687f61a1d70ca10d6f7ac6972bef81acc54300e59cc6a77556e8` 核 87 件及实际命令状态，A/B/fresh 均 12 文件、4 项 NOT_FOUND，逐路径原字节通过；输入拒绝及工具写拒绝各保留旧包并读回，索引与载荷破坏分别为 create 20 和 verifyAll 21。打包已释放，未碰正式资源。
- `pv12-apply42` 已有只读采集和 `pinned-inputs.json` `63e315557e8e674a0c61ddce3f02aaa55fc0c408be9ae816d0e6c844392b7342`，无备份、无 apply 策略或运行。主审逐件核 101 实体仍是前像、7 缺席；旧 driver.py:149 还将整数当路径调用 startswith。原根保留，D43 仅在新根生成只读备份、独立预演和等待审核的精确驱动。

### 集成验证 131 · DX2 Android 候选按停止条件中止

- `dx2-android8/evidence.sha256` 的三件证据复核通过。未修改正式工程，未生成补丁候选，未运行构建、打包或设备验收。预检确认项目声明 AGP 8.8.1 / Gradle 8.10.2，但非缓存环境没有 Gradle、Groovy、Java、AGP 源码/发行物或 zipflinger；现有 `compress*Assets` 输出和 APK 增量目录仅为工程假设，不能证明内部任务边界。真实 ABI shader 清单也未建立。`ses_d3e9c0ae1ffeUcGrnhiXRZUBRz` 已停止并交付 HANDOFF；DX2 保持阻断，不应用零字节补丁。

### 集成验证 132 · DX5 沙盒兼容性阻断

- `dx5-toolprobe9/evidence.sha256` `38d793d6a428cf3132a79ada8c4c58b4653504635ad43ce20903ee831df8aeca` 已交付。D08 等价 profile 下 Python、shell、clang++ 均在 payload 前 SIGABRT/134；未扩大权限、未运行项目入口、配置、列名、测试或 G8。可复现的首个缺口是 Homebrew Python 实际 `Python.app/Contents/MacOS/Python` 未列入 process-exec；clang 内部子程序及完整读取域仍未证。fallback 仅证明无沙盒合成 C++/CMake 能力，不能替代正式 profile。另有 CMake `4.1.0-rc1` 对 D08 `4.1.0` 标签差异，DX5 继续阻断。

### 集成验证 133 · DX5 窄沙盒修正仍失败

- `dx5-toolprobe10/evidence.sha256` `e2f1016be3610326c2949c8dcf4c82bc6e41d1f5220af8f1865e65742a00b79b` 已复核。只加入实测 Python.app 可执行入口和单一合成目标路径，未扩大文件读写域；Python print、shell 报告、clang++、shell child、CMake configure 全为 SIGABRT，报告/对象/配置均未生成，configure 失败后未 build。D08/D09 和正式工程均未改。DX5 不再通过猜测放宽 profile；待工具链版本标签和可证明的 sandbox 方案外部解决。

### 集成验证 134 · PV12 正式写入前终核

- 独立复读 D43 封存 401 件、439 个锚点的字节和属性、101 份备份及正式对应前像、7 个缺席目标；候选策略恰为 108 条字面正式路径、`formal-next/` 和 `/dev/null`，无通配正式写域。原阶段失败留档；备用演练正向逐件三事件、101 恢复及 7 移除，锁失败记录确认仅第一件完成。备份前后十四份账本逐字相同，七仓 HEAD/索引/暂存匹配，限定状态 226 项、目标本地修改 41 件。正式独占入口未使用；PV-D44 单独放行一次，写后验证与后批分开。

### 集成验证 135 · PV12 的 108 件正式落地

- `pv12-ready43/formal-next/COMPLETE.json` `3ac8c084f377feb2c9d75ae9c59e2481335b6faf058e98a50ddf312123fd149c`，一次入口退出 0；后像账 SHA `677d060924efd19446c81bc027a9bc66d1e2b1635fd710255be45a021689ca62`。主审复读 16528 项，含 3 缺席，101 原 inode/权限保留、7 新各 0644，非目标 16420 项不变；Content 10548、77 金样、G8、16 生成件、七仓 index/暂存均核对。日志 108 begin/ready/done、43 次既有件打开时 ctime 固定窗口合规，无 stop/lock-failed；这些是目标件行为，不新增非目标豁免。无提交推送。
- 写后完整规则交 `ses_d42e7c7c2ffeCZjaceMVuhCna3`，只在 `pv12-post-rules44` 运行；`ses_d405729f5ffeXdT3ie4dWuGp9w` 在 `sv1-ready22` 仅准备 SV1 前像与演练。正式写入仍串行。

### 集成验证 136 · SV1 准备完成与收尾口径复核

- `sv1-ready22/04-seal/evidence.sha256` `f5b20eba0346f707a37779ef221f22961ea7cb9d38cdc7a7cb2daa0929fd2a02` 的 128 件、33 份独立前像/候选及对应 16 个正式源/17 个候选源均复核。精确写域 17 条字面路径，备份前后十五份账本同字节；隔离演练正向 17、反向 16 加模拟新件移除，第二件锁冲突时只第一件完成。正式入口未启，待 PV12 完整规则结果及单独放行。
- `ses_d3e6ae00affeehuU4EdGi1on15` 的只读盘点作为线索，修正早期进度表误读：正式 `DungeonSelectScreen.cpp:41–55` 已仅公开主线/狩猎，`PartyTransitionTest.cpp:3086–3192` 三例覆盖标签互切、直入三类与 44/150/19 门；历史 `DungeonTownRouting` 已有图形结果，不另建写回批。HD9 组队三源的最终合流清单由 `ses_d4247188affePEHzYYVvJJx2IM` 只在 `hd9-final-overlay` 准备。
- `ses_d3e29e68fffesbnZtGohKocJL1` 的 DX5 升级审查与 D08–D10 原件相符：五项 SIGABRT 无法区分失败层；Python 缺项不是已证根因。同一可支持的隔离环境必须先通过最小合成正负控及精确版本核验。记录延期，不把合成结果或历史 XML 算正式验收。
- WP1 最终合流准备的续派 `ses_d412fcad2ffeVOIA6sKgqAxBFL` 未被宿主接受，未送达；`wp1-ready` 两件候选和原证据保留，待 HD9 前像确定后再评估，不当作已建合流。

### 集成验证 137 · PV12 写后规则进程通过、验收门槛未过

- `pv12-post-rules44/evidence.sha256` `b0336c71a7f0f1b197fa31695df7322a63e828af52f7a7120127c74a101ea9d2`，主审复读 22,052 件。冻结 05 完整规则无过滤调用一次，退出 0，双流 0 字节。验收明确 BLOCKED：tree/engine 根实为 0700（留现场），前置名单不是独立时间点，未复推 961 扫描范围及保护账。不是产品规则失败，也不是写后验收通过。
- `ses_d42e7c7c2ffeCZjaceMVuhCna3` 仅在新 `pv12-post-rules45` 准备已封存只读副本、严格前置和一次性调用方案。旧证据不改写，不重跑；SV1 保持未写入，等待独立门槛。
- 按用户确认，Android 大包、Spine 真实导出、Copy 101 完整败局路线和跨平台实机验证移入后续清单，不阻塞本轮结束。保持证据原状：HD1 两胜局与败局未通过分账，不发布资源，不把任何延期项算通过。

### 集成验证 138 · D45 前门误断言、HD9 合流账完成

- D45 失败封存 SHA `04795450e51d0972f9fff74b9678c0d52c8de145d337b9004bfaac18b23fd5c1`，主审复读 22,043 件，副本全树无写位、961 件范围及四表同 rules5。`pv12-prewrite2/pre.py:27` 第三列是 C++ 生成件分类，8 true/8 false；16 字节均一致，3 null 在正式/D44/D45 均无别名、3 归档字节一致。D45 没有启动规则，不重跑旧 gate；D46 单独补准入。
- `hd9-final-overlay/evidence.sha256` `3f321eb6e4d1ed14dc9b621684b569ec60834d831d5223348101fa440944536f` 主审复读 33 件；后像 `ddb7a84bdccb12ea2e5d11c83996de5cc11982093f324c95e965d7caaf9d1b0b` 相对冻结 SV1 恰改三个测试文件，16,529 键、保留所有 SV1 项。两 wire 实物独立、引擎只增五例；未在最终程序实跑，不写正式。

### 集成验证 139 · 最终合流索引与 D46 准入

- `prune-final-inputs/evidence.sha256` `4d3eea6d5aed1e24f0622fb960b1487ec1234bef172b15566ea6be82e4349c1a`，主审复读 8 件；最终 16,530 键、3 原缺席、10,548 件 Content 不变，HD9 后像之上恰叠 WP1 两件。交接误列的 `reuse.json`、`inputs.sha256` 不存在；逻辑索引不是实体输入闭包。
- `ses_d4247188affePEHzYYVvJJx2IM` 独占 `prune-final-projection` 准备只读共用树；`ses_d3d4ee1d3ffeYpNKrxQTf0O1hD` 独立只读审计 Game／Battle／CLI 旧成绩复用边界。两路均不运行项目、不写正式，主审分别核签。
- PV-D46 封存 `4f3796afe3c0cc607976a7ee118b17368e12d5856463767b7ed19effcd0becb7`，主审复核清单、限域策略、排他令牌流程和非执行准入；重验 961 直接扫描项（757／34／170）、998 排除项、冻结实体及保护账，`rules_started=0`。此记录不是规则执行结果。
- PV-D46 写后签收：2026-12-29 16:52:28–16:52:48 UTC 在 D45 冻结后像无过滤实跑一次，退出 0、双流均 0 字节，真实前后账字节相等，后门通过，令牌留存。主审复读 `run/run.sha256` 的 11 件、摘要 `6091fb61d7b31345e0b59fed37be516e3d2d4e43b71d21a8a9caeb0c280630d4`；核实际 argv／限域同封存计划。D44/D45 旧现场不改判，不计其他范围通过。
- SV1 单批正向委托原准备会话 `ses_d405729f5ffeXdT3ie4dWuGp9w`，待独立后验。`ses_d3d3f6ef5ffezBU5keBPe3Tc4u` 仅在隔离 `closeout-writeback` 准备 HD9、WP1 各自入口和小范围演练，不读在写正式实体、不授正式执行。
- SV1 停于启动器之外的只读前置命令（退出 1，无诊断）；正式入口未启。主审重读 D22 封存 128 件，验证 16 个正式目标字节与九项属性均等于封存前像，新增路径及大小写／Unicode 别名均缺席，`formal-next` 未创建。0/17 写入；原准备会话只读追溯首个失败条件，不重跑正式入口。
- D23 核对：历史只读检查为 `set -eu; ulimit -c 0; …`，无逐句输出；主审同 zsh 独立验证默认软／硬为 `0/unlimited`，单设 `-c 0` 不降硬限，显式 `-Sc 0`、`-Hc 0` 得 `0/0`。保持旧封存与失败记录；只批准已核 D22 启动器的首次实际调用，外层检查逐项带诊断。

### 集成验证 140 · SV1 写回签收、最终只读树签收

- SV1-D23 首次且仅一次进入 D22 正式入口，退出 0。`sv1-ready22/formal-next/after/sha.json` `afcd096f20aeae0f9b5a2d3f0f758109b4434e77b134f4608fae462652f68eda`，`forward.jsonl` `60bed428c1fe1e0881ad1cbf4ed4e031e8c3e213aee8833fbeeccfdc2ba726a5`，`COMPLETE.json` `fb219f32b55f60d0d67429096ff91f8fc1ca7dd20aeeadf4684b62af9210565e`。独立复读 16,529 键（16,526 实体、3 缺席），16 旧件保留 inode 和权限、1 新件 0644、16,509 非目标字节与属性不变；17 次 begin/ready/done、9 次允许窗口内 open-ctime、无停线。主审首个只读日志断言误把新增排除于 ready，纠正后从头复核通过；未重复写入。Content 10,548、金样 77、生成 16、G8、D17 最终 Net/Selection 和七仓 HEAD/index/零暂存通过。未构建或运行 SV1。
- `prune-final-projection/evidence.sha256` `44fb75dfc444bda9f5b31f9bc46eb1f7686fe0b16a869171ab7cb211602124e7` 主审复读 16,549 件；只读独立 16,527 项实体、三个缺席键、22 层增量，原 D45 路径引擎 5,499 摘要复核。该引擎不在新根下，不用投影路径拼接。未变更 Content，不把物化等同构建/运行闭包。
- `ses_d3d4ee1d3ffeYpNKrxQTf0O1hD` 证据审计：Game 221 源输入、Battle 2,124 实体／602 项项目依赖、CLI 352 项项目依赖及 10,603 art/config 已与最终逻辑索引对锁；三目标均未闭合实际最终链接、工具及运行资源，暂不复用。Game 保留离线和 15 忽略限制；Battle 生产目标历史只建不跑；CLI 不以 cwd 替代编译时 Content 根。
- 只在验后投影准备最终构建：`ses_d3d0cc888ffe2y4WIzCRJiBx2q` 无头三目标，`ses_d4247188affePEHzYYVvJJx2IM` 图形目标，`ses_d3d0b8d40ffeupNy44zHNxGjRH` 转换器；各独占输出域，无列名、运行或导出授权。复用审计会话继续独立静态追踪所有选定用例到装配/触发，未证 G8 不可达即不启动对应目标。

### 集成验证 141 · HD9 前门通过，最终构建分账

- `closeout-writeback/evidence.sha256` `3cf0f9669eb0036313215771d942f2a0018621f90155f4d482721cb9ff769cce` 主审复读 62 件，核两批精确字面写域和两个正控／六个负控。独占生成独立 `receipt-SV1/receipt.sha256` `14d546d63446984b3081801182e05b177eef82824ccc57950954b28d1f6c58e8`；封存只读 prelaunch 实跑通过。只委托 `ses_d3d3f6ef5ffezBU5keBPe3Tc4u` 进入 HD9 正向实跑，WP1 不放行。
- 无头：最终投影 Debug arm64 从新根完成一次配置与三个目标构建，`prune-final-headless/SEAL-root.sha256` 与 `SEAL.sha256` 主审复读。未列名、未运行，静态 G8 独立核签未完成。图形：`prune-final-graph/evidence.sha256` `9d96cb6ef55e93e8ef126c7d2fdd26b57cdaf1b193424dbdae61b960e1fe0674` 复读 7 件，静态停于 D45 只读引擎生成目标和缺锁工具／SDK；未启动 CMake。续派同会话仅准备私有引擎副本和来源计划，不物化或构建。
- 转换器：`prune-final-converter/evidence/preflight.{argv,stdout,stderr,exit}` 保存退出 1 与 Python.app `posix_spawn` 原件；未启动配置或生成数据。`audit.sb:33` 与实际报出的 Framework 路径不同，待同会话在新根以非项目最小正负控证明，不把路径差异先断为已证根因，不修改失败根。

### 集成验证 142 · HD9 写回签收，WP1 前门通过

- `closeout-writeback/formal-HD9/receipt.sha256` `2d58e979bb8874ada4ea857c3d4676a9826f36e567396b4b84c2ad6106318b64` 主审复读 9 件；正式启动一次退出 0，三原 inode 保留，按封存 scope 顺序 begin/ready/done，末条 verified。独立复读 16,529 键、16,526 实体、3 无别名缺席、16,523 非目标不变，Content／金样／124 项保护／G8 静态／生成 16／七仓 HEAD、index、零暂存不变。独立只读脚本先后修正 spdlog 路径与顺序假设后全量通过；无正式重跑。
- 主审生成独立 `receipt-HD9/receipt.sha256` `9383fdad4af42231b2df0db2ab78a5201c230c67d8006bfe79aabb15b8a8204e`，WP1 只读 `prelaunch` 通过；正式仅放行 Lua 六键与排他新增一个测试源，待独立后验。

### 集成验证 143 · WP1 写回签收，定向无头准入

- WP1 正式入口一次退出 0；`closeout-writeback/formal-WP1/receipt.sha256` `9402e03aa4d868f879746edadea9260cabdd2b67f3157e3f42ab9a89dd57af6e` 主审复核 9 件，独立读回 16,530 键、16,527 实物、3 缺席，最终同冻结索引。Lua 精确六行、原 inode 保留，测试源排他新建 0644、独立 inode；16,525 非目标、Content/JSON、77 金样、124 保护项、16 协议、G8 片段和七仓 HEAD/index/零暂存通过。完整正式写回队列已收，产品回归另账。
- `prune-final-headless/SEAL-root.sha256` `b6efd94685a646f3f81bef97c49df66173f8bf0d09efe82e8a129700d8943767`，主审核封存与三个实际程序。`ses_d3d4ee1d3ffeYpNKrxQTf0O1hD` 静态装配分析与主审源码一致：两份 wire 不进模拟，WP1 两例为 141013/90058/30120、AI 关闭；doctest 查询分支不执行用例。仅准 `ses_d3d0cc888ffe2y4WIzCRJiBx2q` 精确列名核对后跑两份 wire 与 WP1 两例，禁整套 Sim。图形 E01–E05／Session 正式运行仍未获批；Net/Selection 还要锁精确集合。
- `prune-final-graph-plan` 6 件封存 `4864a0038accf532a7705fc0ae4df7ca62f0804e8ef4d580d78e84cb5452c212` 主审复读；只准另根核主机工具／SDK／离线依赖上界，不物化或启动配置。转换器 admission 确认旧白名单路径不存在；因无 `/usr/bin/realpath` 未执行任何对照，另根只准用现有 Python 解析后做合成对照。两条均保留原件，尚未恢复构建。

### 集成验证 144 · 转换器隔离对照停线

- `prune-final-converter-control/evidence/`：Python 正控退出 0；未准入的 `/usr/bin/true` 由 `sandbox-exec` 报 `execvp()` / `Operation not permitted`，退出 71。复读 `run-control.zsh:42–44`：门槛要求 126，且诊断匹配条件没有包含原件中的单引号。原件支持本次目标被拒绝启动，但未达到预设验收条件；不事后改判为隔离通过。限写／网络控未执行；没有启动 CMake、转换器或导出，也没有改写历史现场。

### 集成验证 145 · 图形静态账完成，无头预检停线

- 图形 `prune-final-graph-tool-lock/evidence.sha256` 15 件主审复核通过（`361d3c5f3b15f0e88d0d714b7ad8cc70d1d5dbac96455e2cc38b6d4409f0675b`）。静态账记录 D46 680 节点对锁、CMake Modules 1,610／Templates 58、clang resource 317、SDK 文件 13,685；均是准入上界，不是实际消费闭包。KCP 首次 `_1kfetch` 仍启动 `fetch.ps1`，现有 sentinel 不能证明该路径只读离线；两个生成头外的引擎写域也无执行证据。没有复制引擎或运行 CMake；图形测试及最终 Game／Battle／CLI 无新可签收成绩。
- 无头 `prune-final-headless-run/STOP.sha256` 8 件主审复核通过（`c99127ba40d538f928adfaa554aadb658242121b13353d1a761f322542eb1c82`）。预检退出 1，`run.py:197` 拒绝 Skill wire 第 283 行完整用例名的字面逗号；`run.py:386` 也尚未编码字面逗号。不是用例失败：未启动任何测试程序，0 次列名、0 次实跑，运行依赖及资源前后账未完成，G8 未触发。
- 已静态核对封存 doctest `doctest.cpp:3439–3478`：参数串以未转义逗号分隔，`\,` 可保留字面逗号，`\\` 可保留字面反斜杠。若另行获批，只在新根修正精确筛选编码，继续拒绝 `*`、`?`，在启动前核对编码往返及四组全名；原停止现场不改不重跑。

### 集成验证 146 · 筛选转义已核，启动前发现空套件 XML 差异

- `prune-final-headless-run2/STOP.sha256` `bca40adebabe153466b9ace12aab2d5bd2a7652f8658241aea42ca905b996b27` 主审复核 9 件。驱动差分只改隔离根、筛选转义和往返检查；四组全名逆解析 17／10／1／1。封存 `doctest.cpp:2426–2430,2285–2288` 输出列名时省略空字符串属性，而 `run.py:358` 强取 `testsuite`，两份无套件 wire 会在校验时报错。按授权停在静审；没有启动测试程序，累计列名 0、实跑 0，无用例成败结论。WP1 仍须显式匹配非空套件名。

### 集成验证 147 · 空套件驱动修正后隔离应用失败

- `prune-final-headless-run3/STOP.sha256` `52262be9968009a416211cfb0ecea11b5e648b53e06d57582d99e6fcac7f38b7` 主审复核 345 件。启动前校正有封存源码依据：`doctest.cpp:2285–2288,2424–2433` 的空属性省略，以及 `2513–2529,2575–2581` 的运行 XML 结构；离线 12 个正例、164 个反例通过，四组筛选往返 17／10／1／1，13,432 项输入前后指纹一致。
- 首次 Party 列名调用 `sandbox-exec` 即在应用策略阶段退出 71，stderr 为 `sandbox_apply: Operation not permitted`；不是测试进程退出，测试二进制启动 0、列名 0、实跑 0。无 XML/PASS，无 G8；未放宽策略、未重试，三次停线现场均保留。
