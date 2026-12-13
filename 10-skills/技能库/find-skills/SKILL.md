---

name: find-skills
description: "技能发现与安装助手，用于扩展 agent 能力。触发：用户问「怎么做X」「有没有做X的技能」「你能做X吗」，或表达想扩展能力。不用于：已有技能覆盖的任务、一次性简单操作、用户想创建新技能（走 skill-creator）。英文触发：\"how do I do X\", \"is there a skill for X\", \"can you do X\"。"
default-enabled: false
---

# 查找技能

# Find Skills

此技能帮助你从开放 agent 技能生态中发现和安装技能。

This skill helps you discover and install skills from the open agent skills ecosystem.

## 何时使用此技能

## When to Use This Skill

在以下情况使用此技能：

Use this skill when the user:

- 问"我怎么实现 X"，而 X 可能是有现成技能的常见任务
- Asks "how do I do X" where X might be a common task with an existing skill
- 说"帮我找个 X 的技能"或"有没有做 X 的技能"
- Says "find a skill for X" or "is there a skill for X"
- 问"你能做 X 吗"，而 X 是某种专业能力
- Asks "can you do X" where X is a specialized capability
- 对扩展 agent 能力表现出兴趣
- Expresses interest in extending agent capabilities
- 想搜索工具、模板或工作流
- Wants to search for tools, templates, or workflows
- 提到希望在某个特定领域（设计、测试、部署等）获得帮助
- Mentions they wish they had help with a specific domain (design, testing, deployment, etc.)

## 什么是 Skills CLI？

## What is the Skills CLI?

Skills CLI（`npx skills`）是开放 agent 技能生态的包管理器。技能是模块化的包，通过专门的知识、工作流和工具来扩展 agent 的能力。

The Skills CLI (`npx skills`) is the package manager for the open agent skills ecosystem. Skills are modular packages that extend agent capabilities with specialized knowledge, workflows, and tools.

**核心命令：**

**Key commands:**

- `npx skills find [query]` - 交互式或按关键字搜索技能
- `npx skills find [query]` - Search for skills interactively or by keyword
- `npx skills add <package>` - 从 GitHub 或其他来源安装技能
- `npx skills add <package>` - Install a skill from GitHub or other sources
- `npx skills check` - 检查技能更新
- `npx skills check` - Check for skill updates
- `npx skills update` - 更新所有已安装的技能
- `npx skills update` - Update all installed skills

**浏览技能：** https://skills.sh/

**Browse skills at:** https://skills.sh/

## 如何帮助用户查找技能

## How to Help Users Find Skills

### 第一步：理解用户需求

### Step 1: Understand What They Need

当用户寻求帮助时，识别以下内容：

When a user asks for help with something, identify:

1. 领域（如 React、测试、设计、部署）
1. The domain (e.g., React, testing, design, deployment)
2. 具体任务（如编写测试、创建动画、审查 PR）
2. The specific task (e.g., writing tests, creating animations, reviewing PRs)
3. 这项任务是否足够常见，可能存在对应技能
3. Whether this is a common enough task that a skill likely exists

### 第二步：先查看排行榜

### Step 2: Check the Leaderboard First

