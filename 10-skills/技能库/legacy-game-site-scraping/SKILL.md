---
name: legacy-game-site-scraping
description: '老页游站（oldswf/17yy/7k7k/4399）Flash 与 H5 游戏资源定位与下载：地址来源、Referer 方向、令牌与防盗链、限流退避、路径穷举、陷阱文件识别。触发：爬取老游戏、页游抓取、SWF 直链。不用于绕过账号闸门。'
version: "1.0.0"
default-enabled: false
---

# 老页游站资源抓取

把"某款老游戏的 SWF/资源怎么拿下来"从**猜**变成**按顺序排查**。
三站（oldswf / 17yy / 7k7k）的链路都是实测打通过的，速查表在 §3，完整证据在 `references/三站机制对照.md`。

**先读这一条**：这类站点的反爬**不是一种机制，是三层**——边缘指纹、请求头白名单、应用层签名。三层要分别定位，别指望一招通吃。

---

## 1. 第一件事：Referer 方向必须双向试

这是最高频的翻车点。**同类站点的规则可以完全相反**：

| 站点 | Referer |
|---|---|
| oldswf | **绝不能带**（带了判盗链 → 404） |
| 17yy | **必须带**（不带 → 403 `denied by Referer ACL`） |
| 7k7k | **必须带**（不带 → 拿不到） |

**动作**：拿到任何直链后，「带 Referer」和「不带 Referer」各发一次，比较响应。**不许靠经验假设方向。**

配套铁律：**判断"文件不存在"之前，必须先排除"被防盗链拒绝了"。**
两者都可能返回 404，而且这类站的 404 页 `Content-Type` 常被路径规则误标成 `application/x-shockwave-flash`，**必须点开正文看**（站点的 404 页有自己的一段 HTML）。

---

## 2. 三步定位法：地址从哪来

**永远不要去猜 CDN 域名。** 猜过 `swf.` / `s1.` / `img.` / `flash.` 等 6 个域名全错，而答案就明写在页面里。

1. **读页面自己给自己写的地址。** 找这些信号：
   - 现代站：内联 `var gameInfo = {...}` → 里面的 `gamePath` **就是完整绝对地址**（7k7k 就是这个）
   - 老站：`loadSwf("...")` / `getUrls()` / `url:` 这类播放器配置
2. **页面里没有 → 找接口。** 播放页往往内联一个"目录"而不是文件名，真名由接口下发：
   - 17yy：`POST /e/payapi/vip_ajax.php` `action=getStatus&id=<id>` → `data.game_path`
   - 判据：页面里的路径正则匹配出的是**目录**（没有扩展名）或者干脆是空串
3. **接口也没有 → 用浏览器看它实际请求了什么。**
   打开页面 → `performance.getEntriesByType('resource')` → 过滤出媒体请求。
   （此法对 oldswf 直接定位到了带签名的真实 URL）

---

## 3. 三站速查表

| | **oldswf.com** | **17yy.com** | **7k7k.com** |
|---|---|---|---|
| 地址来源 | 页面 `loadSwf("...")` | 接口 `vip_ajax.php` | 页面 `gameInfo.gamePath` |
| URL 形态 | `/data/{game_2024,game,swf}/<id>.swf` | `http://{imgN}/{classes}/{date}/{game_path}`<br>**与** `http://{imgN}/{classes}/{game_path}` | `https://flash.7k7k.com/cms/cms10/...` |
| Referer | **绝不能带** | **必须带** | **必须带** |
| 自定义头 | `x-requested-with: ShockwaveFlash/ruffle_emulator` | 调接口需 `X-Requested-With: XMLHttpRequest` | 无 |
| 签名 | `?from=<40位>` + Cookie `oldswf=<40位>` | 无 | 无 |
| 限流 | **有 429**，需指数退避 | 宽松 | 宽松 |
| 免费面 | 解析成功即 100% | 老 flash 100%（2010–2017 样本 13/13） | flash 类 5/5 |
| 账号闸门 | 无 | **有：VIP** | 无 |
| 现状 | Flash 归档站 | 2020 后转 H5 | 2022 后基本全转 H5 |

### 各站的坑点

**oldswf**
- 路径有三个族（`game_2024` / `game` / `swf`），遗留 id 与 uid **无算术关系** → 必须逐页解析页面里的 `loadSwf()`，不能按 uid 硬拼。
- 令牌由服务端注入**个性化版** `/js/dyn_patch.js`，缺请求特征时降级为**通用版**（77,448 字节，不含令牌）。
  → 用**随机查询串 + `Sec-Fetch-Site: same-origin`** 可零浏览器直接拿到个性化版（99,258 字节，含令牌），取法见 §5。**一对令牌全站通用**。
  → ⚠️ 两者都不报错：少了查询串或少了头，要么静默返回通用版，要么 404，**不看体积分不出来**。
