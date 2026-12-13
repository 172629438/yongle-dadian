# 拆解报告 · daschu.pptx

- 画布：12.5986 × 7.0868 in（16:9，比例 1.7778）
- 页数：25　　版式：25 页用了 3 种 layout、1 个母版
- 版式明细（页:版式部件名）：1:slideLayout1.xml　2:slideLayout6.xml　3:slideLayout6.xml　4:slideLayout6.xml　5:slideLayout3.xml　6:slideLayout6.xml　7:slideLayout6.xml　8:slideLayout6.xml　9:slideLayout6.xml　10:slideLayout6.xml　11:slideLayout6.xml　12:slideLayout6.xml　13:slideLayout6.xml　14:slideLayout6.xml　15:slideLayout6.xml　16:slideLayout1.xml　17:slideLayout6.xml　18:slideLayout6.xml　19:slideLayout6.xml　20:slideLayout1.xml　21:slideLayout6.xml　22:slideLayout1.xml　23:slideLayout1.xml　24:slideLayout6.xml　25:slideLayout1.xml
- 来源（原机路径，历史记录）：`daschu.pptx`

> 本文件只写**机器测到的事实**。为什么这样设计、好在哪——由模型基于这些事实来写。事实与解读分开，是为了不把偶然当成规律。

## 一、色彩体系

**主题色板（theme1.xml，作者声明的）**

| 槽位 | 色值 |
|---|---|
| dk1 | #000000 |
| lt1 | #FFFFFF |
| dk2 | #1F497D |
| lt2 | #EEECE1 |
| accent1 | #4F81BD |
| accent2 | #C0504D |
| accent3 | #9BBB59 |
| accent4 | #8064A2 |
| accent5 | #4BACC6 |
| accent6 | #F79646 |
| hlink | #0000FF |
| folHlink | #800080 |

**实际用色（按出现次数，这才是真品牌色）**

| 色值 | 次数 | 占比 | 角色推测 |
|---|---|---|---|
| `#E60012` | 47 | 16.3% | primary |
| `white` | 35 | 12.2% | neutral |
| `#00B0F0` | 28 | 9.7% | primary |
| `#BC9754` | 27 | 9.4% | primary |
| `#FF0000` | 27 | 9.4% | primary |
| `#00B050` | 12 | 4.2% | accent |
| `#FFFFFF` | 10 | 3.5% | neutral |
| `#00F0FF` | 9 | 3.1% | accent |
| `#0A1836` | 8 | 2.8% | accent |
| `#060E22` | 8 | 2.8% | accent |
| `#1E6E9E` | 8 | 2.8% | accent |
| `#00E5FF` | 8 | 2.8% | accent |

**渲染后实际观感占比**

- `#000000` — 13.9%
- `#000018` — 7.0%
- `#181818` — 5.0%
- `#F0F0F0` — 3.8%
- `#181830` — 3.2%
- `#303030` — 2.0%
- `#001818` — 1.7%
- `#D8D8D8` — 1.4%

用色总数：**39** 个。（越克制越像体系；>40 个通常意味着没有色彩纪律）

## 二、字体与字号阶梯

**字体配对**

- `Calibri` — 使用 214 次
- `+mj-lt` — 使用 181 次
- `等线` — 使用 148 次
- `方正兰亭黑简体` — 使用 138 次
- `微软雅黑` — 使用 116 次
- `+mj-ea` — 使用 107 次
- `+mn-ea` — 使用 98 次
- `Arial Unicode MS` — 使用 69 次
- `方正兰亭中粗黑简体` — 使用 36 次
- `+mn-lt` — 使用 34 次
- `Segoe UI` — 使用 27 次
- `Nunito Sans ExtraBold` — 使用 27 次
- `Arial` — 使用 26 次
- `方正兰亭中黑简体` — 使用 24 次
- `HarmonyOS Sans SC Black` — 使用 5 次
- `Nunito Sans` — 使用 5 次
- `Century Gothic` — 使用 3 次
- `Microsoft YaHei UI` — 使用 1 次
- `Bahnschrift` — 使用 1 次

**字号阶梯**（高频字号排行 + 相邻比值）

