# 资源迁移说明 · ppt-agent-akxan

> 2026-09-27 技艺修复时补入。

## 背景
本技能（`ppt-agent-akxan`）是 **ppt-agent 的旧版中文变体**（6 步 pipeline + 26 风格）。
其上游 `sunbigfly/ppt-agent-skills` 已升级到 **v4.1**（P0–P5 + subagent 架构），目录结构随之重构。

## 已补入（来自上游 v4.1 完整包）
`references/` 下的 `charts/ blocks/ layouts/ page-templates/ playbooks/ principles/ prompts/ design-runtime/ styles/` 与 `scripts/`（16 个）、`assets/` 均已补入。

## 仍缺的文件（旧版特有，上游已不再提供）
以下 13 项是本技能 SKILL.md 引用的**旧版结构**文件，在当前上游包中不存在同名文件：

| 旧引用 | 现状 / 替代 |
|---|---|
| `references/styles/index.md` | 上游改为 `references/styles/README.md`（已存在） |
| `references/styles/{light,dark,vibrant,cultural,natural}.md` | 上游改为具体风格名（`blue-white.md` / `dark-tech.md` …，已存在） |
| `references/charts/index.md` | 上游改为 `references/charts/README.md`（已存在） |
| `references/prompts.md`（单文件） | 上游改为 `references/prompts/`（目录，已存在） |
| `references/bento-grid.md` | 上游对应 `references/layouts/`（已存在） |
| `references/typography.md` / `method.md` / `style-system.md` / `pipeline-compat.md` | 上游 v4.1 已移除，无对应 |

## 使用建议
- **主干可用**：SKILL.md + scripts + 大部分 references 已就位。
- **遇旧引用缺失时**：按上表用上游实际文件替代，或改走完整版 `ppt-agent-sunbigfly`（v4.1）。
- 若需完整旧版资源，需找到 akxan 旧仓库（当前 GitHub 未检索到）。
