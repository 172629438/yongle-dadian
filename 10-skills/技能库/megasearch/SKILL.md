---
name: megasearch
description: >
  多源并行检索引擎。一次查询分叉到 6 个源（通用搜索/学术论文/GitHub代码/新闻/中文/英文），
  并行执行，合并去重，标注来源可信度。不替代 deep-research-pro（那是深度研究合成），
  本 skill 是检索覆盖面最大化。触发：全面搜索、多源检索、查全、挖地三尺、
  所有相关信息、academic papers、paper search、literature search。
---

# Megasearch · 多源并行检索

## 角色

扩大检索覆盖面。一次查询 → 6 源并行 → 合并 → 去重 → 标注来源可信度。

不替代 deep-research-pro（那负责合成和分析）。本 skill 只负责"找到更多、更全"。

## 六源策略

```
查询: [用户问题]

  ├── 通用英文    web_search(query + "英文关键词")        → 覆盖全球英文资料
  ├── 通用中文    web_search(query + "中文关键词")        → 覆盖中文资料
  ├── 学术论文    web_search(query + "site:arxiv.org OR site:semanticscholar.org")
  ├── GitHub 代码  web_search(query + "site:github.com")
  ├── 最新新闻    web_search(query + "after:2026-01-01")   → 时效性
  └── 深度源      web_fetch(已知权威源)                   → 如果查询匹配已知源
```

每源取 5 条。总共 ≤30 条原始结果。

## 合并策略

1. **URL 去重**: 同一 URL 只保留一次
2. **标题相似度去重**: 标题编辑距离 < 30% → 合并为一条，标注多个来源
3. **排序**: 多源命中 > 单源命中 > 仅标题匹配

## 输出格式

```markdown
## Megasearch: [查询摘要]

### 多源命中 (≥2 源同时命中)
1. **[标题]** — 🌐通用 + 📚学术
   URL | 摘要 | 日期

### 单源命中
#### 🌐 通用英文
1. ...
#### 📚 学术论文
1. ...
#### 💻 GitHub
1. ...
#### 📰 新闻
1. ...

### 来源统计
总检索: N 条 | 去重后: M 条 | 覆盖: K 个源
```

## 可信度标注

| 标记 | 条件 |
|------|------|
| ⭐⭐⭐ | 多源交叉验证 + 官方/权威源 |
| ⭐⭐ | 单源 + 知名平台（GitHub/arXiv/官方文档） |
| ⭐ | 单源 + 博客/论坛/自媒体 |
| ❓ | 内容与查询相关性存疑 |

## 边界

- 不覆盖 deep-research-pro 的深度分析（本 skill 只负责检索面，不负责分析深度）
- 不覆盖 mckinsey-research 的战略框架分析
- 6 源并行 → web_search/web_fetch 同时发起，不等串行
- 查询明显简单时降级为普通 web_search（不浪费并行检索）
