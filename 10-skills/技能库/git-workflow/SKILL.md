---

name: git-workflow
description: "Git 流程自动化：提交规范、分支管理、变更日志、发布说明。触发：提交代码、写commit message、管理分支、生成changelog、准备发版。 Git workflow automation — commit conventions, branch management, changelogs, release notes. Triggers when committing code, writing commit messages, managing branches, generating changelogs, or preparing releases. Do NOT use for non-Git projects, code review (use code-review-and-quality), or CI/CD setup (use cicd-pipeline)."
license: MIT
default-enabled: true
---

# Git Workflow · 提交规范 + 分支管理 + Changelog

## Commit Message 规范

```
<type>(<scope>): <subject>

[body]

[footer]
```

| type | 含义 |
|------|------|
| feat | 新功能 |
| fix | 修 bug |
| refactor | 重构（不改变行为） |
| perf | 性能优化 |
| docs | 文档 |
| test | 测试 |
| chore | 杂项（依赖、构建、配置） |
| style | 格式（不影响代码运行） |

### 规则
- subject ≤ 50 字符，祈使语气，不加句号
- body 解释 what + why，不是 how
- footer: `BREAKING CHANGE:` 或 `Closes #123`

### 强制约束
- **MUST** type 从 8 种中选——不允许自创
- **MUST** scope 用小写英文——不允许中文 scope
- **MUST** 破坏性变更标注 `BREAKING CHANGE:`——不标注 = 假定兼容
- **NEVER** 一个 commit 包含无关变更——feat 和 fix 分开 commit
- **NEVER** commit 包含 secrets/token/密码

### 示例
```
feat(ess-calc): add multi-season weighted optimization

Replace single typical-day calculation with summer/winter/transitional
weighted average. Improves accuracy by ~20% for projects with seasonal
load variation. Adds --billing flag for demand vs capacity mode.

Closes #42
```

---

## 分支策略

| 分支 | 用途 |
|------|------|
| main | 生产就绪 |
| develop | 集成 |
| feat/<name> | 新功能 |
| fix/<name> | 修 bug |
| refactor/<name> | 重构 |

合并前: 测试绿 + review 过 + 无冲突

---

## Changelog 生成

从 git log 自动提取:
```bash
git log --oneline --since="2026-06-01" --format="%s"
```

分组模板:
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

---

## Release Note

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