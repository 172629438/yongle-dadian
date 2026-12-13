---
name: rag-workspace
description: "本地 RAG：索引工作区文件/对话/文档，语义检索注入上下文。触发：RAG/检索增强/知识库搜索/语义搜索/找之前的方案/查历史对话。"
license: MIT
metadata:
  author: Hanako（参考 openclaw-rag-skill、Goodnight77/rag-skills 架构，适配HanaAgent环境）
  version: "1.0.0"
  domain: [knowledge, retrieval]
  triggers:
    - RAG
    - 检索增强
    - 知识库
    - 语义搜索
    - 文档问答
    - 查历史
    - 找之前的
    - 向量搜索
    - retrieval
  role: infrastructure
  scope: both
  output-format: [code, context, analysis]
  related-skills: [deepseek-reasoning-boost, docling-parser, skill-orchestrator]
default-enabled: false
---

# RAG 工作区检索系统 v1.0

> **给 DeepSeek V4 Pro 开卷考试。检索 → 注入上下文 → 增强推理。**

---

## 一、核心原理

```
用户问题
  ↓
1. Embedding：问题 → 向量
  ↓
2. 检索：在 ChromaDB 中找语义最相似的文档片段（Top-K）
  ↓
3. 增强：检索结果 + 原始问题 → 拼接为增强 prompt
  ↓
4. 生成：DeepSeek V4 Pro 基于增强 prompt 推理回答
```

---

## 二、快速搭建

### 2.1 安装依赖（一次性）

```bash
pip install chromadb openai
```

### 2.2 方案选择

| 方案 | Embedding 模型 | 网络要求 | 适用场景 |
|------|---------------|---------|---------|
| **方案 A（推荐）** | DeepSeek API embedding | 需 API 连通 | 默认，零本地下载 |
| 方案 B | 本地 sentence-transformers | 需下载模型（~90MB） | 离线/高频查询 |

> 默认使用方案 A。如果 DeepSeek API 不可用，回落方案 B。

### 2.3 方案 A：初始化（DeepSeek API 版）

```python
# init_rag.py — 使用 DeepSeek API 做 embedding
import chromadb
import os
from openai import OpenAI

# DeepSeek API 客户端（embedding 接口兼容 OpenAI）
client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com"
)

# 自定义 embedding function
from chromadb.api.types import EmbeddingFunction
import numpy as np

class DeepSeekEmbedding(EmbeddingFunction):
    def __call__(self, texts):
        response = client.embeddings.create(
            model="deepseek-embedding",  # 或 text-embedding-3-small 兼容
            input=texts if isinstance(texts, list) else [texts]
        )
        return [d.embedding for d in response.data]

# 创建 ChromaDB
chroma_client = chromadb.PersistentClient(path="C:/Users/LENOVO/.hanako/chromadb")
collection = chroma_client.get_or_create_collection(
    name="workspace_knowledge",
    embedding_function=DeepSeekEmbedding(),
    metadata={"hnsw:space": "cosine"}
)
print("✅ RAG 知识库就绪（DeepSeek API 模式）")
```

### 2.4 方案 B：本地模型版（网络不好时跳过，等能下载时再切）

```bash
$env:HF_ENDPOINT="https://hf-mirror.com"
python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')"
```

---

```python
# ingest_workspace.py — 索引 D:\DSwork 和技能文档
import os
from pathlib import Path

def chunk_text(text, chunk_size=500, overlap=50):
    """简单分块：每500字符一块，50字符重叠"""
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunks.append(text[start:end])
        start = end - overlap
    return chunks

def ingest_files(collection, root_dir, extensions=None):
    if extensions is None:
        extensions = {'.py', '.md', '.txt', '.json', '.yaml', '.csv', '.html', '.js', '.ts'}
    
    count = 0
    for filepath in Path(root_dir).rglob('*'):
        if filepath.suffix.lower() in extensions and filepath.stat().st_size < 1_000_000:
            try:
                content = filepath.read_text(encoding='utf-8')
                chunks = chunk_text(content)
                for i, chunk in enumerate(chunks):
                    doc_id = f"{filepath.relative_to(root_dir)}_chunk{i}"
                    collection.add(
                        documents=[chunk],
                        metadatas=[{"source": str(filepath), "type": "workspace"}],
                        ids=[doc_id]
                    )
                count += 1
            except Exception:
                pass
    print(f"✅ 已索引 {count} 个文件")

# 索引工作区
ingest_files(collection, "D:/DSwork")
# 索引技能文档
ingest_files(collection, "C:/Users/LENOVO/.hanako/skills")
```

