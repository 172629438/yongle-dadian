---
name: test-generator
description: "自动生成单元/集成/边界测试与测试固件；含 Python/pytest 专项（完整套件 / 快速骨架）与测试策略。Triggers: write tests, generate tests, add test coverage, 写测试, 生成测试, 测试用例, unit test, 单元测试, pytest, 测试骨架, 测试策略, missing tests, 补测试"
---

# Test Generator

根据被测代码的特征自动生成测试用例。**三合一**：通用生成 + Python/pytest 专项 + 测试策略（2026-09-28 融合自 `sovereign-test-generator` / `neo-py-test-creator` / `python-testing-patterns`）。

---

## 一、通用测试生成

### 测试类型优先级

先判断被测代码的性质：

| 代码类型 | 优先测试 |
|---------|---------|
| 纯函数 | 边界值、等价类、异常输入 |
| 有副作用的函数 | mock 外部依赖、验证副作用 |
| 异步代码 | 超时、并发、错误回调 |
| API 接口 | 状态码、响应体、认证 |
| 数据库操作 | 事务回滚、约束违反、并发写入 |

### 测试用例清单

对每个函数至少覆盖：

1. **Happy path** — 正常输入，预期正常输出
2. **边界值** — 空值、零值、最大值、最小值
3. **异常输入** — 错误类型、null/undefined、超长字符串
4. **组合场景** — 多个参数的组合边界

### 输出格式

```markdown
## [函数名] 测试计划

### Happy Path
\`\`\`language
// 正常输入 → 预期正常输出
\`\`\`

### 边界测试
\`\`\`language
// 空值、零值、极值
\`\`\`

### 异常测试
\`\`\`language
// 错误输入 → 预期错误处理
\`\`\`
```

### 原则

- 测试应该验证行为，不是验证实现
- 每个测试只测一件事
- 测试名描述场景：`should_returnError_when_inputIsEmpty`
- 不要为了覆盖率写无意义的测试
- mock 只 mock 外部边界（网络、文件系统、数据库），不 mock 内部函数

---

## 二、Python 专项 · pytest 完整套件

> 适用：核心函数、复杂逻辑、需要深度测试（含 mock 策略与边界分析）。输出完整可运行的 `.py` 测试文件。

### pytest 模式速查

| 模式 | 场景 | 示例 |
|---|---|---|
| `@pytest.fixture` | 共享测试数据/依赖 | 数据库连接、测试用户 |
| `@pytest.mark.parametrize` | 同逻辑不同输入 | 验证规则、边界值 |
| `pytest.raises(Exception)` | 断言抛出异常 | `with pytest.raises(ValueError):` |
| `pytest.approx(value)` | 浮点数比较 | `assert 0.3 == pytest.approx(0.1+0.2)` |
| `MagicMock` / `AsyncMock` | Mock 依赖 | `mock_db.query.return_value = ...` |
| `tmp_path`（内置） | 临时文件测试 | `def test_write(tmp_path):` |
| `capsys`（内置） | 捕获 stdout/stderr | `captured = capsys.readouterr()` |
| `conftest.py` | 跨文件共享 fixture | 放 test/ 目录根部 |

### 生成流程

1. 读取代码 → 理解公开 API 和依赖
2. 识别测试框架 → pytest（默认）
3. 分析：公开接口、复杂度、耦合度、mock 策略
4. 生成测试文件：完整导入 + fixture + 测试类/函数
5. 覆盖优先级：高风险路径 > 正常路径 > 边界 > 异常
6. 列出未覆盖的边界（显式说明跳过的原因）

### 生成示例

```python
# 输入函数
def get_user(user_id: int, db: Database) -> dict | None:
    if user_id <= 0:
        raise ValueError("user_id must be positive")
    return db.query("SELECT * FROM users WHERE id = ?", user_id)

# 生成的测试
import pytest
from unittest.mock import MagicMock

@pytest.fixture
def mock_db():
    return MagicMock()

class TestGetUser:
    def test_returns_user_when_found(self, mock_db):
        mock_db.query.return_value = {"id": 1, "name": "Test"}
        result = get_user(1, mock_db)
        assert result["id"] == 1

    def test_returns_none_when_not_found(self, mock_db):
        mock_db.query.return_value = None
        result = get_user(999, mock_db)
        assert result is None

    def test_raises_for_zero_id(self, mock_db):
        with pytest.raises(ValueError, match="positive"):
            get_user(0, mock_db)

    def test_raises_for_negative_id(self, mock_db):
        with pytest.raises(ValueError):
            get_user(-1, mock_db)
```

### 约束 / Gotchas

- 生成完整可运行文件（含所有 import）；不修改被测代码
- 优先覆盖高风险路径，标注跳过的边界；参数化优先于重复代码
- **不要为了覆盖率写无意义测试**（`assert True` 不算测试）
- **Mock 要最小化**：只 mock 外部依赖，不 mock 被测代码本身
- **异常测试要精确**：用 `match` 参数确保是预期异常而非碰巧的异常
- **Qt/PySide 代码特殊处理**：信号槽和事件循环测试需 QApplication 实例

