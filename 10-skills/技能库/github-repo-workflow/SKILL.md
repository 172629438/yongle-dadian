---
name: github-repo-workflow
description: '从 GitHub 取仓库并在已有代码上迭代：拉取更新、浅克隆控体积、fork 与 PR、私有库认证、提交与回推规范。触发：拉代码、克隆仓库、在项目基础上改、fork 提 PR、提交代码、准备发版。不用于本地代码理解、纯本地重构、CI/CD 搭建。'
default-enabled: true
---

# GitHub Repo Workflow — 从远端取代码，在已有基础上改

## 定位

代码任务的**来源与同步**层。管三件事：代码从哪来、本地副本怎么保持最新、改完怎么回去。

- 上游（来源）：用户给的 URL / `owner/repo`，或 `gh search`
- 下游（理解）：交给 `codebase-navigator` 建架构地图
- 下游（执行）：小改自己动，大改派 `code-agent`（Claude Code CLI）或 `dsh-bridge`（DeepSeek Harness）
- 下游（回推）：`git push` / `gh pr create`

**铁律**：不凭记忆想象的代码动手。先拿到真实代码，再改。

## 前置条件（已就绪，勿重复折腾）

- `gh` 已装且已登录（token 带 `repo` 权限 → 私有库可拉）
- `git` 已装
- 这台机器的出口 IP **匿名** GitHub 额度可能已耗尽 → **一律走 gh 认证**，不要裸 `curl` 访问 GitHub

一行验证：
```
gh auth status
```

> 文档里的 `%REPOS%` 是路径符号，**实际执行时必须替换成真实路径**（cmd/PowerShell 会把 `%...%` 当变量展开）。真实值见下。

## 路径约定

| 用途 | 落点 | 说明 |
|---|---|---|
| 只读参考副本 | `C:\Users\LENOVO\.hanako\repos\<owner>__<repo>` | 浅克隆，看完可清 |
| 长期工作副本 | 用户指定（`%WORKBENCH%\...` 或 `%PROJ:<名>%`） | 完整克隆 + 分支 |
| 一次性试验 | 当前工作区 `_tmp\tests\` | 用完即删 |

- 仓库缓存根：`C:\Users\LENOVO\.hanako\repos`（金轮自用区，不污染小老板工作台）
- 命名统一 `<owner>__<repo>`，避免不同作者同名仓库撞车
- 首次使用若目录不存在，先创建

## 三种形态（先判形态，再动手）

### A. 只读参考 —— 学实现 / 找轮子

```
git clone --depth 1 https://github.com/<owner>/<repo>.git "C:\Users\LENOVO\.hanako\repos\<owner>__<repo>"
```

- 只要最新快照 → `--depth 1`
- 超大仓库（linux 内核 / chromium）改用稀疏检出：
  ```
  git clone --filter=blob:none --sparse https://github.com/<owner>/<repo>.git <目标>
  git -C <目标> sparse-checkout set <子目录>
  ```

### B. 工作副本 —— 在自己/指定的项目上迭代

```
git clone https://github.com/<owner>/<repo>.git "<目标目录>"
git -C "<目标目录>" fetch --all --prune
git -C "<目标目录>" status
git -C "<目标目录>" pull --ff-only
```

- 动手前开分支：`git -C <目录> switch -c feat/<描述>`
- 有未提交改动时**禁止** pull / reset / checkout，先 stash 或提交

### C. fork + PR —— 给别人的开源项目提改动

```
gh repo fork <owner>/<repo> --clone --remote
cd <目录>
git switch -c fix/<描述>
git add -A
git commit -m "<类型>: <描述>"
git push -u origin fix/<描述>
gh pr create --fill
```

- push 目标永远是**自己的 fork**，不打上游分支
- 无 fork / 无推送权限时如实报告，不硬闯

## 命令速查

```
gh repo view <owner>/<repo>                          # 仓库信息
gh search repos <关键词> --limit 10                  # 找仓库
gh repo list <用户> --limit 30                        # 列某人的仓库
gh api repos/<owner>/<repo> --jq '.default_branch,.language,.pushed_at'
git -C <目录> log --oneline -10                       # 最近提交
git -C <目录> remote -v                               # 远端配置
git -C <目录> switch -c <分支>                        # 开分支
```

## 工作流（六步）

1. **定位** — 确认 `owner/repo`：用户给 URL / 名字，或 `gh search` 找
2. **判形态** — 只读参考 / 工作副本 / fork+PR
3. **拉取** — 按形态选命令，落到约定路径
4. **理解** — 切 `codebase-navigator` 建心理地图，别上手就逐行读
5. **改** — 小改自己动；大改派 `code-agent` 或 `dsh-bridge`
6. **验证 + 回推** — 本地跑测试/构建；需要时按下方《提交与回推规范》commit → push → PR

## 提交与回推规范

回推阶段（commit → push → PR）的写作规范。commit 是与远端同步的交接点，格式统一才可被 changelog / PR 复用。

### Commit Message

```
<type>(<scope>): <subject>

