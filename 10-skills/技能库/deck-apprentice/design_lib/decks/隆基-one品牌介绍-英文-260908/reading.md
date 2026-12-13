# 拆解报告 · deck_slim.pptx

- 画布：18.8972 × 10.6299 in（16:9，比例 1.7777）
- 页数：48　　版式：48 页用了 4 种 layout、1 个母版
- 版式明细（页:版式部件名）：1:slideLayout6.xml　2:slideLayout6.xml　3:slideLayout6.xml　4:slideLayout6.xml　5:slideLayout5.xml　6:slideLayout6.xml　7:slideLayout6.xml　8:slideLayout6.xml　9:slideLayout6.xml　10:slideLayout6.xml　11:slideLayout5.xml　12:slideLayout5.xml　13:slideLayout5.xml　14:slideLayout5.xml　15:slideLayout4.xml　16:slideLayout4.xml　17:slideLayout2.xml　18:slideLayout2.xml　19:slideLayout2.xml　20:slideLayout4.xml　21:slideLayout4.xml　22:slideLayout2.xml　23:slideLayout2.xml　24:slideLayout2.xml　25:slideLayout4.xml　26:slideLayout2.xml　27:slideLayout2.xml　28:slideLayout2.xml　29:slideLayout2.xml　30:slideLayout2.xml　31:slideLayout2.xml　32:slideLayout2.xml　33:slideLayout2.xml　34:slideLayout4.xml　35:slideLayout4.xml　36:slideLayout2.xml　37:slideLayout2.xml　38:slideLayout2.xml　39:slideLayout2.xml　40:slideLayout4.xml　41:slideLayout2.xml　42:slideLayout4.xml　43:slideLayout2.xml　44:slideLayout2.xml　45:slideLayout4.xml　46:slideLayout2.xml　47:slideLayout2.xml　48:slideLayout4.xml
- 可编辑页比例：**0.708**｜整页压平页 14 页：[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14]（连续块 1-14）
  ⚠️ 压平页的设计信息全在像素里，OOXML 层拆不到东西；连续成块通常意味着「整段别处的 deck 贴进来」。
- 来源（原机路径，历史记录）：`deck_slim.pptx`

> 本文件只写**机器测到的事实**。为什么这样设计、好在哪——由模型基于这些事实来写。事实与解读分开，是为了不把偶然当成规律。

## 一、色彩体系

**主题色板（theme1.xml，作者声明的）**

| 槽位 | 色值 |
|---|---|
| dk1 | #000000 |
| lt1 | #FFFFFF |
| dk2 | #44546A |
| lt2 | #E7E6E6 |
| accent1 | #4472C4 |
| accent2 | #ED7D31 |
| accent3 | #A5A5A5 |
| accent4 | #FFC000 |
| accent5 | #5B9BD5 |
| accent6 | #70AD47 |
| hlink | #0563C1 |
| folHlink | #954F72 |

**实际用色（按出现次数，这才是真品牌色）**

| 色值 | 次数 | 占比 | 角色推测 |
|---|---|---|---|
| `#FFFFFF` | 496 | 32.3% | neutral |
| `#F9F2CF` | 248 | 16.2% | primary |
| `#D8D8D8` | 107 | 7.0% | neutral |
| `#E60012` | 78 | 5.1% | accent |
| `#D1E1EF` | 78 | 5.1% | accent |
| `#BC9754` | 78 | 5.1% | secondary |
| `#C08B2F` | 73 | 4.8% | accent |
| `#A5A5A5` | 59 | 3.9% | neutral |
| `#000000` | 58 | 3.8% | neutral |
| `#7F7F7F` | 54 | 3.5% | neutral |
| `#BFBFBF` | 34 | 2.2% | neutral |
| `#3F7E45` | 32 | 2.1% | secondary |

**渲染后实际观感占比**

- `#000000` — 12.2%
- `#F0F0F0` — 8.2%
- `#000018` — 5.0%
- `#181818` — 4.1%
- `#D8D8D8` — 2.9%
- `#303030` — 1.8%
- `#A8A8A8` — 1.6%
- `#181830` — 1.5%

用色总数：**28** 个。（越克制越像体系；>40 个通常意味着没有色彩纪律）

**渐变配方（体系身份的最强指纹）**

| 出现次数 | 配方（色@位置*透明度 / 方向） |
|---|---|
| 88 | `text:#F9F2CF@11.0*None|#8A643E@100.0*None/ang45.0` |
| 70 | `text:#FFFFFF@0.0*None|#F9F2CF@75.0*None|#8A643E@100.0*None/ang40.0` |
| 35 | `text:#F9F2CF@0.0*None|#8A643E@100.0*None/ang0.0` |
| 10 | `#9CC2E5@0.0*0.75|#2E75B6@50.0*0.3|#002060@100.0*0.0/ang45.0` |
| 9 | `#002060@0.0*0.0|#000071@85.0*0.3/ang270.0` |
| 8 | `#002060@10.0*0.0|#D1E1EF@100.0*None/ang270.0` |
| 7 | `#D20000@10.0*0.0|#E60012@100.0*None/ang270.0` |
| 7 | `#9CC2E5@0.0*0.75|#2E75B6@33.0*0.3|#002060@95.0*0.0/ang45.0` |
| 6 | `#000000@100.0*0.0|#000000@0.0*None/ang90.0` |
| 6 | `#A5A5A5@100.0*0.0|#A5A5A5@50.0*0.2/ang90.0` |
| 5 | `text:#C08B2F@0.0*None|#D8D8D8@74.0*0.0/ang90.0` |
| 5 | `#000000@0.0*0.0|#000000@75.0*0.25/ang270.0` |

- 口径：渐变配方 = 停靠点(色@位置*透明) 顺序 + 方向。比色集合稳得多：色集合会被内容结构污染，配方逐字相同几乎只可能同源。

## 二、字体与字号阶梯

**字体配对**

