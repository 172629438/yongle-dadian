# 脱敏报告 · Sanitization Report

> **本文件为生成物 · 原创。** 由 `tools/sanitize_check.py` 自动生成，不手改。
> 生成：2026-12-13 · 脚本：`tools/sanitize_check.py`
> 扫描文件：**174** 个（.md / .py / .txt / .json / .yaml / .js / .mjs）
> **自指排除**：本报告与两个检查脚本自身不计入统计——它们必然包含被检查的词。

## 第一重 · 路径白名单

**0 命中。** 全库无本机绝对路径。

## 第二重 · 内容正则（凭据 / 隐私）

**0 命中。** 无密钥、无私钥、无邮箱、无手机号、无身份证号。

## 第三重 · 关键词逐文件（人工复核清单）

**必挡级：1 个文件命中客户名 / 账号 / 机器名。**

| 文件 | 命中词（次数） |
|---|---|
| `90-meta/验证记录.md` | 172629438×1 |

保留级：127 个文件含仓名或平台名（来源可追，允许保留）。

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
| `20-experience/数据与系统工程.md` | Hana-home×2 · hanako×5 |
| `20-experience/输出质量与验证.md` | Hana-home×2 · hanako×5 |
| `20-experience/代码审查.md` | Hana-home×2 · hanako×4 |
| `README.md` | Hana-home×1 · Hana-company×1 · DSH-home×1 · DSH-company×1 · 金轮×1 |
| `40-methods/工具选型.md` | Hana-company×1 · hanako×4 |
| `50-cases/人格样本-公开版.md` | Hana-company×1 · 金轮×4 |
| `50-cases/人格样本-金轮.md` | Hana-company×1 · 金轮×4 |
| `90-meta/精读记录-20261213.md` | Hana-home×1 · Hana-company×1 · DSH-home×1 · DSH-company×1 · 金轮×1 |
| … | 其余 97 个 |

**这些一律保留**：编辑原则第七条要求来源可追。删了仓名，读者就不知道这份判据是谁的经验。

---

## 总结

| 重 | 命中 | 判定 |
|---|---:|---|
| 路径白名单 | 0 | 通过 |
| 内容正则 | 0 | 通过 |
| 必挡关键词 | 1 | 需修 |
| 保留关键词 | 127 | 允许保留（来源可追） |
