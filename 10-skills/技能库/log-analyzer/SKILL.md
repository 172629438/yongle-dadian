---
name: log-analyzer
description: "日志解析分析：grep/jq 过滤、堆栈提取、监控告警。触发：分析日志/查错误/堆栈分析/日志监控/traceback。"
default-enabled: true
---

# Log Analyzer — 日志分析专家

## 快速搜索

### 找错误
```bash
grep -i 'error\|exception\|fatal\|traceback' app.log
grep -i -C 3 'error' app.log          # 含上下文
grep -c 'error' app.log                # 计数
```

### 按时间范围
```bash
awk '$0 >= "2026-06-09T10:00" && $0 <= "2026-06-09T11:00"' app.log
```

### 按请求ID追踪
```bash
grep 'req-abc123' app.log
grep -rH 'correlation-id-xyz' /var/log/
```

---

## JSON 结构化日志（jq）

```bash
# 按级别过滤
cat app.log | jq 'select(.level == "error")'

# 提取字段
cat app.log | jq -r '[.timestamp, .level, .message] | @tsv'

# 按错误消息分组统计
cat app.log | jq -r 'select(.level=="error") | .message' | sort | uniq -c | sort -rn

# 统计请求耗时
cat app.log | jq -r 'select(.duration) | .duration' | \
  awk '{sum+=$1; count++; if($1>max)max=$1} END {print "avg="sum/count, "max="max}'
```

---

## 堆栈跟踪分析

### 提取 Python traceback
```bash
awk '/^Traceback/{p=1} p{print} /^[A-Za-z].*Error/{if(p) print "---"; p=0}' app.log
```

### 按根因去重分组
```python
import re
from collections import Counter

def extract_tracebacks(filepath):
    traces, current, in_trace = [], [], False
    with open(filepath) as f:
        for line in f:
            if line.startswith('Traceback'):
                in_trace, current = True, [line.rstrip()]
            elif in_trace:
                current.append(line.rstrip())
                if re.match(r'^[A-Za-z]\w*(Error|Exception)', line):
                    traces.append('\n'.join(current))
                    in_trace = False
    return traces

traces = extract_tracebacks('app.log')
causes = Counter(t.split('\n')[-1] for t in traces)
for cause, count in causes.most_common(20):
    print(f"  {count:4d}x  {cause}")
```

---

## 实时监控

```bash
# 跟踪 + 高亮错误
tail -f app.log | grep --color=always -i 'error\|warn\|$'

# 错误计数/分钟
tail -f app.log | grep --line-buffered -i 'error' | \
  while read line; do echo "$(date '+%H:%M') ERROR"; done | uniq -c
```

---

## 常见日志格式解析

### Apache/Nginx 访问日志
```bash
awk '{print $1, $9, $7}' access.log              # IP + 状态码 + 路径
awk '{print $1}' access.log | sort | uniq -c | sort -rn | head -20  # Top IP
awk '$9 >= 500' access.log                        # 5xx 错误
awk '{print $9}' access.log | sort | uniq -c | sort -rn  # 状态码分布
```

### CSV 日志
```python
import csv
with open('app.csv') as f:
    for row in csv.DictReader(f):
        if row.get('level') == 'error':
            print(f"{row['timestamp']} {row['message']}")
```

---

## loguru 配置（推荐替代标准库 logging）

```python
from loguru import logger

# 一行配置
logger.add("app.log", rotation="10 MB", retention="7 days",
           format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}")

# 结构化上下文
logger.bind(user_id="u123").info("User logged in")
logger.bind(request_id="req-456").error("Database timeout")

# 自动捕获异常堆栈
try:
    risky_operation()
except Exception:
    logger.exception("Operation failed")  # 自动包含 traceback
```

---

## Gotchas

1. **大日志文件不要全量读入内存。** 用 `grep`/`awk`/`tail` 流式处理，不要 `cat | python` 全量加载。
2. **堆栈去重时注意根因不同但表现相同的情况。** 同一个异常类型可能是由不同调用路径触发的。
3. **实时监控不要在生产环境跑复杂的 jq 管道。** 先用 grep 粗筛，再 jq 精细过滤。
4. **日志文件可能被轮转。** 检查是否有 `app.log.1`、`app.log.2.gz` 等归档文件。
