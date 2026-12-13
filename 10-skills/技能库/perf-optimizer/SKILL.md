---
name: perf-optimizer
description: "统一 Python 性能分析与优化引擎：cProfile/py-spy/Scalene/memory_profiler/line_profiler 做 CPU+内存分析，自动 benchmark、向量化审计、异步诊断、火焰图。触发：性能分析、优化代码、太慢了、卡顿、CPU占用高、内存泄漏、启动慢、加载慢、响应慢、profile、benchmark、提速、找出瓶颈、火焰图。"
license: MIT
default-enabled: true
---

# Perf Optimizer · 统一性能工程

## 诊断决策树

```
慢在哪里？
├── CPU 高 → 火焰图找热点函数
│   ├── 热点集中 → 算法优化/向量化/缓存
│   └── 热点分散 → 架构问题（层次太多）
├── 内存高 → 内存分析
│   ├── GC 压力大 → 减少分配、对象池
│   ├── 内存泄漏 → heap snapshot 对比
│   └── Cache 抖动 → 调整 cache 大小或淘汰策略
├── IO 等 → IO 分析
│   ├── 数据库 → 查询分析 (EXPLAIN)
│   ├── 网络 → 连接池/合并请求/异步
│   └── 磁盘 → IO 调度优化
└── 并发 → 锁/协程分析
    ├── 锁竞争 → 缩小临界区、lock-free 结构
    ├── 线程饥饿 → 调整池大小
    └── 死锁 → 锁顺序分析
```

## 诊断工具

| 工具 | 命令 | 输出 | 适用 |
|------|------|------|------|
| cProfile | `python -m cProfile -o profile.prof <script>` | Top 30 热点函数 | CPU 热点定位 |
| py-spy | `py-spy record -o flame.svg --pid <PID>` | 火焰图 (SVG) | 可视化调用栈 |
| Scalene | `scalene --html --outfile mem.html <script>` | CPU+内存+GPU | 全维度诊断 |
| line_profiler | `kernprof -l -v <script>` | 逐行耗时 | 函数内部热点 |
| memory_profiler | `python -m memory_profiler <script>` | 逐行内存 | 内存泄漏定位 |
| tracemalloc | `python -m tracemalloc` | 内存分配堆栈 | 内存增长溯源 |
| hyperfine | `hyperfine 'python old.py' 'python new.py'` | 统计对比 | CLI 性能 A/B |

## 诊断流程

### Step 1: 定位热点

```bash
# CPU 热点（最常用）
python -m cProfile -o profile.prof target.py
python -c "
import pstats
p = pstats.Stats('profile.prof')
p.sort_stats('cumulative').print_stats(30)
"

# 火焰图（如果有 py-spy）
py-spy record -o flame.svg --pid $(pgrep -f target.py) --duration 30
```

### Step 2: 深入分析

```bash
# 逐行分析热点函数
kernprof -l -v target.py 2>&1 | head -60

# 内存分析
python -m memory_profiler target.py

# 内存泄漏检测
python -c "
import tracemalloc
tracemalloc.start()
import target  # 或运行目标代码
snapshot = tracemalloc.take_snapshot()
for stat in snapshot.statistics('lineno')[:10]:
    print(stat)
"
```

### Step 3: 优化 → 验证

```bash
# A/B 对比
hyperfine --warmup 3 --runs 10 \
  'python target_old.py' \
  'python target_new.py' \
  --export-json bench.json
```

## Python 专项优化

### 向量化审计
扫描 for 循环中的 numpy/pandas 逐元素操作：
```python
# 低效 (Python loop)
for i in range(len(data)):
    result[i] = data[i] * 2 + 1

# 高效 (向量化)
result = data * 2 + 1
```
检测模式: `for ... in range(len(` 且在循环体内使用 numpy 数组 → 建议向量化

### GIL 诊断
```bash
# 检测 GIL 争用
python -c "
import sys, threading, time
def cpu_burn():
    for _ in range(10**7): pass
threads = [threading.Thread(target=cpu_burn) for _ in range(4)]
start = time.time()
[t.start() for t in threads]
[t.join() for t in threads]
elapsed = time.time() - start
if elapsed > 1.5:  # 4核应该接近1x单核时间
    print('GIL contention detected')
"
```

### 异步性能诊断
检测 sync-in-async 瓶颈：在 async 函数中直接调用同步阻塞函数。标记为需改为 `loop.run_in_executor()` 或用 aio 库替代。

### 正则编译
```python
# 低效 (每次调用都编译)
re.match(r'pattern', text)

# 高效 (编译一次)
PATTERN = re.compile(r'pattern')
PATTERN.match(text)
```

## 火焰图阅读

| 特征 | 含义 |
|------|------|
| X 轴宽度 | 栈帧占总采样的比例（越宽越热） |
| 顶部平顶 | 叶函数（最终执行者），优先级最高 |
| 中间宽条 | 调用路径上的开销 |
| GC 帧 (绿色) | 内存压力信号 |
| 大量小栈 | 函数调用过于碎片化 |

## 反模式

- 不先 profile 就开始"优化" → 优化非瓶颈
- 只看平均不看 p95/p99 → 忽略长尾延迟
- 只优化不 benchmark → 不知道效果
- 过早优化 → 代码复杂度换微小收益
- 优化算法前不检查数据规模 → 小数据不值得

## 强制约束

- **MUST** 任何优化前先 profile——不 profile 不动手
- **MUST** 优化前后各跑一次相同 benchmark——输出"X 操作: Yms → Zms (改善 N%)"
- **MUST** 瓶颈定位到具体函数/行——不能只说"数据库慢"
- **NEVER** 没有量化改善就提交优化代码

## 交付标准

- 优化前后给同一口径的测量数据（命令 + 数值），不信「感觉快了」
- 指出瓶颈位置（函数 / 行）与占比，不笼统说「某处慢」
- 记录改了什么并给出回滚方式
