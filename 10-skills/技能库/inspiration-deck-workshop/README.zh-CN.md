# 灵感演示工坊

灵感演示工坊是一个面向本地 Agent 的跨平台 HTML 演示文稿工具包。它使用静态 HTML/CSS/JS 作为 deck 核心，并通过 Node CLI、PowerShell 和 Bash 提供新建、校验、manifest 生成以及 PNG/PDF 导出能力。

第一阶段目标：

- 静态 HTML deck
- 键盘翻页
- 基础主题
- Starter 模板
- Node CLI
- Windows/macOS 脚本入口
- 结构校验
- manifest 生成
- PNG/PDF 导出

许可证策略：第一阶段暂不声明开源许可证。

注意：`package.json` 中的 npm scripts 会在 Phase 0 Task 3 添加 CLI 后变为可用。在此之前，Task 1 只建立项目元数据和脚手架目录。

## 快速开始

以下命令会在 Phase 0 Task 3 添加 CLI 后变为可执行；Task 1 阶段只记录预期接口。

```powershell
node .\tools\cli.mjs doctor
node .\tools\cli.mjs new my-demo --template starter --theme clear-board
node .\tools\cli.mjs validate .\examples\my-demo --write-manifest
```

## Phase 0 验证

运行：

```powershell
node tools/cli.mjs doctor
node test/validate-smoke.mjs
node tools/cli.mjs validate templates/starter --write-manifest
node tools/cli.mjs validate examples/demo --write-manifest
```

验证通过后，确认两个 manifest 文件存在：

```powershell
Test-Path .\templates\starter\manifest.json
Test-Path .\examples\demo\manifest.json
```

## Phase 1A 验证

Phase 1A 提供 15 个内置主题，并在 `templates/theme-showcase/index.html` 中提供主题预览页。该预览 deck 共 16 页：1 页封面，加 15 页主题预览。

运行：

```powershell
node tools/cli.mjs doctor
node test/validate-smoke.mjs
node test/themes-smoke.mjs
node tools/cli.mjs list themes
node tools/cli.mjs validate templates/starter --write-manifest
node tools/cli.mjs validate templates/theme-showcase --write-manifest
npm test
npm run test:themes
```

如需做浏览器 smoke check，可从仓库根目录启动本地静态服务器：

```powershell
python -m http.server 54124 --bind 127.0.0.1
```

然后打开 `http://127.0.0.1:54124/templates/theme-showcase/index.html`，检查键盘翻页、概览模式，以及不同主题预览页之间的主题样式切换。

## 主题预览

打开 `templates/theme-showcase/index.html` 可以浏览 15 个内置主题。使用方向键翻页，每一页会自动切换到对应主题。

## 布局预览

打开 `templates/layout-showcase/index.html` 可浏览 15 个单页布局；独立布局可从 `templates/layouts/<layout-id>/index.html` 打开用作复制起点。

## Phase 1B 验证

Phase 1B 增加 15 个单页布局、`templates/layout-showcase/index.html` 布局预览页和 layout smoke test。

运行：
```powershell
node test/layouts-smoke.mjs
node tools/cli.mjs list layouts
node tools/cli.mjs validate templates/layout-showcase --write-manifest
```

浏览器 smoke check 可从仓库根目录启动本地静态服务，并打开 `http://127.0.0.1:54125/templates/layout-showcase/index.html`。检查 16 页布局预览、键盘翻页、概览模式，以及每个布局页的 `data-title` 是否互不重复。

## Phase 1C 验证

Phase 1C 完成 6 个可复制的 deck 模板，位于 `templates/decks/`：`tech-talk`、`business-report`、`product-launch`、`social-carousel`、`course-module` 和 `proposal-pitch`。可以用以下命令从任意模板新建 deck：

```powershell
node tools/cli.mjs new my-deck --template <deck-id>
```

查看可用 deck 模板：

```powershell
node tools/cli.mjs list decks
```

运行 Phase 1C smoke suite：

