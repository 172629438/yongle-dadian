---
name: superpowers
description: "完整的软件开发方法论套件（obra/superpowers 适配版）：写代码之前先把规格聊出来，再出可执行计划，然后按计划逐任务实现、双阶段评审、完成前验证。包含 15 个子技能：头脑风暴取规格、写实施计划、执行计划、子代理驱动开发、TDD 红绿循环、系统化调试、请求与接收代码评审、并行代理派发、git worktree、分支收尾、完成前验证、写技能。触发：做功能、开新项目、需求不清先梳理、写实施计划、按计划开发、系统化排查 bug、代码评审、并行开多个代理、用 worktree 隔离、宣称完成前验证、brainstorm/plan/TDD/debug/review/worktree/verify。NOT for 纯文档写作、纯视觉设计、单点查询、与代码工程无关的闲聊。"
version: 1.0.0
license: MIT
metadata:
  upstream: obra/superpowers
  upstream-license: MIT
  adapted: 2026-12-07
  note: 命名空间由 superpowers:xxx 映射为 references/skills/xxx/xxx-guide.md
---

# superpowers — 软件开发方法论套件

> 上游：`obra/superpowers`（MIT）。原版是 Claude Code 插件，技能之间用 `superpowers:<name>` 命名空间互相引用。本机安装时改为套件形式：**所有子技能完整保留在 `references/skills/<name>/` 下，原 SKILL.md 改名为 `<name>-guide.md`**（避免索引器把 references 里的 SKILL.md 当成独立技能）。遇到原文里的 `superpowers:<name>`，一律按本文件的映射表展开为对应文件路径。
>
> **重要区分**：本文件提到的子技能名（brainstorming、test-driven-development、subagent-driven-development、writing-plans、executing-plans 等）**指本套件 `references/skills/` 下的副本，不是本机同名技能**。本机同名技能是中文改编版，与本套件互不覆盖、互不替代；查引用时以本文件的加载列路径为准。

## 核心工作流

```
需求模糊 → brainstorming 取规格 → writing-plans 出计划
        → subagent-driven-development（推荐）或 executing-plans
        → TDD 红绿循环 → requesting-code-review → receiving-code-review
        → verification-before-completion → finishing-a-development-branch
```

铁律：**没有规格不写代码；没有计划不开工；没有失败的测试不算 TDD；没验证不说完成。**

## 子技能映射表

| 触发场景 | 子技能 | 加载 |
|---|---|---|
| 开工第一课：怎么找技能、怎么用技能 | using-superpowers | `references/skills/using-superpowers/using-superpowers-guide.md` |
| 需求模糊、要做新东西、先把想法聊清楚 | brainstorming | `references/skills/brainstorming/brainstorming-guide.md` |
| 规格定了，要出可执行的实施计划 | writing-plans | `references/skills/writing-plans/writing-plans-guide.md` |
| 按计划逐任务实现（控制上下文） | executing-plans | `references/skills/executing-plans/executing-plans-guide.md` |
| 派子代理逐任务开发并双阶段评审（推荐） | subagent-driven-development | `references/skills/subagent-driven-development/subagent-driven-development-guide.md` |
| 写代码 / 修 bug 的红绿循环 | test-driven-development | `references/skills/test-driven-development/test-driven-development-guide.md` |
| 难 bug、性能回归、系统化排查 | systematic-debugging | `references/skills/systematic-debugging/systematic-debugging-guide.md` |
| 要人评审你的改动 | requesting-code-review | `references/skills/requesting-code-review/requesting-code-review-guide.md` |
| 收到评审意见后怎么处理 | receiving-code-review | `references/skills/receiving-code-review/receiving-code-review-guide.md` |
| 多个互不依赖的任务并行开代理 | dispatching-parallel-agents | `references/skills/dispatching-parallel-agents/dispatching-parallel-agents-guide.md` |
| 多分支并行、隔离工作区 | using-git-worktrees | `references/skills/using-git-worktrees/using-git-worktrees-guide.md` |
| 分支收尾：合并 / PR / 清理 | finishing-a-development-branch | `references/skills/finishing-a-development-branch/finishing-a-development-branch-guide.md` |
| 宣称完成之前必须验证 | verification-before-completion | `references/skills/verification-before-completion/verification-before-completion-guide.md` |
| 写新技能 / 改技能 | writing-skills | `references/skills/writing-skills/writing-skills-guide.md` |
| 这套方法论本身出问题时的自检 | diagnosing-superpowers | `references/skills/diagnosing-superpowers/diagnosing-superpowers-guide.md` |

## 加载规则

1. 只加载当前任务需要的那一个子技能全文，不要一次全读。
2. 子技能内部的相对路径（如 `scripts/`、`references/`、`*-prompt.md`）**相对于它所在目录**解析，即 `references/skills/<name>/`。
3. 原文写 `superpowers:<name>` 的，等于「加载上表对应文件」。
4. 与本机已有技能冲突时：本机 `brainstorming` / `test-driven-development` / `subagent-driven-development` 是中文改编版，**未被本套件覆盖**；需要上游原文语义时用本套件的子技能，需要中文精简版时用本机原技能。
5. 上游更新：重新从 GitHub 拉取后按本结构重建，不手工改子技能正文。

## 边界

- 这套东西管「怎么把代码做对」，不管具体技术栈（技术细节走 code-engineering / 各语言技能）。
- 不适用于：纯文档、纯设计、纯查询、非工程类闲聊。
