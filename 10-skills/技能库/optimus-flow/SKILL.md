---
name: optimus-flow
description: '全链路自动优化引擎：诊断瓶颈 → 批量实验搜索最优参数 → 结构化经验结晶 → 用户审批后技能进化。触发：深度优化、全链路优化、全面性能优化、整体代码质量提升。单点需求走子技能。'
license: MIT
default-enabled: true
---

# Optimus Flow · 全链路优化引擎

## 适用场景

- 大文件/大项目需要多维度优化 (性能+结构+可维护性+UI)
- 需要自动搜索最优参数配置
- 需要将优化经验固化为可复用知识
- 单点优化无法解决整体问题

不适用：改一个变量、修一个 bug、加一个功能。简单问题别上重型流程。

**项目类型适配**：虽然示例偏 Python，但四阶段闭环适用于任何项目。前端用 Lighthouse/Webpack分析代替cProfile，Go用pprof，Java用JFR。根据实际项目类型替换诊断工具。

---

## Phase 1: 诊断 — 找到真正的瓶颈

### 1.1 性能诊断
根据项目类型选择工具:

| 项目类型 | CPU Profiling | 内存 | 火焰图 |
|----------|-------------|------|--------|
| Python | cProfile / py-spy | memory_profiler / Scalene | py-spy |
| Node.js | clinic flame / 0x | clinic heapprofiler | 0x |
| Go | pprof | pprof -alloc_space | go tool pprof |
| 前端 | Lighthouse / Webpack analyzer | Chrome Memory | Chrome Profiler |

```bash
# Python 示例
python -m cProfile -o profile.prof <target>.py
python -m memory_profiler <target>.py

# Node.js 示例
npx clinic doctor -- node app.js
```

输出: Top 10 热点函数 + 内存峰值 + 判断瓶颈类型 (CPU-bound / IO-bound / memory-bound)

### 1.2 代码质量审计
扫描以下维度:
- 重复代码 (>10 行相似片段)
- 过长函数 (>50 行)
- 过深嵌套 (>4 层)
- 硬编码魔数
- 未处理异常
- 缺失类型注解
- 循环导入风险

输出: 问题清单，按严重程度排序

### 1.3 结构审计
- 模块依赖图: 有没有循环依赖？
- 单文件过大 (>500 行)
- 职责混乱: 一个模块做三件不相关的事
- 接口不清晰: 公开 API 和内部实现混在一起

### 1.4 诊断报告
```
瓶颈排名:
1. [最严重问题] — 影响: [量化] — 修复成本: [低/中/高]
2. ...
3. ...

推荐优化顺序: [按影响/成本比排序]
```

---

## Phase 2: 实验 — 自动搜索最优参数

### 2.1 变量识别
从诊断报告中提取可调参数:
- 魔数: `cache_size=100`, `batch=32`, `timeout=30`
- 算法选择: `list vs deque`, `regex vs manual parse`
- 架构参数: `max_workers=4`, `chunk_size=4096`

### 2.2 实验策略

**低成本实验**（单次 <30s）：标准单变量网格搜索，调用 autoresearch。

**高成本实验**（单次 >几分钟）：用贝叶斯优化替代网格搜索：
```python
from skopt import gp_minimize
result = gp_minimize(
    lambda x: run_benchmark({"batch_size": int(x[0]), "lr": x[1]}),
    dimensions=[(16, 256), (1e-5, 1e-2)],
    n_calls=20, n_initial_points=5
)
```

**多变量交互**：用自适应迭代代替网格搜索。轮1只调A→锁定→轮2调B→轮3回调A微调。每轮仍是单变量，整体覆盖交互效应。

### 2.3 结果验证
- 最优配置 vs 基线: 量化改善 (n%)
- p 值或至少标准差: 改善是否统计显著？
- 回归测试: 功能是否完整？

---

## Phase 3: 结晶 — 经验固化

### 3.1 记录发现
对高收益优化（改善>10% 或解决长期痛点）:
```
LRN-YYYYMMDD-NNN: [优化内容]
- Category: best_practice
- Source: optimus-flow Phase 2 experiment
- Pattern: [可复用的规律]
- Before/After: [量化改善]
- Confidence: high (有实验数据支撑)
```
注: 一次性项目的小优化不需要记录，避免 learnings 膨胀。

