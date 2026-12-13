---
default-enabled: true
name: cli-anything
description: >
  CLI-Anything: 将任何Python程序/GUI软件/代码库转化为Agent可操作的CLI。
  自动7阶段生成CLI包装器+SKILL.md，让AI能命令行交互、调函数、传参数、自动调试。
  已安装: pip install cli-anything-hub (v0.3.0)
  触发：CLI化、包装成CLI、agent CLI、cli-anything、harness、命令行包装器、
  让agent操作这个程序、自动化调试接口。
---

default-enabled: true
# CLI-Anything · 让任何软件变成 Agent 可操作

## 已装组件

```bash
pip install cli-anything-hub    # ✓ v0.3.0
cli-hub list                    # 浏览已有CLI (GIMP/Blender/OBS等 60+)
cli-hub search <keyword>        # 搜索
cli-hub install <name>          # 安装特定CLI
cli-anything-<name> --help      # 使用
```

## 核心能力

### 1. 用已有的 CLI 操作软件

```bash
# 比如装了 gimp CLI:
cli-anything-gimp --json resize --width 800 image.png
cli-anything-gimp --json export --format jpg project.xcf

# 所有 CLI 支持 --json 输出，供 Agent 解析
```

### 2. 为你的 Python 程序生成 CLI 包装器
7 阶段自动生成流水线：

```
Analyze → Design → Implement → Plan Tests → Write Tests → Update → Publish

你的程序 → 自动分析入口/函数/参数 → 生成 Click CLI → 自动写测试 → 输出完整包
```

生成后的结构：
```
cli-anything-myapp/
├── cli.py          # Click CLI (一条命令一个函数)
├── SKILL.md        # Agent 自动发现和使用的说明书
└── tests/          # 自动生成的测试
```

Agent 使用方式：
```bash
cli-anything-myapp --json process-data --input data.csv --output result.json
cli-anything-myapp --json get-status
cli-anything-myapp --json debug --step 3
```

## 工作原理

```
你的代码                CLI包装器             Agent
───────                ─────────              ─────
def process(x):   →   cli process --x 5  →  bash 执行 → 读 stdout
def debug():      →   cli debug          →  自动重试 → 验证结果
```

本质：函数签名 → Click 参数 → Agent 通过命令行调函数 → JSON 返回值

## 不需要 CLI-Anything 的情况

如果只是想让 Agent 操作你的 Python 程序，直接手写一个 `cli.py` 更快：
```python
# cli.py — 10行搞定
import json, sys
from myapp import process_data, get_status

if sys.argv[1] == "process":
    result = process_data(sys.argv[2])
    print(json.dumps(result))
elif sys.argv[1] == "status":
    print(json.dumps(get_status()))
```

Agent 调用：`python cli.py process data.csv`

## 边界

- CLI-Anything 的 7 阶段生成器是 Claude Code 插件，HanaAgent 不可用。用 `cli-hub` 浏览/安装已有 CLI，或手写 `cli.py`
- 不适用场景：Python 程序 < 50 行 → 手写 cli.py 比学 CLI-Anything 快
- 不适用场景：纯数据处理脚本 → 直接 `python script.py` 不需要包装
- 不适用场景：已有成熟 CLI 的工具 → 不需要重复包装
