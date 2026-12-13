---
default-enabled: false
name: trailmark
description: "构建并查询多语言源码图用于安全分析：爆炸半径、污点传播、权限边界、入口点枚举。触发：代码图、调用链分析、攻击面测绘、污点追踪、复杂度热点。"
---

# Trailmark

Parses source code into a directed graph of functions, classes, calls, and semantic metadata for security analysis.

## Installation

```bash
pip install trailmark
```

## Programmatic API

```python
from trailmark.parse import detect_languages, supported_languages
from trailmark.query.api import QueryEngine

# Auto-detect language
engine = QueryEngine.from_directory("path/to/project", language="auto")

# Core queries
engine.callers_of("function_name")       # Who calls this?
engine.callees_of("function_name")       # What does this call?
engine.paths_between("entry_func", "db_query")  # How does A reach B?
engine.complexity_hotspots(threshold=10)  # Most complex functions
engine.attack_surface()                   # Entry points
engine.summary()                          # Stats

# Pre-analysis (blast radius, taint, privilege, entrypoints)
result = engine.preanalysis()
engine.subgraph("tainted")           # Tainted propagation paths
engine.subgraph("high_blast_radius") # High-impact change points
engine.subgraph("privilege_boundary") # Trust boundary crossings
engine.subgraph("entrypoint_reachable") # Reachable from entry points

# Annotations
engine.annotate("func", "precondition", "input is validated", source="llm")
engine.annotations_of("func")
```

## Pre-Analysis Passes

1. **Blast radius** — downstream/upstream nodes per function
2. **Entry point enumeration** — maps entrypoints by trust level
3. **Privilege boundary detection** — trust level transitions
4. **Taint propagation** — all nodes reachable from untrusted entrypoints

## Supported Languages

Python, JavaScript, TypeScript, Rust, Go, Java, C, C++, and more via tree-sitter.
Use `detect_languages(targetDir)` to determine what's available.
