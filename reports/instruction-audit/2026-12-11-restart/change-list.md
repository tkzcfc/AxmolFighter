# 具体删改清单

本轮已实施的是检查工具与说明的有界改进；AGENTS、产品规则、配置、协议和 golden 没有新增修改。下列文档修订仅为提案，没有删除实施。领域与全局原始件已持久化，父代理定位及直接源码复核的范围另列证据；精确引文保留于 [rules-domain.json](rules-domain.json)/[rules-global.json](rules-global.json)，提案见 [change-proposals.json](change-proposals.json)。七份指南均有代表，默认余文仍 unresolved，不能宣布全语料精简完成。

| 已实施工程项 | 文件 | 具体结果与证据 |
| --- | --- | --- |
| 元数据 catalog | `scripts/instruction_audit.py`、`scripts/tests/test_instruction_catalog.py` | 有界发现、默认 delivery unobserved、历史/生成产物区分；只在 catalog 增加 JSON 与 `.runtime` 剪枝，旧 inventory/实验判定语义保留。 |
| 必需范围与报告门禁 | `scripts/check_repository.py`、`scripts/tests/test_check_repository.py` | 缺失/空/仅排除文件的范围拒绝通过；完整 fixture、实际诊断、身份、压力和汇总校验；目录与文件 glob casefold 修正。 |
| 检查器 bundle 身份 | `scripts/benchmarks/rule_lexer_benchmark.py` | 增加辅助脚本身份元数据；原 TASK_SPEC、suite、fixture、评分保持不变。 |
| 函数宏邻接 | `scripts/check_structure.py`、`scripts/tests/test_check_structure.py` | 加固宏名与左括号间空白/注释的识别；既有单物理行签名限制保留。边界例含可合法 C++ 行拼接却被拒绝的情况，不把所有拒绝都称为无效对象宏。 |
| CI 检查范围 | `.github/workflows/checks.yml` | 仅 HTTPS 初始化实际需要的 Client/Server，保留 static/lexer jobs，不递归拉取无关 submodule。 |
| 检查说明 | `README.md` | 在原检查段说明 fail-closed 门禁；只保留 CI 按根 gitlink 检出、使用本地 Client 检查脚本前须发布 Client 提交并更新根 gitlink 的稳定规则，一次性未提交/未跑 CI 状态移至报告。没有扩展语义保证。 |
| 耐久审计报告 | 本 restart 目录内本 lane 的新增报告 | 原子规则、范围、来源、证据、窄性质、命令、未决余文与历史保全边界明确留存。 |

上述源码已由父代理阅读；[统一执行](validation/static-lexer.json)退出码 0，122 单测、结构和 PowerShell 检查通过，[冻结 lexer](validation/frozen-lexer.report.json)26/26、压力 8/8，errors=[]。完整变更身份和 10 份既有脏文件的逐项解释见[保全回执](validation/preservation.json)。本表不把每个建议命令都伪装为实际运行过。

本轮实际 Client 两份 PowerShell 文件 `TestsHeadless/RuleLexer.ps1`、`TestsHeadless/check_rules.ps1` 未发布为对应提交，根 gitlink 未更新，远端 CI 未运行。README 最后说明句调整未改检查代码，已有统一执行证据仍有效；其最终字节身份已纳入 catalog/source-scope，来源与代码均冻结。[工程映射](engineering-map.md)列出实际检查变化、复用、风险和正反例，不把基础设施门禁视为新增产品规范。

