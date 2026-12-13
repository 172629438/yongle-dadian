---
name: browser-automation
description: '浏览器任务指南：何时用 browser 工具、表单交互模式、数据提取策略、反检测技巧。触发：浏览器、抓取、网页自动化、填表、截图、登录页面、点按钮、测试网页、QA测试。'
---

# Browser Automation

教授 Agent 何时以及如何正确使用浏览器工具。

> **跨通道纪律在** `%HANAKO%\docs\software-control-playbook.md`：四通道选型（内置 / hanako-web-access / twinkstar / web-shot）、用户接管清单（登录 / 验证码 / 付款）、固定收尾（文件系统回读）。本文件只管浏览器内部方法。

## 什么时候用浏览器

**必须用浏览器：**
- 页面需要 JavaScript 渲染（SPA、React/Vue 应用）
- 需要登录、填表、点击交互
- `web_fetch` 返回空内容或 403
- 需要截图或视觉验证

**不需要浏览器（用 web_fetch）：**
- 静态博客文章
- API 返回的 JSON
- 纯 HTML 文档页面
- Markdown 文档

## 可选 CLI 通道：agent-browser.exe

除内置 `browser` 工具外，本机可能装有 `agent-browser` CLI（原生 Rust，走 CDP 直连 Chrome）。**仅当 `%HANAKO%\bin\agent-browser.exe` 存在时可用**；本机实测缺失，缺失时一律改用内置 `browser` 工具（见上）。若存在，其 Chrome 位于 `C:\Users\LENOVO\.agent-browser\browsers\chrome-149.0.7827.115`。

### 与内置 browser 工具的分工

| agent-browser（CLI） | browser（内置） |
|---|---|
| CDP 直连 Chrome | Headless 浏览器 |
| `@eN` 元素引用 | `ref` number |
| 表单/截图/爬取/自动化 | 快速浏览/页面检查 |
| 适合复杂交互 | 适合简单检查 |

### CDP 直连 / @eN 操作要点

- Chrome/Chromium 经 CDP 直连，无 Playwright / Puppeteer 依赖
- 快照基于 accessibility tree，元素引用形如 `@eN`
- 与内置工具同理，每次导航/点击/输入后元素引用会过期，需重新取快照

```powershell
# 打开页面
& "%HANAKO%\bin\agent-browser.exe" open https://example.com
# 快照（含 @eN 元素引用）
& "%HANAKO%\bin\agent-browser.exe" snapshot -i
# 点击 / 输入 / 截图
& "%HANAKO%\bin\agent-browser.exe" click @e5
& "%HANAKO%\bin\agent-browser.exe" type @e3 "hello"
& "%HANAKO%\bin\agent-browser.exe" screenshot
```

优势：原生 Rust CLI（非 Node 包装）、无 Playwright/Puppeteer 依赖、accessibility-tree 快照、相比传统浏览器工具约省 93% 上下文。

## 操作模式

### 1. 导航 → 快照 → 操作循环

```
navigate(url)
  ↓
snapshot()  ← 获取元素引用 [ref=N]
  ↓
click(ref) / type(ref, text)
  ↓
snapshot()  ← 确认页面变化
  ↓
继续操作或提取结果
```

关键规则：
- **每次 navigate/click/type 后必须重新 snapshot**，元素引用会过期
- 等待页面稳定后再操作（`wait(state: "networkidle")`）
- 操作前确认目标元素存在于最新 snapshot 中

### 2. 表单填写

```markdown
1. snapshot → 确认所有表单字段的 ref
2. 逐个 type(ref, value)
3. 对下拉框用 select(ref, value)
4. 对复选框用 click(ref)
5. 最后 click 提交按钮
6. snapshot → 验证结果（成功提示/错误信息）
```

### 3. 数据提取

```javascript
// 提取结构化数据的通用模式
evaluate(`
  JSON.stringify(
    [...document.querySelectorAll('.item')].map(el => ({
      title: el.querySelector('.title')?.textContent?.trim(),
      price: el.querySelector('.price')?.textContent?.trim(),
      link: el.querySelector('a')?.href
    }))
  )
`)
```

## 反检测

- 不要在短时间内高频操作（每次操作间隔 0.5-1s）
- 不要固定操作节奏（随机化间隔）
- 遇到验证码或登录墙，停止并告知用户

## 错误处理

| 情况 | 处理 |
|------|------|
| 元素未找到 | 等待 2s 后重试一次，仍失败则 snapshot 检查页面状态 |
| 超时 | 增加 timeout 参数，检查网络连接 |
| 导航失败 | 检查 URL 格式，尝试 HTTP→HTTPS |
| 内容未加载 | `wait(state: "networkidle")` 后重试 |
