# 指令审计主报告

本轮检查工程已完成并通过统一验证；七份 AGENTS 都已纳入有边界的部分语义审计，定位与已交付的直接源码复核分别留证。领域 121 条与全局 225 条共 346 条主记录，另列 8 个文档原子性质、35 个重复子句；精确引文、证据、检查与默认未决余文均已持久化。没有修改或删除 AGENTS，没有删除未决规则，没有启动新消融，也不宣称全部指令可被代码替代。

| 结论 | 证据 | 实际支持范围 |
| --- | --- | --- |
| 最终统一检查通过 | [执行回执](validation/static-lexer.json)、[日志](validation/static-lexer.log) | 唯一最终 `--static --lexer` 退出码 0；122 项单测通过，用时 12.771 秒；结构和生产 PowerShell 规则检查通过。 |
| 冻结 lexer 门禁通过 | [完整原报告](validation/frozen-lexer.report.json) | 26/26 用例、4/4 acceptance 分组、压力 8/8，`errors=[]`。完整报告 35,604 字节，SHA-256 `ace50f715fb69ed9dd1088810367c8d96bc52582a5d51ce353c1eba0a14118c2`；这是工程证据，不是新消融。 |
| 冻结任务与 fixture 未改 | 同上及[父代理复核](validation/parent-review.md) | TASK_SPEC 与 suite 匹配原身份，26 fixture 和评分未改；检查汇总、诊断与辅助脚本身份不能靠伪造通过。 |
| 已交付保全无失败 | [preservation.json](validation/preservation.json) | 7 HEAD、7 AGENTS 不变；786 档案及 5 个旧终态元数据符合列明保留边界；10 既有脏文件中 3 份同字节、7 份有授权差异解释。 |
| 七份指南部分语义审计已成文 | [领域报告](audit-domain.md)/[JSON](rules-domain.json)与[全局报告](audit-global.md)/[JSON](rules-global.json) | 领域 121：55 judgment、23 mechanizable、5 unresolved、38 expressed_complete；全局 225：57 judgment、55 mechanizable、25 unresolved、88 expressed_complete。另列 8 个文档性质；余文 unresolved。 |
| 引用位置核对通过 | [领域](validation/domain-reference-review.json)与[全局回执](validation/global-reference-review.json) | 领域 121/121 引文、96/96 证据位置；全局 233/233 引文（225+8 单列）、238/238 位置有效，档案身份匹配。定位/二进制身份不等于语义证明。 |
| 没有指令删减实施 | [具体删改清单](change-list.md) | 文档事实修订仅为提案，架构冲突和判断规则保留；不以 lint 通过授权整句/整文删除。 |

当前清单为 822 条：786 历史档案、7 份指南、29 份按需文档；当前 36 条来源的路径、字节数和哈希见 [source-scope.json](source-scope.json)。递归发现 8 个 Git 仓库，不与 7 仓库 worktree 保全基线混用口径。catalog 全部 delivery 默认 `unobserved`，不含正文；目录、哈希、元数据读取均不冒充模型正文暴露。生成报告排除元数据只是 catalog 生成时快照，不是最终报告哈希清单。

| 已代表指南 | 主记录 | 数据来源 |
| --- | ---: | --- |
| Root `AGENTS.md` | 63 | 全局：61 rules + 2 unresolved。 |
| Client `AGENTS.md` | 5 | 领域。 |
| mugen `AGENTS.md` | 69 | 领域。 |
| Config `AGENTS.md` | 34 | 领域。 |
| Tools `AGENTS.md` | 9 | 领域。 |
| Server `AGENTS.md` | 154 | 全局：132 rules + 22 unresolved。 |
| Editor `AGENTS.md` | 8 | 全局：7 rules + 1 unresolved。 |

七份指南为 342 条记录，加领域 DESIGN 的 4 项即 346 条主记录；全局另有 8 个规范文档性质，独立列示。未决记录有些覆盖整段，重复子句也非独立任务，不能将这些计数解释为规范总数、语义完成率或删减收益。

| 计数口径 | expressed_complete | mechanizable | judgment | unresolved | 合计 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 领域 + 全局主记录 | 126 | 78 | 112 | 30 | 346 |
| 另列文档原子性质 | 3 | 1 | 4 | 0 | 8 |

如合并列示则为 354 条记录；这里统计的是原子性质/余文范围，不是语义完成百分比。

初始 developer 可见的 12 个 skill ID 已逐项记录；只有 `verification-planning` 和 `opencode` 有 `functions.skill` 正文 `tool_read` 证据。前者有工具报告的基目录/相对 `SKILL.md` locator，后者为 `skill://opencode` 环境资源；原 bytes/hash 未采集。目录可见不等于正文发送，也不能宣称完整全局技能库存。本 lane 未访问保护 home。其他动态注入、connector/plugin 范围仍 unresolved。