- `+mn-lt` — 使用 370 次
- `微软雅黑` — 使用 245 次
- `+mj-lt` — 使用 226 次
- `方正兰亭黑简体` — 使用 103 次
- `方正兰亭中粗黑简体` — 使用 87 次
- `Arial Unicode MS` — 使用 76 次
- `Arial` — 使用 24 次
- `+mj-ea` — 使用 19 次
- `+mn-ea` — 使用 7 次
- `Arial-BoldMT` — 使用 6 次
- `Segoe UI Black` — 使用 3 次
- `HarmonyOS Sans SC Black` — 使用 3 次
- `Noto Sans S Chinese Light` — 使用 2 次
- `Calibri` — 使用 2 次
- `Century Gothic` — 使用 1 次

**字号阶梯**（高频字号排行 + 相邻比值）

| 字号 | 使用次数 |
|---|---|
| 7.0pt | 110 |
| 8.0pt | 41 |
| 10.0pt | 149 |
| 12.0pt | 148 |
| 13.5pt | 19 |
| 14.0pt | 112 |
| 15.0pt | 15 |
| 16.0pt | 63 |
| 18.0pt | 26 |
| 20.0pt | 101 |
| 24.0pt | 33 |
| 30.0pt | 60 |

**相邻常用字号比值**（用来认级差体系）

- 7.0 → 8.0：**1.143x**
- 8.0 → 10.0：**1.25x**
- 10.0 → 12.0：**1.2x**
- 12.0 → 13.5：**1.125x**
- 13.5 → 14.0：**1.037x**
- 14.0 → 15.0：**1.071x**
- 15.0 → 16.0：**1.067x**
- 16.0 → 18.0：**1.125x**
- 18.0 → 20.0：**1.111x**
- 20.0 → 24.0：**1.2x**
- 24.0 → 30.0：**1.25x**

- 命中经典比例 → 5:4: 8.0→10.0, 24.0→30.0

字号种类数：**20**

## 三、版面与栅格

- 左边距：2.93%（跨页一致：True）
- 右边距：3.06%（跨页一致：True）
- 上边距：4.81%
- 判据：百分比是相对画布；标准差 ≤1.2% 才认为建立了统一边距规则

- 正文区列数候选（逐页）：[14, 3, 5, 3, 4, 4, 4, 2, 3, 3, 1, 2, 2, 1, 1, 7, 1, 7, 1, 3, 5, 2, 5, 4, 5, 2, 4, 6, 1, 3, 5, 1, 3, 1, 1, 3, 2, 7, 2, 1]
- 列数分布：{'14': 1, '3': 8, '5': 5, '4': 5, '2': 7, '1': 10, '7': 3, '6': 1}
- 口径：列数取自正文区（切掉页眉页脚带），避免横跨元素把分栏抹平；看分布而不是众数，因为每页承载的信息结构本就不同

**对齐习惯**

- ctr: 574
- l: 151
- r: 8

## 四、跨页复用组件（模板化痕迹）

| 组件 | 尺寸(in) | 相对位(左%,上%) | 出现在 | 文本样例 |
|---|---|---|---|---|
| `图片` | 1.77 × 0.44 | 87.6%, 3.6% | 第 15, 16, 17, 18, 19, 20, 21, 23, 24, 25, 26, 27, 28, 29, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48 页 |  |
| `灯片编号占位符` | 4.7 × 0.41 | 3.1%, 93.7% | 第 17, 18, 19, 21, 22, 23, 24, 26, 27, 28, 29, 30, 31, 32, 33, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 46, 47 页 | Part 1 / Part 2 / Part 3 / Part 4 / Part 5 / |
| `文本框` | 13.84 × 0.61 | 3.1%, 3.7% | 第 23, 24, 26, 27, 28, 29, 31, 32, 33, 36, 46 页 | The Architecture behind LONGi ONE: Full-Stac |
| `图片` | 18.89 × 10.63 | 0.0%, 0.0% | 第 1, 3, 4, 6, 7, 8, 9, 10 页 |  |
| `文本框` | 14.75 × 0.61 | 3.1%, 3.7% | 第 37, 38, 40, 41, 42, 43, 44, 47 页 | OneBank 3.0：the Optimal Choice for the Lowes |
| `图片` | 18.9 × 10.63 | 0.0%, 0.0% | 第 5, 11, 12, 13, 14 页 |  |
| `图片` | 4.92 × 2.76 | 24.0%, 74.1% | 第 16, 20, 25, 34, 45 页 |  |
| `图片` | 4.53 × 2.76 | 76.0%, 74.1% | 第 16, 20, 25, 34, 45 页 |  |
| `图片` | 18.9 × 7.83 | -0.0%, 0.0% | 第 16, 20, 25, 34, 45 页 |  |
| `矩形` | 4.92 × 2.76 | 24.0%, 74.1% | 第 16, 20, 25, 34, 45 页 |  |
| `文本框` | 3.25 × 1.11 | 41.4%, 24.1% | 第 16, 20, 25, 34, 45 页 | PART 1 |
| `矩形` | 4.53 × 2.76 | -0.0%, 74.1% | 第 16, 20, 25, 34, 45 页 |  |

相对位是母版血统的指纹：组件「长什么样」可以巧合重复，『放在哪』（如 logo 固定于 87.6%, 3.6%）不会。
## 五、逐页形态

