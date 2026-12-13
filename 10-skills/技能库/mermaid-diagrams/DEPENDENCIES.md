# 依赖与环境 · mermaid-diagrams

> 本文件由 `tools/gen_deps_md.py` 从 `_deps.json` 生成。改了技能内容要重跑 `python tools/deps_scan.py && python tools/gen_deps_md.py`。

**判定：需要系统工具。** 缺了它命令会「不是内部或外部命令」，技能里的调用全部失效。

## Node 包

| 包 | 装法 |
|---|---|
| `@mermaid-js/mermaid-cli` | `npm i -g @mermaid-js/mermaid-cli`（或项目内 `npm i @mermaid-js/mermaid-cli`） |

> 全局装的包要能被 `npx` 找到；找不到时先跑 `npm root -g` 看全局路径在不在 PATH 里。

## 系统工具

| 工具 | 用途 | Windows | macOS | Linux |
|---|---|---|---|---|
| `puppeteer` | Node 浏览器自动化 | `npm i puppeteer（自带 Chromium）` | `同左` | `同左` |

> 装完要开新终端（PATH 才会刷新）。Windows 上用 `where <工具>`、macOS/Linux 用 `which <工具>` 确认。

## 判定依据（抓到的原文片段）

- `SKILL.md npm install: @mermaid-js/mermaid-cli`
- `SKILL.md 安装语境/命令: puppeteer`

> 这些是机器抓出来的，可能含误报。**如果你实际跑起来不缺这项，以实际为准**，并把误报反馈到 `tools/deps_scan.py`。
