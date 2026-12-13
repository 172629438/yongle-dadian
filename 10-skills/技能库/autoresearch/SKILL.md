---
name: autoresearch
description: "自动实验搜索最优参数：每次只改一个变量，生成自验证批量实验脚本，自动记录结果，保留最优配置。触发：调参、找最优配置、试试不同参数、自动实验、参数搜索、搜索最优、对比测试、批量测试不同配置。"
license: MIT
default-enabled: true
---

# Autoresearch · 自动实验搜索

核心理念来自 Karpathy 的 autoresearch：**改一个变量 → 跑实验 → 看结果 → 留存或丢弃 → 重复**。让 Agent 自主迭代优化任何可测量的目标。

## 适用场景

- 调参: `cache_size`, `batch_size`, `timeout`, `max_workers` 等魔数
- 算法选择: `list vs deque`, `regex vs str.find`, `threading vs asyncio`
- 阈值搜索: 相似度阈值、超时时间、缓冲区大小
- 任何有明确量化指标的优化目标

## 实验设计原则

1. **一次只改一个变量** — 同时改多个变量无法归因
2. **有可量化指标** — "变快了"不够，要 "p95 延迟从 45ms 降到 32ms"
3. **可复现** — 相同输入必须产生可比输出
4. **有基线** — 跑实验前先记录当前值

## 脚本生成模板

每次生成 `run_experiments.py`:

```python
#!/usr/bin/env python3
"""Autoresearch experiment script — auto-generated"""
import json, time, statistics
from dataclasses import dataclass, field

@dataclass
class Experiment:
    name: str
    config: dict
    score: float = 0.0
    results: list = field(default_factory=list)

# ========== CONFIG SPACE ==========
VARIABLE = "cache_size"          # 当前正在调的变量
DIRECTION = "minimize"           # minimize 或 maximize
CONFIGS = [
    {"cache_size": 10},
    {"cache_size": 50},
    {"cache_size": 100},
    {"cache_size": 200},
    {"cache_size": 500},
]
TRIALS = 3                       # 每个配置跑几次取中位数
TIMEOUT = 60                     # 单次实验超时(秒)
RANDOM_SEED = 42                 # 固定随机种子保证可复现

# ========== TARGET FUNCTION ==========
def run_benchmark(config: dict) -> float | None:
    """用给定配置跑一次，返回指标。异常返回 None"""
    import random, subprocess
    random.seed(RANDOM_SEED)
    try:
        start = time.perf_counter()
        result = subprocess.run(
            ["python", "main.py", f"--cache={config['cache_size']}"],
            timeout=TIMEOUT, capture_output=True
        )
        elapsed = time.perf_counter() - start
        if result.returncode != 0:
            print(f"  ⚠ Experiment crashed: {result.stderr.decode()[-200:]}")
            return None
        return elapsed
    except subprocess.TimeoutExpired:
        print(f"  ⚠ Timeout after {TIMEOUT}s")
        return None
    except Exception as e:
        print(f"  ⚠ Error: {e}")
        return None

# ========== EXPERIMENT LOOP ==========
def main():
    results = []
    
    # 基线
    print("=== Baseline ===")
    baseline_scores = [run_benchmark({"cache_size": 100}) for _ in range(TRIALS)]
    baseline = statistics.median(baseline_scores)
    print(f"Baseline: {baseline:.4f} (median of {TRIALS} trials)")
    
    # 实验
    print("\n=== Experiments ===")
    best = None
    for cfg in CONFIGS:
        scores = []
        for t in range(TRIALS):
            s = run_benchmark(cfg)
            if s is None:
                print(f"  {cfg} trial {t+1}: CRASHED — skipping remaining trials")
                break
            scores.append(s)
            print(f"  {cfg} trial {t+1}: {s:.4f}")
        
        if not scores:
            print(f"  → All trials crashed, marking as invalid")
            continue
        
        median_score = statistics.median(scores)
        exp = Experiment(name=str(cfg), config=cfg, score=median_score, results=scores)
        results.append(exp)
        
        improvement = (baseline - median_score) / baseline * 100
        is_better = median_score < baseline if DIRECTION == "minimize" else median_score > baseline
        verdict = "✓ BETTER" if is_better else "✗ WORSE"
        print(f"  → median: {median_score:.4f} ({improvement:+.1f}%) {verdict}")
        
        if best is None or (median_score < best.score if DIRECTION == "minimize" else median_score > best.score):
            best = exp
    
    # 结果
    print(f"\n=== Best Config ===")
    print(f"Config: {best.config}")
    print(f"Score: {best.score:.4f}")
    improvement = (baseline - best.score) / baseline * 100
    print(f"Improvement: {improvement:+.1f}%")
    
    # 持久化
    with open("experiments.json", "w") as f:
        json.dump({
            "variable": VARIABLE,
            "baseline": baseline,
            "best_config": best.config,
            "best_score": best.score,
            "improvement_pct": improvement,
            "all_results": [{"config": r.config, "score": r.score, "raw": r.results} for r in results]
        }, f, indent=2)
    
    return best.config, best.score

if __name__ == "__main__":
    main()
```

## 搜索策略

所有策略遵循核心原则：**一次只改一个变量**。多变量场景用自适应迭代逐个击破。

### L1: 线性扫描
单变量、范围已知。均匀取 5-10 个点，找最优区间。适合 cache_size、timeout 等连续参数。

### L2: 二分搜索
单调关系。先确定上下界，二分逼近。适合阈值类参数，比线性快。

### L3: 自适应迭代
多变量有交互效应时：轮 1 只调变量 A，锁定最优 → 轮 2 在 A 最优基础上只调变量 B → 轮 3 回调 A 做微调。每轮仍是单变量，但整体覆盖交互效应。

### 指标方向
脚本需要知道最优化方向（默认越小越好）：
- `direction: 'minimize'` — 延迟、内存、错误率
- `direction: 'maximize'` — 吞吐量、准确率、命中率

## 执行流程

1. **识别变量**: 从诊断报告中提取可调参数
2. **生成脚本**: 基于模板生成 `run_experiments.py`
3. **跑实验**: `python run_experiments.py`，等待完成
4. **读结果**: 从 `experiments.json` 提取最优配置
5. **应用**: 将最优配置写回代码
6. **验证**: 功能回归，确保优化没引入 bug
7. **记录**: 固化经验到 learnings

## 前置信息收集

触发后先问用户（缺失则无法生成有效脚本）：
1. 要调什么参数？参数范围或可选值？
2. 优化指标是什么？方向是最大化还是最小化？
3. 基线值是多少？
4. 单次实验大概多久？有没有资源限制？

## 职责边界

本 skill 是优化类 skill 的子工具，不独立响应非参数优化的对比需求。如果用户要"对比两个方案"而非"搜索最优参数"，走 quiet-musing 或其他技能。

## 反模式

- 同时改变多个变量 → 无法归因（用自适应迭代代替网格搜索）
- 每次只跑 1 次 → 噪声太大
- 只看均值不看方差 → 不稳定配置不可靠
- 不固定随机种子 → 不可复现
- 不处理实验崩溃 → 整个流程中断
- 不记录结果 → 下次从零开始

## 强制约束

- **MUST** 每次只改一个变量——多变量用自适应迭代
- **MUST** 每组参数跑 ≥ 3 次——输出均值+标准差
- **MUST** 固定随机种子——不固定 = 不可复现 = 不可信
- **NEVER** 没有 baseline 就开始调参
