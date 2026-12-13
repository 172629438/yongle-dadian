# Python Dataviz — 完整算例

## 场景：工商业用户典型日负荷曲线

```python
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np

# ============================================================
# 1. 生成示例数据（实际使用时替换为真实负荷数据）
# ============================================================
hours = np.arange(0, 24, 0.25)  # 15 分钟间隔
np.random.seed(42)

# 模拟典型日负荷：早上爬升、上午高位、午间回落、下午回升、夜间低位
base_load = 500  # 基线负荷 kW
morning_ramp = 2000 * np.exp(-((hours - 8.5) ** 2) / 3)  # 早上 8:30 峰值
afternoon_peak = 1500 * np.exp(-((hours - 15.5) ** 2) / 2)  # 下午 15:30 峰值
noise = np.random.normal(0, 80, len(hours))
load = base_load + morning_ramp + afternoon_peak + noise
load = np.clip(load, 300, 3500)

df = pd.DataFrame({'时刻': hours, '负荷(kW)': load})

# ============================================================
# 2. 配置中文字体
# ============================================================
plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei']
plt.rcParams['axes.unicode_minus'] = False

# ============================================================
# 3. 绘制负荷曲线
# ============================================================
fig, ax = plt.subplots(figsize=(14, 6))

# 分时电价背景色
ax.axvspan(0, 8, alpha=0.08, color='green', label='低谷 (22:00-8:00)')
ax.axvspan(8, 9, alpha=0.08, color='gray', label='平段')
ax.axvspan(9, 11, alpha=0.12, color='red', label='高峰 (9:00-11:00)')
ax.axvspan(11, 15, alpha=0.08, color='gray')
ax.axvspan(15, 17, alpha=0.12, color='red', label='高峰 (15:00-17:00)')
ax.axvspan(17, 22, alpha=0.08, color='gray')
ax.axvspan(22, 24, alpha=0.08, color='green')

# 负荷曲线
ax.plot(df['时刻'], df['负荷(kW)'], linewidth=1.5, color='#2563eb', zorder=3)
ax.fill_between(df['时刻'], df['负荷(kW)'], alpha=0.08, color='#2563eb')

# BESS 充放电示意（简化）
# 谷充：22:00-8:00，峰放：9:00-11:00 + 15:00-17:00
charge_times = np.concatenate([np.arange(22, 24, 0.25), np.arange(0, 8, 0.25)])
discharge_times = np.concatenate([np.arange(9, 11.25, 0.25), np.arange(15, 17.25, 0.25)])

ax.scatter(charge_times, [300]*len(charge_times), 
           marker='^', color='#10b981', s=30, alpha=0.7, label='谷充', zorder=4)
ax.scatter(discharge_times, [3400]*len(discharge_times), 
           marker='v', color='#ef4444', s=30, alpha=0.7, label='峰放', zorder=4)

# 标注
ax.annotate('早高峰\n需量 3,200kW', xy=(9.25, 3100), xytext=(11, 3300),
            arrowprops=dict(arrowstyle='->', color='#ef4444', lw=1.2),
            fontsize=10, color='#ef4444', fontweight='bold')
ax.annotate('BESS 削峰 500kW\n降至 2,700kW', xy=(9.5, 2700), xytext=(13, 2400),
            arrowprops=dict(arrowstyle='->', color='#2563eb', lw=1.2),
            fontsize=10, color='#2563eb')

ax.set_xlabel('时刻', fontsize=12)
ax.set_ylabel('负荷 (kW)', fontsize=12)
ax.set_title('典型日负荷曲线与 BESS 充放电策略', fontsize=16, fontweight='bold')
ax.set_xlim(0, 24)
ax.set_xticks(range(0, 25, 2))
ax.set_xticklabels([f'{h}:00' for h in range(0, 25, 2)])
ax.grid(axis='y', alpha=0.3)
ax.legend(loc='upper right', framealpha=0.9)

plt.tight_layout()
plt.savefig('load_curve_with_bess.png', dpi=300, bbox_inches='tight')
print("图表已保存：load_curve_with_bess.png")
```

## 输出效果

生成一张 A4 横版适配的负荷曲线图，包含：
- 蓝色填充的负荷曲线
- 红/灰/绿三色时段背景（分时电价可视化）
- BESS 充放电标记（绿三角 = 谷充，红三角 = 峰放）
- 早高峰需量标注
- BESS 削峰效果标注

可直接嵌入方案报告或 PPT。
