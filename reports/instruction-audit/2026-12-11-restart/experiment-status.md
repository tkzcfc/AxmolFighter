# 实验状态

历史消融结论仍为 unresolved；本轮未启动新消融。本文件是状态说明，不是预登记，不新增消融评分、盲评结论或语义审计完成声明。

已观察的历史 v2 终态为 `instruction-audit-experiment-v2/decisions/result.json`，字段 `status=unresolved`、`chosen=A`；其 lock 与 collection marker 一并保留。`instruction-audit-decisions/r08-r09-skip.json` 是用户跳过记录；`instruction-audit-forensics/r07-forensics-20261210.json` 是相关取证，不是终态决定。v1 终态路径仍未观察。精确文件路径与锚点哈希见 [protected-external-history.json](protected-external-history.json)。父代理[保全回执](validation/preservation.json)确认这 5 个元数据文件自本轮观察锚点起无变化；未证明其他旧目录或锚点前的不可变性。

本轮工程验证已经完成：[统一检查](validation/static-lexer.json)退出码 0，122 项单测、结构检查和生产 PowerShell 检查通过；[冻结 lexer](validation/frozen-lexer.report.json)26/26、压力用例 8/8，冻结任务/fixture 身份匹配。这些结果说明检查机制在声明范围内工作，不能替代代表性任务上的指令价值消融，也不能把历史 `chosen=A` 解释为新语料收益结论。

[领域报告](audit-domain.md)与[全局报告](audit-global.md)共保留 346 条主记录，另列 8 个文档原子性质；七份指南均有代表，默认余文 unresolved，完整语义仍 partial。[父代理复核](validation/parent-review.md)区分源码证据与执行。本轮具体提案不依赖新的消融结论，未启动新实验；条件性新实验的用户授权和先决条件保留。未提出整文/整套指令删除，未决规则全部保留。

只有工程证据不能回答某个具体删减问题时，才考虑未来实验。下列是用户要求的先决条件，不是本轮已执行或注册的方案：

- 使用独立且有代表性的任务族，包含类型、确定性、配置和协议，不能仅测 lint。
- 预先冻结样本数、模型、工具、基线、预算、重试和停止条件，使用新隔离会话。
- 独立盲评在揭示标签和比较结果前锁定。
- 先完成有界的传输、用量和证据 pilot；区分 `actual_sent`、`tool_read`、`path_reference`、`unobserved`，不能以路径/哈希冒充正文暴露。
- 基础设施和重试必须有界；运行中不恢复、删除或归档候选目录。
- 样本不足保持 unresolved；分组文本实验不能推断逐文档因果。

本 lane 未对历史实验计算、重跑、评分、恢复、删除或归档，也未修改候选工作目录。工程完成、历史保全、部分语义审计与 unresolved 消融分别报告。
