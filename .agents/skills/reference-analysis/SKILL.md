---
name: reference-analysis
description: 按项目参考文档追溯 heiyue 中实际加载的 Lua、配置、战斗逻辑与 AI，分析差异或为移植收集证据。
---

# 参考实现取证

从 Reference/heiyue-结构.md 的启动链与有效模块开始。移植前按根 AGENTS.md 先读四份文档，包括 heiyue-战斗逻辑.md、heiyue-战斗配置.md 和 heiyue-AI与行为树.md。仅需回答已记录的问题时优先使用文档。

1. 按问题记录文档所引 Lua 的具体路径和行号，以 UTF-8 只读查看对应片段。禁止批量扫描 heiyue/src。引用缺失或与源码不符时标出证据缺口，回查文档索引。
2. 验证入口是否真的加载。技能查 SkillPool、SkillBase 和 AttackRole，角色行为查 AEBT，AI 查 behaviac。沿读表、条件、状态写入、表现事件还原顺序，记录单位、边界和默认值的出处。
3. 对照本项目的源表、转换器、运行时唯一规则入口、UI 消费者与场景测试。输出差异表，列出参考证据、当前路径、可观察影响、预期验证。区分已确认差异、设计取舍与证据不足。
4. 仅在用户要求实现时进入修改。参考目录及 .slim/clonedeps/repos 保持只读。代码注释遵守根目录的引用边界，不将私有源文件带入版本库。
