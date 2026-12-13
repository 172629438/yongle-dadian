# pptxgenjs 与 OOXML 硬坑清单

> **来源等级：官方文档转写，未在真机验证。** 本文件由 anthropics/skills 仓库的 pptx 技能正文提炼转写，其中「文件会坏」那组条目**没有一条在本机真实 deck 上复现过**。引用前把置信度按「文档说」而非「我踩过」计；真碰上一条，把现象补进本文件并升级该条等级。
>
> 来源：Anthropic 官方 `skills/pptx`（生产环境文件能力底座，源码可见）提炼，2026-10-21 落盘。
> 用途：本文件是 **deck 生成与改装的失败模式字典**，不是教程。写 pptxgenjs 脚本或改既有 deck 前扫一遍；交付前按「QA 三段」验收。
> 与本地链的关系：版式与审美判断走 `ppt-aesthetic-pipeline.md` 与 `aesthetic-core`；本文件只管「文件会不会坏、图会不会丢、字会不会溢出」。

---

## 零 · 三条路线先分清

| 任务 | 路线 | 判据 |
|---|---|---|
| 从零新建 deck | 写 pptxgenjs 脚本 | 没有既有版式要继承 |
| 改既有 deck / 套模板 | 解包 → 改 `ppt/slides/slideN.xml` → 重打包 | 要保住模板的版式与母版 |
| 只读内容 | `markitdown deck.pptx` | 每页一块，按 `<!-- Slide number: N -->` 分节 |

**不要混用**：用 pptxgenjs 重建一份本该套模板的 deck，会丢掉全部母版继承关系，后续每改一个字都要人肉同步。

---

## 一 · pptxgenjs 硬坑（A 类：文件会坏）

这几条写下去不报错，打开才发现文件打不开或内容丢失。

- **`pres.layout` 必须在加第一张幻灯片之前设。** 默认画布是 `LAYOUT_16x9`，即 **10″ × 5.625″**，不是 13.3″。超出画布的坐标会照写进去而不裁切——形状就是不在页面上。要现代宽屏用 `LAYOUT_WIDE`（13.3″ × 7.5″）。
- **十六进制颜色：不带 `#`，不能 8 位。** 写 `"FF0000"`。带 `#`（`"#FF0000"`）或把透明度塞进十六进制（`"00000020"`）**都会损坏文件**。半透明用 `transparency: 0-100`（填充与图片）或 `opacity: 0.0-1.0`（阴影）——两者互换会静默失效。
- **阴影 `offset` 必须 ≥ 0。** 负值损坏文件。要向上投影用 `angle: 270` 配正值 offset。
- **组合图用了 `secondaryValAxis` / `secondaryCatAxis`，必须同时给 `valAxes` 和 `catAxes`，各两项。** 只给 `valAxes` 不够——pptxgenjs 会写出从未声明的轴 id，PowerPoint 直接把整张图表丢弃并报文件损坏。这是最阴的一条：python-pptx 能打开、LibreOffice 能渲染、XSD 也过，**只有真 PowerPoint 拒收**。
- **堆叠柱状图上 `dataLabelPosition` 只能是 `ctr` / `inEnd` / `inBase`。** 用 `outEnd` 损坏文件。
- **一个输出文件只 new 一次 `pptxgen()`。** 复用实例会串状态。
- **`<p:presentation>` 的子元素顺序永远不要调整。** pptxgenjs 把 `<p:notesMasterIdLst>` 写在 `<p:sldIdLst>` 之后、两个母版指向同一个主题部件——PowerPoint 读得动；你一挪顺序，同一份 deck 就变成打不开。

## 二 · pptxgenjs 硬坑（B 类：静默失效）

写了没效果，不报错，得盯着输出才看出来。