### 2.4 检索接口

```python
# search.py — 语义搜索
def search(collection, query, top_k=5, filter_type=None):
    """搜索知识库，返回最相关的 Top-K 文档片段"""
    where_filter = {"type": filter_type} if filter_type else None
    results = collection.query(
        query_texts=[query],
        n_results=top_k,
        where=where_filter
    )
    return results

# 使用示例
results = search(collection, "储能项目电价测算方法")
for i, (doc, meta, dist) in enumerate(zip(
    results['documents'][0],
    results['metadatas'][0],
    results['distances'][0]
)):
    print(f"\n--- 结果 {i+1} (相似度: {1-dist:.3f}) ---")
    print(f"来源: {meta['source']}")
    print(doc[:300])
```

---

## 三、与推理增强联动

### 3.1 RAG → 增强 Prompt 模板

```python
def build_rag_prompt(query, collection, top_k=5):
    """构建 RAG 增强 prompt，喂给 DeepSeek V4 Pro"""
    results = search(collection, query, top_k=top_k)
    
    context_parts = []
    for doc, meta in zip(results['documents'][0], results['metadatas'][0]):
        context_parts.append(f"[来源: {meta['source']}]\n{doc}")
    
    rag_context = "\n\n---\n\n".join(context_parts)
    
    prompt = f"""请基于以下检索到的资料回答问题。如果资料不包含相关信息，请明确说明并基于你的知识回答。

## 检索资料
{rag_context}

## 问题
{query}

## 要求
- 引用资料时标注来源
- 区分"资料中的信息"和"你的推断"
- 如果资料之间有矛盾，指出并分析
"""
    return prompt
```

### 3.2 RAG + ToT（多分支多源检索）

```
ToT 分支探索时，每条分支检索不同来源：

问题："储能项目选 A 方案还是 B 方案？"

分支 1（收益角度）→ RAG 检索：电价政策文件 + 负荷数据
  → query: "当地分时电价 峰谷价差 储能收益"

分支 2（成本角度）→ RAG 检索：设备参数 + 历史项目成本
  → query: "储能系统单价 电池成本 2026"

分支 3（风险角度）→ RAG 检索：政策变动 + 类似案例
  → query: "储能政策变化 消纳率风险 实际案例"

→ DeepSeek V4 Pro Think Max 综合三路检索结果，交叉验证，给出最优解
```

### 3.3 RAG + 自对抗验证

```
V4 Pro 推理完成 → 自对抗质疑
  ├─ "结论的数据依据是什么？" → RAG 检索原始数据验证
  ├─ "有没有反例？" → RAG 检索边界案例
  └─ "如果 XX 条件变了呢？" → RAG 检索敏感性分析场景
```

---

## 四、检索策略速查

| 场景 | 检索方式 | Top-K | 过滤 |
|------|---------|-------|------|
| 代码实现查询 | 语义搜索 | 5 | `type=workspace` |
| 历史方案复用 | 语义搜索 | 10 | `type=workspace` |
| 技术文档参考 | 语义搜索 | 3 | `type=skills` |
| 事实核查 | 关键词+语义混合 | 5 | 无过滤 |
| 跨领域关联 | 语义搜索 | 10 | 无过滤 |

---

## 五、与现有 Skill 的分工

```
知识来源
  ├─ 需要从文件读取 → docling-parser（文档解析）
  ├─ 需要语义搜索 → rag-workspace（本 skill，向量检索）
  ├─ 需要内化到模型权重 → lora-fullstack（微调）
  └─ 需要联网获取最新信息 → web_search（实时搜索）
```

| 工具 | 场景 | 延迟 | 精度 |
|------|------|------|------|
| **rag-workspace** | 已知文档库内检索 | 毫秒级 | 高 |
| **web_search** | 最新/外部信息 | 秒级 | 中 |
| **lora-fullstack** | 高频固定知识内化 | 训练耗时长，推理零延迟 | 最高 |

---

## 六、维护命令

```bash
# 查看知识库统计
python -c "from rag_manage import stats; stats()"

# 重新索引（文件有更新时）
python ingest_workspace.py

# 删除过期文档
python -c "from rag_manage import cleanup; cleanup(days=30)"

# 测试搜索
python search.py "你的查询"
```

---

## 七、铁律

- 检索结果 ≠ 答案。始终区分"资料说的"和"模型推断的"
- RAG 提升事实准确性，不替代推理。复杂推理仍需 deepseek-reasoning-boost
- 不在检索结果中时明确告知用户"未在知识库中找到相关信息"
- 索引前确认文件编码（UTF-8），跳过二进制和超大文件
