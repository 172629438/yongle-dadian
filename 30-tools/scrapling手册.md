<!--
来源仓：Hana-home
原路径：docs/scrapling-使用手册.md
收录日期：2026-12-10
收录方式：full
脱敏：1 类 / 2 处已替换
-->

# Scrapling 部署与使用手册（本机实测 · 2026-09-14）

> 金轮自用。记录"这台机器上怎么跑通 Scrapling"，非官方文档抄录。
> 官方文档：https://scrapling.readthedocs.io/en/latest/index.html

## 一、部署状态（实测）

| 项 | 状态 | 事实 |
|---|---|---|
| 技能 `scrapling-official` | ✅ 已装 | 官方包，v0.4.15 |
| Python 库 `scrapling` | ✅ 已装 | 0.4.15 |
| CLI | ✅ 可用 | `%USER_HOME%\AppData\Local\Programs\Python\Python312\Scripts\scrapling.exe` |
| 浏览器内核 | ⚠️ 未下载 | `scrapling install --force` 卡在 storage.googleapis.com 超时（30s 断） |
| 浏览器绕过方案 | ✅ 已验证 | 用 **`--real-chrome`** 驱动本机 Chrome（`C:\Program Files\Google\Chrome\Application\chrome.exe`） |

**结论：不需要下载内核**，本机 Chrome 直接顶用。这就是这台机器的标准姿势。

## 二、三个 fetcher 怎么选

| 命令 | 用途 | 实测 |
|---|---|---|
| `extract get` | 静态页 / 博客 / 新闻（纯 HTTP，**不依赖浏览器**） | ✅ 200 |
| `extract fetch` | 现代 web app / 动态内容（浏览器） | 用 `--real-chrome` |
| `extract stealthy-fetch` | 反爬站 / Cloudflare（隐身浏览器） | ✅ 200，JS 渲染通过 |

**升级顺序**：`get` → 失败或空 → `fetch` → `stealthy-fetch`。后两者速度几乎一样，别舍不得升级。

## 三、实测命令（可直接抄）

```powershell
$SC = "%USER_HOME%\AppData\Local\Programs\Python\Python312\Scripts\scrapling.exe"
$TMP = "$env:TEMP\sc_out.md"

# 1) 静态页（HTTP，最快）
& $SC extract get "https://example.com" $TMP --ai-targeted

# 2) 隐身浏览器 + 本机 Chrome（反爬站）
& $SC extract stealthy-fetch "https://quotes.toscrape.com/js/" $TMP --real-chrome --ai-targeted --network-idle -s ".quote"

# 3) 动态内容，等网络空闲
& $SC extract fetch "https://站点" $TMP --real-chrome --network-idle --ai-targeted
```

输出格式看扩展名：`.md`（可读，首选）/ `.html`（要解析结构）/ `.txt`（纯文本）。
`-s/--css-selector` 只取需要的内容，省 token。

## 四、铁律与坑

1. **CLI 必须带 `--ai-targeted`**（防提示注入；浏览器命令下还自动开广告拦截省 token）。
2. **temp 文件用完即删**（官方 SKILL 明确要求）。
3. **PowerShell 的 `Get-Content` 读 UTF-8 输出会乱码**（`鈥淭` 这种），**那是控制台显示问题，文件本身是好的**。要看内容用 `read` 工具或指定 `-Encoding UTF8`。
4. 本机装着 Chrome + Edge，playwright 缓存有 `chromium-1234`；优先 `--real-chrome`，别去下载内核。

## 五、什么时候用 / 不用

| 场景 | 选择 |
|---|---|
| 普通取一页文本 | ❌ 用内建 `web_fetch`，别上 Scrapling |
| 有 Cloudflare / 反爬 | ✅ `stealthy-fetch` |
| 需要 JS 渲染 | ✅ `fetch` / `stealthy-fetch` |
| 批量爬整站 / 站点常改版 | ✅ spider 框架 + `adaptive=True` |
| 页面对话式交互（点/填/截图） | ❌ 用内建 `browser` |

## 六、⚠ 依赖副作用记录（重要）

`pip install "scrapling[all]"` 装到了**全局 Python312**，顺带升级了这些全局包：

```
playwright 1.43.0 → 1.62.0      mcp 1.27.2 → 2.2.0
anyio 4.13 → 4.15.1             curl_cffi 0.15 → 0.16.3
greenlet 3.0.3 → 3.5.5
```

并报冲突：`docling-mcp 2.1.0 requires python-dotenv>=1.1.0, but you have 1.0.1`。

**风险**：`mcp` 跨大版本（1.x→2.x）、playwright 跨版本，可能影响依赖它们的既有工具（docling / mcp 相关）。
**兜底**：若发现工具链异常，优先怀疑这几项；需要隔离可另建 venv 重装 Scrapling。
