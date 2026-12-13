---
name: python-code-surgeon
description: "Python 全流程深度改造（审计/重构/测试/性能/迭代七阶段）。触发：代码外科/全维度优化/深度重构/代码审计/代码体检。单点任务走专项 skill。"
default-enabled: true
---

# Python Code Surgeon（PCS）

## 核心理念

Python 代码改进不是一次性的补丁操作，而是一个完整的**诊断→治疗→康复→进化**闭环。PCS 将 10 个各自为战的 skills 的精华融合为一条无缝流水线：

```
DIAGNOSE  →  TOOLCHAIN  →  FORTIFY  →  REFACTOR  →  OPTIMIZE  →  AUTOEVOLVE
   │            │            │            │             │             │
   └──────────────────────── LEARN ────────────────────────────────────┘
```

每进入一个阶段，你都应该先快速扫描当前代码库的特征，判断该阶段是否适用，然后在当前阶段内完成全部子任务，再推进到下一阶段。遇阻可跳过当前阶段并标注 skip reason。

核心原则：

- **度量先行，盲改是猜**——每次改动前必有数据（profile、coverage、lint score、benchmark）
- **小步迭代，一步一验**——每次只改一个模式，改完立即 `ruff check` + `pytest`
- **安全兜底，随时可退**——关键改动走 `git branch` 备份路径，失败即 `git reset --hard`
- **先测试后重构**——补测试优先于改代码。没有测试安全网的优化是赌博
- **工具链优于人肉**——uv/ruff/ty/pytest 的自动化覆盖 > 人眼 review
- **经验沉淀，越用越聪明**——每次修复产出的经验写入 learnings，避免同类问题重复出现

---

## 阶段决策树

当你接到"改进代码"的请求时，先不要动手，用下面的决策树做 triage：

```
用户请求
  ├─ 没提具体问题 → 运行 Phase 1 DIAGNOSE 全维度审计 → 输出优先级报告
  │
  ├─ 明确说"太慢" → 跳过 Phase 4（结构已定），直达 Phase 2 TOOLCHAIN → Phase 5 OPTIMIZE
  ├─ 明确说"太乱/看不懂" → Phase 1 DIAGNOSE → Phase 4 REFACTOR
  ├─ 明确说"老是出 bug" → Phase 1 DIAGNOSE → Phase 3 FORTIFY（补测试）
  ├─ 明确说"想现代化" → Phase 2 TOOLCHAIN → Phase 4 REFACTOR
  │
  ├─ 项目零测试 → 先 Phase 3 FORTIFY，再进入其他阶段
  ├─ 单文件 > 3000 行 → Phase 4 REFACTOR 优先级提到最高
  ├─ 裸 except: 泛滥 → Phase 2 TOOLCHAIN 中 ruff --fix 优先处理
  │
  └─ 已在稳定迭代中 → Phase 6 AUTOEVOLVE 或 Phase 7 LEARN
```

---

## Phase 1：DIAGNOSE（全维度审计）

融合来源：`code-qc` + `code-review` + `python-optimization-master Phase A`

### 进入条件
用户未指定具体问题类型，或你需要先摸清代码库全貌。

### 执行协议

#### Step 1.1 项目类型检测

```
自动识别：
  - 有 pyproject.toml → 标准包项目
  - 只有 .py 文件 → 单文件/脚本项目
  - 有 setup.py / requirements.txt → 旧式项目
  - 有 PySide6/PyQt 导入 → 桌面 GUI 应用
  - 有 fastapi/django/flask 导入 → Web 服务
  - 有 __main__.py → CLI 工具
```

#### Step 1.2 静态分析（先于一切）

```bash
# 若已有 ruff 配置则直接跑，否则先检测
ruff check --select=F821,E999,F401,F841,B006,UP,I --statistics .
ruff check --select=C901 --statistics .   # 圈复杂度 > 10 的函数

# 若项目用了 typing 但无类型检查器
# Python 3.8+: 检查 typing 导入量
grep -c "from typing import" $(find . -name '*.py')   # 粗略估计
grep -c "-> " $(find . -name '*.py')                    # 返回类型标注量
```

