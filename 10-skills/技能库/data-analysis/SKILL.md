---
name: data-analysis
description: "科学数据分析（pandas/numpy/scipy）：清洗→探索→统计检验→导出。Triggers: data analysis, statistics, data processing, 数据分析, 统计检验, 数据清洗, 探索性分析."
default-enabled: true
---

# Data Analysis · 科学数据分析

pandas / numpy / scipy 实操骨架。**做分析**走这里；**出图**走 `python-dataviz`（工程/报告）或 `data-visualization`（学术出版）。

## 六阶段流水线（工程数据处理）

> 工程数据（报表/告警/导出表）走这六阶段；纯统计分析可跳 1/5/6。

### 0. Read 读取

- **编码**：`utf-8-sig` → `gbk` 降级；不确定就用 `chardet` 或双试；空文件给可诊断消息，不静默返回空表
- **长数字保真**：含 ≥16 位数字的列（资产编号/订单号/身份证）**强制 `dtype=str`**；写回 Excel 时 `number_format='@'`
  - 反面：按数字读写会变 `1.63e+20` 科学计数法，后 6 位直接丢
- 参考实现：`skills\ops-alert-report\scripts\build_report.py` 的 `read_csv_smart()`

### 1. Inspect 检查

```python
df.shape; df.dtypes; df.info(); df.describe()
df.isna().sum(); df.duplicated().sum()
```
- 先看形状 / 类型 / 缺失 / 重复，再动手
- 时间列先 `pd.to_datetime`；数值列确认没被读成 `object`

### 2. Clean 清洗

- **缺失值**：先判性质（随机缺失 vs 系统性缺失）——`dropna` / `fillna(均值/前值/插值)` 各有适用，别默认填均值
- **重复**：`drop_duplicates(subset=[...])`
- **类型**：`astype` / `pd.to_numeric(errors='coerce')`
- **异常值**：IQR 或 3σ，**先问是错误还是真实极值**（负荷尖峰常是真的）
- **每步留痕**：记录改了哪些行、为什么

### 3. Explore 探索

```python
df.describe(); df['列'].value_counts()
df.corr(); df.groupby(['月份']).agg({'负荷': 'mean'})
```

### 4. Test 统计检验（**先验正态**）

```python
from scipy import stats
stat, p = stats.shapiro(x)          # n<50 用 Shapiro；n≥50 用 K-S
normal = p > 0.05
t, p = stats.ttest_ind(a, b) if normal else stats.mannwhitneyu(a, b)
```

**铁律**：报 p 值必须同报**效应量**（Cohen's d / η²）。p 只说"是否显著"，效应量说"差多少"。

### 5. Export 导出

清洗后数据 + 结果表一起存，附「转换说明」（每步做了什么）。

### 6. Recalc & Deliver 复算与交付

- **复算**：关键数字用**第二口径**独立核对——横向合计 vs 纵向合计、逐行累加 vs 向量求和；两口径不等就是有行被漏或重计
- **交付前四件**：① 数据质量说明（缺什么、怎么处理、影响什么）② 口径声明（“条数”还是“事件数”）③ **B3 档位标签** ④ 原始文件未改动

> 校验清单（工程数据必过）：字段齐全 / 日期可解析且跨度对 / **覆盖完整（应有格数 = 日期数 × 分类数）** / 无负值或量级异常 / **重复按完整业务键判**（见 Gotcha 8）。

## 储能场景常用

- **96 点负荷 / 电价**：一天 = 96 点 × 15min；先按日期分组再运算
- **峰谷判断**：结合当地分时时段表，**勿硬编码时段**
- **需量**：按月取 max，或 15min 滑动均值最大值（看合同口径）
- **单位统一**：kW / kWh 分清；电价 元/kWh

## Gotchas

1. **不查缺失就运算** → 均值被 NaN 吃掉、sum 静默为 0
2. **不验正态就用 t 检验** → 非正态下 p 值不可信
3. **只看 p 不看效应量** → "显著"可能只是样本大
4. **时间列没转 datetime** → 分组 / 排序全错
5. **单位混用** → kW 与 MW 相加，量级错 1000 倍
6. **异常值直接删** → 可能删掉真实尖峰（负荷数据尤其）
7. **不记录变换** → 三天后不知道数据动过什么
8. **去重按单字段** → 同一日期不同类型/电站是**分类维度、不是重复**；判重复必须用完整业务键（`date+type+station`）。只按 `date` 去重会把分类数据压扁（实测：15 行 5 天×3 类，去重后只剩 5 行，总数 209→100）
9. **时间列没排序就聚合** → 源文件可能是倒序导出的，不先 `sort` 会把“连续上升天数”这类顺序指标算反（实测：不排序得 2 天，排序后 4 天）
10. **编码靠默认值** → Windows 导出常见 GBK，直接 `utf-8` 读会报 UnicodeDecodeError 或乱码；必须降级重试
11. **只做内容回读、不做渲染验收** → 文本对了不代表版面对；视觉类交付（docx/pdf）必须过 `tools\docx_visual_check.py` 看像素