### 3.2 推广检查
- 这个优化在其他模块是否适用？
- 是否可以提取为 lint 规则自动检测？
- 是否值得更新到对应 skill 的指导中？

---

## Phase 4: 进化 — 技能更新

### 4.1 生成提案
高收益优化有普适性时（收益>15% 且 ≥2 处适用）:
1. 提取 fix/pattern
2. 生成 unified diff 对目标 skill
3. 写入 `evolution/proposals/<skill>.proposed.md`

### 4.2 审批闭环
```
展示: diff + 来源学习 + 置信度 + 影响范围
等待: 用户确认
拒绝: 记录拒绝原因，用于优化后续提案
执行: 原子写入 → 版本备份 → 验证(用原始任务重跑)
```

---

## 回滚机制

优化上线前必须建立回滚点:
```bash
git stash push -m "pre-optimize checkpoint"
# 优化出问题后:
git stash pop  # 一键回退
```
技能更新也保持版本备份: `.skill_versions/SKILL.md.YYYYMMDD-HHMM`

---

## 全流程检查清单

- [ ] Phase 1: 诊断报告已生成，瓶颈已排序
- [ ] Phase 2: 实验已完成，最优配置已找到并有量化数据
- [ ] Phase 3: 高收益经验已记录，推广性已检查
- [ ] Phase 4: (如适用) 提案已生成，等待审批
- [ ] 全局: 功能回归通过，无新引入问题
- [ ] 安全: 回滚点已建立，可随时撤销

## 职责边界

本 skill 是**全链路**优化编排器（需要 2+ 个阶段）。单点需求直接调子 skill：
- 只做性能诊断 → perf-optimizer / perf-optimizer
- 只做代码审计 → refactor-safely
- 只做参数搜索 → autoresearch
- 只做经验记录 → agent-memory

触发拦截: 如果用户需求只需 1 个子 skill 就能完成，不触发本重型流程。

## 反模式

- 跳过诊断直接优化: 优化了不瓶颈的东西
- 一次改太多变量: 不知道哪个改对了（单变量原则贯穿始终）
- 没有量化 before/after: 不知道优化效果
- 优化后不记录: 下次遇到同样问题从零开始

---

## v1.1 新增: 五轮渐进优化方法论

*源自 res-downloader 实战：28 项优化分五轮推进，每轮有明确的主题和交付物，从底层引擎到上层体验逐层穿透。*

### 五轮框架

```
第一轮: 引擎层（性能）     → 缓冲/线程/校验/连接池/TLS/节流
第二轮: 架构层（可靠性）    → 续传/并发/原子写/清理/插件
第三轮: 工具层（功能）      → FFmpeg/aria2c/直播/自启
第四轮: 质量层（测试）      → 单元测试/速度显示/YouTube插件
第五轮: 地基层（韧性）      → panic恢复/退避重试/内存池/优雅关闭/隔离
```

### 每轮执行模板

```
## 第 N 轮优化: [主题]

### 诊断 (本轮痛点)
- [具体问题 + 量化影响]

### 优化项
| 优化 | 位置 | Before | After | 预期效果 |
|------|------|--------|-------|---------|

### 执行
- [ ] 逐项修改代码
- [ ] 编译验证
- [ ] 回归测试（已有测试全绿）
- [ ] 记录经验
```

### 五轮优先级矩阵

| 场景 | 首轮 | 次轮 | 末轮 |
|------|------|------|------|
| 新项目接手 | 架构层 | 引擎层 | 工具层 |
| 性能瓶颈 | 引擎层 | 工具层 | 质量层 |
| 生产事故 | 地基层 | 架构层 | 质量层 |
| 全面重构 | 架构层 | 地基层 | 工具层 |

### 退出条件

每轮结束后自问：
1. 本轮是否有量化改善？（>10% → 值得）
2. 下一轮的边际收益是否 > 边际成本？
3. 是否进入"只剩边角料"阶段？（每轮 <3 项 → 停）

### 与其他阶段的关系

五轮框架是 Phase 1-4 的补充：
- Phase 1（诊断）→ 确定从哪一轮开始
- Phase 2（实验）→ 在每轮内部执行
- Phase 3（结晶）→ 每轮结束后记录
- Phase 4（进化）→ 高收益模式跨项目推广