```powershell
node tools/cli.mjs doctor
node test/validate-smoke.mjs
node test/themes-smoke.mjs
node test/layouts-smoke.mjs
node test/decks-smoke.mjs
node tools/cli.mjs list themes
node tools/cli.mjs list layouts
node tools/cli.mjs list decks
npm test
npm run test:themes
npm run test:layouts
npm run test:decks
```

manifest 生成仍然是显式操作。只有在刷新确定性的模板产物时使用 `--write-manifest`；普通 `validate` 保持非写入行为。Phase 1C 不承诺 PPTX 导出、画布编辑或导出工作流。

浏览器 smoke check 可从仓库根目录启动本地静态服务，并至少检查 `templates/decks/tech-talk/index.html` 和 `templates/decks/social-carousel/index.html`。确认初始渲染、键盘翻页、`O` 概览模式和 `N` 备注浮层行为；`tech-talk` 包含演讲备注，`social-carousel` 不应暴露备注内容。

## Phase 1D 验证

Phase 1D 增加 15 个 CSS 动画、5 个轻量 HTML Canvas FX，以及两个展示 deck：

- `templates/animation-showcase/index.html`
- `templates/fx-showcase/index.html`

运行 Phase 1D closeout 验证：

```powershell
node tools/cli.mjs doctor
node test/validate-smoke.mjs
node test/themes-smoke.mjs
node test/layouts-smoke.mjs
node test/decks-smoke.mjs
node test/animations-smoke.mjs
node test/fx-smoke.mjs
node tools/cli.mjs list templates
node tools/cli.mjs validate templates/animation-showcase --write-manifest
node tools/cli.mjs validate templates/fx-showcase --write-manifest
npm test
npm run test:themes
npm run test:layouts
npm run test:decks
npm run test:animations
npm run test:fx
```

浏览器 smoke check 时，从仓库根目录启动本地静态服务，打开 `templates/animation-showcase/index.html` 和 `templates/fx-showcase/index.html`，确认 ArrowRight 翻页、`O` 概览、当前页 CSS 动画重新触发、FX canvas 只出现在当前 FX 页面，并且没有控制台错误。

Canvas FX 是 deck 内部使用的轻量 HTML canvas 效果，不是独立视觉伴随应用。Phase 1D 不承诺 PPTX 导出，也不新增导出工作流。

## Phase 1E 验证

Phase 1E 增加浏览器环境诊断、PNG 导出、PDF 导出，以及 Windows/macOS wrapper 覆盖。

运行 closeout 验证：

```powershell
node tools/cli.mjs doctor
node test/validate-smoke.mjs
node test/themes-smoke.mjs
node test/layouts-smoke.mjs
node test/decks-smoke.mjs
node test/animations-smoke.mjs
node test/fx-smoke.mjs
node test/doctor-smoke.mjs
node test/export-smoke.mjs
node test/script-smoke.mjs
node tools/cli.mjs list templates
npm test
npm run test:themes
npm run test:layouts
npm run test:decks
npm run test:animations
npm run test:fx
npm run test:doctor
npm run test:export
npm run test:scripts
```

`doctor` 会报告 Node、平台、Playwright 可用性、Chrome/Edge 检测结果，以及路径是否包含空格或非 ASCII 字符。导出需要本机可检测到 Chrome/Edge 或等效 Chromium 可执行文件。

导出 PNG：

```powershell
node tools/cli.mjs export templates/starter --format png --out dist/starter-png
```

导出 PDF：

```powershell
node tools/cli.mjs export templates/starter --format pdf --out dist/starter.pdf
```

也可以使用 wrapper：

```powershell
.\scripts\export.ps1 templates/starter -Format png -Out dist/starter-png
.\scripts\export.ps1 templates/starter -Format pdf -Out dist/starter.pdf
.\scripts\validate.ps1 templates/starter
.\scripts\new-deck.ps1 demo -Template starter -Theme clear-board
```

```bash
./scripts/export.sh templates/starter --format png --out dist/starter-png
./scripts/export.sh templates/starter --format pdf --out dist/starter.pdf
./scripts/validate.sh templates/starter
./scripts/new-deck.sh demo --template starter --theme clear-board
```

