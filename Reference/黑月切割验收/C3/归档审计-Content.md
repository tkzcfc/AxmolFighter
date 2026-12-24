# Content 子仓归档审计（C3）

> **审计时间：** 2026-12-24 18:25:35 CST
> **审计对象：** `AxmolFighter-Client/Content` 子仓当前工作树差异
> **性质：** 只读审计。未执行 `git add` / `git commit` / `git push`，未修改源码、配置、生成物、UI 或测试，未运行构建、转换器、测试、pack、verify 或任何生成命令。除本报告文件外未写入任何文件。
> **审计结论：** `Content` 工作树当前仅包含 `mugen/config/config.bin` 与 `mugen/config/lower_report.txt` 两处已跟踪修改，均在 C3 允许范围内；`Content/UI`、`avatar.bin` 无改动；未发现未跟踪文件、暂存区变更、C4 删除批或临时构建/日志文件混入。**当前差异本身无越界项**；是否允许提交仍受 C3 Gate 1 / Oracle 放行及远端对齐等外部阻断约束（见 §6）。

## 1. HEAD 与索引/父仓指针

| 对象 | 值 | 说明 |
|---|---|---|
| `Content` 当前 HEAD | `79c339f9e7569d8dbfb5577f139b1e19b1a9656c` | `main`，提交 `build(ui): refresh the validated dungeon catalog`（2026-12-23 11:10:25 +0800） |
| `Content` 远端基线 | `origin/main` = `01f41950024d6874bab1ab8c4cbc649f08a804dc` | 本地 `main` 领先 `origin/main` 2 个提交：`25e16c935`、`79c339f9e`（均早于本次工作树改动） |
| `AxmolFighter-Client` 索引中的 `Content` gitlink | `160000 79c339f9e7569d8dbfb5577f139b1e19b1a9656c 0 Content` | 与 `Content` HEAD 一致，无指针变化 |
| `AxmolFighter-Client` HEAD | `d490c463b1ac664f30a2f9f81f794a6dabd52569` | `Content` 状态为 `M`，`git -C AxmolFighter-Client diff -- Content` 仅显示 `79c339f...-dirty`，不是新提交指针 |
| 根仓 HEAD 中 `AxmolFighter-Client` gitlink | `160000 d490c463b1ac664f30a2f9f81f794a6dabd52569` | 与 `AxmolFighter-Client` HEAD 一致 |
| `Content` 索引标志 | 无 `skip-worktree` / `assume-unchanged` 等非 `H` 标志 | 已核对 `git ls-files -v` |
| `Content` stash | `stash@{0}: On (no branch): pre-sync 20261217 client content` | 既有 stash，未应用；本次归档不得 pop/apply 或混入 |

## 2. git status 核对

`git -C AxmolFighter-Client/Content status --porcelain=v1 -uall`：

```text
 M mugen/config/config.bin
 M mugen/config/lower_report.txt
```

- 已跟踪修改：2 个（均为 `M`），无 `D`、无 `R`、无新增已跟踪文件。
- 暂存区：`git diff --cached --name-status` 为空。
- 未跟踪文件：`git ls-files --others --exclude-standard` 为空。
- 未跟踪且被忽略文件：仅 `.DS_Store` 类（`.DS_Store`、`UI/.DS_Store`、`mugen/.DS_Store`、`mugen/box/.DS_Store`、`mugen/motion/.DS_Store`、`mugen/spine/.DS_Store`、`video/.DS_Store`），由用户全局 `~/.gitignore_global` 忽略；不属于提交内容，也不应 `git add -f`。
- 未发现 `*.tmp`、`*.bak`、`*~`、`*.orig`、`*.rej` 等临时/备份文件。

## 3. SHA256、大小与时间戳

| 路径 | 工作树大小 | 工作树 SHA256 | HEAD 版本大小 / SHA256 | mtime |
|---|---|---|---|---|
| `mugen/config/config.bin` | 21,622,522 bytes | `e7e3439bfd391f6e93f0efd03da803d475b8fc930f1b38b2558b9717e77daf76` | 22,151,845 bytes / `bfba0862958ca9d9eadfea74fd8a9ed85d86b7e30ea2925435c4138465df21ae` | 2026-12-23 21:56:51 |
| `mugen/config/lower_report.txt` | 43,569 bytes | `6247acbbc8a475c9bda31c781ccb4007cf12e70538b48a727c01afca8ede43ce` | 396,396 bytes / `24b65ae5db28816ba37862afefdb0ebf5b7b056a4e2c85114c56811d9163c44a` | 2026-12-23 21:56:51 |

两文件 mtime 相同，符合同一次配置转换/打包产出。

## 4. diff 统计与范围

`git -C AxmolFighter-Client/Content diff --stat`：

```text
 mugen/config/config.bin       |  Bin 22151845 -> 21622522 bytes
 mugen/config/lower_report.txt | 4344 ++++-------------------------------------
 2 files changed, 408 insertions(+), 3936 deletions(-)
```

- `git diff --numstat`：`config.bin` 为二进制 `- -`；`lower_report.txt` 为 `408 3936`。
- `git diff --raw`：仅两条 `100644 -> 100644` 的 `M`，文件权限未变；无 `D`/`A`/`R`。
- `git diff --check`：无空白错误。
- `mugen/config/lower_report.txt` 头部变化：
  - `schemaHash: 9982992328165368411` → `5751911566684968788`
  - `battle_skill: 2163 lowered` → `2224 lowered`
  - `artifact: 5400 lowered` 移除，新增 `weapon: 244 lowered`
  - `total: 62345 lowered rows` → `57250 lowered rows`
  - `battle_buff summary [rows] x9337 ... noop=128` → `x9329 ... noop=120`
  - 与 C3 将旧 artifact 表/规则替换为 weapon 表/规则、技能表更新的预期一致，未见 C4 拆除特征或 UI/avatar 类条目变化。