- ⚠️ **静默错文件陷阱**：缺 token 或缺 cookie 时，返回的不是 404，而是一个 **13,116,555 字节、结构完好、但完全是另一款游戏**的 SWF，HTTP 仍是 200。

**17yy**
- URL **两种形态并存**（`date` 段可无）。只试一种会大面积 404，曾据此误判"文件已下架"。**必须两种都试。**
- 页面是 **GBK** 编码，正则前要 `content.decode('gbk','ignore')`。
- 遇到 `isVip=true` + `deductNum=N` → `game_path` 返空串，需登录 + 扣功勋。**硬墙，不绕，直接报告。**

**7k7k**
- 页面里的「开始游戏」按钮只是个普通链接，点了不加载游戏；资源信息早在 `gameInfo` 里，不需要交互。
- id 边界：flash ≈ 90000–195000；**200000 起是 H5**（`gamePath` 变 `index.html`，另有 `gameType=5` 的 `swf/swfh5/<id>.htm` 路由）。
- `isOutlink=1` / `outLink` 字段是外站游戏，要单独处理。

---

## 4. 六条铁律

1. **Referer 双向试**，不许假设方向。
2. **HTTP 200 + 合法文件头 ≠ 对的文件。** 必须验**文件身份**（大小 / 哈希 / 内容特征）。oldswf 的 13,116,555 字节陷阱就是靠这条抓出来的。
3. **地址形态穷举**，不假设唯一（17yy 的 `date` 段）。
4. **限流用指数退避**（3s→6s→12s），别硬刚。oldswf 退避后 18/18 全中。
5. **别猜 CDN，去读页面/接口/网络记录。**
6. **解压 + 走完标签流到 End tag** 才算文件完整。只看 HTTP 200 会吃到截断件（曾有文件 200 但只给 785 KB / 声明 4.76 MB）。

---

## 5. oldswf 令牌刷新（**不需要浏览器**，就一个 GET）

```bash
curl -s "https://oldswf.com/js/dyn_patch.js?0.$RANDOM" \
     -H "Sec-Fetch-Site: same-origin"
```

响应 99,258 字节（个性化版）里正则取两个 40 位值，写进 `scripts/oldswf-token.json`：

```json
{ "from": "<40位令牌>", "cstr": "<40位串>" }
```

**判据（实测，2026-09-18）**：

| 请求 | 结果 |
|---|---|
| 随机查询串 + `Sec-Fetch-Site: same-origin` | **200 / 99,258 B，含令牌** ✅ |
| 有查询串，缺 `Sec-Fetch-Site` | 404（站点自有 1,818 B 404 页） |
| 无查询串（带头或不带头） | 200 / **77,448 B 通用版，无令牌**（静默降级） |

→ **`?0.<随机小数>` 与 `Sec-Fetch-Site: same-origin` 两个都要有**，缺一个就拿不到令牌，而且不报错。

**兜底（上面这招哪天失效时）**：浏览器打开任意 oldswf 游戏页，F12 控制台

```js
const s = localStorage.getItem('cachedScript');
console.log(s.match(/fromStr=[^;]*?"([A-Za-z0-9]{20,})"/)[1],
            s.match(/cstr="([A-Za-z0-9]{20,})"/)[1]);
```

---

## 6. 用法

```bash
pip install curl_cffi

python scripts/grabber.py oldswf --id 83070   --out OUTDIR
python scripts/grabber.py 17yy   --id 33650   --out OUTDIR
python scripts/grabber.py 7k7k   --id 100000  --out OUTDIR
python scripts/grabber.py smoke                       # 三站各抓一个冒烟验证
```

工具自带：结构级校验、oldswf 陷阱识别、429 退避、17yy 双形态穷举、Referer 方向按站内置。

**oldswf 的全站目录**（245,954 条 uid/标题/分类，约 19 MB）在
`D:\DSwork\页游站挖掘\data\oldswf-catalog.json`，可当标题索引反查 uid。
原始来源是 `https://oldswf.com/js/swf.json`（**直接下即可，不需要令牌**），失效了自己重取。

---

## 7. 边界（硬约束）

- 只取**站点公开下发、匿名可得**的资源。
- **账号级闸门（登录 / 付费 / 功勋值）不绕。** 正确动作：如实报告 + 给替代选项，**不许找别的文件冒充**。
- 这是老游戏的**离线保存**用途，不是打站。请求保持克制，遇到限流退避而不是加压。