| 页 | 版式 | 形态判定 | 机器依据 |
|---|---|---|---|
| 1 | 标题幻灯片 | raster-page（整页压平·推断） | 铺满画布的单张图 + 零文字 + 图内在比例≈画布比例（偏差 0.003%）——像整页导出图而非摄影页；OOXML 层在这里学不到任何设计，看图判定（图内有排版文字 = 实锤）；元素1, 字0, 最大0pt, 图1, 结构覆盖7.2% |
| 2 | 标题幻灯片 | raster-page（整页压平·推断） | 铺满画布的单张图 + 零文字 + 图内在比例≈画布比例（偏差 0.003%）——像整页导出图而非摄影页；OOXML 层在这里学不到任何设计，看图判定（图内有排版文字 = 实锤）；元素1, 字0, 最大0pt, 图1, 结构覆盖11.5% |
| 3 | 标题幻灯片 | raster-page（整页压平·推断） | 铺满画布的单张图 + 零文字 + 图内在比例≈画布比例（偏差 0.003%）——像整页导出图而非摄影页；OOXML 层在这里学不到任何设计，看图判定（图内有排版文字 = 实锤）；元素1, 字0, 最大0pt, 图1, 结构覆盖8.0% |
| 4 | 标题幻灯片 | raster-page（整页压平·推断） | 铺满画布的单张图 + 零文字 + 图内在比例≈画布比例（偏差 0.003%）——像整页导出图而非摄影页；OOXML 层在这里学不到任何设计，看图判定（图内有排版文字 = 实锤）；元素1, 字0, 最大0pt, 图1, 结构覆盖28.7% |
| 5 | 空白 | raster-page（整页压平·推断） | 铺满画布的单张图 + 零文字 + 图内在比例≈画布比例（偏差 0.003%）——像整页导出图而非摄影页；OOXML 层在这里学不到任何设计，看图判定（图内有排版文字 = 实锤）；元素1, 字0, 最大0pt, 图1, 结构覆盖24.5% |
| 6 | 标题幻灯片 | raster-page（整页压平·推断） | 铺满画布的单张图 + 零文字 + 图内在比例≈画布比例（偏差 0.003%）——像整页导出图而非摄影页；OOXML 层在这里学不到任何设计，看图判定（图内有排版文字 = 实锤）；元素1, 字0, 最大0pt, 图1, 结构覆盖9.5% |
| 7 | 标题幻灯片 | raster-page（整页压平·推断） | 铺满画布的单张图 + 零文字 + 图内在比例≈画布比例（偏差 0.047%）——像整页导出图而非摄影页；OOXML 层在这里学不到任何设计，看图判定（图内有排版文字 = 实锤）；元素1, 字0, 最大0pt, 图1, 结构覆盖11.9% |
| 8 | 标题幻灯片 | raster-page（整页压平·推断） | 铺满画布的单张图 + 零文字 + 图内在比例≈画布比例（偏差 0.003%）——像整页导出图而非摄影页；OOXML 层在这里学不到任何设计，看图判定（图内有排版文字 = 实锤）；元素1, 字0, 最大0pt, 图1, 结构覆盖9.8% |
| 9 | 标题幻灯片 | raster-page（整页压平·推断） | 铺满画布的单张图 + 零文字 + 图内在比例≈画布比例（偏差 0.003%）——像整页导出图而非摄影页；OOXML 层在这里学不到任何设计，看图判定（图内有排版文字 = 实锤）；元素1, 字0, 最大0pt, 图1, 结构覆盖5.2% |
| 10 | 标题幻灯片 | raster-page（整页压平·推断） | 铺满画布的单张图 + 零文字 + 图内在比例≈画布比例（偏差 0.047%）——像整页导出图而非摄影页；OOXML 层在这里学不到任何设计，看图判定（图内有排版文字 = 实锤）；元素1, 字0, 最大0pt, 图1, 结构覆盖9.6% |
| 11 | 空白 | raster-page（整页压平·推断） | 铺满画布的单张图 + 零文字 + 图内在比例≈画布比例（偏差 0.003%）——像整页导出图而非摄影页；OOXML 层在这里学不到任何设计，看图判定（图内有排版文字 = 实锤）；元素1, 字0, 最大0pt, 图1, 结构覆盖20.7% |
| 12 | 空白 | raster-page（整页压平·推断） | 铺满画布的单张图 + 零文字 + 图内在比例≈画布比例（偏差 0.003%）——像整页导出图而非摄影页；OOXML 层在这里学不到任何设计，看图判定（图内有排版文字 = 实锤）；元素1, 字0, 最大0pt, 图1, 结构覆盖20.5% |
| 13 | 空白 | raster-page（整页压平·推断） | 铺满画布的单张图 + 零文字 + 图内在比例≈画布比例（偏差 0.003%）——像整页导出图而非摄影页；OOXML 层在这里学不到任何设计，看图判定（图内有排版文字 = 实锤）；元素1, 字0, 最大0pt, 图1, 结构覆盖32.8% |
| 14 | 空白 | raster-page（整页压平·推断） | 铺满画布的单张图 + 零文字 + 图内在比例≈画布比例（偏差 0.003%）——像整页导出图而非摄影页；OOXML 层在这里学不到任何设计，看图判定（图内有排版文字 = 实锤）；元素1, 字0, 最大0pt, 图1, 结构覆盖17.9% |
| 15 | 1_自定义版式 | full-image statement | 整页图片 + 极短文本；元素4, 字66, 最大40.0pt, 图2, 结构覆盖15.9% |
| 16 | 1_自定义版式 | content（常规内容页） | 未命中任何特殊形态；元素25, 字238, 最大60.0pt, 图6, 结构覆盖7.6% |
| 17 | 02 | card-grid（卡片栅格页） | 检测到 ≥3 个等宽结构块，说明用栅格承载并列信息——优先级高于「文字多」；元素78, 字735, 最大40.0pt, 图2, 结构覆盖10.4% |
| 18 | 02 | card-grid（卡片栅格页） | 检测到 ≥3 个等宽结构块，说明用栅格承载并列信息——优先级高于「文字多」；元素12, 字465, 最大30.0pt, 图3, 结构覆盖8.0% |
| 19 | 02 | dense-content（密集正文页） | 文字量大且元素多；元素29, 字536, 最大30.0pt, 图6, 结构覆盖10.8% |
| 20 | 1_自定义版式 | content（常规内容页） | 未命中任何特殊形态；元素25, 字238, 最大60.0pt, 图6, 结构覆盖18.5% |
| 21 | 1_自定义版式 | card-grid（卡片栅格页） | 检测到 ≥3 个等宽结构块，说明用栅格承载并列信息——优先级高于「文字多」；元素22, 字672, 最大30.0pt, 图4, 结构覆盖12.0% |
| 22 | 02 | card-grid（卡片栅格页） | 检测到 ≥3 个等宽结构块，说明用栅格承载并列信息——优先级高于「文字多」；元素11, 字447, 最大30.0pt, 图1, 结构覆盖8.5% |
| 23 | 02 | card-grid（卡片栅格页） | 检测到 ≥3 个等宽结构块，说明用栅格承载并列信息——优先级高于「文字多」；元素25, 字326, 最大30.0pt, 图10, 结构覆盖16.1% |
| 24 | 02 | card-grid（卡片栅格页） | 检测到 ≥3 个等宽结构块，说明用栅格承载并列信息——优先级高于「文字多」；元素102, 字909, 最大30.0pt, 图11, 结构覆盖14.3% |
| 25 | 1_自定义版式 | content（常规内容页） | 未命中任何特殊形态；元素25, 字238, 最大60.0pt, 图6, 结构覆盖20.3% |
| 26 | 02 | dense-content（密集正文页） | 文字量大且元素多；元素72, 字414, 最大30.0pt, 图8, 结构覆盖6.7% |
| 27 | 02 | dense-content（密集正文页） | 文字量大且元素多；元素55, 字507, 最大30.0pt, 图4, 结构覆盖9.1% |
| 28 | 02 | card-grid（卡片栅格页） | 检测到 ≥3 个等宽结构块，说明用栅格承载并列信息——优先级高于「文字多」；元素68, 字651, 最大30.0pt, 图9, 结构覆盖13.0% |
| 29 | 02 | card-grid（卡片栅格页） | 检测到 ≥3 个等宽结构块，说明用栅格承载并列信息——优先级高于「文字多」；元素38, 字600, 最大30.0pt, 图3, 结构覆盖15.6% |
| 30 | 02 | data（数据页） | 含原生图表或表格对象；元素5, 字180, 最大30.0pt, 图1, 结构覆盖13.5% |
| 31 | 02 | dense-content（密集正文页） | 文字量大且元素多；元素9, 字444, 最大30.0pt, 图6, 结构覆盖10.6% |
| 32 | 02 | dense-content（密集正文页） | 文字量大且元素多；元素42, 字519, 最大30.0pt, 图5, 结构覆盖10.6% |
| 33 | 02 | card-grid（卡片栅格页） | 检测到 ≥3 个等宽结构块，说明用栅格承载并列信息——优先级高于「文字多」；元素40, 字712, 最大100.0pt, 图1, 结构覆盖10.8% |
| 34 | 1_自定义版式 | content（常规内容页） | 未命中任何特殊形态；元素25, 字225, 最大60.0pt, 图6, 结构覆盖15.2% |
| 35 | 1_自定义版式 | card-grid（卡片栅格页） | 检测到 ≥3 个等宽结构块，说明用栅格承载并列信息——优先级高于「文字多」；元素24, 字277, 最大30.0pt, 图6, 结构覆盖4.7% |
| 36 | 02 | dense-content（密集正文页） | 文字量大且元素多；元素48, 字1016, 最大30.0pt, 图2, 结构覆盖17.6% |
| 37 | 02 | dense-content（密集正文页） | 文字量大且元素多；元素38, 字1150, 最大30.0pt, 图6, 结构覆盖17.0% |
| 38 | 02 | dense-content（密集正文页） | 文字量大且元素多；元素32, 字1007, 最大30.0pt, 图5, 结构覆盖21.4% |
| 39 | 02 | card-grid（卡片栅格页） | 检测到 ≥3 个等宽结构块，说明用栅格承载并列信息——优先级高于「文字多」；元素38, 字1423, 最大30.0pt, 图6, 结构覆盖25.0% |
| 40 | 1_自定义版式 | content（常规内容页） | 未命中任何特殊形态；元素68, 字253, 最大30.0pt, 图8, 结构覆盖9.6% |
| 41 | 02 | dense-content（密集正文页） | 文字量大且元素多；元素39, 字516, 最大30.0pt, 图4, 结构覆盖10.7% |
| 42 | 1_自定义版式 | dense-content（密集正文页） | 文字量大且元素多；元素23, 字573, 最大30.0pt, 图10, 结构覆盖9.3% |
| 43 | 02 | dense-content（密集正文页） | 文字量大且元素多；元素43, 字663, 最大30.0pt, 图9, 结构覆盖10.5% |
| 44 | 02 | card-grid（卡片栅格页） | 检测到 ≥3 个等宽结构块，说明用栅格承载并列信息——优先级高于「文字多」；元素21, 字435, 最大30.0pt, 图9, 结构覆盖7.9% |
| 45 | 1_自定义版式 | content（常规内容页） | 未命中任何特殊形态；元素25, 字238, 最大60.0pt, 图6, 结构覆盖17.9% |
| 46 | 02 | card-grid（卡片栅格页） | 检测到 ≥3 个等宽结构块，说明用栅格承载并列信息——优先级高于「文字多」；元素225, 字1522, 最大30.0pt, 图2, 结构覆盖19.8% |
| 47 | 02 | dense-content（密集正文页） | 文字量大且元素多；元素58, 字710, 最大30.0pt, 图19, 结构覆盖26.3% |
| 48 | 1_自定义版式 | cover（满版视觉 + 超大标题） | 全幅图形底 + 超大字号 + 文字极少；元素3, 字25, 最大40.0pt, 图2, 结构覆盖17.4% |

