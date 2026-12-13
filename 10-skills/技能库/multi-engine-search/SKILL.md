---
name: multi-engine-search
description: "多引擎搜索路由：中文走国产引擎、非中文走国际引擎，支持 site:/filetype:/时间过滤等算子与 cookie 重试，无需 API key。触发：搜不到/搜索结果跑偏/web_search 不准/需要中文搜索/需要搜索算子/多引擎交叉验证/权威来源检索。NOT for 登录态或交互页面→hanako-web-access；已知 URL 取文→web_fetch。"
default-enabled: true
license: MIT
---

# Multi-Engine Search · 多引擎搜索路由

> 机制来源：clawhub `Multi Search Engine`（162k 下载）——中文优先的多引擎路由 + cookie 重试 + 高级算子。本文件为其在 HanaAgent 工具链上的本地化实现，不依赖任何外部服务或 API key。

## 何时用

- 内置 `web_search` 结果跑偏、答非所问、返回无关站点（这是最常见的触发信号）
- 需要**中文**资料（国产引擎对中文语料命中率普遍更高）
- 需要搜索**算子**：`site:` / `filetype:` / 时间过滤 / 精确匹配 / 排除词
- 需要多源**交叉验证**一个事实
- 需要指定权威来源（如限 `site:github.com`、`site:gov.cn`）

## 何时不用

- 登录态、需点击/填表的页面 → `hanako-web-access`（chrome_* 工具）
- 已知 URL、只要正文 → `web_fetch` 直接取
- 站内结构化数据有公开 API → 直接调 API

---

## 一、引擎路由

**第一步永远是判定查询语言**：查询含 CJK 字符 → 走国产引擎；否则走国际引擎。

### 国产引擎（7）

| 引擎 | URL 模板 |
|------|---------|
| 百度 | `https://www.baidu.com/s?wd={kw}` |
| 必应 CN | `https://cn.bing.com/search?q={kw}&ensearch=0` |
| 必应国际 | `https://cn.bing.com/search?q={kw}&ensearch=1` |
| 360 | `https://www.so.com/s?q={kw}` |
| 搜狗 | `https://sogou.com/web?query={kw}` |
| 微信 | `https://wx.sogou.com/weixin?type=2&query={kw}` |
| 神马 | `https://m.sm.cn/s?q={kw}` |

### 国际引擎（9）

| 引擎 | URL 模板 | 特点 |
|------|---------|------|
| Google | `https://www.google.com/search?q={kw}` | 覆盖最广 |
| Google HK | `https://www.google.com.hk/search?q={kw}` | 中文友好 |
| DuckDuckGo | `https://duckduckgo.com/html/?q={kw}` | 无追踪，支持 bang |
| Yahoo | `https://search.yahoo.com/search?p={kw}` | — |
| Startpage | `https://www.startpage.com/sp/search?query={kw}` | Google 结果+隐私 |
| Brave | `https://search.brave.com/search?q={kw}` | 独立索引 |
| Ecosia | `https://www.ecosia.org/search?q={kw}` | — |
| Qwant | `https://www.qwant.com/?q={kw}` | 欧盟 |
| WolframAlpha | `https://www.wolframalpha.com/input?i={kw}` | 计算/换算/知识 |

---

## 二、工作流

```
[1] 语言判定 → 选区（中文 7 / 国际 9）
      │
[2] 选 3-4 个引擎（不贪多，按查询相关性挑）
      │
[3] web_fetch 逐个取，引擎间间隔 1-2 秒（礼貌限速）
      │
[4] 若 403/429 → 先 web_fetch 该引擎首页拿会话 cookie → 2 秒后重试一次
      │
[5] 汇总成功结果，去重，按来源标注，输出核心报告
```

**要点**：
- 引擎间加 1-2 秒延迟，批量时每 3-4 个分批顺序执行。
- cookie 只在内存中临时使用，处理完即弃，不写入任何文件。
- 单引擎失败不阻断整体，记录失败原因即可。

---

## 三、高级算子速查

| 算子 | 示例 | 作用 |
|------|------|------|
| `site:` | `site:github.com python` | 限定站点 |
| `filetype:` | `filetype:pdf 报告` | 限定文件类型 |
| `""` | `"机器学习"` | 精确匹配 |
| `-` | `python -snake` | 排除词 |
| `OR` | `cat OR dog` | 任一匹配 |
| 时间 | `&tbs=qdr:w` | 过去一周（h/d/w/m/y） |

**DuckDuckGo bang**：`!gh`(GitHub) `!so`(Stack Overflow) `!w`(维基) `!yt`(YouTube) `!g`(Google)

---

## 四、工具对应（HanaAgent）

| 场景 | 工具 |
|------|------|
| 主力搜索 | `web_fetch`（按上表模板构造 URL） |
| JS 渲染 / 反爬兜底 | `browser` |
| 登录态 / 交互 | `hanako-web-access`（chrome_*） |
| 快速概览（可能不准） | `web_search` |

---

## 五、反模式

- ❌ 只打一个引擎就把结果当结论（单源易偏）
- ❌ 不判语言乱选引擎（中文查询打 Google 常被墙或质量差）
- ❌ 遇 403/429 直接放弃（应先取会话 cookie 重试一次）
- ❌ 高频无延迟地连续请求（易被封）
- ❌ 把 cookie 写进配置文件（只应内存中临时持有）
