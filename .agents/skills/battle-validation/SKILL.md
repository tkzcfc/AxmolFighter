---
name: battle-validation
description: 验证共享 mugen、战斗配置或协议变更。覆盖 macOS 客户端、C++ 战斗服、无头测试、规则检查及场景摘要差异。
---

# 双端验证

先查根、Client、Client/Source/mugen 和 Server 下的 AGENTS.md。确认 Config、Content、协议生成物及本次源代码版本稳定。行为保持重构应在变更前保留同输入的场景摘要，标记已存在的失败。测试期间不并发打包。

以下为仓库根目录的 macOS shell 示例。先按全局规则核实 Alice 卷、创建独占临时目录并设置 TMPDIR、TMP、TEMP。检查 AX_ROOT、axmol、pwsh、CMake 与 make。单步检查退出码，失败后不使用旧可执行文件。

```sh
pwsh AxmolFighter-Client/TestsHeadless/check_rules.ps1
cmake -S AxmolFighter-Client/TestsHeadless -B "$TMPDIR/headless" -G "Unix Makefiles" -DCMAKE_BUILD_TYPE=Debug
cmake --build "$TMPDIR/headless" --target mugen_sim_tests mugen_sim_cli
"$TMPDIR/headless/mugen_sim_tests"
manifest="$PWD/AxmolFighter-Client/TestsHeadless/data/golden_summaries/scenarios.txt"
"$TMPDIR/headless/mugen_sim_cli" compare-scenario --all --manifest "$manifest"
```

`run_headless_tests.ps1` 使用共享构建目录，不能假定它重建了 CLI。CLI 默认从工作目录的 data/ 查找清单，从根目录调用时显式指定上述路径。对比前后摘要时，对每个场景的 min 和 max 各执行一次下列示例，分别保存输出并追踪首个分歧。

```sh
"$TMPDIR/headless/mugen_sim_cli" run-summary --scenario class1_swordman --crit min --manifest "$manifest" --output "$TMPDIR/class1_swordman.min.summary"
```

修复行为时解释每项差异，区分已知失败和新增回归，禁止自行改写 golden。

```sh
cmake -S AxmolFighter-Server/battle -B "$TMPDIR/battle" -G "Unix Makefiles" -DCMAKE_BUILD_TYPE=Release -DBATTLE_RUNTIME_OUTPUT_DIRECTORY="$TMPDIR/battle-bin"
cmake --build "$TMPDIR/battle"
"$TMPDIR/battle-bin/battle_tests"
pwsh AxmolFighter-Client/build.ps1 -Platform osx -Config Release
```

离线配置战斗服时，若已有与 CMakeLists.txt 指定版本一致且无改动的 spdlog 源码，可给配置命令追加 `-DFETCHCONTENT_SOURCE_DIR_SPDLOG="$PWD/AxmolFighter-Server/battle/build/_deps/spdlog-src"` 复用本地依赖。

战斗服只改 -B 仍会写到共享 bin。客户端命令使用项目常规构建树，先确认独占且临时产物符合本机规则。受影响的回连边界、引擎套件和实机视觉另按模块指引验证。分别报告每项输入、命令、配置、退出码、通过/失败/跳过数和未测范围。