#### Step 1.3 代码异味扫描

按以下清单逐项检查，每一项给 PASS / WARN / FAIL：

| # | 检查项 | 阈值 | 工具 |
|---|--------|------|------|
| 1 | 裸 except: | = 0 处 | `grep -rn "except:"` |
| 2 | 裸 except Exception | ≤ 5% 的异常处理总数 | `grep -rn "except Exception"` |
| 3 | 全局可变状态 | = 0 处 | `grep -rn "^[A-Z_]+ = \[" / "^[A-Z_]+ = \{" / "global "` |
| 4 | 文件 > 1000 行 | ≤ 1 个 | `wc -l *.py` |
| 5 | 函数 > 50 行 | ≤ 5% 的函数 | 手动扫描 |
| 6 | 嵌套深度 > 4 | = 0 处 | ruff C901 |
| 7 | 魔法数字 | ≤ 10 处 | 手动扫描（排除 0, 1, -1, 100 等合理值） |
| 8 | TODO/FIXME/HACK | 不限（仅记录） | `grep -rn "TODO\|FIXME\|HACK"` |
| 9 | import * | = 0 处 | `grep -rn "import \*" / "from .* import \*"` |
| 10 | 可变默认参数 | = 0 处 | ruff B006 |

#### Step 1.4 架构风格识别

```
扫描结果标注：
  - 架构风格：单文件巨石 / MVC / 分层 / 六边形 / 微服务
  - 模块数：__ 个 .py 文件
  - 最大文件：__ 行（文件路径）
  - 类总数：__ 个
  - 函数总数：__ 个
  - 是否有测试：是/否，覆盖率 __%
  - 是否有 CI/CD：是/否
  - 包管理工具：pip / poetry / uv / 无
  - 是否有类型检查器配置：是/否
```

#### Step 1.5 输出诊断报告

```markdown
## 📊 诊断报告：<项目名>

### 整体健康度：__/100
（基于代码异味数、测试覆盖率、架构合理性、工具链完整性加权计算）

### P0（阻塞级）— 立即修复
- [ ] ...
### P1（高危）— 本次修复
- [ ] ...
### P2（中危）— 下次迭代
- [ ] ...
### P3（低危）— 技术债务，择机清理
- [ ] ...

### 推荐进入阶段
→ Phase __（原因：___）
```

---

## Phase 2：TOOLCHAIN（工具链现代化）

融合来源：`modern-python` + `senior-python-developer`

### 进入条件
- 项目没有 pyproject.toml
- 或使用 pip/Poetry 而未用 uv
- 或使用 flake8/black/isort 而未用 ruff
- 或使用 mypy 而未用 ty (pyright)
- 或没有类型检查器

### 执行协议

#### Step 2.1 生成 pyproject.toml

```bash
# 全新项目
uv init --no-readme

# 已有 setup.py/requirements.txt → 先转换
uv add $(cat requirements.txt | tr '\n' ' ')  # 批量迁移依赖
```

#### Step 2.2 配置 Ruff（替代 flake8 + black + isort）

在 pyproject.toml 中写入：

```toml
[tool.ruff]
target-version = "py312"
line-length = 120

[tool.ruff.lint]
select = [
    "E",      # pycodestyle errors
    "F",      # pyflakes
    "I",      # isort
    "UP",     # pyupgrade
    "B",      # flake8-bugbear
    "C4",     # flake8-comprehensions
    "SIM",    # flake8-simplify
    "TCH",    # flake8-type-checking
    "RUF",    # ruff specific
]
ignore = ["T201"]  # 允许 print（按项目调整）

[tool.ruff.lint.mccabe]
max-complexity = 10

[tool.ruff.format]
quote-style = "double"
indent-style = "space"
```

#### Step 2.3 配置类型检查器（ty / pyright）

```toml
[tool.pyright]
include = ["src"]
exclude = ["tests", "**/__pycache__"]
typeCheckingMode = "standard"
reportMissingTypeStubs = false
reportUnknownMemberType = false
```

