# 领域指令语义审计

领域审计状态为 `bounded_partial_semantic_audit`。已提取 Client、mugen、Config、Tools 及部分设计规格的 121 条原子规则；未分类余文和长规格缺口继续 unresolved，不建议删除。[全局报告](audit-global.md)和映射已交付，定位核对与已交付的直接源码复核分别列证，两份报告共同代表七份指南。工程复核、最终检查与保全已完成；它们不使整份文档或全部指令语料的语义审计变为 complete。

[rules-domain.json](rules-domain.json)保留原始全部字段、规则 ID、精确引文、证据、检查配置、阅读范围、冲突、未决段落和措辞建议；`_assembly` 只补出处、窄性质及父代理证据。父代理不可变输入为 [domain-audit.raw.json](validation/domain-audit.raw.json)，117,897 字节，SHA-256 `e638f2a1954b73a6231b9503855305e00239db195bcc3c73dba75f7cd7738bc1`；[原始 Markdown 导出](validation/domain-audit.raw.md)也由父代理维护。父代理通过 documented CLI 输出到普通文件后提取 JSON，避免管道截断；本 lane 不重做 oracle。

[定位核对](validation/domain-reference-review.json)确认 121/121 原子引文在指定来源区间精确匹配，96/96 证据路径存在且范围有效。这只是定位，不是语义证明。[父代理复核](validation/parent-review.md)另外直接阅读了 38 项 `expressed_complete` 的对应实现，以及全部本轮检查工程改动。

| 原分类 | 数量 | 含义与限制 |
| --- | ---: | --- |
| `judgment` | 55 | 仍需要语义、架构或流程判断。 |
| `mechanizable` | 23 | 可以设计机械检查，不代表现有检查已经完整覆盖。 |
| `unresolved` | 5 | 存在冲突或证据不足，无法完成分类。 |
| `expressed_complete` | 38 | 仅覆盖 `why` / `normalized_property` 描述的窄原子性质及其证据边界，不覆盖原引文整句；这是源码表达结论，不是逐条新构建/测试结果。 |

独立 `coverage` 字段为 38 complete、41 partial、42 none。这些是已提取原子性质的计数，不是文档完成率。一句原文可拆为多个性质，其中一项成立不消费同句剩余内容；全部未引述、未分类余文保持 unresolved。

[原规则→检查→命令映射](rule-check-command-map.md)及其 [JSON](rule-check-command-map.json)把每条 ID 连接到原区间、`normalized_property`、证据、检查范围、风险与命令。`normalized_property` 逐字复制原 `why`，不从大句另造结论。以下差异必须保留：

- L4-M49/M50：同句分别覆盖可复制与反射 trait，后者不证明预期字段都反射。
- L4-G07/G08：验证帧数为正，6/9 是数据值，不是仅允许值。
- L4-G11：只覆盖 slot 唯一性；完整出现 1..12 仍在 L4-G10 unresolved。
- L4-G26/G27/G28：同句分别覆盖类型、整数值和注册键唯一性；不把全部整数越界描述为拒绝，饱和报告仍有单独边界。

| 来源键 | 文档 | 原子规则 | 已读范围与未决余文 |
| --- | --- | ---: | --- |
| C | `AxmolFighter-Client/AGENTS.md` | 5 | 已读 1–60 行；全部未分类余文仍 unresolved。 |
| M | `AxmolFighter-Client/Source/mugen/AGENTS.md` | 69 | 已读 1–158 行；全部未分类余文仍 unresolved。 |
| G | `AxmolFighter-Config/AGENTS.md` | 34 | 已读 1–64 行；全部未分类余文仍 unresolved。 |
| T | `AxmolFighter-Tools/AGENTS.md` | 9 | 已读 1–40 行；全部未分类余文仍 unresolved。 |
| D | `AxmolFighter-Client/Source/mugen/DESIGN.md` | 4 | 已读 1–159、1113–1232、1348–1369；160–1112、1233–1347、1370–1420 明确未审，其他未分类内容也 unresolved。 |
| R | `AxmolFighter-Tools/config_converter/README.md` | 0 | 已读 1–208 用于盘点与选定冲突；26–74、106–128、153–190、197–208 语义仍未核实，阅读不等于验证。 |
| K | `AxmolFighter-Tools/config_converter/docs/table-kind-mapping.md` | 0 | 已读 1–127 以核对选定陈旧断言；完整矩阵与嵌套映射仍 unresolved。 |

R、K 没有原子规则不代表文档没有规范或已经完成审计。完整阅读范围、非规则上下文、默认未决合同和 12 个显式未决区间均保留在 JSON。Root/Server/Editor 的 225 条记录另在[全局映射](global-rule-check-command-map.md)；其余已发现文档不会因任一报告而自动 complete。

38 个窄完整性质包括注册组件的可复制、反射与非多态断言，已读 `each` 重载固定上界，schema hash 不符拒载，选定转换输入约束，注解/通用导入边界，以及对实际序列化缓冲区计算哈希。它们不证明无拥有型指针、反射完整、全部查询纯度、所有输入已入快照或全部运行行为。规则 profile 中的命令是可运行的检查/观察方法；不能把它们全部当作本轮逐项执行的测试。

