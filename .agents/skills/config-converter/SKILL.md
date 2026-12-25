---
name: config-converter
description: 修改或验证 AxmolFighter Lua 配置、转换器降级规则、类型化运行时表及 config.bin，排查打包、校验和双端读表差异。
---

# 配置打包

- 读 Config、Tools、Client/Source/mugen 的 AGENTS.md 和 Tools/config_converter/README.md。以 AxmolFighter-Config/table 为配置源。检查 game、town 直接读 Lua 的字段，同时追到客户端和战斗服真正使用的归档。
- 对照 `config_converter/source/SourceTables.h` 的 MG_SOURCE_TABLES、lower 和 `Source/mugen/conf/ConfigTables.h` 的 MG_CONFIG_TABLES。辨明仅导入、编译派生与直接归档的区别。命令字符串在转换器解析，新增字段核对引用、类型、合法范围、序列化及无效输入测试。
- 仅请求检查时避免默认打包。确认独占 Client/Content 后才写正式产物。以下命令在仓库根目录逐条执行，macOS 须先按全局规则将 TMPDIR、TMP、TEMP 设置为 Alice 上同一任务独占目录。

```sh
pwsh AxmolFighter-Tools/config_converter/run_config_converter.ps1 --build-dir "$TMPDIR/converter" selftest
pwsh AxmolFighter-Tools/config_converter/run_config_converter.ps1 --build-dir "$TMPDIR/converter"
pwsh AxmolFighter-Tools/config_converter/run_config_converter.ps1 --build-dir "$TMPDIR/converter" verify "$PWD/AxmolFighter-Client/Content"
```

脚本切换到 Tools，传入路径用绝对路径。无业务参数时默认 pack 写入 `AxmolFighter-Client/Content/mugen/config/config.bin`。区分全量 Import、界面文本导出、pack-avatar 和 publish-data，避免额外覆盖。检查归档、schema 和 Content 子仓差异。按 $battle-validation 重建并验证双端，直接读表的服务也要验证；配置管线变化同步 README.md。
