# 全局、Server 与 Editor 指令审计

原始状态为 `final_partial_semantic_audit`。本报告保留 Root、Server、Editor 的 225 条指南记录：200 条 rules、25 条 unresolved；另列 8 个规范文档原子性质、35 个重复子句及 10 项发现。与领域报告结合，七份 AGENTS 均有代表记录；全部未引述/未分类余文继续 unresolved，没有完整语义完成或删除主张。父代理最终有界语义复核已记录于 [parent-global-review.md](validation/parent-global-review.md)；不将该复核或定位/身份核对外推成整段或全文证明。

不可变输入为 [global-audit.raw.json](validation/global-audit.raw.json)，108,255 字节，SHA-256 `6f68fb94a9791c5f643db3968b3061ad858d580d1de006a989359877d2ba13e8`，以及同目录原始 Markdown。[rules-global.json](rules-global.json)保留所有原字段、九元组、ID、精确引文、证据、命令和未决范围，仅 `_assembly` 补出处与执行说明；不设原始命令纠正 overlay，原始件不改。[全局映射](global-rule-check-command-map.md)和[机器版](global-rule-check-command-map.json)逐行连接原子、检查和命令。

[全局定位回执](validation/global-reference-review.json)为 failures=[]：233/233 精确引文（225 指南记录 + 另列 8 个文档性质）匹配当前来源，238/238 证据路径/范围有效。配置档案的 magic、version、schema hash、大小及 SHA-256 也与原观察一致。这只证明定位和二进制身份，不证明语义、完整反射、fresh pack/verify 或新构建测试成功。原始件中的读取时间与 `post_fixer_status` 仍原样保留。

| 父代理已直接复核的源码范围 | 可支持的有界判断 | 不外推的性质 |
| --- | --- | --- |
| 内部 auth 与账户 | Rust/C++ token 覆盖/拒绝、常量时间比较/关闭分支；Argon2id、随机盐、hash 验证、共用错误、迁移与启动调用表达。 | 全部部署 token 一致、迁移/完整数据库登录已执行或安全性总证明。 |
| 升级 SQL、formula、defaults | transition admission、共用 owned-row lock、expected-level/cap、有符号公式、恰增一、schema、谱系默认与其他职业存量级别合并、response 与加载路径。 | ignored 数据库集成已运行、所有重绑定竞态原子性或完整经济/伤害隔离。 |
| Battle/FIFO 与 create/rejoin/cancel | 源 guards、有限响应码、WaitingReady 取消/路由删除、hotbar 权威展开、FIFO/drop-oldest/failed-head、service 回调、退出码、C++20/shared-build 设置与常量表达。 | durable ACK、跨进程恢复、全部房间编排或实际双目标构建成功。 |
| 帧与 protobuf tags | 所读格式字段及源协议编号/标签对应。 | 跨语言字节等价已测试、生成端/客户端消费者全部符合。 |
| claim-before-await 与 disconnect/Town | Game 暂态清理与战斗记录保留、验证/认领早于首个 await、去重调度；Town 重连身份、Game-only entry、entry/re-entry 权限、选择性移除、邻居 leave 和空场景回收。 | 所有 party、lifetime、邻居图、恢复移交和成功送达语义。 |
| listener 与 watchdog | 所读退出/监听错误传播、停止与重试条件。 | 所有 OS 失败注入、远端运行或完整生产重启证明。 |
| Editor launcher | Windows CMake 生成启动器及模板路径。 | 所有新功能注册采用、完整 `.box` 互操作或 Editor/Client 构建执行。 |

上述最终复核已经收口，范围和未验证项由父代理记录明确保留。没有为这次复核运行新构建、测试、生成器或实验；不能用定位回执为未决语义背书。工程最终执行仍是唯一已通过的统一 static/lexer 运行。

| 来源 | rules | unresolved | 合计 | 分类构成 |
| --- | ---: | ---: | ---: | --- |
| `AGENTS.md` | 61 | 2 | 63 | 23 mechanizable、38 judgment、2 unresolved。 |
| `AxmolFighter-Server/AGENTS.md` | 132 | 22 | 154 | 87 expressed_complete、28 mechanizable、17 judgment、22 unresolved。 |
| `AxmolFighter-Editor/AGENTS.md` | 7 | 1 | 8 | 1 expressed_complete、4 mechanizable、2 judgment、1 unresolved。 |
| 合计 | 200 | 25 | 225 | 88 expressed_complete、55 mechanizable、57 judgment、25 unresolved。 |

coverage 为 88 complete、74 partial、63 none。25 条 unresolved 有些代表整个混合段落，不能把行数/条数当作独立规范总量或完成比例。另列 8 个文档性质为 3 expressed_complete、1 mechanizable、4 judgment，不并入这 225 条。35 个重复子句只建立对应关系，不视为 35 项独立收益证据，也不自动获得删除许可。

原九字段依次为 stable_id、source_lines、exact_source_quote、category、actual_coverage、evidence_ids、check_ids、applicability_and_limits、proposed_retained_wording。映射中 `normalized_property` 逐字取自 applicability_and_limits，须与精确引文和证据一起解读。complete 只覆盖该孤立性质及边界，不给原文整句“全绿”。源码表达不代表新测试成功；本 oracle 未运行构建、测试、生成器或消融。