形态分布：{'raster-page（整页压平·推断）': 14, 'full-image statement': 1, 'content（常规内容页）': 6, 'card-grid（卡片栅格页）': 13, 'dense-content（密集正文页）': 12, 'data（数据页）': 1, 'cover（满版视觉 + 超大标题）': 1}

## 五之二、逐页文本（已修双计数；每页截断，全文看 profile.json）

**[01]** —（整页压平，文本在图里，需看图）

**[02]** —（整页压平，文本在图里，需看图）

**[03]** —（整页压平，文本在图里，需看图）

**[04]** —（整页压平，文本在图里，需看图）

**[05]** —（整页压平，文本在图里，需看图）

**[06]** —（整页压平，文本在图里，需看图）

**[07]** —（整页压平，文本在图里，需看图）

**[08]** —（整页压平，文本在图里，需看图）

**[09]** —（整页压平，文本在图里，需看图）

**[10]** —（整页压平，文本在图里，需看图）

**[11]** —（整页压平，文本在图里，需看图）

**[12]** —（整页压平，文本在图里，需看图）

**[13]** —（整页压平，文本在图里，需看图）

**[14]** —（整页压平，文本在图里，需看图）

**[15]** About LONGi Energy Storage / Building the Next-Gen “Solar Generator”

**[16]** PART 1 / PART 2 / LONGi ONE — Ending the Fragmented Era / PART 3 / 5S Innovation: Design For Optimal System / PART 5 / Global Trust: Proven At Scale / PART 4 / LONGi ONE Product Portfolio / From Leading “Solar Revolution” / to Defining the “Solar Generator”

