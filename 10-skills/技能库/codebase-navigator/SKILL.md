---
name: codebase-navigator
description: "代码库深度理解与导航：①扫描项目生成结构化导航地图 ②按需深度分析关键文件 ③更新维护地图。触发：理解这个项目、分析代码库、项目架构、代码导航、这个项目怎么跑、帮我看看结构、数据流怎么走的、模块依赖关系、读一下这个项目、看看这个仓库、分析代码结构、帮我理解这个代码库。D:\\DS work 下 Python 项目自动触发。"
license: MIT
metadata:
  version: "1.0.0"
  category: codebase-intelligence
  sources:
    - atris (codebase navigation)
    - repo-analysis (structured analysis)
    - code-analyzer (deep analysis)
default-enabled: true
---

# Codebase Navigator

让 AI 真正理解你的项目，不是扫文件，是建地图。

## 核心原则

- **地图优先**：生成一次 MAP.md，之后只读地图不重扫
- **按需深入**：不是把全部代码读进上下文，是从地图定位再深入
- **增量更新**：代码变了只改那一小块，不全量重建

## Phase 1: 扫描生成地图

**触发条件**: MAP.md 不存在 OR 用户说"重建地图" OR 发现地图明显过期

### 1.1 目录扫描

```powershell
# 项目骨架（2层）
Get-ChildItem -Recurse -Depth 2 -Directory | Where-Object { $_.FullName -notmatch 'node_modules|\.git|__pycache__|\.venv|dist|build|\.idea' } | ForEach-Object { $_.FullName.Replace((Get-Location).Path + '\', '') }
```

### 1.2 关键文件定位

扫描以下信号文件确定技术栈和入口：
- 入口: `main.py`, `app.py`, `__main__.py`, `run.py`, `manage.py`
- 配置: `config.py`, `settings.py`, `*.toml`, `*.yaml`, `.env.example`
- 数据: `models.py`, `schema.py`, `migrations/`
- 路由: `routes.py`, `urls.py`, `views.py`
- 接口: 搜索 `@app.route`, `@router`, `FastAPI`, `Flask`
- 顶级函数/类: 搜索 `^(def |class |async def )`

### 1.3 生成 MAP.md

```markdown
# MAP.md — [项目名] 导航指南
> 生成: YYYY-MM-DD | 文件数: N

## 快速索引
| 想找 | 去 |
|------|-----|
| 主入口 | `path/file.py:line` — 说明 |
| 核心模型 | `path/models.py:line` — 说明 |
| 配置 | `path/config.py:line` — 说明 |
| 业务逻辑 | `path/service.py:line` — 说明 |
| 数据流 | `path/pipeline.py:line` — 说明 |

## 模块地图
### src/ — 核心源码
- `core/` — 引擎层 (MILP求解、数据处理)
  - `engine.py:15` class BESSOptimizer — 储能优化引擎
  - `solver.py:42` def solve_milp() — MILP求解器封装
- `ui/` — 界面层 (PySide6)
- `utils/` — 工具函数

## 数据流
```
输入数据 → DataLoader.parse() → BESSOptimizer.optimize() → ResultsExporter → 输出
```

## 关键决策记录
- 用 ele-trading 引擎而非手写MILP — 已有充放互斥建模
- 多季节分夏/冬/过渡季 — 负荷模式差异大
```

## Phase 2: 深度分析

当用户要求"深入分析XX"或需要理解具体模块时：

### 2.1 调用链追踪

```
# 从入口开始，画调用图
main() → load_config() → read_file() → parse_data()
       → run_optimizer() → build_model() → solve()
       → export_results() → write_csv()
```

### 2.2 数据模型分析

| 类/结构 | 字段 | 来源 | 流向 |
|---------|------|------|------|
| LoadProfile | timestamps, values | CSV导入 | Optimizer输入 |
| BESSConfig | power_mw, capacity_mwh | config.toml | 约束构建 |
| DispatchResult | schedule, revenue | MILP求解 | 经济分析 |

### 2.3 架构风格识别

```
检测信号:
- 有 __init__.py 分层目录 → Package架构
- 单文件 <500行 → 脚本型
- MVC 目录 (models/views/controllers/) → MVC
- 大量 @dataclass + 纯函数 → 函数式核心
- 类继承 + 策略模式 → OOP设计
```

## Phase 3: 增量更新

**触发**: 用户修改代码后

```
代码变更了 → 只更新相关 section:
- 新增文件 → 添加到模块地图
- 改名/移动 → 更新所有引用
- 新重要函数 → 添加到快速索引
- 删除 → 从地图移除
- 大重构 → 重新扫描受影响目录
```

## Phase 4: 智能问答

用户问问题时，严格遵循：

```
1. 读 MAP.md 找定位 (1次文件读取)
2. 找到 → 直接去 file:line 深入
3. 没找到 → ripgrep搜索 → 更新MAP.md
4. 回答时附带 file:line 引用
```

**禁止模式**:
- MAP.md存在时还从头扫全项目
- 发现了重要信息但不更新MAP.md
- 猜测文件位置而非从地图定位

## 输出格式

每次分析完成后，用以下格式总结：