本轮实际工程修改集中于元数据 catalog、检查范围预检、冻结 lexer 报告门禁、注册宏邻接检查、对应正反例、检查 CI 和 README 检查说明。[工程专用映射](engineering-map.md)区分实际新增/加固、Systems 等既有结构检查复用及基础设施保护，并列出原约束、真实正反例文件和已执行结果。独立复核发现的大小写排除差异已改成目录与文件 glob 的 casefold，4 项局部边界测试及最终统一验证通过。既有 PowerShell lexer 与规则检查器、原 legacy 审计测试保持原字节；本轮没有游戏逻辑、配置、协议、golden 变更或游戏构建/测试。

`expressed_complete` 只覆盖窄原子性质。领域映射逐字列 `why`，全局映射逐字列 `applicability_and_limits` 并结合精确引文与证据，不会给整句“全绿”：组件 copyable/reflected 分开，帧数 positivity 不等于硬编码 6/9，slot uniqueness 不等于完整 1..12，类型/整数/键唯一分别有边界。领域 38 项已有直接复核；[全局最终复核](validation/parent-global-review.md)也已收口，源码群与限制详见全局报告。定位/二进制身份、源码表达和实际执行分别留证，不替剩余语义背书。

优先需要审阅的文档事实提案包括：当前版本 29/23/3、运行时 39 shared + 12 derived、源表 17 项、通用 Import 42/56 留 14 项在外、JudgeTable 拒绝 `-1`、`res_sound` 的刻意无斜杠例外、SummonLink 已填充和陈旧矩阵接线说明。每项的原引文、证据及保留界限见具体删改清单和规则 JSON。这些提案未落到指南或产品代码。

全局另列 10 项发现：单 game/town 是部署限制而非完整运行时强制，while 禁令应与有限 parser/catch-up 区分，Game slot 校验还含 code7，Editor `.box`/converter 有字段和有效域边界，英文错误存在读取时反例，数据库端点描述与配置不同，Windows launcher 是 configure 生成项，以及当前常量/档案描述冲突。只提出措辞和范围校准，保留原始观察时间边界与历史结论；不据此改产品或删除合同。

需要保留判断的重点包括 BuffOps 跨域写入/依赖与原架构约束冲突、hotbar 完整集合还是有界子集的意图、全部状态进入快照/hash、查询纯度和唯一规则职责。不能用实现违反约束作为删除约束的理由，也不能用有限场景/hash 成功证明所有行为影响均已序列化。英文日志、注释、条件编译、字面 include、结构头和宏检查均有[明确机制边界](mechanism-coverage.md)。

历史 v2 实验仍为 unresolved、chosen=A；用户跳过记录及原始终态元数据保留。最终 lexer 分数属于固定工程门禁，不提供指令语料收益或逐文档因果。本轮具体提案不依赖新的消融结论，未启动新实验；条件性新实验的用户授权及[先决条件](experiment-status.md)保留，不是本轮预登记。

完整交付索引见[证据索引](evidence-index.md)；[领域映射](rule-check-command-map.md)覆盖 121 项，[全局映射](global-rule-check-command-map.md)覆盖 225 条并另列 8 个性质，均有保留原值与限制的机器版；实际已执行工程结果另由[工程映射](engineering-map.md)承接。原始全局 `-RepoRoot` 经实际 param 确认有效，未凭猜测改命令；指导命令不冒充逐项执行结果。当前来源/代码和最终 catalog 已冻结，36/36 当前元数据由父代理核对一致。生成报告排除记录只是生成时快照，父代理另提供 final-state 产物索引；不重跑 catalog 形成报告自引用。

本轮实际限制是 Client 的 `TestsHeadless/RuleLexer.ps1` 与 `TestsHeadless/check_rules.ps1` 尚未发布为对应 Client 提交，根仓库 gitlink 未更新，远端 CI 未运行。因此本报告证明本地结果，不声称远端干净检出已经可运行。README 仅保留稳定规则：CI 按根仓库记录的 Client gitlink 检出；使用本地新增或修改的 Client 检查脚本前，须先发布对应 Client 提交并更新根 gitlink。最终 README 为 140,563 字节，SHA-256 `9562e0f508623fe1b1d1d03d133162aed20bb7f27aa057f30f3f51c5c07967e2`，已与最终 catalog 对齐；检查代码未改，既有执行证据仍有效。

保全核对曾因校验器重复 Client 路径前缀产生两项假缺失；父代理修正后实际重新哈希两份 PS，确认同字节，并在回执 `method_correction` 记录原因。其他成功比较复用，最终 `failures=[]`；不把该中间误报解释为产品丢失，也不因此隐藏核对方法修正。没有重复执行归档哈希或已有效的测试。
