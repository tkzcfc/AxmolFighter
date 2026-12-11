# 证据索引与出处

工程检查与保全已完成，领域和全局原始件均已持久化。父代理直接语义复核按已交付范围归档，与全量定位核对分开。两份部分语义审计共 346 条主记录，另列 8 个文档性质和 35 个重复子句，七份指南均有代表；未分类余文与长规格缺口仍 unresolved。不声称整文/语料完整语义，不实施规则删除，不新增消融。

| 证据 | 已支持的结论 | 边界 |
| --- | --- | --- |
| [最终执行回执](validation/static-lexer.json)与[日志](validation/static-lexer.log) | 父代理唯一一次最终 `--static --lexer` 执行退出码 0；122 项 Python 单测、结构检查、生产 PowerShell 规则检查通过。 | 这是本地工程验证，不包含游戏构建、游戏测试或指令消融。 |
| [冻结 lexer 报告](validation/frozen-lexer.report.json) | 完整实际原报告 35,604 字节，SHA-256 `ace50f715fb69ed9dd1088810367c8d96bc52582a5d51ce353c1eba0a14118c2`；26/26 用例通过、4/4 分组通过、压力用例 8/8，`errors=[]`；TASK_SPEC 与 suite 匹配原冻结值。 | 属于实际工程执行，不是新消融；不证明完整 C++ 解析、业务确定性或规则语义。 |
| [父代理源码复核](validation/parent-review.md) | 复核工程实现及新增测试，并逐项阅读领域 38 个 `expressed_complete` 的对应实现；区分了类型/转换边界与剩余判断。 | “完整表达”仅覆盖每条 `why` 指出的窄性质，不覆盖原引文整句。 |
| [保全回执](validation/preservation.json) | `failures=[]`；7 个仓库 HEAD、7 份 AGENTS 不变；786 份档案共 7,651,690 字节无差异；5 个终态元数据自本轮锚点起不变。10 份既有脏文件中，3 份同字节、7 份为逐项解释的授权检查工具修正。 | 仅覆盖回执列出的对象；不证明未列历史、旧候选目录全部内容或锚点前的不可变性。 |
| [baseline.json](baseline.json) | 父代理建立的 7 仓库、10 份既有脏文件与 786 份受保护档案基线。 | 原工作不能因本轮检查结果而被重置或归档。最终差异以保全回执解释。 |
| [verification-plan.md](verification-plan.md) | 分开工程机制、保全、语义删减和消融结论的证据预算。 | 计划不代替执行回执。 |
| [catalog.json](catalog.json) | 最终冻结清单 600,469 字节，SHA-256 `8f7ac58d5c0e5a1a276625ef3b49ec94001d9c9b34ba4fec71b1387ae03ac0f7`；822 条 = 786 档案 + 7 指南 + 29 按需文档，delivery 全为 `unobserved`，无正文。 | 生成报告排除记录仅为生成时快照，不是最终产物完整性清单；父代理 final-state 提供最终报告索引，无需重跑 catalog。 |
| [source-scope.json](source-scope.json) | 最终 36/36 元数据已由父代理核对；README 为 140,563 字节，SHA-256 `9562e0f508623fe1b1d1d03d133162aed20bb7f27aa057f30f3f51c5c07967e2`；另列 8 个递归仓库、会话暴露和 12 个可见 skill ID。 | 当前来源/代码冻结，无后续刷新预期；元数据与角色预期不证明正文发送或完整语义。 |
| [领域原始 JSON](validation/domain-audit.raw.json) | 父代理不可变输入：117,897 字节，SHA-256 `e638f2a1954b73a6231b9503855305e00239db195bcc3c73dba75f7cd7738bc1`；121 规则、35 证据项、17 配置、14 冲突/事实、12 未决段落。 | oracle 未执行构建、测试、导入、打包或配置再生成；父代理工程执行另有回执。 |
| [全局原始 JSON](validation/global-audit.raw.json) | 父代理不可变输入：108,255 字节，SHA-256 `6f68fb94a9791c5f643db3968b3061ad858d580d1de006a989359877d2ba13e8`；225 指南记录、另列 8 个文档性质、35 重复子句、10 发现、51 证据、18 检查 profile。 | `final_partial_semantic_audit`；原元组、命令、发现时间与未决范围保留，不因独立复核收束而改写 raw。 |
| [领域定位核对](validation/domain-reference-review.json) | 121/121 引文精确匹配来源区间；96/96 证据路径存在且范围有效。55,943 字节，SHA-256 `d9009000f667513bd44b9e86882d5b8d341e339302c40c06fb28bbea7e6cdd60`。 | 这是定位校验，不是语义证明。 |
| [全局定位与身份核对](validation/global-reference-review.json) | 233/233 精确引文（225 指南 + 单列 8 项）匹配当前来源；238/238 证据位置有效；配置档案头/大小/hash 匹配原始观察，failures=[]。 | 仅定位及二进制身份，不证明语义或 fresh pack/build。原 `-RepoRoot .` 由真实参数声明确认有效，无需纠正。 |
| [父代理全局最终源码复核](validation/parent-global-review.md) | 已收口：认证/账户、升级 SQL/公式/defaults、disconnect/Town、gateway/codec、Battle/FIFO/codes/hotbar、Editor launcher 等当前源码群；确认中文 progress 错误、额外 hotbar coverage 和 duration 差异。 | 只证明孤立性质的已读边界；未重跑源码 guidance 命令，不证明全部生命周期、部署、生成消费者、互操作或未来符合。规则与产品均未改。 |
| [领域报告](audit-domain.md)与[rules-domain.json](rules-domain.json) | 原始字段、ID、引文、证据、默认余文规则均保留；新增 `_assembly` 只补出处、窄性质与父代理证据。 | 55 judgment、23 mechanizable、5 unresolved、38 expressed_complete 不是文档完成率，也不产生删除依据。 |
| [全局报告](audit-global.md)与[rules-global.json](rules-global.json) | 原九元组无损保留；88 expressed_complete、55 mechanizable、57 judgment、25 unresolved，另列 8 个文档性质；定位和直接源码证据分开归档。 | 原分类不冒充全量执行或无边界手工证明；complete 仅在精确原子及其 applicability/证据边界内，默认余文 unresolved。 |
| [主审计报告](audit.md)与[具体删改清单](change-list.md) | 说明七份指南、346+8 计数口径、已实施工具改动与领域 14 / 全局 10 项有交叉的提案；[机器提案](change-proposals.json)保留原始对象。 | 不把提案数当独立收益；无指南/规格删除实施，不从工程通过推出删除。 |
| [原规则→检查→命令映射](rule-check-command-map.md)与[JSON](rule-check-command-map.json) | 121 条规则逐项连接原文区间、`normalized_property`、检查配置、命令、证据与风险；`normalized_property` 逐字取自原 `why`。 | 指令性命令列表不等于逐条执行回执；最终实际执行以父代理回执中的命令为准。 |
| [全局映射](global-rule-check-command-map.md)与[JSON](global-rule-check-command-map.json) | 225 条指南记录、8 个另列性质映射原子/证据/check/命令，保留 35 个重复对应；`-RepoRoot` 有效，不设纠正 overlay。 | 只另列执行说明；原命令未逐条另跑，入口复用与未运行 Rust/构建/生成等命令分开。 |
| [工程映射](engineering-map.md)与[JSON](engineering-map.json) | 5 项实际工程检查：注册宏、Systems 形状、fail-closed 范围、完整冻结报告、catalog 边界；列真实正反例和统一验证结果。 | 既有复用与本轮加固分开，基础设施保护不改写产品规则，不替代领域指导命令或语义证明。 |
| [报告组装自检](assembly-check.json) | 通过：领域/全局原 JSON 无损保留，121+225 主记录与另列 8 项、35 重复子句映射一致；36 当前元数据匹配最终 catalog；5 工程行的 35 测试方法引用、17 实现函数引用存在；无过时工程等待措辞。 | 仅报告/映射完整性核对，不执行产品或单元测试、不重跑 catalog、不读取或重哈希档案；原 plan 引用先统一为仓库相对路径。 |
| [主代理最终交付核对](validation/final-report-review.json) | 独立核对原始件无损、121+225 映射及另列 8 项、35 个测试方法引用、17 个实现引用、36 来源元数据；134 个已有报告链接有效，检查代码身份与 7 HEAD 保持。 | 复用已通过工程执行和保全证据；只修正四处过时状态说明并补记 README 部分工具读取，不新增语义完成或执行结论。 |
| [最终产物索引](final-state.json) | 记录最终报告文件的路径、字节数和 SHA-256，并连接代码身份、验证与保全回执。 | 排除索引自身以避免自引用；它不是可信外部时间戳，也不替代原始证据。 |
| [独立检查器复核](validation/checker-review.raw.json) | 发现 preflight 大小写排除缺陷并认可其余声明边界；2,576 字节，SHA-256 `a140cbbf6131d4ce3876bafe2c9d364349406ac8c5b8ad84f759f8f80061b148`。 | 原始 `concrete_gap_found` 状态保留；修复结论须结合父代理复核和最终执行。 |
| [机制边界](mechanism-coverage.md) | 大小写排除已改为目录和文件 glob 的 casefold；4 项局部边界测试通过，父代理已读修正；最终统一检查亦通过。 | 英文日志、完整依赖边界、快照完整性、职责和纯度仍不能由 lint 全面证明。 |
| [外部历史保全元数据](protected-external-history.json) | 明列 21 个已知目录和 5 个精确哈希文件；父代理回执确认这 5 个文件自本轮锚点起无变化。 | 目录存在不是不可变证明；v1 终态路径和其他未列内容仍未核实。 |
| [实验状态](experiment-status.md) | 历史 v2 为 unresolved、chosen=A，保留用户跳过记录；无新消融。 | 工程 lexer 分数不能外推成指令语料收益或逐文档因果结论。 |