**[17]** LONGi Leads Energy Transition 1.0 / Leading Solar Innovation: Unlocking Solar Energy’s Infinite Potential / Relentlessly extend the leadership landscapes by researching and developing innovative technologies. / Polycrystalline / Cell efficiency / 21%-24% / 2016-2021 / Monocrystalline replaces polycrystalline / PERC / Theoretical maximum / efficiency / 24.5% / PERC / 2022-Now / New technology revolution / setting mutiple world records / Cell efficiency / 28%+ / HIBC / Modular maximum / efficiency / 26.4% / BC / HIBC / Solar cell maximum / efficiency / 28.13% / HIBC / TSCs / Crystalline Silicon-…

**[18]** The Tipping Point: The Challenges of Solar Energy / The next challenge is no longer generating more solar energy. It’s about how energy is managed, delivered and utilized. / Every kWh needs greater value. / Low grid utilization: growing generation capacity lead to structural grid congestion / Rapid PV deployment: daytime supply-demand imbalances leads to net load volatility / Part 1 | Part 2 | Part 3 | Part 4 | Part 5 / From Changing Solar to Defining the “Solar Generator”

**[19]** Generate / Store / Dispatch / Optimize / Deliver Dependable Energy / More than solar. A complete energy system. / Energy Transition 2.0: The Future of Energy Is “Solar Generator” / Transforming intermittent solar into dependable, dispatchable and valuable energy. / Solar Generator is an integrated energy system that generates, stores, manages and delivers renewable energy whenever it is needed. Solar-Plus-Storage Will Become a Mainstream Power Source. / Part 1 | Part 2 | Part 3 | Part 4 | Part 5 / From Changing Solar to Defining the “Solar Generator”

**[20]** PART 2 / LONGi ONE — Ending the Fragmented Era / PART 5 / Global Trust: Proven At Scale / PART 3 / 5S Innovation: Design For Optimal System / PART 4 / LONGi ONE Product Portfolio / PART 1 / From Leading “Solar Revolution” / to Defining the “Solar Generator”

**[21]** More Than Paying for, / Customers Are Even Suffering From Fragmented Systems / Part 1 | Part 2 | Part 3 | Part 4 | Part 5 / LONGi ONE — Ending the Fragmented Era / Safety Risks / Efficiency Bottlenecks / Unclear Accountability / Safety incidents increase due to low integration / Limited system efficiency by poor coordination / Multiple vendors create unclear responsibility boundaries / ~4-5 / The average number of suppliers invloved in one ESS projects / 1 per 10 days / Fire accidents globally related / to ESS in 2025 / >€400 million / The average direct economic loss caused by fire accidents …

**[22]** Part 1 | Part 2 | Part 3 | Part 4 | Part 5 / LONGi ONE — Ending the Fragmented Era / One System / Full-stack in-house PV & BESS system integrated as one / One Platform / The self-developed intelligent collaborative software platform / One Responsibility / The turnkey solution and integrated O&M services / From physical assembly to “Native Integration” / Ultimate BC Technology × 5S Fully Self-Developed ESS / How Can the Challenges of Fragmented Systems Be Solved?

**[23]** Optimal System / BMS / iCCS / EMS / PCS / TMS / Highest Efficiency / Optimal System Means / The Architecture behind LONGi ONE: Full-Stack In-House Innovation / Part 1 | Part 2 | Part 3 | Part 4 | Part 5 / LONGi ONE — Ending the Fragmented Era / Extreme Safety / solar panel / Full-stack in-house R&D is the only way to achieve true system optimization.

**[24]** The Value Propositions behind LONGi ONE / Part 1 | Part 2 | Part 3 | Part 4 | Part 5 / LONGi ONE — Ending the Fragmented Era / Optimized LCOS / Strong Bankability / Delivery Excellence / Extreme Safety / Native Solar-Storage Integration / Ultimate Total-Cost-of-Ownership / Confidence backed by LONGi Group. / From Design to lifecycle service. / One integrated approach from generation to storage. / Recognized Safety Leader in the Industry / BC and BESS / high efficiency coupling / Global All-in-one / CoE Network / -30% / Delivery Lead Time / 13+ GWh / Delivered Globally / 50 GWh / Production Cap…

**[25]** PART 2 / LONGi ONE — Ending the Fragmented Era / PART 3 / 5S Innovation: Design For Optimal System / PART 5 / Global Trust: Proven At Scale / PART 4 / LONGi ONE Product Portfolio / PART 1 / From Leading “Solar Revolution” / to Defining the “Solar Generator”

**[26]** Different / Part 1 | Part 2 | Part 3 | Part 4 | Part 5 / 5S Innovation: Design For Optimal System / Why Fragmented Systems Reach Their Limits? / Optimized Independently / BMS / Supplier / CCS / Supplier / EMS / Supplier / PCS Supplier / TMS / Supplier / Fragmented Solar-Storage Systems / Customer / Energy Storage System / Nobody optimizes and / responsibile for the whole system. / Designed architecture / Software / Logic / Update cycles / Responsibilities

**[27]** LONGi ONE: Optimizing the Entire Energy System / Part 1 | Part 2 | Part 3 | Part 4 | Part 5 / 5S Innovation: Design For Optimal System / The performance of that system is determined not by the strongest component, but by how every component works together. / That's why LONGi takes a different approach. / LONGi ONE Systems / LONGi iCCS / LONGi TMS / LONGi BMS / LONGi PCS / Grid / Grid / PACK / LONGi EMS / (Local) / Cell / Communication / Cooling circuit / Power Flow / Designed for Optimal Systems / LONGi ONE / Energy Storage System / OneOS(Cloud)

