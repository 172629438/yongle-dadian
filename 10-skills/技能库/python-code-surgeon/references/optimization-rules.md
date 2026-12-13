# Python 42 条优化规则速查

> 来源：python-optimization-master + python-performance-optimization 融合提炼
> 优先级排序：按预期性能收益从高到低

---

## P0：I/O 与并发（预期 2-10× 提升）

### 1. asyncio.gather 并发 I/O
```python
# ❌ 串行
for url in urls:
    data = await fetch(url)

# ✅ 并发
tasks = [fetch(url) for url in urls]
results = await asyncio.gather(*tasks)
```

### 2. 进程池处理 CPU 密集
```python
# ❌ 单进程
results = [heavy_compute(x) for x in data]

# ✅ 多进程
from concurrent.futures import ProcessPoolExecutor
with ProcessPoolExecutor(max_workers=os.cpu_count()) as pool:
    results = list(pool.map(heavy_compute, data))
```

### 3. 线程池处理 I/O 密集
```python
# ✅ 适合文件 I/O / 网络请求（非 asyncio 场景）
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(max_workers=8) as pool:
    results = list(pool.map(read_file, file_paths))
```

### 4. 数据库连接池
```python
# ❌ 每次查询新建连接
conn = psycopg2.connect(DSN)
conn.close()

# ✅ 连接池复用
from psycopg2.pool import ThreadedConnectionPool
pool = ThreadedConnectionPool(5, 20, DSN)
conn = pool.getconn()
# ... use conn ...
pool.putconn(conn)
```

---

## P1：数据结构（预期 O(n²)→O(n)）

### 5. set/dict 替代 list 查找
```python
# ❌ O(n) 每次
if item in my_list: ...

# ✅ O(1)
my_set = set(my_list)
if item in my_set: ...
```

### 6. defaultdict 替代手动初始化
```python
# ❌ 每次检查
if key not in d:
    d[key] = []
d[key].append(v)

# ✅ 自动初始化
from collections import defaultdict
d = defaultdict(list)
d[key].append(v)
```

### 7. deque 替代 list 头插
```python
# ❌ O(n) 头插
items.insert(0, x)

# ✅ O(1)
from collections import deque
items = deque()
items.appendleft(x)
```

### 8. Counter 替代手动计数
```python
# ❌ 手动
counts = {}
for x in items:
    counts[x] = counts.get(x, 0) + 1

# ✅ 一行
from collections import Counter
counts = Counter(items)
```

### 9. namedtuple/dataclass 替代裸 tuple
```python
# ❌ 魔法索引
point = (10, 20)
x, y = point[0], point[1]

# ✅ 命名访问
from dataclasses import dataclass
@dataclass
class Point:
    x: float
    y: float
```

---

## P2：内存（预期 20-80% 降低）

### 10. `__slots__` 减少对象内存
```python
# ❌ 每个实例 ~56 bytes 的 __dict__
class Node:
    def __init__(self, value, next=None):
        self.value = value
        self.next = next

# ✅ ~16 bytes 开销
class Node:
    __slots__ = ('value', 'next')
    def __init__(self, value, next=None):
        self.value = value
        self.next = next
```

### 11. 生成器替代 list
```python
# ❌ 全量加载到内存
lines = [line.strip() for line in open('huge.csv')]

# ✅ 惰性迭代
lines = (line.strip() for line in open('huge.csv'))
```

### 12. numpy 向量化替代 Python 循环
```python
# ❌ Python 循环
result = [a[i] + b[i] for i in range(len(a))]

# ✅ numpy 向量化（10-100×）
import numpy as np
result = np.array(a) + np.array(b)
```

### 13. array 替代 list of numbers
```python
# ❌ Python list（每个float ~24 bytes）
prices = [float(x) for x in range(100000)]

# ✅ array（每个float 8 bytes）
import array
prices = array.array('d', range(100000))
```

### 14. chunked 读取大文件
```python
# ❌ 一次性读入
df = pd.read_csv('huge.csv')

# ✅ 分块处理
for chunk in pd.read_csv('huge.csv', chunksize=10000):
    process(chunk)
```

---

## P3：循环优化（预期 2-3× 提升）

### 15. 列表推导式替代 for + append
```python
# ❌ 慢
result = []
for x in items:
    result.append(x * 2)

# ✅ 快
result = [x * 2 for x in items]
```

### 16. 局部变量绑定
```python
# ❌ 每次循环查找全局
for i in range(1000000):
    math.sin(i)

# ✅ 局部绑定
sin = math.sin
for i in range(1000000):
    sin(i)
```

### 17. itertools 替代手写循环
```python
# ✅ itertools.product / combinations / chain
from itertools import product, chain
for x, y in product(range(10), range(10)):
    ...
all_items = list(chain(*list_of_lists))
```

### 18. any() / all() 短路求值
```python
# ❌ 完整遍历
found = False
for x in items:
    if condition(x):
        found = True
        break

# ✅ 内建短路
found = any(condition(x) for x in items)
```