| 字号 | 使用次数 |
|---|---|
| 8.0pt | 37 |
| 8.95pt | 47 |
| 9.0pt | 42 |
| 9.45pt | 22 |
| 10.0pt | 294 |
| 10.5pt | 67 |
| 10.65pt | 35 |
| 11.0pt | 19 |
| 12.0pt | 152 |
| 14.0pt | 82 |
| 16.0pt | 25 |
| 20.0pt | 28 |

**相邻常用字号比值**（用来认级差体系）

- 8.0 → 8.95：**1.119x**
- 8.95 → 9.0：**1.006x**
- 9.0 → 9.45：**1.05x**
- 9.45 → 10.0：**1.058x**
- 10.0 → 10.5：**1.05x**
- 10.5 → 10.65：**1.014x**
- 10.65 → 11.0：**1.033x**
- 11.0 → 12.0：**1.091x**
- 12.0 → 14.0：**1.167x**
- 14.0 → 16.0：**1.143x**
- 16.0 → 20.0：**1.25x**

- 命中经典比例 → 5:4: 16.0→20.0

字号种类数：**29**

## 三、版面与栅格

- 左边距：3.61%（跨页一致：False）
- 右边距：4.38%（跨页一致：False）
- 上边距：6.4%
- 判据：百分比是相对画布；标准差 ≤1.2% 才认为建立了统一边距规则

- 正文区列数候选（逐页）：[1, 6, 9, 16, 3, 4, 1, 5, 2, 6, 4, 2, 3, 2, 2, 2, 1, 1, 1, 2, 2, 1]
- 列数分布：{'1': 6, '6': 2, '9': 1, '16': 1, '3': 2, '4': 2, '5': 1, '2': 7}
- 口径：列数取自正文区（切掉页眉页脚带），避免横跨元素把分栏抹平；看分布而不是众数，因为每页承载的信息结构本就不同

**对齐习惯**

- ctr: 433
- l: 248
- r: 10
- just: 11

## 四、跨页复用组件（模板化痕迹）

| 组件 | 尺寸(in) | 相对位(左%,上%) | 出现在 | 文本样例 |
|---|---|---|---|---|
| `文本框` | 9.84 × 0.4 | 3.1%, 3.7% | 第 6, 7, 8, 18, 21, 24 页 | OneBank 3.0：the Optimal Choice for the Lowes |
| `文本框` | 10.62 × 0.4 | 3.1%, 3.7% | 第 9, 10, 11, 13, 14, 15 页 | Innovative Intelligent Cell Connection Syste |
| `图片` | 1.18 × 0.29 | 87.6%, 3.6% | 第 1, 2, 3, 4, 25 页 |  |
| `任意多边形: 形状` | 0.09 × 0.09 | 37.6%, 56.1% | 第 5, 6, 16, 17, 18 页 |  |
| `任意多边形: 形状` | 0.15 × 0.08 | 37.4%, 59.3% | 第 5, 6, 16, 17, 18 页 |  |
| `任意多边形: 形状` | 0.11 × 0.19 | 36.2%, 56.3% | 第 5, 6, 16, 17, 18 页 |  |
| `任意多边形: 形状` | 0.28 × 0.3 | 37.6%, 54.5% | 第 5, 6, 16, 17, 18 页 |  |
| `任意多边形: 形状` | 0.38 × 0.14 | 36.2%, 54.5% | 第 5, 6, 16, 17, 18 页 |  |
| `任意多边形: 形状` | 0.19 × 0.13 | 38.4%, 57.1% | 第 5, 6, 16, 17, 18 页 |  |
| `任意多边形: 形状` | 0.18 × 0.38 | 37.2%, 55.1% | 第 5, 6, 16, 17, 18 页 |  |
| `图片` | 12.6 × 7.09 | 0.0%, 0.0% | 第 5, 16, 22, 23 页 |  |
| `标题` | 5.12 × 0.26 | 29.7%, 11.1% | 第 6, 7, 8, 18 页 | All-in-One (AIO) Independent R&D Native Inte |

相对位是母版血统的指纹：组件「长什么样」可以巧合重复，『放在哪』（如 logo 固定于 87.6%, 3.6%）不会。
## 五、逐页形态

