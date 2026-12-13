---
name: graphify
description: '代码库知识图谱生成器：tree-sitter AST 解析加 LLM 语义提取，把代码目录转成可查询图谱（GRAPH_REPORT.md + graph.html + graph.json）。触发：理解代码库架构、追溯函数依赖、分析模块耦合、评估变更影响。'
default-enabled: true
---

# Graphify — 代码库知识图谱

## 定位

不是逐行审查代码——是把整个代码库变成一张可查询的知识图谱。跑一次，以后用自然语言问代码结构问题。

## 核心能力

### 三遍解析流水线
```
① AST提取：tree-sitter解析所有代码文件（零LLM调用，确定性）
② 音视频转录：本地Whisper处理视频/音频
③ 语义提取：并行LLM调用分析文档、论文、图片（需API key）
```

### 输出文件
| 文件 | 说明 |
|---|---|
| `GRAPH_REPORT.md` | 先读这个。God节点、社区结构、意外连接、建议追问方向 |
| `graph.html` | 交互式浏览器可视化 |
| `graph.json` | 原始图数据，供CLI/脚本编程查询 |
| `cache/` | SHA-256增量缓存 |

---

## 查询方式

```bash
# 语义搜索
graphify query "认证逻辑在哪里处理的？"

# 路径追踪（DFS遍历）
graphify query "请求怎么到达数据库的？" --dfs

# 影响范围分析
graphify path "NodeA" "NodeB"

# 深模式（最大化推断覆盖）
graphify . --mode deep
```

---

## 使用场景

### 场景一：理解陌生代码库
```
刚接手一个项目 → graphify . → 读 GRAPH_REPORT.md
→ 找到"God节点"（连接度最高的概念）→ 从那里开始读代码
```

### 场景二：评估变更影响范围
```
改函数A之前 → graphify path "A" "B"
→ 看到A→B→C→D的耦合链 → 知道改A会波及D
```

### 场景三：找重复实现
```
graphify query "有没有多个函数在做同样的事？"
→ 图谱中同一概念有多个函数指向 → 合并去重
```

---

## 与 codebase-navigator 的分工

| | codebase-navigator | graphify |
|---|---|---|
| 速度 | 5-15分钟人工速读 | 首次跑需要解析+LLM |
| 深度 | 人工判断，高层视角 | 图谱级，精确到函数/类 |
| 适合 | 快速"这个项目做什么" | 深度"这个函数被谁用" |
| 输出 | 结构化报告 | 可查询的知识图谱 |

---

## Gotchas

1. **首次运行需要API key**。语义提取步骤需要LLM调用，无key则只做AST解析。
2. **大项目耗时长**。几千个文件的项目首次跑可能需要几分钟。
3. **增量缓存**。第二次跑只解析变更的文件，速度快一个量级。
4. **先读 REPORT 再读代码**。GRADE_REPORT.md 里的"推荐追问方向"是最佳入口。