### 19. enumerate 替代 range(len())
```python
# ❌ 慢且丑
for i in range(len(items)):
    item = items[i]

# ✅ 快且 Pythonic
for i, item in enumerate(items):
    ...
```

### 20. zip 替代并行索引
```python
# ❌
for i in range(len(a)):
    x, y = a[i], b[i]

# ✅
for x, y in zip(a, b):
    ...
```

---

## P4：字符串（预期 2-10× 提升）

### 21. f-string 替代 .format() / % 
```python
# ✅ f-string 是最快的
name = "World"
msg = f"Hello, {name}!"
```

### 22. str.join 替代 + 拼接
```python
# ❌ O(n²) 字符串拼接
result = ""
for part in parts:
    result += part

# ✅ O(n) join
result = "".join(parts)
```

### 23. 避免正则预编译
```python
# ✅ 预编译
import re
DATE_RE = re.compile(r'\d{4}-\d{2}-\d{2}')
DATE_RE.match(text)
```

### 24. str.startswith / endswith 替代切片比较
```python
# ❌ 创建中间字符串
if url[:5] == "https":

# ✅ 零拷贝
if url.startswith("https"):
```

---

## P5：函数开销

### 25. @lru_cache 缓存纯函数
```python
from functools import lru_cache

@lru_cache(maxsize=256)
def fibonacci(n):
    if n < 2:
        return n
    return fibonacci(n-1) + fibonacci(n-2)
```

### 26. @cached_property 缓存属性
```python
from functools import cached_property

class DataSet:
    @cached_property
    def stats(self):
        return self._compute_heavy_stats()
```

### 27. 内联热点小函数
```python
# 如果函数体 < 3 行且被调百万次，考虑内联
# 但注意：保持可读性优先
```

---

## P6：微优化

### 28. in 替代多 or
```python
# ❌
if x == 1 or x == 2 or x == 3:

# ✅
if x in {1, 2, 3}:
```

### 29. 预计算常量
```python
# ❌ 每次计算
def process(data):
    threshold = len(data) * 0.1

# ✅ 模块级常量（如果 data 大小固定）
THRESHOLD_RATIO = 0.1
```

### 30. dict.get() 替代 if key in dict
```python
# ❌ 两次查找
if key in d:
    value = d[key]

# ✅ 一次查找
value = d.get(key, default)
```

---

## P7：反优化（永远别做）

### 31. 不要用 try-except 做流程控制
```python
# ❌ 慢 100×
try:
    value = d[key]
except KeyError:
    value = default

# ✅
value = d.get(key, default)
```

### 32. 不要在循环中重复 import
```python
# ❌ 
for x in items:
    import json
    json.dumps(x)

# ✅ 循环外 import
import json
for x in items:
    json.dumps(x)
```

### 33. 不要用 list(generator) 套娃
```python
# ❌ 多次遍历
items = list(x for x in data if condition(x))
result = [process(x) for x in items]

# ✅ 一次遍历
result = [process(x) for x in data if condition(x)]
```

---

## 专项：PySide6 / PyQt 优化

### 34. 使用 QTimer.singleShot 替代 time.sleep
```python
# ❌ 阻塞事件循环
time.sleep(2)

# ✅ 非阻塞
QTimer.singleShot(2000, callback)
```

### 35. 使用 Signal 通信替代轮询
```python
# ❌ 轮询
while not worker.is_finished():
    time.sleep(0.1)

# ✅ 信号
worker.finished.connect(on_finished)
```

### 36. 大量控件使用 QListView + Model
```python
# ❌ 1000+ QPushButton
for i in range(1000):
    btn = QPushButton(f"Item {i}")

# ✅ QListView + QStringListModel
model = QStringListModel(items)
view = QListView()
view.setModel(model)
```

### 37. matplotlib 后端用 Agg
```python
# ✅ 非交互式后端，速度更快，线程安全
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
```

### 38. QSS 缓存避免重复生成
```python
# ✅ 主题切换时复用 QSS
class ThemeManager:
    _qss_cache = {}
    @classmethod
    def get_qss(cls, theme):
        if theme not in cls._qss_cache:
            cls._qss_cache[theme] = cls._generate_qss(theme)
        return cls._qss_cache[theme]
```

---

## 专项：NumPy / pandas 优化

### 39. .values / .to_numpy() 替代 DataFrame 索引
```python
# ❌ 逐行
for i in range(len(df)):
    val = df.iloc[i]['col']

# ✅ 直接 numpy 数组
vals = df['col'].values
```

### 40. 向量化替代 apply
```python
# ❌ 慢
df['new'] = df['col'].apply(lambda x: x * 2)

# ✅ 快
df['new'] = df['col'] * 2
```

### 41. category dtype 减少字符串内存
```python
# ❌ object dtype（每个字符串独立存储）
df['category'] = df['category'].astype('category')
```

### 42. query() / eval() 加速复杂过滤
```python
# ✅ 对于复杂条件，query 更快
df.query('A > 100 and B < 50 and C == "active"')
```
