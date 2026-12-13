---
default-enabled: true
name: agent-browser
description: "浏览器自动化 CLI：导航、填表、点击、截图、抓数据、测试网页、登录站点。触发：打开网页、填表单、点按钮、截图、抓取页面数据、测试这个网页、登录网站、浏览器自动化、QA测试。 Browser automation CLI for AI agents. Use when the user needs to interact with websites, including navigating pages, filling forms, clicking buttons, taking screenshots, extracting data, testing web apps, or automating any browser task. Triggers include requests to 'open a website', 'fill out a form', 'click a button', 'take a screenshot', 'scrape data from a page', 'test this web app', 'login to a site', 'automate browser actions', or any task requiring programmatic web interaction. Also use for exploratory testing, dogfooding, QA, bug hunts, or reviewing app quality. Prefer agent-browser only when `%HANAKO%\bin\agent-browser.exe` exists; if absent, use the built-in browser tools instead."
---

# agent-browser

Fast browser automation CLI. Chrome/Chromium via CDP with
accessibility-tree snapshots and compact `@eN` element refs.

**需要**: `%HANAKO%\bin\agent-browser.exe` (v0.27.2；本机实测缺失，缺失时改用内置 browser 工具)
**Chrome**: `C:\Users\LENOVO\.agent-browser\browsers\chrome-149.0.7827.115`

## 核心工作流

```powershell
# 打开页面
& "%HANAKO%\bin\agent-browser.exe" open https://example.com

# 获取页面快照（含 @eN 元素引用）
& "%HANAKO%\bin\agent-browser.exe" snapshot -i

# 点击元素
& "%HANAKO%\bin\agent-browser.exe" click @e5

# 输入文字
& "%HANAKO%\bin\agent-browser.exe" type @e3 "hello"

# 截图
& "%HANAKO%\bin\agent-browser.exe" screenshot
```

## 与内置 browser 工具分工

| agent-browser | browser (内置) |
|---|---|
| CDP 直连 Chrome | Headless 浏览器 |
| @eN 元素引用 | ref number |
| 表单/截图/爬取/自动化 | 快速浏览/页面检查 |
| 适合复杂交互 | 适合简单检查 |

## Why agent-browser

- Fast native Rust CLI, not a Node.js wrapper
- Chrome/Chromium via CDP with no Playwright or Puppeteer dependency
- Accessibility-tree snapshots with @eN element refs for reliable interaction
- ~93% less context usage vs traditional browser tools