| 页 | 版式 | 形态判定 | 机器依据 |
|---|---|---|---|
| 1 | 1_自定义版式 | full-image statement | 整页图片 + 极短文本；元素6, 字43, 最大26.65pt, 图2, 结构覆盖17.1% |
| 2 | 02 | card-grid（卡片栅格页） | 检测到 ≥3 个等宽结构块，说明用栅格承载并列信息——优先级高于「文字多」；元素79, 字282, 最大21.35pt, 图2, 结构覆盖7.9% |
| 3 | 02 | content（常规内容页） | 未命中任何特殊形态；元素11, 字93, 最大20.0pt, 图3, 结构覆盖5.4% |
| 4 | 02 | card-grid（卡片栅格页） | 检测到 ≥3 个等宽结构块，说明用栅格承载并列信息——优先级高于「文字多」；元素28, 字103, 最大20.0pt, 图6, 结构覆盖8.8% |
| 5 | 完全空白 | card-grid（卡片栅格页） | 检测到 ≥3 个等宽结构块，说明用栅格承载并列信息——优先级高于「文字多」；元素51, 字139, 最大24.0pt, 图1, 结构覆盖10.3% |
| 6 | 02 | dense-content（密集正文页） | 文字量大且元素多；元素36, 字1058, 最大20.0pt, 图5, 结构覆盖18.3% |
| 7 | 02 | card-grid（卡片栅格页） | 检测到 ≥3 个等宽结构块，说明用栅格承载并列信息——优先级高于「文字多」；元素58, 字825, 最大20.0pt, 图1, 结构覆盖16.4% |
| 8 | 02 | card-grid（卡片栅格页） | 检测到 ≥3 个等宽结构块，说明用栅格承载并列信息——优先级高于「文字多」；元素54, 字705, 最大20.0pt, 图8, 结构覆盖9.8% |
| 9 | 02 | card-grid（卡片栅格页） | 检测到 ≥3 个等宽结构块，说明用栅格承载并列信息——优先级高于「文字多」；元素47, 字930, 最大20.0pt, 图9, 结构覆盖23.7% |
| 10 | 02 | card-grid（卡片栅格页） | 检测到 ≥3 个等宽结构块，说明用栅格承载并列信息——优先级高于「文字多」；元素60, 字1151, 最大20.0pt, 图12, 结构覆盖17.6% |
| 11 | 02 | card-grid（卡片栅格页） | 检测到 ≥3 个等宽结构块，说明用栅格承载并列信息——优先级高于「文字多」；元素20, 字1112, 最大20.0pt, 图3, 结构覆盖21.3% |
| 12 | 02 | card-grid（卡片栅格页） | 检测到 ≥3 个等宽结构块，说明用栅格承载并列信息——优先级高于「文字多」；元素34, 字1392, 最大20.0pt, 图3, 结构覆盖33.9% |
| 13 | 02 | dense-content（密集正文页） | 文字量大且元素多；元素42, 字614, 最大24.0pt, 图8, 结构覆盖14.9% |
| 14 | 02 | card-grid（卡片栅格页） | 检测到 ≥3 个等宽结构块，说明用栅格承载并列信息——优先级高于「文字多」；元素38, 字1237, 最大20.0pt, 结构覆盖16.4% |
| 15 | 02 | card-grid（卡片栅格页） | 检测到 ≥3 个等宽结构块，说明用栅格承载并列信息——优先级高于「文字多」；元素44, 字1358, 最大20.0pt, 图1, 结构覆盖16.9% |
| 16 | 1_自定义版式 | card-grid（卡片栅格页） | 检测到 ≥3 个等宽结构块，说明用栅格承载并列信息——优先级高于「文字多」；元素25, 字146, 最大28.0pt, 图4, 结构覆盖16.8% |
| 17 | 02 | card-grid（卡片栅格页） | 检测到 ≥3 个等宽结构块，说明用栅格承载并列信息——优先级高于「文字多」；元素36, 字1362, 最大20.0pt, 图5, 结构覆盖27.6% |
| 18 | 02 | card-grid（卡片栅格页） | 检测到 ≥3 个等宽结构块，说明用栅格承载并列信息——优先级高于「文字多」；元素32, 字1184, 最大20.0pt, 图4, 结构覆盖24.8% |
| 19 | 02 | dense-content（密集正文页） | 文字量大且元素多；元素48, 字407, 最大20.0pt, 图13, 结构覆盖20.7% |
| 20 | 1_自定义版式 | content（常规内容页） | 未命中任何特殊形态；元素16, 字176, 最大20.0pt, 图8, 结构覆盖21.9% |
| 21 | 02 | dense-content（密集正文页） | 文字量大且元素多；元素46, 字850, 最大20.0pt, 图1, 结构覆盖18.1% |
| 22 | 1_自定义版式 | content（常规内容页） | 未命中任何特殊形态；元素6, 字186, 最大24.0pt, 图2, 结构覆盖5.3% |
| 23 | 1_自定义版式 | full-image statement | 整页图片 + 极短文本；元素2, 字20, 最大54.0pt, 图1, 结构覆盖3.8% |
| 24 | 02 | card-grid（卡片栅格页） | 检测到 ≥3 个等宽结构块，说明用栅格承载并列信息——优先级高于「文字多」；元素139, 字840, 最大20.0pt, 图30, 结构覆盖20.8% |
| 25 | 1_自定义版式 | cover（满版视觉 + 超大标题） | 全幅图形底 + 超大字号 + 文字极少；元素3, 字25, 最大32.0pt, 图2, 结构覆盖18.5% |