| 冲突/事实 ID | oracle 发现 | 保留边界与建议 |
| --- | --- | --- |
| L4-F01 | 当前 snapshot/replay/setup 为 29/23/3，多处现在时断言仍为旧值。 | 当前值链接源码常量；历史版本与验证结论按历史保留。 |
| L4-F02 | 运行时表为 39 shared + 12 derived，共 51；部分文档写 38 shared。 | 注册表作为当前事实来源，不删除历史测量。 |
| L4-F03 | 源表注册 17 项，包含 `ghost_color`、`crazy_attack`；矩阵写 15。 | 当前矩阵需校准，历史记录另保留。 |
| L4-F04 | 56 Config Lua 文件、42 通用 Import kind，14 文件不在该 importer。 | 不能推断这 14 个全部手写、独立维护或没有其他生成器。 |
| L4-F05 | `JudgeTable` 只接受非空 1/2/3 参数，拒绝 `-1`。 | 与其他 operation/condition 命名空间分开，不能泛化。 |
| L4-F06 | 导入器刻意保留 `res_sound` 的无前导斜杠 `mugen/sound/...`。 | 明确既有数据例外，不在指令清理中静默迁移。 |
| L4-F07 | hotbar 验证非空、有界、唯一子集，不要求 1..12 每项出现。 | 完整集合还是有界子集的意图仍 unresolved。 |
| L4-F08 | `BuffOps` 写 `Stats`、`SkillBook`、`Health`，与只写本域措辞冲突。 | 保留约束，等待有意架构决策；不能因实现违反而直接删规则。 |
| L4-F09 | `BuffOps` include/call combat、skill rules，与禁止依赖方向冲突。 | 实现存在不是弱化架构的授权。 |
| L4-F10 | `SummonLink.summonRoleId` 已通过绑定 ability 的首个 action effect 填充。 | inert 断言陈旧；未证明完整召唤生命周期。 |
| L4-F11 | 矩阵多行仍写 Pack 未接线，当前已有对应注册项。 | 选定接线事实不能认证整个矩阵。 |
| L4-F12 | row/name + 四个 IO 字段实际为五行，文档称四行。 | 改写建议是列字段；头标记检查只证明存在。 |
| L4-F13 | ID-keyed 注解是显式作者数据；通用 lowering 与内容专用验证 fixture 是不同情况。 | 不把数据绑定误报为运行时内容 ID 特判，也不声称完整审过 Tools C++ 的所有特判。 |
| L4-F14 | `DrawPolicy` 能影响 RNG，却不在序列化/clone 状态中。 | 保留生产状态完整性约束，明确测试/摘要 instrumentation 例外；hash 成功不足以证明所有行为影响已入快照。 |

全部 14 项的原文与源码区间均在 JSON。措辞建议只是提案，本报告不改 AGENTS/规格、不改 golden，也不删除冲突约束。

| 未决 ID | 保留的缺口 |
| --- | --- |
| L4-U01 | 混合长段中的阶段门槛、验收结论、历史、计数和延期工作。 |
| L4-U02 | 视觉验收、表现职责与完整输入/网络行为。 |
| L4-U03 | Buff、ability、summon、timer、cooldown、combat/death 生命周期。 |
| L4-U04 | 剩余注释/风格、失败返回、转换和 nullable API 约定。 |
| L4-U05 | 完整几何导出、所有调用者、投影和插值合同。 |
| L4-U06 | 表 scaffold、derived CMake、再生成及双目标验收流程。 |
| L4-U07 | exporter 事务顺序、数字/UTF-8、staging 和已宣称的检查数。 |
| L4-U08 | Ghost、Boss warning、avatar packing、fingerprint、孤儿清理与 hero 属性。 |
| L4-U09 | 历史迁移验收、比较器容差和摘要/脚本合同。 |
| L4-U10 | 未校准矩阵类型名、嵌套类型、行为和源/运行时映射。 |
| L4-U11 | 打包、资产保留、Spine 导出、协议排除和工具选择。 |
| L4-U12 | 未被精确原子引文分类的所有有效约束均 unresolved 并保留。 |

[机制边界](mechanism-coverage.md)与本 oracle 分类并列：L4-M04 入口受正则采集限制，M05 只验证头标记存在，M06/07 的调用约束超出字面 include，M31–36 的日志/注释要求超出已识别模式，M15/16 的注册权威也不能由 token 集合证明。纯度、职责、全部输入确定性和完整依赖边界继续需要判断或针对性测试。

工程结果已收口：[最终执行](validation/static-lexer.json)退出码 0，122 项单测、结构和生产 PowerShell 检查通过；[冻结 lexer](validation/frozen-lexer.report.json)26/26 与压力 8/8，`errors=[]`，原 TASK_SPEC/suite 不变。独立复核发现的 preflight 大小写问题已 casefold 修正并通过局部和最终验证。[保全](validation/preservation.json)无 failures，7 HEAD、7 AGENTS、786 档案和 5 个终态元数据符合保留边界。没有执行游戏构建/测试或新消融；工程通过不能补齐本报告明确未审的语义。