#### Step 2.4 配置 pytest

```toml
[tool.pytest.ini_options]
testpaths = ["tests"]
python_files = ["test_*.py"]
addopts = ["-v", "--tb=short", "--strict-markers"]
markers = [
    "unit: unit tests",
    "integration: integration tests",
    "slow: slow running tests",
]
```

#### Step 2.5 执行首次修复

```bash
# 自动修复能修的一切
uv run ruff check --fix .
uv run ruff format .

# 运行类型检查
uv run ty check src/ 2>&1 | head -50

# 如果有测试
uv run pytest --cov=src --cov-report=term
```

#### Step 2.6 补充 .gitignore 和 .env.example

```gitignore
# Python
__pycache__/
*.py[cod]
*.egg-info/
dist/
build/
.venv/
.env
uv.lock

# IDE
.vscode/
.idea/

# OS
.DS_Store
Thumbs.db
```

#### 退出条件
- pyproject.toml 存在且包含 ruff + ty + pytest 配置
- `ruff check` 零 error（warning 可接受）
- 裸 except: 已修复或标记为有意保留（带注释说明原因）
- `.gitignore` 包含 Python 标准忽略项

---

## Phase 3：FORTIFY（测试安全网）

融合来源：`clean-pytest` + `python-optimization-master Phase V`

### 进入条件
- 测试覆盖率 < 80%
- 或项目零测试
- 或需要建立回归保护后才敢重构

### 核心原则

- **Fake 优于 Mock**：Fake 是内存实现，Mock 是猴子补丁。Fake 可调试、可复用、可理解
- **AAA 模式**：每个测试三步：Arrange（准备）→ Act（执行）→ Assert（验证）
- **Contract Testing**：验证组件正确注册工具/函数且传入预期参数
- **先补关键路径**：先测数据流主路径，再测边界和异常

### 执行协议

#### Step 3.1 识别待测目标

```
按优先级排序：
  1. 纯逻辑函数（无副作用，输入→输出）        ← 最优先
  2. 数据转换函数（DataProvider / parser）     ← 次优先
  3. 配置迁移逻辑（Config._migrate_*）         ← 高价值
  4. 缓存/缓存失效逻辑                          ← 易出错
  5. 业务规则验证                              ← 核心价值
  6. GUI 组件（如有 QT_QPA_PLATFORM=offscreen）  ← 最后
```

#### Step 3.2 为每个目标生成测试

示例模板：

```python
# tests/unit/test_sliding_window.py
import pytest
import numpy as np
from src.powercurve.core import _calc_sliding_window_demand

class TestSlidingWindowDemand:
    """滑动窗口需量计算"""

    def test_basic_window(self):
        # Arrange
        load = np.array([1.0, 2.0, 3.0, 2.0, 1.0], dtype=np.float64)
        times = ["00:00", "00:15", "00:30", "00:45", "01:00"]

        # Act
        result = _calc_sliding_window_demand(load, times, window_minutes=60)

        # Assert
        assert len(result) == len(load)
        assert result[3] == pytest.approx(8.0 / 4)  # 4点平均

    def test_empty_input(self):
        # Arrange
        load = np.array([], dtype=np.float64)
        times = []

        # Act
        result = _calc_sliding_window_demand(load, times)

        # Assert
        assert len(result) == 0

    def test_single_point(self):
        # Arrange
        load = np.array([5.0], dtype=np.float64)
        times = ["12:00"]

        # Act
        result = _calc_sliding_window_demand(load, times)

        # Assert
        assert result[0] == pytest.approx(5.0)

    def test_window_larger_than_data(self):
        # Arrange
        load = np.array([1.0, 2.0], dtype=np.float64)
        times = ["00:00", "00:15"]

        # Act
        result = _calc_sliding_window_demand(load, times, window_minutes=120)

        # Assert：窗口大于数据时返回全局平均
        assert result[0] == pytest.approx(1.5)
```

