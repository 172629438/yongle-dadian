---
name: translation
description: "学术级中英互译（论文/摘要/术语一致/本地化）。触发：翻译论文/摘要互译/学术文档翻译/中英互译。"
default-enabled: true
---

# Translation — 学术级中英双语翻译

## 核心原则

1. **术语一致性**：同一概念在全文中使用同一译法，不随意换词
2. **语境优先**：理解段落整体含义后再翻译，不逐句机械转换
3. **风格匹配**：原文正式 → 译文正式；原文技术性 → 译文精确
4. **不可译术语**：专有名词、软件名、品牌名保留原文

## 中→英 学术翻译规范

### 摘要翻译（论文必备）

结构对应：
- 研究背景 → Background/Context
- 研究方法 → Methods/Approach  
- 研究结果 → Results/Findings
- 研究结论 → Conclusions/Implications

常见陷阱：
| 中文习惯 | 错误英译 | 正确英译 |
|---|---|---|
| 本文研究了... | This paper studied... | This study investigates... / We examine... |
| 通过...方法 | Through...method | Using... / Via... / By employing... |
| 具有良好的效果 | Has good effect | Demonstrates effectiveness / Achieves... |
| 具有重要意义 | Has important significance | Has important implications / Plays a critical role |
| 首先...其次...最后 | Firstly... Secondly... Finally | First,... Second,... Finally,... (Nature 风格：不用 -ly 副词) |

### 术语对照表

| 中文 | English |
|---|---|
| 削峰填谷 | Peak shaving and valley filling |
| 储能系统 | Energy storage system (ESS) / Battery energy storage system (BESS) |
| 负荷曲线 | Load profile / Load curve |
| 分时电价 | Time-of-use (TOU) tariff |
| 需量管理 | Demand management |
| 充放电策略 | Charging/discharging strategy |
| 自给率 | Self-sufficiency rate |
| 投资回收期 | Payback period |
| 文献综述 | Literature review |
| 研究方法 | Research methodology |
| 实证分析 | Empirical analysis |

## 英→中 学术翻译规范

### 原则
- 中文用正式书面语（书面语），不用口语化表达
- 专业术语使用国家标准译法（GB/T）
- 长句可适当拆分，但保留原文逻辑链
- 英文被动语态按中文习惯转为主动

### 常见陷阱
| English | 错误中译 | 正确中译 |
|---|---|---|
| This suggests that... | 这建议了... | 这表明... |
| It has been shown that... | 它已经被展示了... | 已有研究表明... |
| In contrast to... | 与...形成对比 | 与...不同 / 相比之下 |
| Importantly | 重要地 | 值得注意的是 / 关键在于 |
| Address this gap | 解决这个缺口 | 填补这一空白 |

## 翻译检查清单

交付前确认：
- [ ] 同一术语在全文中译法一致
- [ ] 无口语化或网络用语
- [ ] 专有名词首字母大写（英文）
- [ ] 数字和单位格式正确
- [ ] 引用格式与目标期刊一致
- [ ] 中文无翻译腔（读起来像直接用中文写的）
- [ ] 英文无中式英语（Chinglish）

---

## 中式英语（Chinglish）专项陷阱清单

这是中→英学术翻译中最常见的 15 个错误，全部来源于真实论文审稿反馈：

| 中文习惯 | ❌ Chinglish | ✅ 正确学术英语 |
|---|---|---|
| 本文研究了... | This paper studied... | This study investigates... / We examine... |
| 通过...方法 | Through...method | Using... / Via... / By employing... |
| 具有良好的效果 | Has good effect | Demonstrates effectiveness / Achieves... |
| 具有重要意义 | Has important significance | Has important implications / Plays a critical role |
| 首先...其次...最后 | Firstly... Secondly... Finally | First, Second, Finally (Nature: 不用 -ly 副词) |
| 在...方面 | In the aspect of... | In terms of... / Regarding... / 直接省略 |
| 对...进行了研究 | Made a study of... | Studied / Investigated / Examined |
| 起到了...的作用 | Played the role of... | Served as / Acted as / 直接用动词 |
| 在一定程度上 | In a certain degree | To some extent / Partially |
| 越来越 | More and more | Increasingly / Progressively |
| 众所周知 | As we all know | It is widely recognized that... / 删除（用事实说话） |
| 不可否认 | Cannot be denied | Undeniably / It is clear that |
| 值得注意的是 | It is worth noting that | Notably / Importantly / 删除（直接陈述） |
| 相比之下 | By contrast / Compared with | In contrast / Relative to (注意区分) |
| 因此/所以 | So / Thus | Therefore / Consequently / As a result |

---

## Gotchas

1. **逐句翻译是最大的陷阱。** 先读完整段理解意思，再用目标语言"重写"，不是逐句转换。
2. **术语第一次出现必须写全称。** 英文缩写首次出现："Battery Energy Storage System (BESS)"，之后才能用 BESS。
3. **中文"我们"≠英文"we"。** 中文学术写作中"我们"很常见，但英文中过度使用"we"会显得不客观。用被动语态或"this study"替代。
4. **英文摘要不要直译中文摘要。** 两个摘要是独立文本，英文版应该按英文论文摘要习惯重写——更简洁、更直接。
5. **数字和单位的空格。** 英文："500 kW"（数字和单位间有空格），中文："500kW"（无空格）。

## 决策树

```
翻译需求
├─ 中→英
│  ├─ 论文摘要 → 结构对应（背景→方法→结果→结论）+ 字数 150-250 words
│  ├─ 论文全文 → 先确认术语表 → 逐章翻译 → 整体通读修正
│  ├─ 技术文档 → 保留专业术语英文原词 + 术语一致性优先
│  └─ 日常对话 → 自然流畅优先，不追求学术正式
├─ 英→中
│  ├─ 学术论文 → 中文书面语 + GB/T 术语 + 长句拆分 + 被动转主动
│  ├─ 技术资料 → 术语准确优先 + 保留英文缩写标注
│  └─ 通用文本 → 通顺优先，避免翻译腔
└─ 润色模式 → 已有译文 → 只修正术语/语法/风格 → 不改变结构
```

## 自检清单

- [ ] 同一术语全文译法一致（特别是专业术语）
- [ ] 无中式英语或翻译腔
- [ ] 缩写首次出现有全称
- [ ] 数字和单位格式正确
- [ ] 被动/主动语态符合目标语言习惯
- [ ] 段落长度和结构符合目标语言的学术规范
- [ ] 引用格式与目标期刊一致

## 工作模式

### 逐段翻译
用户提供一段文本，输出双语对照。适合精准修改。

### 全文翻译
用户提供完整文档，先输出整体术语表确认，再逐章翻译。适合大篇幅文档。

### 润色模式
用户提供已有的译文，仅修正术语、语法和风格问题，不改变原文结构。