形态分布：{'full-image statement': 2, 'card-grid（卡片栅格页）': 15, 'content（常规内容页）': 3, 'dense-content（密集正文页）': 4, 'cover（满版视觉 + 超大标题）': 1}

## 五之二、逐页文本（已修双计数；每页截断，全文看 profile.json）

**[01]** Designed for Life-time Value / 隆基储能公共事业级产品线介绍

**[02]** 能源转型1.0时代，隆基领航 / 引领光伏创新：释放光芒无限潜能 / 持续投入技术研发，巩固行业领先地位 / 多晶硅 / 电池效率 / 21%-24% / 2016-2021 / 单晶取代多晶 / 单晶PERC / 电池转换效率达 / 24.06% / PERC / 隆基HIBC电池转换效率 / 28.13% / 晶硅-钙钛矿叠层电池 / 原型器件效率35.5% / TSCs / HIBC / 隆基HIBC组件转换效率26.4% / HIBC / 晶硅-钙钛矿两端叠层电池 / 大面积转换效率34.1% / 2T / 2000-2016 / 电池效率 / <20% / BSF / BSF / 2022-Now / 新技术革命，高效电池量产 / 多项参数保持世界纪录 / 创造世界纪录

**[03]** 可再生能源的下一个挑战 / 下一个挑战不再是发更多的电，而是如何对能源进行管理、输送和利用 / 电网利用率承压：装机规模激增，导致结构性输电阻塞 / 光伏大规模快速投建：日间供需失衡，造成净负荷波动

**[04]** 生产 / 储存 / 调度 / 优化 / 交付可靠能源 / 不止于光伏，更是一套完整的能源系统。 / 能源转型 2.0：未来能源，即是 “阳光发电机” / 阳光发电机是一种集成式的能源系统，将间歇性太阳能转变为可靠、可调度且有价值的能源

**[05]** OneBank 3.0 / Utility-scale Battery Energy Storage Flagship / Peak / Performance / Ultimate / Safety / Delivery / Leadership / End-to-End Accountability

**[06]** 20%+ reduction in delivery time attributed to factory pre-assembly of AIO products / 50%+ less SAT workload by factory pre-commissioning & high energy density MVS w/o PCS deployed / Delivery / Leadership / Peak / Performance / OneBank 3.0：the Optimal Choice for the Lowest LCOS / All-in-One (AIO) Independent R&D Native Integration / Built-in String PCS: 430 kW × 4 / OneSync-430 / OneBank 3.0 1.72 MW/6.25 MWh / 93.5% AC-side system RTE / 99.2% system availability , ensuring year-round stable operation / 6–8% usable capacity improvement by cluster-level management / End-to-End / Accountability / …

**[07]** Explosion Vent Panel / Pack / Cell / iCCS / BMS / PCS / Container / EMS / TMS / Self-developed high-precision battery management chips facilitate accurate cell status estimation, enabling 4-level early warning via iCCS-BMS coordination. / High-efficiency bidirectional power conversion technology, featuring 24/7 online insulation monitoring & AI-based arc fault detection, supporting grid forming and black start / Intelligent cloud algorithms empower precise energy scheduling; open & compatible, flexible scaling, multiple income streams / AI-driven intelligent liquid cooling temperature control …