**[28]** Anticipating Every Risk / Understanding Every Cell / Controlling Every Power Flow / Optimizing Every Decision by AI / Controlling Temperature Range For Optimal System Efficiency / iCCS / Safety Intelligence / BMS / Battery Intelligence / PCS / Power Intelligence / EMS / Energy Intelligence / TMS / Thermal Intelligence / One R&D system / One optimization / Safer Assets / Longer Battery Life / Higher Revenue / Better Grid Performance / Higher Efficiency / Five Intelligence Engines Work As One / System Optimization isn't achieved by one technology. It is the result of five intelligence engines wo…

**[29]** Understanding Every Cell / LONGi BMS: For Longer Battery Life / Technical Advantage / What Makes LONGi Different / • Longer battery lifetime • Lower maintenance costs • Enhanced cybersecurity / High-precision cell monitoring / Active balancing technology / International standard-certified cybersecurity (IEC 62443) / Automotive-Grade Standards (IATF 16949 & ISO 26262 ASIL D) / Part 1 | Part 2 | Part 3 | Part 4 | Part 5 / 5S Innovation: Design For Optimal System / LONGi BMS / Industry-leading / SOC ≤ 2.5% / (State of Charge) / More accurate capacity calculation / Maximize the value of every kilo…

**[30]** World's First ESS Safety Early-Warning Standard Verified by TÜV / LONGi’s iCCS vs. Traditional CCS / Part 1 | Part 2 | Part 3 | Part 4 | Part 5 / 5S Innovation: Design For Optimal System

**[31]** LONGi OneOs: Intelligent Platform Upgrade / The system has upgraded from "passive response" to "active decision-making". / AI automatic strategies to increase assets revenue. / Battery Health Center: safety warning+capacity degradation assessment+battery consistency assessment+O&M suggestions+Asset assessment / Better Understanding of Battery (than third-party EMS) / Part 1 | Part 2 | Part 3 | Part 4 | Part 5 / 5S Innovation: Design For Optimal System

**[32]** Part 1 | Part 2 | Part 3 | Part 4 | Part 5 / 5S Innovation: Design For Optimal System / LONGi PCS: For Better Grid Performance / IP66 protection / AI-based arc detection with 99% accuracy / 24/7 active insulation monitoring / Extreme Safety / Peak efficiency >99% / Full operation at 50°C without derating / High Efficiency / Grid-forming & Black start capability / Industry-first TSN ring communication / Faster grid response at microsecond-level / High Performance / Integrated all-in-one solution / Lower costs & faster deployment / Intelligent O&M

**[33]** 01 / 02 / 03 / End-to-End Safety / System-Level Efficiency / Simplified Operations / Three System-Level Advantages of Full-Stack In-house R&D / When thermal runaway happens / iCCS / BMS / EMS / PCS / sensing / judging / system isolation / grid isolation / Faster end-to-end protection / No data fragmentation / Better coordination / Part 1 | Part 2 | Part 3 | Part 4 | Part 5 / 5S Innovation: Design For Optimal System / Installation Lead Time -30% / O&M cost -20% / Clear accountability / / One unified communication architecture / One single operation platform / One technical support team / Factor…

**[34]** PART 2 / LONGi ONE — Ending the Fragmented Era / PART 3 / 5S Innovation: Design For Optimal System / PART 4 / LONGi ONE Product Portfolio / PART 1 / From Changing Solar to Defining the “Solar Generator” / PART 5 / Global Trust: Proven At Scale

**[35]** OneNexus / Microgrid Solution / Hi-MO One / For Business / OneMatrix / OneBank / For Infrastructure / Turnkey Solution For Infrastructure / PCS Flagship / OneSync / Cloud-based Intelligent EMS / OneOS / Part 1 | Part 2 | Part 3 | Part 4 | Part 5 / LONGi ONE Product Portfolio / LONGi ONE Product Portfolio

**[36]** Full Stack In-house Capability Creates Best Performance / For the past 13 years, LONGi has continuously invested into R&D, manufacturing, and testing, which has equipped LONGi with the ability to develop, produce, and test all BESS components except cell. / PACK / CELL / LONGi PCS / LONGi BMS / Self-developed high-precision battery management chips facilitate accurate SOC & SOH estimation, enabling 4-level early warning via iCCS-BMS coordination. / High-efficiency bidirectional power conversion technology, featuring 24/7 online insulation monitoring & AI-based arc fault detection, supporting s…

**[37]** 20%+ reduction in delivery time attributed to factory pre-assembly of AIO products / 50%+ less SAT workload by factory pre-commissioning & high energy density MVS w/o PCS deployed / CAPEX / Leadership / Peak / Performance / OneBank 3.0：the Optimal Choice for the Lowest LCOS / All-in-One (AIO) Independent R&D Native Integration / Built-in String PCS: 430 kW × 4 / OneSync-430 / OneBank 3.0 1.72 MW/6.25 MWh / Part 1 | Part 2 | Part 3 | Part 4 | Part 5 / LONGi ONE Product Portfolio / 93.5% AC-side system RTE, leading industry benchmark by 4% / 99.2% system availability , ensuring year-round stable…

**[38]** LONGiBank 3.0：Ultimate Safety & Performance · Definitive DC Product / Ultimate Safety / Flexible Adaptability / Peak Performance / LONGiBank 3.0 6.25 MWh / Part 1 | Part 2 | Part 3 | Part 4 | Part 5 / LONGi ONE Product Portfolio / Built on Proven Technology · Trusted by Time / Since 2013 · 13+ GWh Deployed · Zero Thermal Runaway / 95.4% DC-side system RTE / 99.5% system availability, high-efficiency hardware and software integration / AI-driven health diagnosis, precise cell-state control, maximized system usable capacity / Innovative iCCS-automotive-grade BMS intelligent synergy technology wi…

**[39]** OneMatrix Solution：Ultimate Flexibility Design · Full-Scenario Application / OneMatrix MVS 3.44~13.8 MVA / Part 1 | Part 2 | Part 3 | Part 4 | Part 5 / LONGi ONE Product Portfolio / Flexible System Configuration · Tailored System Solutions / OneBank 3.0 1.72 MW/6.25 MWh / String PCS: 215/430 kW Modular PCS: 1250~1725 kW / LONGiBank 3.0 with 95.4% RTE, optimal DC solution / 10%+ usable capacity improvement by cluster-level independent management / Compact design delivers industry-leading 13.8 MW AC Skid, maximising site utilization and minimizing footprint. / Peak / Performance / All-scenario A…