#### Step 3.3 为有外部依赖的模块创建 Fake

```python
# tests/fakes.py
class FakeDataProvider:
    """DataProvider 的内存实现，用于测试"""
    def __init__(self):
        self._cache = {}
        self._load_errors = {}

    def get_group_data(self, summary):
        return self._cache.get(
            (summary.file_path, summary.sheet_name, summary.month_str)
        )

    def preload_file(self, file_path, sheet_name, mapping, df=None):
        if df is not None:
            key = (file_path, sheet_name)
            self._cache[key] = df

    def inject_load_error(self, key, error_msg):
        self._load_errors[key] = error_msg
```

#### Step 3.4 运行并验证

```bash
uv run pytest tests/ -v --cov=src --cov-report=term-missing
```

#### Step 3.5 测试覆盖率门槛

```
当前覆盖率 < 80%  → 继续补测试，优先补 P0 关键路径
当前覆盖率 ≥ 80%  → Phase 3 完成，进入下一阶段
```

---

## Phase 4：REFACTOR（结构重构）

融合来源：`python-optimization-master Phase R` + `senior-python-developer`

### 进入条件
- 有测试安全网（Phase 3 完成或覆盖率 ≥ 80%）
- 存在代码异味（长函数、上帝类、深层嵌套、单文件巨石等）

### 安全重构协议（不可违反）

```
CREATE → MIGRATE → VERIFY → REMOVE

1. CREATE：创建新模块/类/函数，写新测试
2. MIGRATE：逐个迁移调用点，每步后 ruff check + pytest
3. VERIFY：确认 100% 迁移完毕，旧代码无引用
4. REMOVE：删除旧代码
```

规则：
- 一次只重构一个模式，不混合多个模式
- 任一错误触发立即 git reset
- 绝不先删再写
- 重构期间不改业务逻辑
- 函数签名保持不变（除非是内部函数且无外部调用者）

### 常用重构模式速查

| 症状 | 手术 | 效果 |
|------|------|------|
| 单文件 > 3000 行 | 按关注点拆包（core / gui / io / config） | 模块化 |
| 函数 > 100 行 | Extract Method（提取方法） | 短函数 |
| if-elif 链 > 5 分支 | Dictionary Dispatch / 策略模式 | O(1) 路由 |
| 嵌套 > 4 层 | Guard Clauses（卫语句） | 扁平化 |
| 上帝类（> 500 行） | Extract Class（提取类） | 单一职责 |
| 全局可变状态 | 封装到类 + 依赖注入 | 可测试 |
| 魔法数字（非 0/1） | 命名常量 / Enum | 可读 |
| `from X import *` | 显式导入 | 清晰 |
| 重复代码块 > 3 处 | Extract Function + DRY | 复用 |
| GUI 与逻辑耦合 | 分离 UI / Business Logic | 可测 |

### 执行协议

#### Step 4.1 选优先级最高的一个模式

从 Phase 1 的诊断报告中挑一个 P0/P1 问题，一次只改一个模式。

#### Step 4.2 规划拆分

如果面对单文件巨石（如你的 13,839 行 PySide6 项目），按关注点拆包：

```
src/powercurve/
├── __init__.py
├── __main__.py           # main() 入口
├── config.py             # Config 类
├── design_tokens.py      # DesignTokens
├── core/
│   ├── __init__.py
│   ├── file_io.py        # _read_file_full, _detect_csv_delimiter, etc.
│   ├── parser.py         # _parse_long_to_standard, _convert_accumulated_to_power
│   ├── math_utils.py     # _calc_sliding_window_demand, compute_daily_spaces
│   └── classify.py       # _smart_classify_columns, _detect_wide_matrix
├── data/
│   ├── __init__.py
│   ├── provider.py       # DataProvider
│   └── cache.py          # LRUCache, MemoryLimitedCache
├── gui/
│   ├── __init__.py
│   ├── main_window.py    # MainWindow
│   ├── dialogs.py        # 各类 AnimatedDialog 子类
│   ├── widgets.py        # FileListWidget, CircularProgressBar, etc.
│   ├── animations.py     # ParticleOverlay, SplashAnimation, TourOverlay
│   └── styles.py         # DesignTokens.generate_qss, apply_global_stylesheet
├── processing/
│   ├── __init__.py
│   ├── thread.py         # ProcessingThread
│   ├── plot.py           # _plot_curves, _draw_curves_core, _plot_single_worker
│   └── signals.py        # ProcessingSignals
└── utils/
    ├── __init__.py
    ├── time_utils.py     # _parse_min, _fmt_time, parse_flexible_time
    └── holiday.py        # _is_holiday_available, _get_day_type
```

