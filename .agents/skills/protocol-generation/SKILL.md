---
name: protocol-generation
description: 修改 AxmolFighter protobuf 消息、服务路由或消息 ID 时，生成并核验 Rust、客户端及 C++ 战斗服的协议代码。
---

# 跨端协议生成

1. 查 Server、Tools 和 Client 的 AGENTS.md。源文件在 `AxmolFighter-Server/game/protocol/pb/*.proto`。追到发送者、路由、接收者和相关测试。核对字段号、消息 ID、方向、service_id 和帧格式。新增文件需检查 `game/protocol/build.rs` 的文件列表和 C++ 脚本分派。
2. 确认协议源、两套 C++ 输出和 Rust 生成文件无人并发写入。macOS 先按全局规则设置 Alice 独占目录及 TMPDIR、TMP、TEMP。在根目录串行执行，检查每步退出码及差异。

```sh
pwsh AxmolFighter-Tools/protoc/run_proto_gen.ps1
cargo check --manifest-path AxmolFighter-Server/game/Cargo.toml -p protocol --target-dir "$TMPDIR/protocol-target"
```

3. 按脚本当前分类核对输出。`game_town.proto` 跳过 C++，`gateway_internal.proto` 和 `game_battle.proto` 进入 `AxmolFighter-Server/battle/src/protocol`，其余通常进入 `AxmolFighter-Client/Source/net`。检查另一端旧生成文件删除情况。不要手改生成代码。
4. Rust Debug 的 build.rs 会处理 pb 并重生成 protocol/src 下的 Rust 文件，Release 跳过生成。检查写回的源文件和 ID；若有效协议发生变化，重新生成对应 C++ 并核对一致性。运行受影响的 Rust 包测试和 $battle-validation。协议常量、帧格式或服务号变化同步根 README.md。