[body]

[footer]
```

| type | 含义 |
|---|---|
| feat | 新功能 |
| fix | 修 bug |
| refactor | 重构（不改变行为） |
| perf | 性能优化 |
| docs | 文档 |
| test | 测试 |
| chore | 杂项（依赖、构建、配置） |
| style | 格式（不影响代码运行） |

规则：
- subject ≤ 50 字符，祈使语气，不加句号
- body 解释 what + why，不是 how
- footer：`BREAKING CHANGE:` 或 `Closes #123`

强制约束：
- **MUST** type 从 8 种中选——不允许自创
- **MUST** scope 用小写英文——不允许中文 scope
- **MUST** 破坏性变更标注 `BREAKING CHANGE:`——不标注 = 假定兼容
- **NEVER** 一个 commit 包含无关变更——feat 和 fix 分开 commit
- **NEVER** commit 包含 secrets/token/密码

示例：
```
feat(ess-calc): add multi-season weighted optimization

Replace single typical-day calculation with summer/winter/transitional
weighted average. Improves accuracy by ~20% for projects with seasonal
load variation. Adds --billing flag for demand vs capacity mode.

Closes #42
```

### 分支命名

| 分支 | 用途 |
|---|---|
| main | 生产就绪 |
| develop | 集成 |
| feat/<name> | 新功能 |
| fix/<name> | 修 bug |
| refactor/<name> | 重构 |

合并前：测试绿 + review 过 + 无冲突。

### Changelog 生成

从 git log 提取：
```bash
git log --oneline --since="2026-06-01" --format="%s"
```

分组模板：
```markdown
# Changelog — vX.Y.Z (YYYY-MM-DD)

## Features
- feat(scope): description

## Fixes
- fix(scope): description

## Refactors
- refactor(scope): description

## Breaking Changes
- description + migration guide
```

### Release Note

```markdown
# vX.Y.Z 发版说明

## 新增
- 

## 修复
- 

## ⚠ 破坏性变更
- 

## 升级指南
1. 
```

## 硬边界

- **不硬闯**：push 别人仓库要权限，没有就 fork；账号级授权是硬墙，如实报告
- **不裸连**：匿名额度可能已空，走 gh 认证
- **不撑爆磁盘**：大仓库必须浅克隆或稀疏检出
- **不覆盖本地改动**：工作副本 pull 前先 `status`
- **不留垃圾**：临时克隆进 `_tmp/`，收尾清理

## 反模式

| 反模式 | 正确做法 |
|---|---|
| 凭记忆改代码 | 先拉真实代码 |
| 全量克隆巨型仓库 | `--depth 1` / 稀疏检出 |
| 直接 pull 覆盖未提交改动 | 先 `git status` |
| 改完 push 到上游 origin | 走 fork + PR |
| 裸 `curl` 访问 GitHub API | 用 `gh api`（走认证） |

---

> **以下章节于 2026-10-19 自另一台 Hana 的同名技能并入**（来源：`hana-asset-pack-20261019/01-skills/github-repo-workflow/SKILL.md`），原文未改；用于补齐本机版本缺失的判据与边界。

## 前置条件（2026-10-16 实测修订）

- `git` 已装；**匿名 `git clone --depth 1` 实测可用**（公开仓库采集默认走此路径）
- **`gh` 当前不存在**（PATH / `%HANAKO%\tools\gh\bin\gh.exe` / 全树搜索均无）——只读不受影响；写操作（push / PR / fork）需先安装 gh 并登录（token 带 `repo` 权限 → 私有库可拉）
- 历史注记：旧版称"gh 已装且已登录、匿名额度可能耗尽"——随环境变化已不成立；如遇 GitHub 限流，如实报告再择路

一行验证：
```
git --version
gh auth status   # 若"找不到命令" → 确认 gh 未安装（预期）
```

> 文档里的 `%REPOS%` 是路径符号，**实际执行时必须替换成真实路径**（cmd/PowerShell 会把 `%...%` 当变量展开）。真实值见下。