**[08]** 3-level architecture / SOC error ≤ 2.5% / SOH error ≤ 4% / BMS / / Comprehensive Safety Control / iCCS / / Cell-level full lifecycle Safety Monitor / TMS / / Comprehensive Thermal Equalization Strategy / EMS / / Site-Level EMS / PCS / / Liquid-cooling String PCS / 4-level thermal runaway early warning / Voltage acquisition accuracy ≤≤±±3mV / Cell-level voltage withstand ≥ 1500V / Hybrid SiC, peak Efficiency 99.1% / Full power operation@50℃ / GFM & black start available / Temperature difference within a Pack: ≤ 2.5℃;; / 10 yrs liquid change free / 77×24 real-time monitoring / Second-level respo…

**[09]** Innovative Intelligent Cell Connection System - the Cutting-Edge Neural Hub / Measure the battery voltage & temperature / iCCS2.0 / (2023-2026) / iCCS3.0 / (2026-now) / iCCS1.0 / (2020-2023) / Add electrolyte leakage & gas leakage sensor / Introduce battery deformation stress sensor / Stress Sensor / Short circuit detection circuit / ((Detecting the status of the cell's pressure relief valve, indicating liquid leakage) / VVoltage (VV) and NTC module temperature (TT) sensors / II--VV--TT Monitoring + / Cloud Big Data AI Algorithm / 15-min Advance Cooling / via Stress Sensing / 3-5 min Early Ele…

**[10]** ISO 26262 / Highest safety level certification / IATF 16949 / Automotive-grade certification / Automotive-grade CCertificationss / Cell LLevel / Cell-level Data Monitoring & Balancing Control / Cluster-Level / Balancing OOptimization && SStrategy SSynergy / Current, voltage & insulation resistance (grounding) sampling / Cluster-level SOC & SOH estimation / Contactor control and diagnosis / Fault diagnosis & alarm management / Array-Level / Power DDistribution && Synchronous Control / Container-level SOC & SOH estimation; / Charge & discharge management; / Environment monitoring access / Therma…

**[11]** OneSync String PCS - Superior Reliability & Efficiency / OneSync-430 430 kW PCS / AI Arc Fault Detection / 24/7 Active Insulation Monitoring / Cluster-level Management, mitigating the barrel effect & circulating current; / Hybrid SiC power modules, peak efficiency up to 99.1%;; / Charge-discharge switch <20 ms;; / Intelligent liquid cooling, 50℃ operation without derating;; / TSN ring network communication with μs-level synchronization / High Efficiency & Superior Performance / High Stability & Easy Maintenance / μs-level fault waveform recording for rapid fault pinpointing;; / Three-level PCS…

**[12]** Thermal Management System - Innovation for Optimized Auxiliary Power / Stable Cooling Performance / Dual-system & 4-evaporator (DS4E) architecture / Eliminating refrigerant maldistribution and heat exchange inconsistency caused by on-site airflow deviation / To ensure sufficient refrigerant supercooling before expansion valve, maintaining constant cooling capacity under diverse installation conditions / Extended Serive Life & / Minimize Auxiliary Power / Intelligent Free-Cooling Design / At low ambient temperatures, the coolant exchanges heat directly through the free-cooling branch: the water…

**[13]** IP55 Protection / C5 Corrosion Resistance / -40~60ºC Wide Temp. Range / 3000 m Full Power Operation / Noise < 65 dB(A) / Intelligent Liquid Cooling, Temp. Diff. within a pack ≤ 2.5ºC / < 1% THDi / P/Q,, V/f,, VSG Modes / HVRT/LVRT Capability / 93.5% RTE - AC Side / 99.2% Availability / Modbus TCP, IEC104, IEC 61850 Comm. Protocal / 2-hour fire resistance / OneBank 3.0 1.72 MW/6.25 MWh / OneMatrix-N10000 10 MVA MVS / (Combiner Cabinet + Transformer + MV Switchgear) / Oil-immersed/Dry-type Transformer 0.69 kV/(6~37 kV) / *Multi-type & multi-size transformer integration, on-demand configuration /…

**[14]** 01/12 / Project initiation review / 01/1 / Project kick-off / 28/2 / Preliminary design (hardware / software / mechanical / industrial Design) / 15/3 / System requirements review / 31/3 / Key component supplier sourcing / 17/4 / DC side design / / 30/4 / AC side design review / / 05/1 / Communication architecture review / / 15/5 / DC & AC solution review / / 31/5 / Structure & thermal simulation / Key component sourcing / / 30/6 / 430 kW PCS design review / 01/7 / 430 kW PCS design freeze, Material released for sampling / / 15/8 / 70 kW TMS design freeze / / 31/8 / BESS design freeze / / 30/9 …

**[15]** OneSync-430 - Development Progress / 30/1 / B-sample system testing: temperature rise, HW white-box, functional/performance, reliability, and EMC / / 30/3 / CE Certification; / Design document archiving / / From 30/5 / Grid codes released for target markets / 10//10 / Thermal design simulation for the B-prototype / / 20//10 / Design of the B-prototype schematic / / 10/11 / Design of B-prototype PCB, structure, and wiring harness / / 10/12 / B-prototype PCBA trial production, board debugging,structural and wiring harness prototyping / / 15/12 / Software design for the B-prototype / 20/7 / A-pro…

**[16]** OneMatrix Solution / One-Stop Utility-Scale BESS Solution / All-scenario Adaptability / Peak / Performance / Ultimate / Safety / O&M / Leadership / Available Now

**[17]** OneMatrix Solution：Ultimate Flexibility Design · Full-Scenario Application / OneMatrix MVS 3.44~13.8 MVA / Flexible System Configuration · Tailored System Solutions / LONGiBank 3.0 6.25 MWh DC Block / String PCS: 215/430 kW Modular PCS: 1250~1725 kW / LONGiBank 3.0 with 95.4% RTE, optimal DC solution / 10%+ usable capacity improvement by cluster-level independent management / Compact design delivers industry-leading 13.8 MVA AC Skid, maximising energy density. / Peak / Performance / All-scenario Adaptability / Flexible Adaptation & on-demand customization for multi-power & multi-type equipment…

**[18]** LONGiBank 3.0：：Ultimate Safety & Performance · Definitive DC Product / Ultimate Safety / Flexible Adaptability / Peak Performance / LONGiBank 3.0 6.25 MWh / Built on Proven Technology · Trusted by Time / Since 2013 · 13+ GWh Deployed · Zero Thermal Runaway / 95.4% DC-side system RTE / 99.5% system availability, high-efficiency hardware and software integration / AI-driven health diagnosis, precise cell-state control, maximized system usable capacity / Innovative iCCS-automotive-grade BMS intelligent synergy technology with accurate control of cell status / All-round thermal runaway protection,…

**[19]** String PCS: 125 kW/ 215 kW/ 430 kW / Modular PCS: 1.25~1.75 MW / OneMatrix: 3.44 MVA ~ 13.8 MVA / 20 ft HQ / Oil-immersed Transformer / (KNAN or ONAN) / Optional ：Dry-type Transformer / Supports AIS, C-GIS (SF₆,N₂), and various RMU configurations / MV Switchgear / 40 ft HQ / Optional ：：Central PCS (>2 MW, Outsourcing), or brands by preference / OneMatrix：the Most Inclusive & Versatile MVS Product Family / OneMatrix-3440~13800

**[20]** C5 Corrosion Resistance / High-altitude Operation / (3000 m＋＋)) / Low-temperature Operation（（-40℃）） / IP55 Protection / Low-noise Design / (≤65 dB(A)) / Full-Scenario Applications

**[21]** Global LTSA - Lifecycle Service / L1 / CUSTOMER FRONTLINE / Unified Service Desk / Basic response entrance with standardized closed-loop issue handling. / L2 / REGIONAL CENTER / Remote Diagnostics & Dispatch / On-site fault support & regional spare parts synchronization. / L3 / GLOBAL EXPERTS / OEM Technical Escalation / Direct OEM expert support & critical technical decision-making. / MULTI-TIER SERVICE PACKAGES / Flexible Service Coverage / L1 Standard Coverage | L2 Enhanced Coverage | L3 Premium Coverage / SERVICE RESPONSE / Rapid SLA Guarantee / ≤ 4h / GLOBAL SUPPLY CHAIN / Logistics Wareh…

**[22]** We go beyond PV modules and BBESS; this is a more efficient ""Solar GGenerator." / From physical assembly to true “Native Integration” / Ultimate BC Technology × 5S Fully Self-Developed ESS

**[23]** Free Discussion / / Q&A

**[24]** Products & Solutions for Australian Markets / DC Block - Flagship / MVS - Designed for Sub 5 / 6.25 MWh Liquid Cooling / 4.992 MVA MVS - LONGi Self-developed String PCS / All-scenarios / Sub 5 / 【【LONGiBank 3.0】】 / 【【OneMatrix-4992】】 / OneMatrix Soluion / Outsourced PCS & EMS / Large-scale / Large-scale Turnkey Soluion / Available Now / Comming Soon / BESS-Centric DC Coupling / OneOS-EMS / Hi-MO 9 / 35 kV / OneMatrix Solution / LONGiBank 3.0 / OneMatrix / with DC/DC Converter / PV / System / 1.33 kV / MPPT / 1.5 kV / DC Electrical Cable / AC Electrical Cable / Communication Cable / OneBank Sol…

**[25]** Now, let‘s make it yours.

## 六、视觉量化（渲染图实测）

| 页 | 结构覆盖率 | 满版 | 视觉重心偏移 | 结构块数 |
|---|---|---|---|---|
| slide01.png | 17.1% | 否 | dx 0.11% / dy -8.37% | 32 |
| slide02.png | 7.9% | 否 | dx -5.52% / dy 10.9% | 36 |
| slide03.png | 5.4% | 否 | dx -6.27% / dy 10.57% | 15 |
| slide04.png | 8.8% | 否 | dx -2.88% / dy 9.35% | 28 |
| slide05.png | 10.3% | 否 | dx -1.06% / dy -5.24% | 21 |
| slide06.png | 18.3% | 否 | dx -5.73% / dy 9.66% | 29 |
| slide07.png | 16.4% | 否 | dx -5.08% / dy 8.64% | 18 |
| slide08.png | 9.8% | 否 | dx -5.46% / dy 10.64% | 36 |
| slide09.png | 23.7% | 否 | dx -2.09% / dy 4.82% | 47 |
| slide10.png | 17.6% | 否 | dx -5.95% / dy 7.37% | 58 |
| slide11.png | 21.3% | 否 | dx -4.56% / dy 8.5% | 40 |
| slide12.png | 33.9% | 否 | dx -2.17% / dy 6.88% | 61 |
| slide13.png | 14.9% | 否 | dx -4.7% / dy 9.61% | 26 |
| slide14.png | 16.4% | 否 | dx -5.1% / dy 9.84% | 36 |
| slide15.png | 16.9% | 否 | dx -5.42% / dy 9.93% | 84 |
| slide16.png | 16.8% | 否 | dx 3.25% / dy -10.3% | 17 |
| slide17.png | 27.6% | 否 | dx -3.41% / dy 6.85% | 37 |
| slide18.png | 24.8% | 否 | dx -4.55% / dy 8.48% | 30 |
| slide19.png | 20.7% | 否 | dx -2.76% / dy 6.41% | 23 |
| slide20.png | 21.9% | 是 | dx -0.83% / dy 1.07% | 9 |
| slide21.png | 18.1% | 是 | dx -2.2% / dy 7.06% | 37 |
| slide22.png | 5.3% | 否 | dx -0.19% / dy 22.72% | 13 |
| slide23.png | 3.8% | 否 | dx -0.31% / dy 23.84% | 4 |
| slide24.png | 20.8% | 否 | dx -2.02% / dy 5.54% | 51 |
| slide25.png | 18.5% | 是 | dx 0.11% / dy -8.1% | 34 |

**跨页一致性**

- left_margin_pct_mean: 3.61
- left_margin_pct_stdev: 3.29
- left_margin_consistent: False
- right_margin_pct_mean: 4.38
- right_margin_pct_stdev: 5.92
- right_margin_consistent: False
- top_margin_pct_mean: 6.4
- top_margin_pct_stdev: 5.73
- top_margin_consistent: False
- structure_coverage_mean: 0.1668
- full_bleed_pages: ['slide20.png', 'slide21.png', 'slide25.png']

`structure_coverage` = 有结构（边缘）的像素占比。低且稳 = 克制且有纪律；高 = 拥挤。

## 七、留给解读的问题（机器答不了，需要模型来判）

1. 这套色板的**分工**是什么——谁是底、谁是主、谁是点睛？为什么这么分？
2. 字号阶梯的**级差**是否成比例？哪一级承担了叙事上的什么角色？
3. 栅格为什么是这几列？和内容的**信息结构**是什么关系？
4. 逐页的**节奏**：疏密怎么交替？哪里故意留白、哪里故意压满？
5. 哪些是**真规则**（多页复现），哪些可能是**一次性巧合**？
