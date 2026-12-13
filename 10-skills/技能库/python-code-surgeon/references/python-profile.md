# Python 代码审查专项规则

> 来源：code-qc + code-review 融合提炼
> 用于 Phase 1 DIAGNOSE 阶段和日常代码审查

---

## 安全审查清单（P0）

### 1. 裸 except 子句
```python
# ❌ CRITICAL — 吞掉 KeyboardInterrupt, SystemExit, MemoryError
except:
    pass

# ✅ 使用具体异常
except (ValueError, KeyError) as e:
    logger.warning(f"解析失败：{e}")
```

### 2. 过于宽泛的 except Exception
```python
# ❌ 可能掩盖未知 bug
except Exception:
    pass

# ✅ 细粒度处理
except ValueError:
    ...
except OSError:
    ...
```

### 3. 硬编码凭证
```bash
# 扫描命令
grep -rn "password\|secret\|token\|api_key\|API_KEY" --include="*.py" | grep -v "os.environ\|SecretStr\|\.env"
```

### 4. 可变默认参数
```python
# ❌ 经典陷阱——所有调用共享同一个 list
def foo(items=[]):
    ...

# ✅
def foo(items=None):
    if items is None:
        items = []
    ...
```

### 5. SQL 注入
```python
# ❌ 字符串拼接
cursor.execute(f"SELECT * FROM users WHERE id = {user_id}")

# ✅ 参数化查询
cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))
```

### 6. 路径遍历
```python
# ❌ 直接拼接用户输入到文件路径
open(f"/data/{user_input}")

# ✅ 校验和规范化
import os
safe_path = os.path.normpath(os.path.join("/data", user_input))
if not safe_path.startswith("/data"):
    raise ValueError("路径越界")
```

---

## 性能审查清单（P1）

### 7. N+1 查询
```python
# ❌ 循环内查询
for user in users:
    posts = Post.objects.filter(author=user)  # N 次查询

# ✅ 预加载
users = User.objects.prefetch_related('posts').all()
```

### 8. 大列表的 in 操作
```python
# ❌ list 的 in 是 O(n)
if item in huge_list:  # 百万级元素

# ✅ set 的 in 是 O(1)
huge_set = set(huge_list)
if item in huge_set:
```

### 9. 循环中的重复计算
```python
# ❌ 每次循环重新计算
for item in items:
    threshold = len(items) * 0.1

# ✅ 循环前预计算
threshold = len(items) * 0.1
for item in items:
    ...
```

### 10. 不必要的深拷贝
```python
# ❌ 如果不需要修改，不要拷贝
import copy
processed = copy.deepcopy(data)

# ✅ 传递引用
processed = data
```

---

## 正确性审查清单（P1）

### 11. 边界值处理
- 空列表、空字符串、None、0、负数
- 文件不存在、权限不足
- 网络超时、API 返回空

### 12. 浮点数比较
```python
# ❌ 浮点直接比较
if a == b:

# ✅ 容差比较
if abs(a - b) < 1e-9:
# 或
import math
if math.isclose(a, b):
```

### 13. 整数除法
```python
# ❌ Python 3 中 // 是整除
x = 5 // 2  # → 2，不是 2.5

# ✅ 如需浮点结果
x = 5 / 2  # → 2.5
```

### 14. 多线程/多进程资源管理
```python
# ❌ 资源可能在异常时泄漏
lock.acquire()
# ... 可能抛异常 ...
lock.release()

# ✅
with lock:
    # ... 自动释放 ...
```

---

## 可维护性审查清单（P2）

### 15. 函数长度
- ≤ 30 行：优秀
- 30-50 行：可接受
- 50-100 行：需要关注
- > 100 行：必须拆分

### 16. 圈复杂度
- ≤ 5：简单
- 5-10：中等
- 10-15：复杂，建议拆分
- > 15：必须拆

### 17. 命名规范
```python
# ❌ 无信息量
def process(data, x, flag):
    ...

# ✅ 清晰意图
def calculate_monthly_average_load(load_data: np.ndarray, multiplier: float, include_weekends: bool) -> float:
    ...
```

### 18. 单一职责
```python
# ❌ 函数做多件事
def process_file_and_send_email(fp):
    data = parse(fp)
    stats = analyze(data)
    send_email(stats)

# ✅ 每个函数一件事
def parse_file(fp): ...
def analyze_data(data): ...
def send_report(stats): ...
```

### 19. 模块级副作用
```python
# ❌ import 时执行副作用
# config.py
API_KEY = os.environ["API_KEY"]  # import 就炸

# ✅ 惰性加载
# config.py
def get_api_key():
    return os.environ.get("API_KEY")
```

### 20. 异常处理信息量
```python
# ❌ 无信息量
except Exception:
    pass

# ✅ 记录上下文
except ValueError as e:
    logger.error(f"解析失败：file={fp}, sheet={sheet}, error={e}")
    raise
```

---

## 文档审查清单（P3）

### 21. 公共 API docstring
```python
# ✅ Google 风格
def calculate_discount(price: float, user_type: str, coupon_code: Optional[str] = None) -> float:
    """计算最终折扣价。

    Args:
        price: 原始价格（元）
        user_type: 用户类型，"regular" 或 "vip"
        coupon_code: 优惠券代码，可选

    Returns:
        折扣后的价格（元）

    Raises:
        ValueError: 当 price <= 0 或 user_type 不在允许列表中
    """
```

### 22. 复杂逻辑注释
```python
# ❌ 无注释的复杂逻辑
if df['col'].shift(1).diff().abs().sum() > threshold:
    ...

# ✅ 解释意图
# 累计示数差分转功率后，检查是否存在负跳变（说明数据有倒转错误）
negative_jumps = (df['col'].diff() < -1e-6).sum()
if negative_jumps > 0:
    logger.warning(f"检测到 {negative_jumps} 处累计示数倒转")
```

---

## PySide6 / PyQt 专项

### 23. 事件循环阻塞
```python
# ❌ 阻塞 GUI
time.sleep(5)

# ✅
QTimer.singleShot(5000, callback)
```

### 24. 跨线程 GUI 更新
```python
# ❌ 子线程直接操作 GUI
self.label.setText("处理中...")  # 在 worker thread

# ✅ 信号机制
signals.status_update.connect(self.label.setText)  # 主线程
```

### 25. matplotlib 多进程安全
```python
# ⚠️ 子进程中必须重新设置 backend
import matplotlib
matplotlib.use('Agg')  # 必须在 import pyplot 之前
import matplotlib.pyplot as plt
```

---

## 评分规则

| 问题 | 扣分 | 修复方式 |
|------|------|---------|
| 裸 except: | -15 | 替换为具体异常 |
| 零测试 | -20 | 创建 tests/ |
| 单文件 > 5000 行 | -15 | 拆分模块 |
| 无 pyproject.toml | -8 | uv init |
| 无 linter | -8 | ruff 配置 |
| 无类型检查器 | -8 | ty 配置 |
| 全局可变状态 | -8 | 封装 |
| import * | -3 | 显式导入 |
| 魔法数字 | -3 | 命名常量 |