## 5. 排除项核对（UI / avatar / C4 / 临时文件）

| 检查项 | 结果 | 证据 |
|---|---|---|
| `Content/UI` 是否改动 | 否 | `git status --porcelain=v1 -- UI`、`git diff --stat -- UI` 均为空 |
| `Content/mugen/config/avatar.bin` 是否改动 | 否 | 不在 `git status` 中；大小 15,696,394 bytes，SHA256 `fb197d46a3007556c0eda184f45edb402219308695fbe7569c7a8641b084bfeb`；mtime 2026-11-18 10:55:34 |
| UI 关键包指纹 | 未变（旧双槽发布包仍在） | `Screen_Battle.fui` `89edd980...`；`Screen_Battle_atlas0.png` `fe982044...`；`Panel_Weapon.fui` `c9fa44ca...`；`Panel_Skill.fui` `ff1e1fa4...`；`Common_Base.fui` `68d98f07...`（完整摘要见 `归档提交前指纹与差异清单.md` §2.2，本次复算一致） |
| C4 删除/清理混入 `Content` | 未发现 | 仅 2 个 `M`；无删除、无新增、无重命名；`Content` 内无 C4 批次文件改动 |
| 根仓 `Reference/黑月切割验收/C4/*` | 不属于 `Content` 子仓，也不得随 `Content` 提交 | 保持根仓未跟踪状态；本报告未改动 |
| 临时目录/构建缓存/日志混入 `Content` | 未发现 | 仅 `.DS_Store` 被忽略文件存在；无其它 ignored/untracked 文件 |
| 生成/测试副作用 | 未产生 | 本次审计只读，未执行转换器、构建、测试、pack/verify 或 FairyGUI 发布 |

## 6. 建议提交路径与阻断项

### 6.1 获批后的建议提交路径（仅 `Content` 子仓）

在 `AxmolFighter-Client/Content` 中只暂存/提交以下 2 个路径：

1. `mugen/config/config.bin`
2. `mugen/config/lower_report.txt`

建议顺序（仍须等待 C3 Gate 1 放行）：

1. 冻结复核：再次确认 `git -C AxmolFighter-Client/Content status --porcelain=v1 -uall` 仅上述两项、暂存区为空、SHA256 与 §3 一致。
2. 仅 `git add -- mugen/config/config.bin mugen/config/lower_report.txt`，确认 `git diff --cached --name-status` 仅有这两个 `M` 后提交（建议信息：`build(config): pack C3 weapon skill configuration`）。
3. 提交后 `Content` 新 HEAD 会变化；随后在 `AxmolFighter-Client` 提交中纳入新的 `Content` gitlink 指针（当前指针 `79c339f...`）。
4. 根仓最后提交，并更新 `AxmolFighter-Client` 指针；顺序不得反过来。
5. 不暂存 `Content/UI/**`、`Content/mugen/config/avatar.bin`、`.DS_Store`、根仓 `Reference/黑月切割验收/C4/**` 或任何未登记文件。

### 6.2 阻断项 / 风险

| 级别 | 项 | 说明 |
|---|---|---|
| 阻断 | C3 Gate 1 / Oracle 尚未放行归档提交 | 当前只允许审计与准备，不代表提交授权；须主会话按 C3 流程批准并确认当前差异全部属于 C3 范围后再执行 |
| 阻断（远端对齐） | `Content` 本地 `main` 已领先 `origin/main` 2 个提交 | `25e16c935`、`79c339f9e` 尚未推送；`AxmolFighter-Client` 当前 gitlink 已指向 `79c339f...`。归档前需确认这 2 个提交及后续归档提交的推送/回传策略，避免远端缺少被父仓引用的提交 |
| 阻断（UI 发布，非本次差异） | `Content/UI` 仍是旧双槽发布包，与已改单武器的 `AxmolFighter-UI` 源工作树分叉 | 属于既有 C3 Gate/UI 阻断；本次 `Content` 提交不得借机重发、删除或手工修改 `Content/UI`，也不得把旧包清理包装成 C4 |
| 注意 | `stash@{0}` 存在既有 `pre-sync 20261217 client content` | 不要在归档操作中 `stash pop/apply` 或删除，避免把 stash 内容混入工作树 |
| 注意 | `.DS_Store` 仍存在于被忽略路径 | 保持忽略，不得 `git add -f`；不影响本次提交路径 |
| 注意 | 现有 C3 测试证据尚未对应任何提交 | 提交后需重新登记 `Content` 新 HEAD、`config.bin` / `avatar.bin` / `lower_report.txt` / UI 包 SHA256；若输入或产物改变，旧验证需按规则重跑 |
| 注意 | 本次审计未读取/反编译 `config.bin` 内部结构 | 仅核对外部 SHA256、大小与 `lower_report.txt` 头部变化；实包内部 schema 校验不在本次只读审计范围内 |

## 7. 审计边界声明

- 仅检查 `AxmolFighter-Client/Content` 及其与父仓 `AxmolFighter-Client`、根仓的指针关系。
- 未执行 `git add`、`git commit`、`git push`、`git stash` 变更操作。
- 未运行生成器、测试、构建、转换器、FairyGUI 发布或 guard 检查。
- 未修改任何源码、配置、UI、测试或生成物；仅新增本审计报告文件 `Reference/黑月切割验收/C3/归档审计-Content.md`。