**[40]** Ultimate / Safety / Solar-Plus-Storage / Full Stack / R&D / Flexible Expansion / All-Scenario / Intelligent Management / LONGi ONE Product Family for Commercial / Hi-MO One / Hi-MO One Pro / Hi-MO One TA / Part 1 | Part 2 | Part 3 | Part 4 | Part 5 / LONGi ONE Product Portfolio

**[41]** Flexible Expansion / High Efficiency / Intelligent Management / Supports "1+11"x capacity expansion / Meets 2-24 hour LDES requirements / Supports both AC and DC, reducing investment and expansion costs / Multi-energy synergy of PV, diesel generator and storage / Millisecond level off-grid response / Max. system efficiency: 90.5% / Built-in OneOs / Automatic fault isolation and capacity expansion / O&M efficiency rasied by 50% / Flagship For Business: Hi-MO ONE Pro / Part 1 | Part 2 | Part 3 | Part 4 | Part 5 / LONGi ONE Product Portfolio

**[42]** OneNexus H2 / OneNexus M5 / OneNexus M20 / LONGi ONE Product Family for Microgrid / Uninterrupted Power Supply / Keep your business running through any grid outage / Semi-Off-grid/Off-grid Power Supply / Reliable power beyond the grid, at lower cost / Generator Fuel Saving / Cut oil consumption and operating costs / Utility Grid Boost / Enable heavy loads to run beyond grid capacity limits / Renewable Energy Optimization / Maximize renewable energy utilization / Mobile Power Station / Power anywhere, Mobile, Reusable, Reliable / Part 1 | Part 2 | Part 3 | Part 4 | Part 5 / LONGi ONE Product Po…

**[43]** The Innovation Behind M5 / Load always receives stable and higher quality power / Source and load operate independently / Renewable, grid and generator are optimally coordinated / One architecture supports multiple applications / Benefits / Part 1 | Part 2 | Part 3 | Part 4 | Part 5 / LONGi ONE Product Portfolio / Source-Load Decouple Architecture (SLD) / Decouple the Source. Stabilize the Load. Unlock the Microgrid / Generator / Diesel/Gas etc. / PV / Solar Power / Utility Power / Commercial Loads / Building/HVAC/Infrastructure / Motor Loads / Pumps/Compressors/Conveyors / Power Source Side /…

**[44]** High-Voltage Traction, Machine, and EV Battery / Part 1 | Part 2 | Part 3 | Part 4 | Part 5 / LONGi ONE Product Portfolio / Power supply for / Light truck / Power supply for / buses and mining waste dump trucks / Power supply for / heavy truck / Power supply for / Electric vesse / Power supply for / Airport tractor / Power supply for / Forklift / Power supply for / AGV / Power supply for / 24V / • Built for Performance • Worksite Ready • Engineered Safety

**[45]** PART 2 / LONGi ONE — Ending the Fragmented Era / PART 4 / LONGi ONE Product Portfolio / PART 5 / Global Trust: Proven At Scale / PART 3 / 5S Innovation: Design For Optimal System / PART 1 / From Leading “Solar Revolution” / to Defining the “Solar Generator”

**[46]** 3 / 4 / 5 / 6 / 7 / 8 / 9 / 10 / 2 / 2 / 3 / 4 / 5 / 6 / 7 / 8 / 9 / 10 / 1 / 17 / 16 / 11 / 1 / 1 / 16 / Sydney, Australia / 17 / Melbourne, Australia / 1 / Xi’an / Xianyang · Shaanxi / 2 / Ordos, Inner Mongolia / 3 / Yinchuan and Zhongning, Ningxia / 4 / Datong, Shanxi / 5 / Hainan Prefecture , Qinghai / 6 / Taizhou and Wuxi, Jiangsu / 7 / Chuzhou and Wuhu , Anhui / 8 / Quzhou and Jiaxing , Zhejiang / 9 / Baoshan, Lijiang, Chuxiong, Tengchong, and Qujing , Yunnan / 10 / Bắc Giang, Vietnam / 11 / Kuching and Selangor, Malaysia / 1 / Xi'an, China / 2 / Shanghai, China / 3 / Tokyo, Japan / 4 / …

**[47]** 3rd Partner / Call Center / Spare Parts / Training / Practice / Troubleshooting / O&M Center / Commissioning / Repair Center / Localised Support and Services / Partnership &Qualification Development / Knowledge and Training Enablement / Planning / O&M / Optimization / Commissioning / Installation / Design / “28-30” All-in-One CoE: Trusted Partner for Full-Lifecycle Project Success / By the End of 2028, LONGi is committed to establish 30 comprehensive local service centers globally. / LONGi provides CoE(Center of Excellence) as a global full service platform, which is not only a facility, but a…

**[48]** Now, let’s make it yours.

## 五之三、文本体检（对外交付前手查）

- **全角标点混进英文**：3 处
    - p37：`OneBank 3.0：the Optimal Choice for the Lowest LCOS`
    - p38：`LONGiBank 3.0：Ultimate Safety & Performance · Definitive DC `
    - p39：`OneMatrix Solution：Ultimate Flexibility Design · Full-Scenar`
- **中文字体挂在纯拉丁文本上**：475 个 run（跨语言复用未清理）
    - p15：Noto Sans S Chinese Light ← `Building the Next-Gen “Solar Generator”`
    - p16：微软雅黑 ← `LONGi`
    - p16：微软雅黑 ← `ONE — Ending the Fragmented Era`
    - p16：微软雅黑 ← `5S Innovation: Design For Optimal System`
- **同一专有名词两种大小写**：
    - `OneOS` / `OneOs`

- 口径：对外交付前手查三类：① 全角标点混进英文（真事故，客户一眼看出）② 纯拉丁 run 上挂着中文字体（**信号而非缺陷**：拉丁字的渲染走 latin 字体，ea 设成中文字体对英文外观零影响——它的意义是「这份文件是从中文母版翻过来的」，计数高说明跨语言复用未清理，不要当成排版错误去批量改）③ 同一专有名词两种大小写（品牌事故，中文输入环境下极难肉眼发现）。