#### Step 4.3 执行拆分（一次一个模块）

```bash
# 1. 创建新模块
mkdir -p src/powercurve/core
touch src/powercurve/core/__init__.py

# 2. 复制函数到新模块
# 编辑 src/powercurve/core/file_io.py，粘贴相关函数

# 3. 在原文件中 import 新模块
# 添加 from src.powercurve.core.file_io import _read_file_full

# 4. 验证
uv run ruff check src/powercurve/core/
uv run pytest tests/ -x

# 5. 确认无误后删除原文件中的函数定义
# 重复 2-5 直到当前模块拆分完毕

# 6. git commit 当前模块的拆分
git add -A && git commit -m "refactor: extract file_io to core package"
```

#### Step 4.4 重构后验证

```bash
uv run ruff check --select=C901 .    # 圈复杂度回归检查
uv run pytest --cov=src --cov-report=term
wc -l src/powercurve/**/*.py         # 确认无文件超过阈值
```

#### 退出条件
- 当前重构模式完成且测试全部通过
- 每个新文件 < 1000 行
- 每层依赖方向正确（GUI → Data → Core，不反向引用）

---

## Phase 5：OPTIMIZE（性能优化）

融合来源：`python-performance-optimization` + `python-optimization-master Phase O`

### 进入条件
- 代码结构已合理（Phase 4 完成或不需要重构）
- 存在可量化的性能瓶颈（速度 / 内存 / I/O）
- 或有 profile 数据支撑

### 优化优先级（按预期收益排序）

> **复杂度硬指标（来自 POM）：** 圈复杂度函数级 ≤ 10 / 函数长度 ≤ 30 行 / 嵌套深度 ≤ 3 层 / 公共 API 类型标注覆盖率 ≥ 90%

| 优先级 | 方向 | 典型收益 | 方法 |
|--------|------|---------|------|
| P0 | I/O 与并发 | 2-10× | asyncio.gather()、连接池、进程池 |
| P1 | 数据结构 | O(n²)→O(n) | set/dict 替代 list 查找、deque 替代 list 头插 |
| P2 | 内存 | 20-50%↓ | `__slots__`、生成器替代 list、numpy 向量化 |
| P3 | 循环优化 | 2-3× | 列表推导式、itertools、内置函数 |
| P4 | 字符串 | 2-10× | f-string、str.join()、避免 + 拼接 |
| P5 | 函数开销 | 可变 | `@lru_cache`、局部变量绑定 |
| P6 | 微优化 | < 10% | `in` 替代多 `or`、预计算常量 |

### 执行协议

#### Step 5.1 Profile（先测量）

```bash
# CPU profile
python -m cProfile -s cumulative -m pytest tests/ 2>&1 | head -40

# 或使用 py-spy（无需改代码）
py-spy top --pid <PID>           # 实时 top
py-spy record -o profile.svg --pid <PID> --duration 30  # 火焰图

# 内存 profile
python -m memory_profiler src/powercurve/core/file_io.py

# 或使用 Scalene（CPU + 内存 + GPU 一体）
scalene src/powercurve/__main__.py
```

#### Step 5.2 选一个热点优化

从 profile 结果中选占比最高的函数，应用一条优化规则。