| 未实施文档修订提案 | 精确来源位置（oracle 键） | 具体建议 | 保留界限 |
| --- | --- | --- | --- |
| L4-F01 当前版本 | C:11；G:19；T:30；D:1126 | 将现在时旧版本指向当前常量 29/23/3，优先链接源码。 | 历史值、原验收结论保留为有日期历史。 |
| L4-F02 运行时表数 | M:16–17；T:28；R:100；D:1227 | 当前描述校准为 39 shared + 12 derived，或直接引用 registry。 | 不删除过去测量。 |
| L4-F03 源表数 | K:18 | 由 15 校准为当前 17，补齐当前 registry 对应行。 | 其余矩阵不因此认证完成。 |
| L4-F04 Import 范围 | G:3；T:21；R:77 | 依据 42 registered kinds / 56 files 描述该 importer 范围，14 在其外。 | 不称 14 个都手写/独立维护；不否认其他生成器。 |
| L4-F05 JudgeTable | M:108；G:40 | mugen 现在时断言应与转换边界一致，明确拒绝 `-1`。 | 不与其他 operation/condition 命名空间混用。 |
| L4-F06 资源路径 | G:27；R:91 | 明确 `res_sound` 已有刻意无斜杠例外及单独迁移要求。 | 不静默改数据、导入结果或路径行为。 |
| L4-F07 hotbar 集合 | G:31；R:136 | 提请决定完整 1..12 还是有界唯一子集；文档不能声称更强规则已受验证。 | 意图 unresolved，约束不删，不擅自改校验。 |
| L4-F08 本域写职责 | M:33 | 提请架构审阅 BuffOps 对 Stats/SkillBook/Health 的写权限。 | 原约束保留；实现冲突不是删除授权。 |
| L4-F09 规则依赖 | D:155 | 提请明确认可的同步依赖图及可能例外。 | 原禁向依赖约束保留，不以 include 存在弱化它。 |
| L4-F10 SummonLink | R:104 | 将“不填写”标为历史，链接当前 bound ability → first action effect → summonRoleId。 | 不认证完整运行召唤生命周期。 |
| L4-F11 接线矩阵 | K:47、58–59 | 校准 special_ability/battle_ability 与 obstacle/goods 已有接线断言。 | 其他类型名/嵌套映射仍 unresolved。 |
| L4-F12 结构头 | M:31 | 用 row/name、读、写、消费、产生五字段代替错误“四行”。 | 检查仅证明标记存在，不证明声明真实。 |
| L4-F13 ID 规则范围 | T:19；G:43 | 区分作者数据绑定、条件代码、运行时 ID dispatch 和验证 fixture。 | 不误删显式注解，不声称已完成 Tools C++ 全负面审计。 |
| L4-F14 快照边界 | D:1122、1139 | 保留生产状态完整性，明确 DrawPolicy instrumentation 例外。 | hash 成功不证明所有仿真影响均被序列化。 |

C/M/G/T/D/R/K 对应路径、精确原文和全部证据 ID 在机器记录中逐项保存。这里的行号属于该冻结原始审计，提案不回写原始 raw。

| 全局未实施提案 | 观察/涉及范围 | 具体措辞与保留要求 |
| --- | --- | --- |
| PL-F-001 当前常量 | Server:70/74；README:76 | 校准 29/23/setup3 的当前引用，保留历史、行为和审阅限制；不让一个常量更新完成整段。 |
| PL-F-002 档案/表数 | Server:74 | 明确旧 schema/count 的历史身份；只读观察不冒充 fresh pack/verify 或编译 hash。 |
| PL-F-003 部署单实例 | Server:5 | 保留 one-game/one-town 部署合同，注明 registry 允许多实例不等于完整运行时强制。 |
| PL-F-004 循环意图 | Server:62；README:327 | 明确禁止自建主循环的意图，区分有限 parser/catch-up，不新增 blanket while 禁令。 |
| PL-F-005 Game 校验 | Server:69；README:409 | 描述 live Game 额外 code7 形状检查，同时保留 Battle 语义权威。 |
| PL-F-006 `.box` 同步 | Editor:17 | 定义草稿/编辑器专用字段、可导出有效域和验证；不因不同模型直接判端到端 bug，不删除同步合同。 |
| PL-F-007 检查边界 | Root:23–40；Server:68 | 英文输出、纯度、唯一职责、全部 snapshot/hash、注册采用继续保留判断，明确词法子集。 |
| PL-F-008 中文错误反例 | Root:23；Game progress 两处 producer | 保留英文错误要求；报告读取时反例，产品修改不在本轮范围，不能因 lint 通过遮盖。 |
| PL-F-009 数据库端点 | Server:10 与 `game.toml` | 链接配置权威或标为示例；未连接数据库，不把当前工作区端点当作期望部署默认。 |
| PL-F-010 launcher 生成 | Editor:6 | 保留 Windows 启动指引并注明 CMake configure 生成 `run.bat`，避免假缺失。 |

全局 10 项与领域 14 项存在交叉，不作为 24 个独立收益点。原始观察时间与 `post_fixer_status` 等边界在机器数据原样保留；只提出措辞与范围修订，不宣称已修产品或指南。

没有批准或实施整句、整份 AGENTS、设计规格或历史档案删除。领域 38 个、全局指南 88 个 complete 以及另列文档中的窄 complete，都仅在其原子/适用边界内成立；原引文其他性质、全部未分类余文、L4-U01–U12、全局 25 个未决记录和长规格区间及其他未审文档继续保留。后续实际指南编辑须把事实校准、架构决策和历史保留分别审阅，不能从工程通过直接推出删除。本轮具体提案不依赖新的消融结论，未启动新实验；用户条件性实验授权不因此取消。