## 六、视觉量化（渲染图实测）

| 页 | 结构覆盖率 | 满版 | 视觉重心偏移 | 结构块数 |
|---|---|---|---|---|
| slide01.png | 7.2% | 否 | dx 0.3% / dy -3.2% | 20 |
| slide02.png | 11.5% | 否 | dx -20.81% / dy -0.16% | 20 |
| slide03.png | 8.0% | 否 | dx -23.61% / dy 15.75% | 29 |
| slide04.png | 28.7% | 否 | dx 11.62% / dy -0.8% | 4 |
| slide05.png | 24.5% | 是 | dx 7.03% / dy 7.93% | 10 |
| slide06.png | 9.5% | 否 | dx 0.8% / dy -2.74% | 39 |
| slide07.png | 11.9% | 否 | dx -4.59% / dy -4.3% | 27 |
| slide08.png | 9.8% | 否 | dx -8.95% / dy 23.37% | 29 |
| slide09.png | 5.2% | 否 | dx -25.45% / dy 19.91% | 13 |
| slide10.png | 9.6% | 否 | dx -2.17% / dy 25.65% | 17 |
| slide11.png | 20.7% | 否 | dx -1.05% / dy 1.46% | 34 |
| slide12.png | 20.5% | 否 | dx -2.88% / dy 4.5% | 25 |
| slide13.png | 32.8% | 否 | dx 9.78% / dy -0.65% | 23 |
| slide14.png | 17.9% | 否 | dx -4.97% / dy 3.82% | 15 |
| slide15.png | 15.9% | 否 | dx 0.12% / dy -8.25% | 31 |
| slide16.png | 7.6% | 是 | dx -0.59% / dy -6.53% | 23 |
| slide17.png | 10.4% | 否 | dx -5.28% / dy 10.11% | 29 |
| slide18.png | 8.0% | 否 | dx -6.03% / dy 9.25% | 15 |
| slide19.png | 10.8% | 否 | dx -2.74% / dy 8.22% | 29 |
| slide20.png | 18.5% | 是 | dx -1.68% / dy -4.85% | 34 |
| slide21.png | 12.0% | 否 | dx -2.39% / dy 5.15% | 36 |
| slide22.png | 8.5% | 否 | dx -5.82% / dy 12.11% | 19 |
| slide23.png | 16.1% | 否 | dx -5.57% / dy 9.32% | 14 |
| slide24.png | 14.3% | 否 | dx -5.04% / dy 8.95% | 36 |
| slide25.png | 20.3% | 否 | dx -4.31% / dy 5.91% | 26 |
| slide26.png | 6.7% | 否 | dx -5.65% / dy 10.13% | 22 |
| slide27.png | 9.1% | 否 | dx -5.89% / dy 8.97% | 26 |
| slide28.png | 13.0% | 否 | dx -5.49% / dy 10.24% | 31 |
| slide29.png | 15.6% | 否 | dx -4.96% / dy 9.6% | 24 |
| slide30.png | 13.5% | 否 | dx -3.77% / dy 7.58% | 37 |
| slide31.png | 10.6% | 否 | dx -5.5% / dy 10.33% | 25 |
| slide32.png | 10.6% | 否 | dx -5.66% / dy 10.63% | 12 |
| slide33.png | 10.8% | 否 | dx -5.03% / dy 9.34% | 31 |
| slide34.png | 15.2% | 是 | dx -3.76% / dy 1.06% | 31 |
| slide35.png | 4.7% | 否 | dx -1.49% / dy 4.17% | 17 |
| slide36.png | 17.6% | 否 | dx -5.56% / dy 8.48% | 15 |
| slide37.png | 17.0% | 否 | dx -5.72% / dy 9.64% | 25 |
| slide38.png | 21.4% | 否 | dx -4.76% / dy 8.77% | 21 |
| slide39.png | 25.0% | 否 | dx -3.9% / dy 7.85% | 23 |
| slide40.png | 9.6% | 是 | dx -2.56% / dy -7.63% | 31 |
| slide41.png | 10.7% | 否 | dx -3.79% / dy 9.85% | 13 |
| slide42.png | 9.3% | 是 | dx -1.04% / dy -5.67% | 25 |
| slide43.png | 10.5% | 否 | dx -5.44% / dy 10.75% | 29 |
| slide44.png | 7.9% | 否 | dx -5.78% / dy 10.75% | 35 |
| slide45.png | 17.9% | 是 | dx -2.39% / dy 11.04% | 20 |
| slide46.png | 19.8% | 否 | dx -5.35% / dy 9.26% | 25 |
| slide47.png | 26.3% | 否 | dx -4.05% / dy 6.45% | 35 |
| slide48.png | 17.4% | 是 | dx 0.11% / dy -7.98% | 33 |

**跨页一致性**

- left_margin_pct_mean: 2.93
- left_margin_pct_stdev: 0.89
- left_margin_consistent: True
- right_margin_pct_mean: 3.06
- right_margin_pct_stdev: 1.05
- right_margin_consistent: True
- top_margin_pct_mean: 4.81
- top_margin_pct_stdev: 2.77
- top_margin_consistent: False
- structure_coverage_mean: 0.1417
- full_bleed_pages: ['slide05.png', 'slide16.png', 'slide20.png', 'slide34.png', 'slide40.png', 'slide42.png', 'slide45.png', 'slide48.png']

`structure_coverage` = 有结构（边缘）的像素占比。低且稳 = 克制且有纪律；高 = 拥挤。

## 七、留给解读的问题（机器答不了，需要模型来判）

1. 这套色板的**分工**是什么——谁是底、谁是主、谁是点睛？为什么这么分？
2. 字号阶梯的**级差**是否成比例？哪一级承担了叙事上的什么角色？
3. 栅格为什么是这几列？和内容的**信息结构**是什么关系？
4. 逐页的**节奏**：疏密怎么交替？哪里故意留白、哪里故意压满？
5. 哪些是**真规则**（多页复现），哪些可能是**一次性巧合**？