```python
# 例：DataProvider._load_group_data 中 pandas 切片太慢
# Before（O(n) 每次过滤）
df_filtered = df[df['date_col'].dt.month == month]

# After（预计算索引，O(1) 查找）
if 'month_index' not in self._cache:
    df['_month'] = df['date_col'].dt.month
    self._cache['month_index'] = df.groupby('_month').indices
df_filtered = df.iloc[self._cache['month_index'][month]]
```

#### Step 5.3 Benchmark 对比

```python
import timeit

before = timeit.timeit(lambda: old_way(), number=100)
after = timeit.timeit(lambda: new_way(), number=100)
print(f"Before: {before:.4f}s | After: {after:.4f}s | Speedup: {before/after:.1f}×")
```

#### Step 5.4 验证

```bash
uv run pytest tests/ -x           # 功能正确性
uv run ruff check .               # 无新增 lint 错误
```

#### 退出条件
- 当前热点优化完成
- 性能提升 ≥ 20% 或已无明确热点

---

> **决策树（吸收自 POM）：**
> ```
> 用户说"代码需要改进"
>   ├─ 有测试吗？
>   │   ├─ 没有 → 先补充测试 → 回 Phase 3 FORTIFY
>   │   └─ 有且通过 → 继续
>   ├─ 问题类型？
>   │   ├─ "太慢" → Phase 5 OPTIMIZE（先 profile）
>   │   ├─ "太乱" → Phase 4 REFACTOR
>   │   ├─ "结构不合理" → Phase 4 REFACTOR
>   │   └─ "报错多" → Phase 3 FORTIFY（补充测试 + 错误处理）
>   └─ 迭代多次效果递减？
>       → 检查是否在微调不重要的事
> ```

---

## Phase 6：AUTOEVOLVE（自动迭代进化）

融合来源：`autoimprove` + `autoresearch` + `open-ralph`

### 核心理念

当你已经建立测试安全网且可量化指标明确时，让代码自己进化。AI 自动提出修改 → 跑测试 → 打分 → 保留或回滚 → 循环。

### 进入条件
- Phase 3 FORTIFY 完成（有测试安全网）
- 有可量化的优化目标（速度/内存/正确率/代码质量评分）
- 用户明确说"自动优化"、"让它自己跑"、"autoimprove"

### 执行协议

#### Step 6.1 创建 improve.md

```markdown
# autoimprove: <优化目标名称>

## Change
scope: <自然语言描述或文件路径>
exclude:
  - tests/
  - .git/
  - __pycache__/
  - .env*

## Check
test: uv run pytest tests/ -x --tb=short
test-files: tests/
run: python -c "<打分脚本>"
score: "SCORE: (\d+\.?\d*)"
goal: lower
timeout: 120

## Stop
rounds: 20
target: <目标分数>
stale: 8

## Instructions
<领域知识：什么可以改、什么不能改、优先试什么方向>
```

#### Step 6.2 启动自动循环

```bash
# 完整流程（交互设置 + 全自动执行）
/autoimprove

# 仅初始化（生成 improve.md）
/autoimprove init

# 生成目标感知测试
/autoimprove bootstrap --generate

# 仅评估（不执行优化）
/autoimprove eval-init
```

#### Step 6.3 自动循环逻辑

```
FOR 每轮实验：
  1. 读 past experiments 日志，跳过已失败的策略
  2. 提出一个假设："改 __ 应该使 __ 提升"
  3. 修改目标文件（只改一处）
  4. git commit
  5. 跑测试 → 失败 → git reset --hard → 记录失败 → NEXT
  6. 跑打分 → 分提高了 → 保留 → 记录成功
  7.         → 分没提高 → git reset --hard → 记录丢弃 → NEXT
  8. 检查停止条件（轮次/目标分数/连续失败数）
```

#### Step 6.4 批量修复模式（适合机械性任务）

当问题清单明确且可自动化验证时（如修复所有 bare except），使用批量修复：

```bash
# 定义成功条件
ralph "Fix all bare 'except:' clauses in src/.
Replace with specific exception types based on context.
Success criteria: grep -rn 'except:' src/ returns 0 matches.
Completion promise: COMPLETE" \
  --max-iterations 20
```

