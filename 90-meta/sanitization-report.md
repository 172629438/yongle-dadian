# 脱敏报告 · Sanitization Report

> **本文件为生成物 · 原创。** 由 `tools/sanitize_check.py` 自动生成，不手改。
> 生成：2026-12-14 · 脚本：`tools/sanitize_check.py`
> 扫描文件：**200** 个（.md / .py / .txt / .json / .yaml / .js / .mjs）
> **自指排除**：本报告与两个检查脚本自身不计入统计——它们必然包含被检查的词。

## 第一重 · 路径白名单

**0 命中。** 全库无本机绝对路径。

## 第二重 · 内容正则（凭据 / 隐私）

**0 命中。** 无密钥、无私钥、无邮箱、无手机号、无身份证号。

## 第三重 · 关键词逐文件（人工复核清单）

**必挡级：3 个文件命中客户名 / 账号 / 机器名。**

| 文件 | 命中词（次数） |
|---|---|
| `10-skills/README.md` | 隆基×1 · 精控×1 |
| `10-skills/技能总表.md` | 隆基×2 · 精控×3 |
| `tools/_yd_roots.json` | LENOVO×1 |

保留级：138 个文件含仓名或平台名（来源可追，允许保留）。

| 文件 | 保留词（次数） |
|---|---|
| `90-meta/repo-inventory/00-四仓总表.md` | Hana-home×17 · Hana-company×17 · DSH-home×23 · DSH-company×27 |
| `90-meta/specs-batch1.txt` | Hana-home×18 · Hana-company×18 · DSH-home×12 · DSH-company×10 · 金轮×1 |
| `90-meta/intake-log.md` | Hana-home×12 · Hana-company×3 · DSH-home×3 · DSH-company×4 · hanako×11 · 金轮×1 |
| `90-meta/specs-batch2.txt` | Hana-home×5 · Hana-company×26 |
| `40-methods/出处可解析判据.md` | Hana-home×6 · Hana-company×9 · DSH-company×1 · hanako×5 |
| `90-meta/repo-inventory/03-DSH-home.md` | Hana-home×3 · Hana-company×3 · DSH-home×3 · DSH-company×9 |
| `40-methods/判断台账法.md` | Hana-home×2 · DSH-home×2 · DSH-company×10 |
| `40-methods/资产吸收边界与榨干台账.md` | Hana-home×5 · Hana-company×5 · DSH-home×1 · DSH-company×3 |
| `40-methods/长任务自驱系统-v2融合.md` | Hana-home×1 · Hana-company×2 · DSH-home×5 · DSH-company×6 |
| `90-meta/repo-inventory/01-Hana-home.md` | Hana-home×3 · DSH-home×2 · DSH-company×2 · hanako×6 · 金轮×1 |
| `90-meta/repo-inventory/02-Hana-company.md` | Hana-home×1 · Hana-company×2 · DSH-home×7 · DSH-company×3 |
| `90-meta/specs-batch3.txt` | Hana-home×3 · Hana-company×2 · DSH-home×3 · DSH-company×3 · hanako×1 |
| `01-core/运行时配置范式.md` | Hana-company×1 · hanako×7 · 金轮×3 |
| `20-experience/工具与运行时.md` | Hana-home×2 · hanako×9 |
| `40-methods/删节补录.md` | Hana-home×2 · Hana-company×7 · DSH-home×2 |
| `10-skills/技能装什么不装什么.md` | Hana-home×4 · Hana-company×2 · DSH-home×4 |
| `20-experience/记忆与定时任务治理.md` | Hana-home×2 · hanako×8 |
| `40-methods/资产同步机制.md` | Hana-home×4 · hanako×5 · 金轮×1 |
| `40-methods/长任务自驱系统.md` | Hana-home×1 · Hana-company×2 · DSH-home×4 · DSH-company×1 · hanako×2 |
| `90-meta/specs-batch4.txt` | Hana-company×6 · DSH-home×1 · DSH-company×2 |
| `20-experience/模型协作.md` | Hana-home×2 · hanako×6 |
| `40-methods/记忆分层架构.md` | Hana-home×1 · hanako×7 |
| `20-experience/动作索引.md` | hanako×7 |
| `20-experience/数据与系统工程.md` | Hana-home×2 · hanako×5 |
| `20-experience/输出质量与验证.md` | Hana-home×2 · hanako×5 |
| `20-experience/代码审查.md` | Hana-home×2 · hanako×4 |
| `40-methods/工具选型.md` | Hana-company×1 · hanako×4 |
| `50-cases/人格样本-公开版.md` | Hana-company×1 · 金轮×4 |
| `50-cases/人格样本-金轮.md` | Hana-company×1 · 金轮×4 |
| `90-meta/精读记录-20261213.md` | Hana-home×1 · Hana-company×1 · DSH-home×1 · DSH-company×1 · 金轮×1 |
| … | 其余 108 个 |

**这些一律保留**：编辑原则第七条要求来源可追。删了仓名，读者就不知道这份判据是谁的经验。

---

## 总结

| 重 | 命中 | 判定 |
|---|---:|---|
| 路径白名单 | 0 | 通过 |
| 内容正则 | 0 | 通过 |
| 必挡关键词 | 3 | 需修 |
| 保留关键词 | 138 | 允许保留（来源可追） |

---

## 外部收录内容（不适用本库原创规则）

`10-skills/技能库/` 下 **15035** 个文件是四个源仓的第三方技能原样收录。
它们带着自己的示例路径与术语——要求它们过本库的路径/关键词白名单，等于要求别人的书改词。

**但凭据扫描照跑：命中 789 处。**


| 类型 | 处数 |
|---|---:|
| 邮箱 | 538 |
| 身份证号 | 108 |
| 私钥块 | 66 |
| 手机号 | 41 |
| 凭据/会话文件名 | 27 |
| JWT | 6 |
| GitHub token 前缀 | 2 |
| 飞书 base token | 1 |

**已人工核查结论（2026-12-14）**：以上命中逐类看过，**无真凭据**——
邮箱/手机号/身份证是文档示例与联系人，私钥块是鸿蒙官方文档里的字符串拼接代码
（`'-----BEGIN PRIVATE KEY-----\n' +` 这种），JWT 是过期示例。

> 判定方法：用更严的正则（要求真实长度与字符集）重扫一遍，结果 0 命中；
> 再逐个看上下文。**`gh[puosr]_` 与 `base_` 前缀的宽匹配会命中占位符**，那不是泄露。

> 若将来真的收录了带真密钥的技能，本条会报出来并阻断。**不要因为“反正都是示例”就关掉这条。**