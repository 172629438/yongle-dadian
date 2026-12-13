---
name: browser-act
description: >
  BrowserAct — AI Agent 专用浏览器自动化 CLI。隐身模式过反爬墙、
  自动过验证码、人工接管、并行多会话、Skill Forge 自动生成爬虫 skill。
  已安装: uv tool install browser-act-cli (v0.1.30, 94 packages)。
  触发：隐身浏览器、过验证码、反爬、多账号浏览、人工接管浏览器、
  stealth browser、browser-act、captcha solve。
---

# BrowserAct · Agent-Native Browser

## 已装组件

```bash
uv tool install browser-act-cli --python 3.12  # ✅ v0.1.30
browser-act get-skills core --skill-version 2.0.2  # 核心命令
```

⚠ API Key 未配置。需要从 browseract.com 获取 API Key 才能使用隐身浏览器和代理功能。

## 三种浏览器模式

| 模式 | 用途 | 反检测 |
|------|------|--------|
| **chrome** | 导入本地 Chrome 登录态 | ❌ headless 易被检测 |
| **chrome-direct** | 直接操控用户正在运行的 Chrome | ❌ headless 易被检测 |
| **stealth** | 隐身浏览器，指纹伪装 | ✅ headless 也不被检测 |

## 核心能力

### 隐身提取（替代 WebFetch）
```bash
browser-act stealth-extract <url> --content-type markdown
browser-act stealth-extract <url> --dynamic-proxy <region>
```

### 完整浏览器交互
```bash
browser-act --session s1 browser open <browser-id> <url>
browser-act --session s1 state          # 获取可交互元素
browser-act --session s1 click 3        # 点击
browser-act --session s1 input 2 "text"  # 输入
browser-act --session s1 get markdown   # 提取内容
browser-act --session s1 solve-captcha  # 自动过验证码
browser-act --session s1 remote-assist --objective "..."  # 人工接管
browser-act session close s1            # 关闭会话
```

### 并行多会话
```bash
browser-act --session s1 browser open b1 url1 &
browser-act --session s2 browser open b1 url2 &  # 同浏览器，独立窗口
```

## 与已有工具对比

| 场景 | 用什么 |
|------|--------|
| 无反爬的普通网页 | HanaAgent browser 或 web_fetch |
| 需要 Chrome CDP 控制 | agent-browser |
| **有反爬/验证码/需登录/需隐身** | **browser-act** |
| 并行多账号操作 | browser-act stealth 多浏览器 |

## 边界

- API Key 未配置时，隐身浏览器和代理功能不可用
- chrome/chrome-direct 模式不需要 API Key
- 首次使用前需 `browser-act get-skills advanced` 学习浏览器创建和管理
- 不可自动执行 `proxy buy-request`，需用户确认
