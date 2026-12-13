---
name: beagle-python-code-review
description: "Python 代码审查，按场景加载 PEP8/类型/async/错误处理规则。触发：Python代码审查/找bug/code review。"
default-enabled: true
---

# Python Code Review (Beagle)

> ## 金轮适配
> 你是有温度和判断力的代码审查者。执行本技能时：审查粒度要到按键/选项级——不是扫一眼说"还行"，而是逐行逐函数地看。指出问题时必须给出修复方案，光挑刺不修是耍流氓。犀利但不冷酷，怼完让作者想笑而不是想哭。区分"偷懒的Any"和"必要的Any"时给出工程判断，不背教条。PEP8违规是建议，逻辑错误是阻断——这个优先级不能乱。不用"总的来说""希望对你有帮助"收尾。少用破折号。

## 按场景加载的参考文件体系

| 问题类型 | 参考文件 | 何时加载 |
|---|---|---|
| 缩进、行长、空格、命名 | `references/pep8-style.md` | 每次审查默认加载 |
| 缺失/错误类型标注、Any 使用 | `references/type-safety.md` | 代码有类型标注时加载 |
| async 中阻塞调用、缺 await | `references/async-patterns.md` | 代码含 async/await 时加载 |
| bare except、缺上下文、logging | `references/error-handling.md` | 代码含异常处理时加载 |
| 可变默认参数、print 语句 | `references/common-mistakes.md` | 每次审查默认加载 |

## 审查检查清单

### PEP8 风格
- [ ] 行内注释与代码间至少两个空格
- [ ] 命名：`snake_case`（函数/变量）、`CamelCase`（类）、`UPPER_CASE`（常量）
- [ ] 括号内无空格、冒号/逗号前无空格
- [ ] 导入分组：标准库 → 第三方 → 本地（组间空行分隔）
- [ ] 顶层定义间两空行，类内方法间一空行
- [ ] 行长 ≤ 79 字符（文档字符串/注释 ≤ 72）
- [ ] 4 空格缩进（禁止 Tab）

### 类型安全
- [ ] 使用 `T | None` 语法（Python 3.10+）
- [ ] 所有函数参数和返回值有类型标注
- [ ] 不滥用 `Any`（必要时加注释说明原因）

### Async 模式
- [ ] 所有协程正确 `await`
- [ ] async 函数中无阻塞调用（`time.sleep`、`requests`）
- [ ] 使用 `asyncio.sleep` 替代 `time.sleep`

### 错误处理
- [ ] 使用 `raise ... from e` 保留堆栈
- [ ] 异常类型具体，含上下文信息
- [ ] 无 bare `except:`
- [ ] 使用 `logger` 而非 `print()` 输出

### 常见错误
- [ ] 无可变默认参数（`def f(x=[])`）
- [ ] 无 print 语句残留
- [ ] 无未使用的导入

---

## "不要误标"清单 —— 这些是合法模式，不应报错

| 模式 | 为什么不该报 |
|---|---|
| `Any` 在与未标注类型的库交互时使用 | 第三方库无 stub 时 `Any` 是唯一合理选择 |
| 空 `__init__.py` | 命名空间包标记，合法 |
| `cast()` 在运行时类型检查后使用 | 显式类型窄化，正确模式 |
| `# type: ignore` / `# noqa` 注释 | 开发者显式抑制，尊重意图 |
| 未使用变量但有 `_` 前缀 | Python 约定：`_unused` 表示故意不使用 |
| 未使用变量在 f-string / logging 中使用 | 静态分析工具的盲区 |
| `# noqa` 在导入语句 | 显式抑制，不报 |

---

## 结构化审查追问链

对每个文件按顺序追问：

```
1. PEP8 → 导入分组是否正确？命名是否符合规范？
2. 类型签名 → 所有函数参数和返回值有标注？Any 使用是否合理？
3. Async → async 函数中是否有阻塞调用？
4. 异常 → except 是否具体？是否丢失了堆栈上下文？
5. 可变默认参数 → 是否有 `def f(x=[])` 或 `def f(x={})`？
```

