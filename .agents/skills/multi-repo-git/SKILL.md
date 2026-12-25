---
name: multi-repo-git
description: 盘点 AxmolFighter 主仓库、子模块及嵌套 Content 的 Git 状态，协调跨仓提交、同步或推送，隔离其他会话的修改。
---

# 跨仓库变更

在根目录先读 .gitmodules 和 AxmolFighter-Client/.gitmodules。macOS 命令先遵守 Alice 临时目录规则。

```sh
git --no-optional-locks status --short --branch --ignore-submodules=none
git submodule status --recursive
git submodule foreach --quiet --recursive 'echo "$displaypath" && git --no-optional-locks status --short --branch --ignore-submodules=none'
```

- 对涉及的仓库分别查看 `git diff`、`git diff --cached`、`git rev-parse HEAD`。用父仓 `git diff --submodule=log` 和 `git ls-files --stage` 确认指针。区分未初始化、分离 HEAD、指针偏移、工作树脏和已有暂存项。盘点期间不要运行 pull.ps1 或更新子模块。
- 写入或提交前复查外部增量。已有暂存项也可能被普通 git commit 带入，避免全量 add、清理或替他人提交。没有提交或推送授权时只交付差异清单。
- 获授权后由叶到根处理。Content 先于 Client，Client 和其他相关子模块先于根仓。只更新本任务确认的指针，核对每层实际提交。Source/3rd/protobuf 是独立依赖，常规协议生成不更换它。
- push.ps1 会推送多个仓库的已有提交，可能包含其他工作，且会跳过分离 HEAD。推送前检查分支与上游差异、授权范围和叶提交可达性。部分成功时报告已完成和剩余仓库，避免强推或无差别重试。
