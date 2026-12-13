# Skill 安装与使用说明

本文面向需要安装和试用“灵感演示工坊”的使用者。它说明如何把本项目作为 Codex Skill 使用，以及如何生成第一份可验证的 HTML 演示样片。

## 1. 项目定位

灵感演示工坊是一套本地 HTML 演示文稿工具包。它通过模板、主题、动效、CLI 校验和导出流程，把演示内容组织成可在浏览器打开的静态页面。

适合用于：

- 企业汇报
- 产品发布
- 咨询提案
- 课程课件
- 调研简报
- 工作坊手册
- 社媒图文型演示

## 2. 安装为 Codex Skill

把整个 `灵感演示工坊` 文件夹放入 Codex skills 目录，目录内必须保留 `SKILL.md`。

推荐目录形态：

```text
<CODEX_HOME>/skills/inspiration-deck-workshop/
  SKILL.md
  assets/
  templates/
  tools/
  scripts/
  examples/
  package.json
```

如果不确定 `CODEX_HOME` 在哪里，可以先在本地项目目录中直接运行命令试用；确认流程后再复制到 skills 目录。

## 3. 基础环境

需要 Node.js 18 或更高版本。

检查环境：

```powershell
node --version
npm --version
```

检查项目状态：

```powershell
node tools/cli.mjs doctor
```

## 4. 查看可用模板和主题

```powershell
node tools/cli.mjs list decks
node tools/cli.mjs list themes
node tools/cli.mjs list layouts
```

常用 deck 模板：

- `business-report`：商业或项目汇报
- `product-launch`：产品发布
- `proposal-pitch`：提案或路演
- `course-module`：课程模块
- `research-brief`：调研简报
- `workshop-playbook`：工作坊手册

常用主题：

- `clear-board`：清爽白板
- `data-brief`：数据简报
- `platinum-launch`：铂金发布
- `black-gold-stage`：黑金舞台
- `editorial-luxe`：高级刊物
- `vivid-pop`：鲜活品牌

## 5. 生成第一份演示样片

```powershell
node tools/cli.mjs new client-demo --template product-launch --theme platinum-launch
```

生成后会得到：

```text
examples/client-demo/
  index.html
  deck.meta.json
```

打开 `examples/client-demo/index.html` 即可在浏览器中查看。

## 6. 校验样片

```powershell
node tools/cli.mjs validate examples/client-demo --write-manifest
```

校验通过后会生成：

```text
examples/client-demo/manifest.json
```

交付前至少确认：

- `ok` 为 `true`
- slide 数量符合预期
- `manifest.json` 已生成
- 浏览器中第一页能正常显示

## 7. 导出 PNG 或 PDF

导出 PNG：

```powershell
node tools/cli.mjs export examples/client-demo --format png --out dist/client-demo
```

导出 PDF：

```powershell
node tools/cli.mjs export examples/client-demo --format pdf --out dist/client-demo.pdf
```

如果本机缺少浏览器自动化环境，导出命令可能不可用；这不影响 HTML 版本的生成和校验。

## 8. 预览主题与动效

主题动效展示厅：

```text
templates/theme-animation-gallery/index.html
```

线上预览：

https://zjsthmjialin.github.io/theme-motion-showroom-preview/

这个页面用于快速查看不同主题和动画组合的真实效果。

## 9. 推荐工作流

1. 明确演示目标、受众和页数。
2. 选择最接近场景的 deck 模板。
3. 选择主题。
4. 生成 deck。
5. 修改 `index.html` 中的真实内容。
6. 写入或保留 speaker notes。
7. 运行 validate 并生成 manifest。
8. 浏览器检查真实页面。
9. 需要时导出 PNG 或 PDF。

## 10. 交付给他人时

建议同时提供：

- 项目文件夹
- 一份已验证示例 deck
- `docs/skill-delivery-checklist.md`
- 线上主题动效展示厅链接
- 最小命令示例

不要把临时截图、历史输出、调试产物作为正式交付内容。
