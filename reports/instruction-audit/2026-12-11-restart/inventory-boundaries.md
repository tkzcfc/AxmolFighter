# 盘点边界与证据限制

最终 catalog 含 822 条来源：786 历史档案、7 份 AGENTS、29 份按需文档。当前 36 条文档元数据与最终清单一致，父代理已核对 36/36。领域与全局报告共同代表七份指南，定位与直接源码复核分别按范围留证；工程、保全已完成，完整语义仍 partial，不把来源盘点或非空行归属当作语义完成。

递归来源发现覆盖 8 个初始化 Git 仓库，包含 `AxmolFighter-Client/Content`；它与建立 worktree 基线的 7 仓库不是同一统计口径。当前来源/代码冻结；README 最终为 140,563 字节，SHA-256 `9562e0f508623fe1b1d1d03d133162aed20bb7f27aa057f30f3f51c5c07967e2`，已纳入 source-scope，不再预期刷新。

[baseline.json](baseline.json)记录 10 份既有脏文件及 786 份受保护档案：452 Markdown、324 JSON、10 text，共 7,651,690 字节。[保全回执](validation/preservation.json)为 `failures=[]`：7 HEAD 与 7 AGENTS 不变，档案无差异；既有脏文件 3 份同字节、7 份为逐项解释的授权检查修正。旧 inventory 仍包含 462 份归档文本；catalog 添加 324 JSON，并只在 catalog 路径剪除实时 `.runtime`，不改旧 inventory 语义。

发现范围包括初始化仓库/submodule 的 tracked 文档候选、本地隐藏指令候选，以及已知仓库根助手目录中的 ignored 指令位置。在该边界内未发现仓库本地 `SKILL.md`、`.cursor` 文件、`*.mdc`、`.cursorrules`、`CLAUDE.md`、`opencode.json(c)`。这是有边界的否定发现，不外推到全局环境。

初始 developer 的 `available_skills` 列出 12 个 ID，逐项记录于 source-scope 的 `runtime_skill_catalog`。目录元数据可见与正文发送分开：仅 `verification-planning`、`opencode` 经 `functions.skill` 工具载入为 `tool_read`，其余正文为 `unobserved`。前者有工具报告的基目录及相对 `SKILL.md` locator，后者为环境资源 `skill://opencode`；原文件/资源 bytes 与 hash 均未采集。本 lane 不读取保护 home。12 个 ID 和两个已知 locator 不能证明完整全局库存；动态注入、connector/plugin 来源仍 unresolved。

排除构建输出、vendor/依赖、`heiyue`、符号链接目标、Git 历史、已知指令位置之外的未知 ignored 路径及只读依赖克隆。`.slim/deepwork` 历史档案是数据，不自动成为当前指令；本 lane 不序列化其正文。审计报告为生成产物，被 hash 也不会因此变成候选指令。

期望加载角色与实际交付独立。交付标签为 `actual_sent`、`tool_read`、`path_reference`、`unobserved`。本会话 Root、Client、Server、Editor 指南正文在 developer 消息中观察到注入，全部 7 份指南显式工具读取；这些父代理观察分别记录 actual_sent/tool_read，注入字节仍未与文件 hash 匹配。catalog 所有条目正确默认 `unobserved`。路径发现、哈希和 loader 预期均不证明正文传输；oracle 自身阅读范围另在原始语义数据中保留。

[领域](audit-domain.md)与[全局](audit-global.md)及其规则/命令映射保留 346 条主记录，另列 8 个文档原子性质、35 个重复子句，七份指南均有代表。窄 `expressed_complete` 只针对原子与边界，不完成整句、文档或语料。未引述/未分类余文、长规格缺口和其他未审来源保留 unresolved，不因 lint 或有限用例而删除。[工程映射](engineering-map.md)另列实际更改/复用检查和运行结果。

最终 [catalog.json](catalog.json)为 600,469 字节，SHA-256 `8f7ac58d5c0e5a1a276625ef3b49ec94001d9c9b34ba4fec71b1387ae03ac0f7`。生成产物排除元数据只是生成时快照，不是最终报告完整性/哈希清单；无需为生成报告形成自引用而重跑 catalog。父代理另维护 final-state 产物索引。

[外部历史记录](protected-external-history.json)精确列出获准临时根下 21 个已知目录、5 个已哈希元数据。父代理回执确认这 5 个文件自本轮锚点起不变；目录存在本身不证明不可变。v1 终态路径、未列内容和锚点前历史仍未核实。

本 lane 只写其新增报告文件，不写父代理的 baseline、verification plan、catalog、`validation/` 或 `final-state.json`，不改脚本、指南、README、产品、旧档案或候选目录。外部读取只使用获准的 `/private/var/folders/jw/tr37lrb925z9hrfkxwsg4cvh0000gn/T/opencode`。本次收口只读取既有回执，未重跑验证或重哈希档案。