---

## 三、Python 专项 · 快速骨架

> 适用：批量函数、简单工具函数、快速起步。输入函数签名 + docstring，输出测试骨架（断言待人工填充）。

### 骨架示例

```python
# 输入
def calculate_irr(cash_flows: list[float], guess: float = 0.1) -> float:
    """计算内部收益率。

    Args:
        cash_flows: 现金流序列（初始投资为负）
        guess: 初始猜测值，默认 0.1

    Returns:
        float: IRR 值
    """
    ...

# 生成测试骨架
import pytest

class TestCalculateIrr:
    def test_returns_float_for_valid_cash_flows(self):
        result = calculate_irr([-1000, 300, 400, 500])
        assert isinstance(result, float)

    @pytest.mark.parametrize("cash_flows,reason", [
        ([], "empty list"),
        ([1000], "single positive value"),
        ([1000, 200, 300], "no negative initial investment"),
    ])
    def test_raises_for_invalid_cash_flows(self, cash_flows, reason):
        with pytest.raises(ValueError):
            calculate_irr(cash_flows)
```

### Gotchas

- **生成的是骨架，不是成品**。`assert isinstance(result, float)` 只是起点——"IRR 为正"比"返回值是 float"有价值 100 倍。
- **不要批量生成后全留空**。挑 3-5 个核心函数的测试写完断言再跑，比生成 50 个空测试有用。
- **复杂 mock 场景走"完整套件"那一节**。骨架是快速起点，不是完整方案。
- **2 万行单文件**：不要给全部函数生成测试，只给对外暴露的核心 API。

---

## 四、测试策略

### 测试金字塔

```
        ┌──────┐
        │ E2E  │  少（5-10%）：关键业务流程
        ├──────┤
        │ 集成  │  中（20-30%）：模块间交互
        ├──────┤
        │ 单元  │  多（60-70%）：每个函数/方法
        └──────┘
```

### Fixture 策略

```python
# ❌ 过度嵌套
@pytest.fixture
def db(): ...
@pytest.fixture
def user(db): ...
@pytest.fixture
def order(user, db): ...

# ✅ 扁平化：只依赖真正需要的
@pytest.fixture
def db(): ...
@pytest.fixture
def user(db): ...
@pytest.fixture
def order(db): ...

# scope 控制
@pytest.fixture(scope="session")   # 整个测试会话共享
@pytest.fixture(scope="module")    # 模块级共享
@pytest.fixture                    # 默认 function 级，每个测试独立
```

### Mock 策略

```python
# ✅ Mock 外部依赖（数据库、API、文件系统）
@patch("myapp.db.query")
def test_with_mock_db(mock_query): ...

# ❌ 不要 mock 被测代码本身
@patch("myapp.core.calculate")
def test_calculate(mock_calc): ...

# ✅ 逼真的 mock 数据
mock_db.query.return_value = [{"id": 1, "name": "Test", "created_at": "2026-01-01"}]
```

### Parametrize 策略

```python
@pytest.mark.parametrize("input,expected", [(0, 0), (1, 1), (2, 1), (10, 55)])
def test_fibonacci(input, expected):
    assert fibonacci(input) == expected

# 用 id 标注用例
@pytest.mark.parametrize("password,valid",
    [("short", False), ("NoSpecialChar1", False), ("Valid@Pass1", True)],
    ids=["too-short", "no-special", "valid"])
def test_password_validation(password, valid):
    assert is_valid_password(password) == valid
```

### 异常测试策略

```python
# 精确匹配
with pytest.raises(ValueError, match="user_id must be positive"):
    get_user(-1)

# 检查异常属性
with pytest.raises(APIError) as exc_info:
    call_api("invalid")
assert exc_info.value.status_code == 400
```

### 大文件（2 万行单文件）测试策略

```
1. 从核心函数开始：先测最关键的模块（如负荷计算、电价匹配、容量推荐）
2. 用 golden file 测试：保存一组已知正确输出的"金标准"，每次改代码后对比
3. 参数化覆盖边界：空数据 / 单点 / 正常一天 / 极端峰值
4. 先补回归测试，再补单元测试：回归保护已有功能，单元保护新功能
```

### Gotchas

- **测试代码也是代码**：需 lint、需维护，不要"写完就忘"
- **覆盖率不是目标，信心才是**：80% 覆盖但全是 `assert True`，不如 50% 每断言有意义
- **慢测试会让人不想跑**：单元测试应毫秒级，慢的加 `@pytest.mark.slow`
- **不要 mock 一切**：过度 mock 变成"测试 mock 行为"而非"测试真实行为"

## 交付标准

- 每个用例写清「测什么行为」与「期望什么」，不写「测试基本功能」
- 覆盖边界与失败路径，不只覆盖 happy path
- 生成的测试要能跑：给出运行命令与预期输出
