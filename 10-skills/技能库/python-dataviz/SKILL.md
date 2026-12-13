---

name: python-dataviz
description: "Python 静态图表（matplotlib/seaborn），含储能场景模板。触发：画图/做图表/数据可视化/负荷曲线/电价对比图。NOT for 交互仪表盘/3D地理→datav-dashboard。"
default-enabled: true
---

# Python Data Visualization

使用 Python 的 matplotlib 和 seaborn 创建专业数据可视化图表。

## 环境确认

当前环境已安装：
- matplotlib ✅
- pandas ✅
- numpy ✅
- seaborn（按需 `pip install seaborn`）

## 图表类型速查

### 时序数据（负荷曲线、电价走势）
```python
import matplotlib.pyplot as plt
import pandas as pd

# 折线图 — 最适合负荷曲线
plt.figure(figsize=(14, 6))
plt.plot(df['时间'], df['负荷(kW)'], linewidth=1.2, color='#2563eb')
plt.fill_between(df['时间'], df['负荷(kW)'], alpha=0.1, color='#2563eb')
plt.title('典型日负荷曲线', fontsize=14, fontweight='bold')
plt.xlabel('时刻')
plt.ylabel('负荷 (kW)')
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig('load_curve.png', dpi=300, bbox_inches='tight')
```

### 对比数据（电价对比、容量方案对比）
```python
# 分组柱状图
df_pivot = df.pivot(index='月份', columns='方案', values='收益')
df_pivot.plot(kind='bar', figsize=(12, 6), width=0.8)
plt.title('各方案月度收益对比', fontsize=14, fontweight='bold')
plt.ylabel('收益 (元)')
plt.grid(axis='y', alpha=0.3)
plt.legend(title='方案')
plt.tight_layout()
plt.savefig('comparison.png', dpi=300, bbox_inches='tight')
```

### 分布数据（负荷分布、收益分布）
```python
# 直方图
plt.figure(figsize=(10, 6))
plt.hist(df['负荷(kW)'], bins=50, color='#2563eb', edgecolor='white', alpha=0.8)
plt.title('负荷分布直方图', fontsize=14, fontweight='bold')
plt.xlabel('负荷 (kW)')
plt.ylabel('频次')
plt.grid(axis='y', alpha=0.3)
plt.tight_layout()
plt.savefig('distribution.png', dpi=300, bbox_inches='tight')
```

### 相关关系（容量-收益关系、自给率分析）
```python
# 散点图
plt.figure(figsize=(10, 8))
plt.scatter(df['容量(kWh)'], df['年收益(元)'], 
            c=df['自给率'], cmap='RdYlGn', alpha=0.7, s=50)
plt.colorbar(label='自给率')
plt.title('储能容量与年收益关系', fontsize=14, fontweight='bold')
plt.xlabel('储能容量 (kWh)')
plt.ylabel('年收益 (元)')
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig('scatter.png', dpi=300, bbox_inches='tight')
```

### 占比数据（收益构成、充放电构成）
```python
# 饼图
fig, ax = plt.subplots(figsize=(8, 8))
wedges, texts, autotexts = ax.pie(
    values, labels=labels, autopct='%1.1f%%',
    colors=['#2563eb', '#f59e0b', '#10b981', '#ef4444'],
    startangle=90, pctdistance=0.85
)
ax.set_title('收益构成', fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig('pie.png', dpi=300, bbox_inches='tight')
```

## 最佳实践

### 尺寸与分辨率
- 报告用图：`figsize=(10, 6)`, `dpi=300`
- PPT 用图：`figsize=(12, 7)`, `dpi=200`
- 论文用图：`figsize=(8, 5)`, `dpi=600`

### 中文字体
```python
plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False  # 解决负号显示
```

### 配色方案
```python
# 方案色（推荐）
colors_blue = ['#2563eb', '#3b82f6', '#60a5fa', '#93c5fd', '#bfdbfe']
colors_green = ['#059669', '#10b981', '#34d399', '#6ee7b7', '#a7f3d0']
# 对比色
contrast = ['#2563eb', '#f59e0b', '#ef4444', '#10b981', '#8b5cf6']
```

### 多子图布局
```python
fig, axes = plt.subplots(2, 2, figsize=(14, 10))
# axes[0, 0] — 负荷曲线
# axes[0, 1] — 电价曲线  
# axes[1, 0] — 收益柱状图
# axes[1, 1] — SOC 热力图
plt.tight_layout()
plt.savefig('dashboard.png', dpi=300, bbox_inches='tight')
```

## 导出格式
- **PNG**：通用嵌入，`dpi=300`
- **SVG**：矢量格式，可继续编辑
- **PDF**：论文插图，`dpi=600`