- **`letterSpacing` 被静默忽略**，真正的选项是 `charSpacing`。
- **pptxgenjs 会就地改写你传的选项对象**（首次使用把值转换成 EMU）。同一个 `shadow` / options 对象不能跨两次 `add*` 调用复用，每次构造新对象。
- **列表用 `bullet: true`，永远不要手打 `•`**（会渲染成双项目符号）。数组除最后一项外都要 `breakLine: true`。项目间距用 `paraSpaceAfter`，不要用 `lineSpacing`（会出现巨大间隙）。
- **`rectRadius` 只对 `ROUNDED_RECTANGLE` 生效**，对 `RECTANGLE` 无效。
- **不支持渐变填充**，要用渐变就把渐变图当背景。
- **文本框自带内边距**，任何需要跟形状/线条/图标在同一个 x 上对齐的文字，都要设 `margin: 0`。
- **演讲备注用 `slide.addNotes("...")`**，不要放进页面上的文本框。
- **图表默认渲染得很素**：无标题、无数据标签、配色过时。要显式给 `showTitle` + `title`、`showValue: true` + `dataLabelPosition`、`chartColors: [...]`，并压掉坐标轴噪音（`catAxisLabelColor` / `valAxisLabelColor`、`valGridLine: { color, size }`、`catGridLine: { style: "none" }`、单系列时 `showLegend: false`）。
- **图表尽量保持原生**。PowerPoint 原生有的都走 `addChart()`（组合图传 `{type, data, options}` 数组）。库没暴露的原生特性（趋势线、误差棒）自己算出一条序列或后处理 OOXML——**不要退化成贴图片**。只有 PowerPo​int 压根没有的图形（Sankey、网络图、和弦图）才用图片。
- **图标**：`react-icons` 渲染成 SVG（`ReactDOMServer.renderToStaticMarkup`），用 `sharp` 栅格化到 ≥256px，再 `addImage({ data: "image/png;base64," + buf.toString("base64") })`——`image/png;base64,` 前缀是必需的。

## 三 · 改既有 deck 与套模板（OOXML 铁律）

- **所有结构性改动（增、删、换序）必须在改任何一页内容之前做完。** 复制幻灯片的脚本是逐字拷贝文件，先改内容再复制会把改动一起克隆过去；清理脚本会删掉 `<p:sldIdLst>` 里没有的页，包括你刚写的那张。
- **永远不要手动拷贝幻灯片文件**，要用带完整登记流程的复制脚本（关系、内容类型、`<p:sldIdLst>` 注册）。手工拷只会得到一个 PowerPoint 打不开的半成品。
- **换序 / 删页 = 改 `ppt/slides/slideN.xml` 之外的 `ppt/presentation.xml` 里的 `<p:sldIdLst>`**，不是改文件名。
- **重打包必须从解包目录内部压，且先删旧输出。** 否则已删除的部件会被残留进新包：`cd unpacked && rm -f ../out.pptx && zip -Xr ../out.pptx .`
- **XML 变换用 `defusedxml.minidom` 解析。** 用 `xml.etree.ElementTree` 走一遍 OOXML 会重写命名空间前缀，直接损坏 deck。
- **模板槽位 ≠ 素材条数。** 模板摆 4 个团队位你只有 3 个人，删掉第 4 位的**整个组合**（图 + 文本框），不是只清文字——然后视觉验收时查有没有孤立的残留图形。
- **一个列表项一个 `<a:p>`**，绝不把多项拼进一段。要保间距就复制同级 `<a:pPr>`。标题、小节头、行内标签（`Status:`、`Owner:`）在 `<a:rPr>` 上加 `b="1"`。
- **项目符号继承版式**，只在该覆盖时加 `<a:buChar>` / `<a:buAutoNum>`（编号）/ `<a:buNone>`，永远不在文本里写 `•`。
- **首尾空格**需要 `<a:t>` 上加 `xml:space="preserve"`。
- **python-pptx 三件做不了的事**：复制幻灯片（入口只有 `add_slide(layout)`）；用 `text_frame.text = "..."` 保住格式（它会把段落压成单个无样式 run，要改 `run.text`）；读模板图常用的 SVG/EMF（`add_picture` 抛 `UnidentifiedImageError`）。
- **老 `.ppt` 先转**：`soffice --headless --convert-to pptx file.ppt`。`.potx` 的解包/打包与 `.pptx` 完全一致，输出保持 `.potx` 扩展名。

