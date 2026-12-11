# 主代理复核记录

本记录区分源码复核与执行结果。它不把子代理的结论直接当作验证通过，也不把路径、哈希或工具读取解释为完整的模型输入传输证据。

## 语义证据

主代理读取了七份 AGENTS、两个审计工具和全部检查器实现，核对了领域审计的 121 条原文定位及 96 个源码证据区间；定位核对结果见 `domain-reference-review.json`。定位成立只说明引用可以找到，不说明原规则整体已完整表达。

对领域审计标为 `expressed_complete` 的 38 项，主代理进一步直接阅读了对应的实现：

| 实现 | 可以确认的窄性质 | 仍需保留的判断 |
| --- | --- | --- |
| `ComponentPool.h`、`ECSManager.h` | 注册组件/单例的反射、可复制、非多态静态断言；已读 `each` 重载固定遍历上界 | 反射字段是否完整、是否存在拥有型指针、回调的其他语义 |
| `World.cpp` | `hash()` 对 `serialize()` 的结果计算哈希 | 是否纳入全部仿真影响；调试抽样策略的范围 |
| `ReflectedConfig.cpp` | schema hash 不符时拒绝加载 | schema 和反射是否表达了全部预期数据 |
| `LuaReader.h/.cpp`、`LuaNumeric.h` | 反射字段的缺失/多余字段、类型、非整数、注册键重复检查 | 整数溢出会报告饱和，不能宣称所有越界都拒绝；反射声明完整性未获证明 |
| `ConfigTables.h`、`ConfigFormat.h`、`SourceTables.h`、converter `main.cpp` | 归档与 schema 展开运行时注册表；源表另读；派生表不从 Lua 读取 | 注册表与领域设计是否完整一致 |
| `CommandRules.cpp` | 支持的指令 token、无空白、长度上限、末键及职业谱系重复/遮蔽边界 | 不证明运行时触达顺序或所有技能规则 |
| `lower/Lower.cpp` | input_rule 单行键、正帧数；hotbar 非空、范围、唯一、行数与页容量 | 不要求完整的 1..12 集合；6/9 是数据值，不是仅允许值 |
| `LowerBuffShared.cpp`、`AbilityLower.cpp`、`RoleLower.cpp`、`HitLower.cpp`、`BuffLower.cpp` | 已引用的条件命名空间、周期限制、双偏移形状、hitMust 0/1、Crazy 闩锁边界 | 不证明其他 lowering 分支或所有数据的正确性 |
| `TableConvert.lua`、`run_table_convert.lua` | 所读通用导入入口拒绝未知 kind、陈旧完整导入注解、冲突增补及不兼容 CLI 选项；输出路径的职责 | 不外推到所有生成器或全部配置维护流程 |

上述“完整表达”仅针对每项 `why` 指出的原子性质。同一句原文可对应多个性质；其中一个性质成立，不使整句或整份文档获得删除依据。原始审计数据保留，不回写以掩盖冲突。

## 工程产物

主代理直接读取了 `check_repository.py`、`check_structure.py`、`instruction_audit.py` 的目录清单增补、相关全部新测试、benchmark 的元数据增补、CI 工作流和 README 检查段落，并复核了已有 `check_rules.ps1` 与 `RuleLexer.ps1` 的完整实现。

- 清单只输出元数据；归档默认是历史数据；交付标签默认 `unobserved`。旧 inventory 的文本范围和旧实验判定入口不变。
- 注册宏邻接检查适用于函数宏定义的词法形式；不声称等价于 C++ 解析器。结构头检查仅验证标记存在，不能验证读写声明为真。
- 最终 lexer 门禁检查 26 个固定用例、实际诊断、完整性及辅助脚本身份；冻结评分和 fixture 未改。额外的报告重算用于拒绝漏项或伪造汇总，最后只读复核未发现值得改写冻结 evaluator 的简化收益。
- 静态范围预检拒绝缺失、空或只含被排除文件的必需范围。最后独立复核发现大小写处理不一致，原实现子任务随后局部修正为 casefold，并加入四个正反边界测试；主代理读取了修正实现和测试。
- 本轮没有新增正则去推断架构职责、查询纯度、快照完整性或业务数值关系。现有词法检查保留字符串误报、条件编译近似和路径范围等限制。
- CI 仅初始化检查实际需要的 Client/Server。远端全新检出的可用性仍依赖发布 Client 内已有未提交脚本并更新根 gitlink，本轮没有提交或远端运行。

统一执行证据单独保存在 `static-lexer.json` / `static-lexer.log`。检查器修改收敛后只运行了一次 `python3 -B scripts/check_repository.py --static --lexer`，退出码为 0：122 项单元测试、结构检查、PowerShell 规则检查及固定 26 用例通过，其中压力用例 8/8。`frozen-lexer.report.json` 保留实际诊断和冻结身份，任务、用例及原评分未改；这是检查器验证，不是指令消融实验。

`preservation.json` 的最终失败列表为空：七个仓库 HEAD 与七份 AGENTS 未变，786 份历史文件与五份已锚定的外部终局元数据逐项一致。既有未提交文件均保留；三份同字节，七份仅在已授权检查器及说明范围内修正。该证据不外推到未列出的外部目录内容或观察前的历史状态。