冻结身份为 TASK_SPEC SHA-256 `1f4f46fff6d8b1ce2fa3976f3bb6ceec82beadaeb9b6c818915ce15245410bae`、suite SHA-256 `aed94b9b9c6edd5b262eed5727c790939e3a9a628e1ce5e8f3b977b9e4e5e74d`。最终 lexer 报告匹配这两个原值；没有改评分或 fixture。

初始 developer 的 `available_skills` 可见 12 个 ID：`browser`、`clonedeps`、`codemap`、`deepwork`、`fgui`、`oh-my-opencode-slim`、`opencode`、`reflect`、`report`、`simplify`、`verification-planning`、`worktrees`。这是运行时目录元数据可见性，不是 12 份正文发送记录，也不是完整全局物理库存。

| 已工具载入的 skill | 工具与已知 locator | 正文字节证据 |
| --- | --- | --- |
| `verification-planning` | `functions.skill` 报告基目录 `/Users/fangcheng/.cache/opencode/npm/oh-my-opencode-slim@latest/1791945537407/node_modules/oh-my-opencode-slim/src/skills/verification-planning`；相对源 `SKILL.md`。 | 正文 delivery 为 `tool_read`；原文件 bytes、byte size、SHA-256 未采集，均记为 `unobserved`。本 lane 不访问该保护 home 路径。 |
| `opencode`（显示名 OpenCode） | `functions.skill` 报告 `skill://opencode`，属于环境资源，不是物理文件路径。 | 正文 delivery 为 `tool_read`；原资源 bytes、byte size、SHA-256 未采集，均记为 `unobserved`。 |

其余 10 个 skill 的正文 delivery 为 `unobserved`。全局技能库存、动态注入和 connector/plugin 来源仍 unresolved；详细逐项元数据在 source-scope 中。

本 lane 只读取父代理既有回执并组装报告，未重跑检查或重哈希历史档案。`validation/`、`final-state.json` 及父代理最终哈希清单均由父代理维护；本 lane 不写入这些位置。

本轮实际 Client 的 `TestsHeadless/RuleLexer.ps1` 与 `TestsHeadless/check_rules.ps1` 尚未发布为对应提交，根 gitlink 未更新，远端 CI 未运行。这些一次性限制留在报告，README 只保留稳定的 Client 提交/gitlink 发布规则。最终文档身份已与 catalog/source-scope 对齐，当前来源冻结；既有执行证据仍有效。

保全回执的 `method_correction` 如实记录校验器修正：初版把根相对 Client 路径重复加前缀，造成两项假缺失；父代理修正路径后实际重新哈希两份 PS，均与基线相同。其他已成功的档案等比较复用，最终 `failures=[]`。这是校验路径错误及其纠正，不是产品丢失或产品修改；本 lane 未重复归档哈希。正式 26-case 原报告的 task/suite 身份也经父代理复查，与冻结基线一致。