```
## 项目理解报告

**类型**: [脚本型 / Package型 / Web应用 / 工具集]
**规模**: N文件, M行代码
**入口**: path/main.py:line
**核心模块**: [列表]
**数据流**: A→B→C
**关键决策**: [列表]
**风险点**: [列表]
```

## Phase 5: 架构深化机会

不是找 bug，是找"这里可以重构得更深"。

### 检查清单

用以下视角遍历代码树（基于 MAP.md）：

| 信号 | 什么意思 | 该怎样 |
|------|---------|--------|
| 理解一个概念要跳多个小模块 | 局部性差 | 相关代码应该聚在一起 |
| 模块接口跟实现差不多复杂 | 浅模块 | 接口应该远简单于实现 |
| 纯函数被抽出来只为可测 | 假局部性 | 真正的 bug 在调用方 |
| 紧耦合模块跨接缝泄露 | 边界模糊 | 定义清晰的接缝/适配器 |
| 某部分完全没测试 | 债务区 | 标注为高风险区 |
| 同样的模式在不同地方写法不同 | 不一致 | 统一模式或记录差异原因 |

### 输出格式

```
## 架构深化建议

### 高风险区（先处理）
1. **path/file.py:100-200** — 原因，建议

### 浅模块（可深化）
1. **module_name** — 当前复杂度/可降到的复杂度

### 好设计（保持）
1. **module_name** — 为什么好
```

## 边界

- 仅分析项目结构和代码模式，不执行代码
- 不覆盖：代码审查（用 code-review-and-quality）、性能分析（用 perf-optimizer）
- 不覆盖：单个文件的简单理解（直接 read 即可，不需要生成 MAP.md）
- 项目 < 5 个文件时不触发——直接逐个读一遍更快

## 强制约束

- **MUST** Phase 1 必须在 3 分钟内完成——不追求完美的 MAP.md
- **MUST** 标注置信度——不确定的模块关系标 [推断]
- **NEVER** MAP.md 超过 200 行——太长 = 没人读

## 三种分析模式 (absorbed from repo-analysis)

| 模式 | 场景 | 输出 |
|------|------|------|
| **速读版** | "这个项目干什么的？" | 一句话定位 + 技术栈 + 核心模块 + 入口点 |
| **架构版** | "它是怎么组织的？" | 模块边界 + 数据流 + 关键抽象 + 复杂度热点 |
| **接手版** | "我能接手维护吗？" | 架构版全部 + 可维护性评估 + 风险清单 + 上手成本 |

根据用户问题自动选择模式。首次分析默认架构版。

### 分析流程（三模式共用）

**Step 1: 扫描仓库形状**
```
① 根目录树结构
② 关键文档：README / ARCHITECTURE / CONTRIBUTING / AGENTS.md / CLAUDE.md
③ 技术栈清单：pyproject.toml / package.json / Cargo.toml / go.mod / Dockerfile
④ 核心目录：src/ / app/ / cmd/ / packages/
```

**Step 2: 读最小高信号文件集**（不必读完整个仓库，按优先级）
1. 根目录 README
2. 技术栈清单（pyproject.toml 等）
3. 主入口文件（main.py / index.js 等）
4. 架构文档（如有）
5. 2-3 个核心模块文件（揭示控制流）

**Step 3: 绘制架构草图**
- 模块/包的边界和依赖方向
- 关键类/函数的职责
- 数据在模块间的流动路径
- 识别复杂度热点（大文件、深嵌套、多依赖的模块）

**Step 4: 追踪一条执行路径**
选一条最核心的用户操作路径（如"输入数据→负荷计算→输出报告"），从入口到出口完整追踪代码执行。

**Step 5: 评估风险**
- 单点故障：哪些模块挂了会影响全局？
- 技术债热点：哪些文件/函数最需要重构？
- 依赖风险：外部库版本/许可证/维护状态
- 测试覆盖盲区：核心路径有没有测试保护？

**Step 6: 输出结构化摘要**

### 输出模板补充（接手版用）

```markdown
## 复杂度热点
| 文件 | 问题 | 影响 |
|---|---|---|
| main.py (800行) | 单文件承载过多职责 | 改一处可能影响全局 |
| utils/calc.py | 函数过长(>200行) | 难以测试和调试 |

## 风险清单
- 🔴 高风险: [描述 + 建议]
- 🟡 中风险: [描述 + 建议]
- 🟢 低风险: [描述]

## 上手成本估算
- 新人读懂核心逻辑: ~X小时
- 能做小修改: ~Y小时
- 能独立开发新功能: ~Z小时
```

### Gotchas

1. **先看结构再读代码**。不要打开第一个文件就逐行读——先扫目录树和入口文件，建立心理地图。
2. **不需要读完所有文件**。100 个文件里真正揭示架构的只有 5-10 个。找对了文件，15 分钟就够了。
3. **README 可能过时**。以代码实际结构为准，README 只是参考。
4. **大文件不等于坏文件**。2 万行单文件如果职责清晰、分段明确，也可以维护得很好。不要预设判断。

## 职责边界

本 skill 已吸收:
- ~~repo-analysis~~ — 三模式分析 + Step1-6 分析流程 + 复杂度热点/风险/上手成本模板 + 四条 Gotchas → 本文
