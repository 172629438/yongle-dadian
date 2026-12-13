---
name: tool-failure-analyzer
description: "自动分析工具调用失败的原因，检索 Hana 经验库，推导最优路径，记录新经验。当工具调用返回错误、超时、乱码、截断、空结果，或用户说「不对」「乱码」「没成功」「你搞错了」时必须触发。"
---

## 触发条件

以下任一情况发生后，**立即执行本流程**，不要跳过：

1. 工具返回 `error` / `exit code ≠ 0` / 明确的失败信息
2. 工具调用**超时**（timeout）
3. 输出**乱码**、明显截断、空结果（预期有内容但 Content 为空）
4. 用户说「不对」「乱码」「没看到」「没成功」「你搞错了」

> 先诊断，再重试。不要盲目重复同样的操作。

---

## 核心流程

```
工具失败
    ↓
Step 1：识别模式 + 定位 category（一步完成）
    ↓
Step 2：recall_experience(category) → 有匹配？ → 直接修复
                                     无匹配？
    ↓                                       ↓
  修复成功                              Step 3：分析+记录+修复
```

---

## Step 1：识别失败模式 + 定位经验分类

从错误信息中提取特征，同时锁定要查的 **一个** category。只查对应分类，不扫全库。

| 错误特征 | 可能根因 | 定位到 category |
|:---------|:---------|:---------------|
| 输出含 `???` 或方框乱码 | 未指定 UTF8 | `encoding` |
| `timeout` / `Command timed out` | 内容过长或阻塞 | `timeout-handling` |
| `未找到 ID 为` / `ID not found` | 文档已删除/ID 过期 | `siyuan-operation` |
| 中文路径返回 `?` 或找不到 | 路径编码问题 | `path-resolving` |
| `No such file` / 找不到路径 | 路径错误 | `path-resolving` |
| `Permission denied` | 权限不足 | `tool-usage` |
| `Validation error` / 参数错误 | 参数格式不对 | `tool-usage` |
| `Busy` / `Rate limited` | 请求过频 | `tool-usage` |
| 以上都不匹配 | — | 先 `recall_experience` 看概览再定 |

---

## Step 2：分级响应

### 2.1 检索经验

优先尝试 `recall_experience(category=上一步锁定的分类)`。

如果 `recall_experience` 不可用 → 回退到文件系统，直接读 `%HANAKO%\agents\hanako\experience\README.md` 看域文件划分，按 category 匹配。

### 2.2 分级

```
有匹配 → 直接按经验执行，一句话汇报，跳过 Step 3/4
无匹配 → 进入 Step 3 完整分析
```

**有匹配时**——不分析、不推理、不废话，直接按经验操作。全程 50t 以内。

汇报格式：「[工具] [问题]，已查经验库，按[方案]处理。」

---

## Step 3：分析根因 + 记录 + 修复（仅新错误才走）

### 3.1 分析

问自己三个问题：

```
Q1：这个工具期望的输入格式是什么？
Q2：我实际传了什么？差异在哪？
Q3：怎么改？列出两个备选方案
```

### 3.2 记录

优先用 `record_experience` 存入 Hana 经验库。如果不可用 → 追加到 `%HANAKO%\agents\hanako\experience\README.md` 对应 category 下。

**格式规范：**

```
[工具名] [错误特征关键词] → [解决方案一句话]
```

**示例：**
```
[siyuan-sisyphus] 中文乱码 → 用 Get-Content -Encoding UTF8 读取再传参
[office_read] PDF 截断 → 指定 pageRange 分段读取
[通用] 路径含中文报错 → 用 document lookup 获取真实路径后再操作
```

**category 选择：**
- 编码问题 → `encoding`
- 超时处理 → `timeout-handling`
- 思源笔记操作 → `siyuan-operation`
- 路径问题 → `path-resolving`
- 其他 → `tool-usage`

### 3.3 修复

执行正确操作，一句话汇报：「[工具] [根因]，已用[方案]修复。」

---

## 自动维护（无需手动）

经验库自动维护，不用等用户说「整理一下」。

### ① 写前去重（每次记录前执行）

每次调用 `record_experience` 前，先用 `recall_experience(category)` 检查该分类下是否已有相似条目。

**判断标准**：同一 `[工具名] + [错误特征]` 已存在 → 跳过，不重复写入。

### ② 自动升级热记忆（每次命中时检查）

同一经验被连续诊断命中 **3 次** → 自动写入 pinned memory，变为永久行为约束。

升级后经验库中的条目保留，但后续优先从 pinned memory 匹配，不再频繁查库。

### ③ 淘汰过时（发现时执行）

当发现某条经验已不适用（工具更新/方案更优），不修改旧条目（无法删除），而是写入新条目并注明「替代旧方案」。

### ④ 反例（什么不存）

- 一次性指令错误（参数拼写错了，下次不会出现）
- 环境偶发问题（网络波动导致的超时）
- 用户说「这次不算」「别记这个」

---

## 数据说明

**双轨存储：**

| 方式 | 检索 | 写入 | 适用条件 |
|:----|:----|:----|:---------|
| Hana 经验库 | `recall_experience` | `record_experience` | 工具可用时优先 |
| 文件系统回退 | 读 `%HANAKO%\agents\hanako\experience\README.md` | 追加到该文件对应 category | 平台工具不可用时自动切换 |

**格式统一**：两种方式都用相同的 `[工具名] [特征] → [方案]` 格式，数据互通。

**文件路径**：`%HANAKO%\agents\hanako\experience\README.md`

---

## 依赖

本技能依赖 HanaAgent 平台提供的以下工具：
- `recall_experience` / `record_experience`（Hana 经验库）
- `pin_memory` / `read` / `write` / `grep`（通用工具）