## 储能专用模板（`tools/ess_charts.py`）

自检清单里“负荷曲线要标注分时电价时段背景”这一条，**已有可执行实现**（2026-09-27 补）：

```python
import sys; sys.path.insert(0, r"C:\Users\LENOVO\.hanako\tools")
from ess_charts import load_curve_tou, soc_curve, peak_shaving, revenue_stack

load_curve_tou(load_96, price_type_96, out="load.png", bess_charge=..., bess_discharge=...)
soc_curve(soc_96, out="soc.png", soc_min=0.1, soc_max=0.9)
peak_shaving(load_96, grid_after_96, out="peak.png")   # 需量削峰前后对比
revenue_stack({"1MW/2h": {"需量": 18, "TOU": 26}}, out="rev.png")
```

- 96 点 = 一天，每点 15min；`price_type` 取 `valley|flat|peak|sharp`
- 输入格式与 `ess-calculator/scripts/ess_calc.py` 的 96 点结构对齐
- 已内置中文字体 + 分时时段底色 + 时段标签 + 可读性处理（需量标签避让、图例外置）

## 工作流

1. 确认数据类型和图表目的（时序/对比/分布/关系/占比）
2. 从上述模板中选择对应类型
3. 执行 Python 代码生成图表
4. 将 PNG 文件路径提供给用户

---

## Gotchas — 最容易犯的 6 个错误

1. **忘记设置中文字体。** matplotlib 默认不支持中文，直接写中文标题/标签会出现方框。必须：`plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei']` + `plt.rcParams['axes.unicode_minus'] = False`

2. **保存图片在 `plt.show()` 之后。** `plt.show()` 会清空画布，之后 `savefig` 得到空白图。正确的顺序：先 `savefig`，后 `show`。

3. **dpi 太低导致图片模糊。** 默认 dpi=100，用于报告/论文至少要 300，用于印刷至少 600。

4. **图表类型选错。** 时序数据用柱状图、占比数据用折线图——这是最常被吐槽的问题。想清楚：时序→折线，对比→柱状，分布→直方图，关系→散点，占比→饼图。

5. **子图标签重叠。** 多子图不用 `plt.tight_layout()`，标签、标题互相遮挡。永远在 `savefig` 前加一行 `plt.tight_layout()`。

6. **数据范围导致图表不可读。** 一个离群值把所有数据压成一条线。检查数据范围，必要时用 `ax.set_ylim()` 或对数坐标。

---

## 决策树 — 选什么图表

```
数据和目的 → 图表类型
├─ 展示随时间变化的趋势（负荷曲线、电价走势、SOC变化）
│  └─ 折线图 plt.plot() → 多系列用不同颜色 + 图例
├─ 对比不同类别（方案对比、月份对比、站点对比）
│  ├─ 类别 ≤ 5 个 → 柱状图 plt.bar()
│  ├─ 类别 > 5 个 → 横向柱状图 plt.barh()
│  └─ 需要展示排名 → 排序后再画
├─ 展示数据分布（负荷分布、收益分布）
│  ├─ 看整体形状 → 直方图 plt.hist(bins=50)
│  └─ 看统计特征 → 箱线图 plt.boxplot()
├─ 展示两个变量的关系（容量-收益、充放电-衰减）
│  ├─ 连续×连续 → 散点图 plt.scatter()
│  └─ 需要看趋势 → 加回归线
├─ 展示构成占比（收益构成、充放电构成）
│  ├─ 类别 ≤ 5 个 → 饼图 plt.pie()
│  └─ 类别 > 5 个 → 堆叠柱状图
├─ 展示矩阵关系（多变量相关性）
│  └─ 热力图（需要 seaborn）：sns.heatmap(df.corr())
└─ 需要嵌入 PPT/报告？
   ├─ 背景透明 → savefig(transparent=True)
   └─ 需要矢量可编辑 → savefig('output.svg')
```

---

## 自检清单 — 保存前逐项审查

- [ ] 中文字体已设置（无方框乱码）
- [ ] 图表类型与数据匹配（时序→折线，对比→柱状）
- [ ] 坐标轴有标签和单位（"负荷 (kW)" 不是 "load"）
- [ ] 标题表达了图表的结论，而非描述（"BESS 削峰效果：月需量降低 500kW" 而非 "需量对比图"）
- [ ] 图例清晰，位置不遮挡数据
- [ ] dpi ≥ 300（报告用）
- [ ] tight_layout() 已调用
- [ ] savefig 在 show 之前
- [ ] 如果是负荷曲线，标注了分时电价时段背景
- [ ] 文件名有意义（load_curve.png 不是 figure1.png）