在执行 CLI 搜索之前，先查看 [skills.sh 排行榜](https://skills.sh/)，看看该领域是否已存在知名技能。排行榜按总安装量排名，展示最受欢迎、经过实战检验的技能。

Before running a CLI search, check the [skills.sh leaderboard](https://skills.sh/) to see if a well-known skill already exists for the domain. The leaderboard ranks skills by total installs, surfacing the most popular and battle-tested options.

例如，Web 开发领域的顶级技能包括：

For example, top skills for web development include:

- `vercel-labs/agent-skills` — React、Next.js、Web 设计（各 100K+ 安装量）
- `vercel-labs/agent-skills` — React, Next.js, web design (100K+ installs each)
- `anthropics/skills` — 前端设计、文档处理（100K+ 安装量）
- `anthropics/skills` — Frontend design, document processing (100K+ installs)

### 第三步：搜索技能

### Step 3: Search for Skills

如果排行榜未能覆盖用户的需求，执行 find 命令：

If the leaderboard doesn't cover the user's need, run the find command:

```bash
npx skills find [query]
```

例如：

For example:

- 用户问"怎么让 React 应用更快？" → `npx skills find react performance`
- User asks "how do I make my React app faster?" → `npx skills find react performance`
- 用户问"能帮我做 PR 审查吗？" → `npx skills find pr review`
- User asks "can you help me with PR reviews?" → `npx skills find pr review`
- 用户说"我需要生成一份 changelog" → `npx skills find changelog`
- User asks "I need to create a changelog" → `npx skills find changelog`

### 第四步：推荐前验证质量

### Step 4: Verify Quality Before Recommending

**不要仅凭搜索结果就推荐技能。** 务必验证以下内容：

**Do not recommend a skill based solely on search results.** Always verify:

1. **安装量** — 优先选择 1K+ 安装量的技能。低于 100 的需谨慎对待。
1. **Install count** — Prefer skills with 1K+ installs. Be cautious with anything under 100.
2. **来源信誉** — 官方来源（`vercel-labs`、`anthropics`、`microsoft`）比未知作者更值得信赖。
2. **Source reputation** — Official sources (`vercel-labs`, `anthropics`, `microsoft`) are more trustworthy than unknown authors.
3. **GitHub stars** — 检查源仓库。来自 <100 stars 仓库的技能应持怀疑态度。
3. **GitHub stars** — Check the source repository. A skill from a repo with <100 stars should be treated with skepticism.

### 第五步：向用户展示选项

### Step 5: Present Options to the User

找到相关技能后，向用户展示以下信息：

When you find relevant skills, present them to the user with:

1. 技能名称及其功能
1. The skill name and what it does
2. 安装量和来源
2. The install count and source
3. 可执行的安装命令
3. The install command they can run
4. 在 skills.sh 上了解更多信息的链接
4. A link to learn more at skills.sh

示例回复：

Example response:

```
我找到了一个可能有用的技能！"react-best-practices"技能提供了
来自 Vercel 工程团队的 React 和 Next.js 性能优化指南。
（185K 安装量）

安装命令：
npx skills add vercel-labs/agent-skills@react-best-practices

了解更多：https://skills.sh/vercel-labs/agent-skills/react-best-practices
```

```
I found a skill that might help! The "react-best-practices" skill provides
React and Next.js performance optimization guidelines from Vercel Engineering.
(185K installs)

To install it:
npx skills add vercel-labs/agent-skills@react-best-practices

Learn more: https://skills.sh/vercel-labs/agent-skills/react-best-practices
```

### 第六步：提供安装帮助

### Step 6: Offer to Install

如果用户想继续，你可以帮他们安装技能：

If the user wants to proceed, you can install the skill for them:

```bash
npx skills add <owner/repo@skill> -g -y
```

`-g` 标志表示全局安装（用户级别），`-y` 跳过确认提示。

The `-g` flag installs globally (user-level) and `-y` skips confirmation prompts.

## 常见技能分类

## Common Skill Categories

搜索时，可参考以下常见分类：

When searching, consider these common categories:

| 分类            | 示例查询                                  |
| --------------- | ---------------------------------------- |
| Category        | Example Queries                          |
| Web 开发        | react, nextjs, typescript, css, tailwind |
| Web Development | react, nextjs, typescript, css, tailwind |
| 测试            | testing, jest, playwright, e2e           |
| Testing         | testing, jest, playwright, e2e           |
| DevOps          | deploy, docker, kubernetes, ci-cd        |
| DevOps          | deploy, docker, kubernetes, ci-cd        |
| 文档            | docs, readme, changelog, api-docs        |
| Documentation   | docs, readme, changelog, api-docs        |
| 代码质量        | review, lint, refactor, best-practices   |
| Code Quality    | review, lint, refactor, best-practices   |
| 设计            | ui, ux, design-system, accessibility     |
| Design          | ui, ux, design-system, accessibility     |
| 效率            | workflow, automation, git                |
| Productivity    | workflow, automation, git                |

## 高效搜索技巧

## Tips for Effective Searches

1. **使用具体关键词**："react testing"比单纯的"testing"更好
1. **Use specific keywords**: "react testing" is better than just "testing"
2. **尝试替代术语**：如果"deploy"找不到，试试"deployment"或"ci-cd"
2. **Try alternative terms**: If "deploy" doesn't work, try "deployment" or "ci-cd"
3. **查看热门来源**：很多技能来自 `vercel-labs/agent-skills` 或 `ComposioHQ/awesome-claude-skills`
3. **Check popular sources**: Many skills come from `vercel-labs/agent-skills` or `ComposioHQ/awesome-claude-skills`

## 找不到技能时

## When No Skills Are Found

如果没有找到相关技能：

If no relevant skills exist:

1. 告知用户未找到现成技能
1. Acknowledge that no existing skill was found
2. 提供用通用能力直接帮助用户完成任务的方案
2. Offer to help with the task directly using your general capabilities
3. 建议用户可以通过 `npx skills init` 创建自己的技能
3. Suggest the user could create their own skill with `npx skills init`

示例：

Example:

```
我搜索了与"xyz"相关的技能，但没有找到匹配项。
我仍然可以直接帮你完成这项任务！需要我继续吗？

如果你经常做这个，可以创建自己的技能：
npx skills init my-xyz-skill
```

```
I searched for skills related to "xyz" but didn't find any matches.
I can still help you with this task directly! Would you like me to proceed?

If this is something you do often, you could create your own skill:
npx skills init my-xyz-skill
```