| 发现 ID | 具体观察与冲突 | 仅供审阅的保留/修订建议 |
| --- | --- | --- |
| PL-F-001 | 读取时源码为 snapshot29/replay23/setup3，Server/README 现在时描述仍混有 28/21/setup2。 | 校准当前常量引用，历史与行为/审阅限制保留，不能把旧验证结果改称当前结果。 |
| PL-F-002 | 读取时档案 schemaHash 为 `7073513250190217224`、22,133,946 字节；registry 为 39 shared + 12 derived，与引用的旧 hash/38 shared 冲突。 | 将旧值明确标为历史。没有 fresh pack/verify 或新编译 schemaHash，不用只读二进制观察替代生成验证。 |
| PL-F-003 | 固定 one-game/one-town 是部署约束；registry 可登记不同实例，queue 测试也使用多个 game 实例。 | 保留部署限制，不宣称运行时完整强制单实例，不因实现允许多实例而删约束。 |
| PL-F-004 | “no while/sleep loops” 字面范围与有限 parser/catch-up 循环冲突；README 的禁止自建主循环更窄。 | 先明确调度意图，不新增 blanket while 正则。 |
| PL-F-005 | Game live handler 还返回 incomplete-coverage code7，超出指南的 only/3–6。 | 说明全部 Game 形状检查，同时保留 Battle 的语义权威；不擅自更改处理行为。 |
| PL-F-006 | Editor `.box` 与 converter 通过不同模型转换；converter 忽略部分 events/version，并要求 duration>0，而 Editor 允许 0。 | 保留同步合同，明确草稿/仅编辑器字段、导出有效域和验证方式；这不是端到端 bug 定论。 |
| PL-F-007 | 现检查器不能全面表达英文输出、查询纯度、唯一职责、全部 snapshot/hash 或 Editor 注册采用。 | 保留语义规则，把 lexical 覆盖限定到实际模式和路径。 |
| PL-F-008 | 读取时两处数据库错误响应含中文内部错误文字；Server 规则扫描只做注释检查。 | 英文错误要求保留；实现修改在本次报告范围外，不因 lint 通过宣称符合。 |
| PL-F-009 | 指南数据库端点与读取时 `game.toml` 端点不同。 | 引用配置权威或明确示例地址；未尝试连接，也不声称当前地址就是期望部署默认。 |
| PL-F-010 | Windows CMake 会生成 `run.bat`，configure 前缺文件属于预期。 | 保留 launcher 指引并注明生成上下文，避免把未生成误报缺实现。 |

这些是原 oracle 观察与建议。原件中 `post_fixer_status` 等取证时间边界完整保留，不回写 raw 来掩盖冲突，也不宣称已经修改这些产品/指南问题。PL-F-002 的档案身份有定位回执佐证；父代理最终复核另外确认 progress 中文错误、额外 hotbar coverage 拒绝和 Editor/converter duration 差异。英文输出、完整 slot 集合和共享格式义务因此继续保留，不因有界 checker 而删除；无 fresh pack/verify 或新编译 schemaHash，全部 AGENTS 和产品代码保持原状。全局提案机器副本附于 [change-proposals.json](change-proposals.json)。

Root 未决项包括外部引擎/CLI/setup 和 ensureXxx 的普遍非空保证。Server 未决项包括完整 crash/reconstruction、MSRV、cache 与重绑定原子性、ACK/重启耐久、AOI 送达、技能生成/客户端消费者，以及 party、dungeon、attempt-ID、duel、异步恢复全部编排。Server 70–74 行的混合仿真、输入、cast、Ghost、历史、阶段和验收段落都保留 unresolved；校准一个常量不会完成整段。Editor Xvfb 执行和完整 `.box` 一致性也没有由有限源码观察证明。

规范文档另有显式未审范围：根 README 只覆盖精确引述性质和对应重复子句，其余资源/表现/同步/历史等余文 unresolved；Server README 与 gateway README 仅列出的重复子句获局部审阅；`Reference/重构总计划.md` 的阶段、决策、门槛、视觉和历史余文保留。Editor README 仅标题，不新增规范。阅读整份文本或核对位置都不等于语义完成。

命令共有 18 个 profile。原 `rules` 命令的 `-RepoRoot` 经源码 param 声明确认有效，无需纠正；只另列工作目录与实际执行说明。父代理最终执行的是统一 static/lexer 检查，其中 rules、structure 入口被实际复用；原 guidance 字符串没有逐条另行运行。Rust、数据库 ignored 集成、客户端/战斗服构建、Editor/Xvfb、格式化和生成命令均不从这个回执推断通过。

[工程专用映射](engineering-map.md)给出新增/加固与既有复用检查、真实正反例、统一命令和结果。[最终回执](validation/static-lexer.json)退出码 0，122 单测、结构/PowerShell 检查及固定 lexer 26/26、stress 8/8 通过；[保全](validation/preservation.json)failures=[]。这些工程证据、全局部分语义审计和历史 unresolved 消融分别报告，不相互替代。