普通 `validate` 仍保持非写入；只有在明确刷新 manifest 时才使用 `--write-manifest`。Phase 1E 不实现 PPTX 导出、云导出或独立伴随应用。

## Phase 2A 视觉升级预览

Phase 2A 增加高级视觉套装：8 个高级主题、10 个高级布局、更明显的动画工具，以及 `templates/visual-showcase/index.html`。

运行：

```powershell
npm run test:themes
npm run test:layouts
npm run test:animations
npm run test:visual
node tools/cli.mjs validate templates/visual-showcase
node tools/cli.mjs export templates/visual-showcase --format png --out dist/phase-2a-preview/visual-showcase
```

预览导出只用于审美验收，除非明确决定保留，否则不要提交到 git。

## Phase 2B-A 完整 Deck 模板升级

Phase 2B-A 升级 `templates/decks/` 下的 6 套完整 deck 模板，让它们使用 Phase 2A premium 视觉系统。

运行：

```powershell
npm run test:decks
node tools/cli.mjs validate templates/decks/tech-talk
node tools/cli.mjs validate templates/decks/business-report
node tools/cli.mjs validate templates/decks/product-launch
node tools/cli.mjs validate templates/decks/proposal-pitch
node tools/cli.mjs validate templates/decks/course-module
node tools/cli.mjs validate templates/decks/social-carousel
```

预览导出只用于评审，除非明确决定保留，否则不要提交到 git。

## Phase 2B-B 场景模板扩展包

Phase 2B-B 在 `templates/decks/` 下新增 4 套完整场景 deck 模板：`project-roadmap`、`research-brief`、`workshop-playbook` 和 `campaign-review`。

运行：

```powershell
node tools/cli.mjs list decks
npm run test:decks
node tools/cli.mjs validate templates/decks/project-roadmap
node tools/cli.mjs validate templates/decks/research-brief
node tools/cli.mjs validate templates/decks/workshop-playbook
node tools/cli.mjs validate templates/decks/campaign-review
```

预览导出只用于评审，除非明确决定保留，否则不要提交到 git。

## Phase 2C 客户展示与资产总览

Phase 2C 增加一个面向客户评审的静态资产总览生成器，用于展示现有资产库：10 套完整 deck、23 套主题配色、25 个单页布局、21 套 CSS 动画和 5 套 Canvas FX。

生成展示目录：

```powershell
node tools/build-catalog-preview.mjs --out dist/phase-2c-catalog
node tools/build-catalog-preview.mjs --out dist/phase-2c-catalog --export-previews
```

运行检查：

```powershell
npm run test:catalog
npm run test:decks
npm run test:themes
npm run test:layouts
npm run test:animations
npm run test:fx
```

生成的 catalog 只用于评审；除非项目所有者明确要求打包，否则不要提交到 git。

## Phase 2D 客户验收交付包

Phase 2D 在 Phase 2C 资产总览的基础上增加一个本地静态客户验收包。它包含验收首页、客户验收清单、中文说明文档、交付 manifest，以及嵌入的 catalog 预览。

打开 `templates/theme-animation-gallery/index.html` 可以在一个完整 HTML 页面里查看全部 23 套主题及 CSS 动画效果。

生成交付包：

```powershell
node tools/build-client-delivery.mjs --out dist/phase-2d-client-package
node tools/build-client-delivery.mjs --out dist/phase-2d-client-package --export-previews
```

运行检查：

```powershell
npm test
npm run test:delivery
npm run test:catalog
npm run test:decks
npm run test:themes
npm run test:layouts
npm run test:animations
npm run test:fx
npm run test:doctor
npm run test:export
npm run test:scripts
npm run test:visual
npm run test:theme-gallery
```

打开 `dist/phase-2d-client-package/index.html` 可查看客户验收包。生成的交付包只用于本地评审；除非项目所有者明确要求打包样例，否则不要提交到 git。

Phase 2D 不新增 PPTX 导出、云端发布、独立伴随应用、模板市场、账号系统、协作功能、在线分享或许可证变更。
