# 团队合作规范

## 1. 分支规范

### 1.1 长期分支

| 分支     | 用途                     | 规则                      |
| ------ | ---------------------- | ----------------------- |
| `main` | 唯一稳定主干，所有发布内容以 main 为准 | 只通过 PR 合并；不直接推送功能提交     |
| `dev`  | 核心层/CLI 阶段性开发与汇总       | 可选长期分支；其变更通过 PR 合入 main |

### 1.2 短期分支

| 分支       | 命名                | 用途                                      |
| -------- | ----------------- | --------------------------------------- |
| 功能分支     | `feature/<scope>` | 一个新功能或一组强相关改动；从最新 main 切出               |
| 修复分支     | `fix/<scope>`     | 修 bug，或作为同步 main 的缓冲分支；从目标分支切出          |
| 同步分支（可选） | `sync/<target>`   | 只做 main → 功能分支同步时使用；也可直接用 `fix/<scope>` |

约定：

- `<scope>` 用模块名或功能名，例如 `commands`、`report`、`cli`。
- 一个分支只做一个范围，不混入无关重构。
- 分支尽量短命，完成并合并后删除。
- 不直接向 `main` 推送提交；`dev` 也应通过 PR 更新。

## 2. 提交规范

使用 Conventional Commits：

```text
<type>(<scope>): <一句话说明>
```

可用类型：`feat` / `fix` / `refactor` / `chore` / `docs` / `test`。

本仓库实际出现过的范围：`cli`、`command`、`report`。建议补充 `core`。

示例：

```text
feat(core): 完成核心层
feat(command): 实现 add/list/done/delete
feat(report): 实现 stats/search/export
refactor(cli): 改为静态挂载
fix(report): 修复 CSV 表头
chore: sync main into feature/report
```

要求：

- 一个提交只做一件事。
- 提交信息写“做了什么”，不写“update”“fix bug”这类无信息内容。
- 同步合并可以使用 `Merge remote-tracking branch 'origin/main' into <branch>` 或 `chore: sync main into <branch>`。

## 3. PR 规范

### 3.1 创建 PR 前

- [ ] 从最新的 `main` 切出或已同步最新 `main`
- [ ] 分支范围单一，没有无关改动
- [ ] 本地手工验收通过（本项目不建 tests/）
- [ ] 没有提交 `tasks.json`、`out.csv`、`__pycache__/`、`.venv/`
- [ ] 需要时先开同步 PR，把 main 合入当前分支

### 3.2 PR 标题

PR 标题与主提交保持一致：

```text
feat(command): add / delete / done / list
feat(report): stats / search / export
refactor(cli): 静态挂载 FEATURE_MODULES
chore: sync main into feature/report
```

### 3.3 PR 描述

至少包含：

```markdown
## 变更内容
做了什么，为什么需要。

## 影响范围
涉及哪些文件/命令。

## 验收方式
执行了哪些命令，结果如何。

## 同步情况
是否已合并最新 main。
```

同步类 PR 可以简短，但必须写清：

```text
源分支 → 目标分支
是否解决冲突
合并后是否重新验收
```

### 3.4 评审

记录中的 8 条 PR 均无正式 review，这是当前流程最大的风险。

规范要求：

- 至少由另一名成员 review 后再合并。
- 只有一名成员可操作时，必须在 PR 中贴出自检清单和验收命令，并明确说明“无第二人 review”。
- 不强制使用 GitHub Review 功能，但至少要在 PR 评论中留下确认记录。

### 3.5 合并方式

- 统一使用 **Create a merge commit**。
- 不使用 Squash and merge 或 Rebase and merge；当前仓库历史全部是 merge commit。
- 合并前确认分支已同步 main。
- 不对 `main`、`dev` 或他人的分支强推。

## 4. 同步 main 的规范

实际记录里有三种同步方式：

1. `main → feature/report`（PR #4）
2. `main → feature/commands`（PR #6）
3. `fix/report` 先合并 main，再 PR 回 `feature/report`（PR #8）

推荐顺序：

```text
方式 A（无冲突）：
  main → feature/<scope> 直接开 PR

方式 B（有冲突或需要验证）：
  feature/<scope> → fix/<scope>
  在 fix 分支合并 main、解决冲突、验收
  fix/<scope> → feature/<scope> 开 PR
```

规则：

- 同步必须通过 PR，不在本地直接往共享分支强推。
- 冲突在同步分支上解决，解决后重新跑验收命令。
- 同步 PR 合并后，功能分支再向 main 提正式 PR。
- 合并进 main 后，其他活跃分支应尽快同步 main。

## 5. 合并顺序

1. **同步 PR**：先把 main 合入待合并的功能分支
2. **依赖先合**：底层/被依赖模块先合（如 core、commands）
3. **功能后合**：依赖方后合（如 report）
4. **修复最后**：功能合并后再合 fix，避免修复分支长期落后

每个 PR 合并后，通知其他协作者拉取 main，避免分支继续落后。