---

## 四 · QA 三段（交付前必过）

### 4.1 内容 QA

```bash
markitdown output.pptx
```

查：内容缺失、错别字、页序错乱。

套模板时必查占位残留：

```bash
markitdown output.pptx | grep -iE "\bx{3,}\b|lorem|ipsum|\bTODO|\[insert|this.*(page|slide).*layout"
```

有命中就是没做完。

### 4.2 文件 QA

用 `validate.py` 做 schema / 关系 / 内容类型 / 图表 / 幻灯片结构五类检查，每条失败都指名修法。

- 从零建的 deck：直接校验。
- **套模板建的 deck：一定要带 `--original 源文件.pptx`。** 模板自身可能就有 XSD 拒绝的部件，裸跑会报一堆不是你造成的失败，真正的回退问题反而藏在里面看不见。`--original` 以模板为基线抑制它自带的错。结构类检查（关系、内容类型、图表）不受 `--original` 影响，模板继承的问题照样报，要单独读。

**pptxgenjs 产出的图表 XML 是 PowerPoint 拒收而其他工具全放过的那一类**——只有真 PowerPoint 会拒。每条失败都在生成器里改，不要手改打包后的 XML。

### 4.3 视觉 QA

转成图片逐页看。**第一眼先查文字溢出/被裁切**——这是最高频且必然被用户看见的缺陷。然后查：元素重叠、引注或页脚与正文相撞、间距小于 0.3″、边距小于 0.5″、同类元素没对齐、低对比、模板装饰在文字替换后错位（比如标题下划线原本配一行、替换后标题折成两行）、文本框过窄导致碎行、占位残留。

看图要当没写过生成代码那样看——盯代码时你看见的是预期，不是渲染结果。

---

## 五 · 字体可信度分级（视觉 QA 的信任边界）

**写进 .pptx 的字体名由用户的 PowerPoint 渲染，不是本机。** 视觉 QA 走 LibreOffice，缺失字体会被替换，部分替换字体宽度不同——预览里的「溢出」或「放得下」可能是假的。

| 分级 | 字体 | 能不能信 QA 的文字适配 |
|---|---|---|
| 安全 | Arial、Calibri、Cambria、Times New Roman、Courier New、Bookman Old Style、Century Schoolbook | 可信，且 Office 自带 |
| 零风险有性格 | 安全表里的衬线标题（Cambria / Bookman Old Style / Century Schoolbook）+ 安全表里的无衬线正文（Calibri / Arial） | 可信，还能拿到对比度 |
| QA 不可信 | Georgia、Trebuchet MS、Impact、Arial Black、Garamond、Consolas、Palatino Linotype；Calibri Light 随环境变化，同样按不可信处理 | 只用于标题/点缀并留约 10% 余量，别信它的文字适配 |
| 永不默认 | **Aptos** | 本机无度量兼容替代、老版 Office 也没有，两头都不可靠 |

字号阶梯（参考值，正文列宽按 800–1000px 折算）：页标题 36–44pt 粗；小节头 20–24pt 粗；正文 14–16pt；图注 10–12pt 弱化。

---

## 六 · deck 专属的反 AI 味项

完整清单在 `aesthetic-core`，deck 场景额外三条最容易犯：

- **标题下不加装饰横线**——这是 AI 生成幻灯片的头号标记。要分隔就用留白或背景色差。
- **不加装饰性色条**：跨页的页眉/页脚横条、单侧竖条、卡片边缘的细色带、「单边描边」矩形。要突出卡片用极淡背景色、投影或图标。
- **不要默认米白/奶油底**：没指定背景就用 `FFFFFF` 或品牌色，避开 `F5F5DC` / `FAF0E6` / `FAEBD7` / `FFF8E1` 这类暖中性默认值。

另外两条 deck 结构层面的：每页至少有一个视觉元素（图、表、图标、形状），纯文字页留不住人；同一页的间距要么 0.3″ 要么 0.5″，不要混着来。