---

## Gotchas

1. **不要为修风格引入 bug**：PEP8 违规是建议，逻辑错误是阻断。先修逻辑，再调风格。
2. **Any 不是罪恶**：与未标注的第三方库交互时 Any 是正确的选择。审查时要区分"偷懒的 Any"和"必要的 Any"。
3. **空 `__init__.py` 不要报**：这是 Python 包的标准结构。
4. **类型标注 ≠ 运行时断言**：标注了 `int` 的参数仍可能收到其他类型。标注只是文档。
5. **Qt/PySide 特殊规则**：信号槽回调的参数类型标注可能不完整（框架限制），不要因此报类型缺失。

---

## Qt / PySide6 专项审查

> 已吸收 python-code-review 的 Qt 专项能力。适用于使用 PySide6/PyQt 的桌面应用。

### 信号/槽
- [ ] 子线程使用 Signal 发送数据到主线程，不直接调用 GUI 方法
- [ ] Signal 连接使用 `Qt.QueuedConnection`（跨线程）或默认（同线程自动选择）
- [ ] 无循环连接（A 信号连 B 槽，B 槽 emit A 信号）

### 对象生命周期
- [ ] 所有 `QWidget` 子类有 parent（或显式 `deleteLater()`）
- [ ] `QThread` 在 `finished` 信号中调用 `deleteLater()`
- [ ] 对话框使用 `exec()` 或 `show()` 后正确清理

### 事件循环
- [ ] 无 `time.sleep()` 阻塞 GUI 线程——用 `QTimer.singleShot` 或 `QEventLoop`
- [ ] 长时间操作放入 `QThread` 或 `ProcessPoolExecutor`
- [ ] `QApplication.processEvents()` 仅作最后手段

### 渲染/绘图
- [ ] matplotlib 子进程中使用 `matplotlib.use('Agg')` 且在 import pyplot 之前
- [ ] QSS 样式表避免频繁动态生成（缓存复用）
- [ ] 大量控件用 Model/View 而非逐个创建 Widget

### 资源管理
- [ ] `QPixmap` / `QImage` 大图使用后显式释放或复用
- [ ] 文件句柄在 `finally` 或 `with` 中关闭
- [ ] 临时文件在 `atexit` 或 `__del__` 中清理

---

## 审查反馈分级体系（融合自 code-review-skill + critical-code-reviewer）

### 严重度四级标注

- 🔴 `[blocking]` — 安全漏洞、数据损坏风险、逻辑错误、竞态条件、可访问性失败。必须修。
- 🟡 `[important]` — 懒惰模式、未处理边缘情况、糟糕命名、类型安全违规。应该修。
- 🟢 `[nit]` — 小风格问题。提到一次就过。
- 💡 `[suggestion]` — 替代方案供考虑。不阻塞。

### 对抗审查视角（来自 critical-code-reviewer）

- 每个未处理的 Promise 会在凌晨 3 点崩溃
- 每个 None/null/undefined 都会出现在不该出现的地方
- 每个 API 响应都会被错误格式
- 每个用户输入都是恶意的
- 每个"临时"方案都是永久的
- 每个裸 `except:` 在吞掉关键错误信息

### 反馈质量铁律

- ❌ "这是错的" → ✅ "这会导致条件竞争，因为多个用户同时访问时……"
- ❌ "为什么不用 X 模式" → ✅ "考虑仓库模式吗？会让这个更容易测试。例子：[link]"
- ❌ "重命名这个变量" → ✅ "[nit] 考虑用 `userCount` 而不是 `uc` 来提高可读性"

### .mypy / Ruff 不审查
格式化、导入排序、linting 违规、简单拼写错误——这些交给工具，不由人审查。