#### 退出条件
- 达到目标分数
- 或达到最大轮次
- 或连续 N 次无改进
- 产出一份实验总结报告

---

## Phase 7：LEARN（经验沉淀）

融合来源：`self-improving-agent` + `capability-evolver`

### 进入条件
- 任何阶段完成后均可触发（建议每次重大变更后跑一次）

### 执行协议

#### Step 7.1 提取本次会话教训

```markdown
## 会话教训：<日期> - <项目名>

### 做了什么
- [Phase]：[操作摘要]

### 踩了什么坑
- **问题**：[现象描述]
- **根因**：[底层原因]
- **修复**：[具体做法]

### 什么模式有效
- [发现]：[可复用的正向经验]

### 什么模式无效
- [尝试]：[失败的方法]
- **为什么**：[失效原因]
```

写入 `learnings/sessions/<日期>.md`。

#### Step 7.2 检查是否提升为永久记忆

```
规则：同一教训在 30 天内出现 ≥ 3 次 → 提升为 PERMANENT
提升后写入 learnings/permanent/<教训标题>.md，附带：
  - 出现频次
  - 触发条件（代码特征）
  - 检测脚本（如果可自动化）
  - 修复模板
```

#### Step 7.3 更新项目 CLAUDE.md / AGENTS.md

```markdown
## 已知坑位（自动维护）

1. **matplotlib Agg 后端 + 多进程**：子进程中 import matplotlib 必须在 `use('Agg')` 之后
2. **PySide6 + mp.Manager**：Windows 下需要在 `if __name__ == '__main__'` 中创建
3. **<新教训>**：<触发条件 + 修复方法>
```

---

## 工具链速查

| 工具 | 命令 | 替代旧工具 |
|------|------|-----------|
| uv | `uv add / uv run / uv sync` | pip, poetry |
| ruff | `ruff check --fix . && ruff format .` | flake8, black, isort |
| ty / pyright | `ty check src/` | mypy |
| pytest | `pytest --cov=src -x --tb=short` | unittest |
| py-spy | `py-spy top --pid <PID>` | cProfile (实时) |
| scalene | `scalene script.py` | memory_profiler + cProfile |
| pip-audit | `pip-audit` | safety (依赖漏洞扫描) |

---

## 常见反模式（禁止事项）

| 反模式 | 为什么禁止 | 正确做法 |
|--------|-----------|---------|
| 不改测试直接重构 | 没有回归保护 | Phase 3 → Phase 4 |
| 不分 profile 直接优化 | 优化错地方，瞎忙 | Phase 5 Step 5.1 |
| 一次改多个模式 | 出了问题不知道是哪个 | Phase 4 协议 |
| 裸 `except:` | 吞掉 KeyboardInterrupt, SystemExit | 用具体异常类型 |
| 裸 `except Exception:` | 掩盖未知故障，难以调试 | 细粒度异常处理 |
| `print()` 做日志 | 不可控，不可过滤 | `logging.getLogger(__name__)` |
| 全局可变状态 | 隐式耦合，不可测试 | 封装到类 + DI |
| 函数 > 100 行 | 不可测试，圈复杂度爆炸 | Extract Method |
| `from X import *` | 命名空间污染 | 显式导入 |
| mutable default args | 隐藏的状态共享 bug | `None` + 内部赋值 |

---

## 快速决策速查

```
"帮我看看这个项目有什么问题"          → Phase 1 DIAGNOSE
"太慢了，帮我加速"                   → Phase 5 OPTIMIZE（先 profile）
"代码像屎山，帮我理一下"              → Phase 1 → Phase 4 REFACTOR
"我想用现代工具链"                   → Phase 2 TOOLCHAIN
"帮我加上测试"                       → Phase 3 FORTIFY
"让它自己跑优化"                     → Phase 6 AUTOEVOLVE
"记一下这次踩的坑"                   → Phase 7 LEARN
"全部来一遍"                        → Phase 1 → 2 → 3 → 4 → 5 → 7
```
