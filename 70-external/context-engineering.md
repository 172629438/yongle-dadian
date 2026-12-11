# 上下文工程 · 你唯一能直接控制的接口

> **来源**：HumanLayer《12-Factor Agents》Factor 3「Own your context window」
> **旁证**（多个独立来源收敛，按本库规则「两个独立来源收敛 = 提高可信度」）：Anthropic《Effective context engineering for AI agents》· Simon Willison《Agentic Engineering Patterns》· Karpathy 2025-06 公开表述
> **一手链接**：
> - 12-Factor Agents Factor 3：https://github.com/humanlayer/12-factor-agents/blob/main/content/factor-03-own-your-context-window.md
> - Anthropic《Effective context engineering for AI agents》：https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
> - Simon Willison《Agentic Engineering Patterns》：https://simonwillison.net/guides/agentic-engineering-patterns/
> - Karpathy 公开表述：https://x.com/karpathy/status/1937902205765607626
> **收录方式**：**提炼 + 判读**，不转载全文。

---

## 一、一句话立场

> 任何时刻，你喂给 LLM 的东西本质上是：**「到目前为止发生了什么，下一步做什么」**。

（原文：*At any given point, your input to an LLM in an agent is "here's what's happened so far, what's the next step"*）

LLM 是**无状态函数**：输入进，输出出。要更好的输出，只能给更好的输入。

**推论**：上下文窗口不是一个「装得下就行」的容器，**它是你和模型之间唯一的接口**。谁控制了这个接口的格式，谁就控制了输出质量。

---

## 二、上下文里到底有什么（原文的五项）

1. 你给模型的提示与指令
2. 检索来的文档或外部数据（RAG）
3. 过去的状态、工具调用、结果、历史
4. 来自**相关但独立**的历史/会话的记忆
5. 关于「要输出什么结构」的说明

**本库判读**：第 4 项是最常被漏的——「同一件事在另一个会话里聊过」这种记忆，与「本会话的历史」是两类东西，混在一起会让模型分不清哪段是当前的。

---

## 三、核心主张：别用标准消息格式，自己造

原文给了一个反直觉的建议：**标准 message-based 格式够用，但不是最优。**

自己造的格式可以是：把整个上下文压进**一条 user 消息**，用 XML 标签分段：

```xml
<slack_message>
    From: @alex
    Text: 能把最新后端部署到生产吗？
</slack_message>

<list_git_tags>
    intent: "list_git_tags"
</list_git_tags>

<list_git_tags_result>
    tags:
      - name: "v1.2.3"
        commit: "abc123"
</list_git_tags_result>

下一步做什么？
```

**这么做的五个好处（原文）**：

| 好处 | 说明 |
|---|---|
| **信息密度** | 同样内容，更少 token，更好理解 |
| **错误处理** | 错误用一种「便于模型恢复」的格式写；**错误解决后把它从上下文里拿掉** |
| **安全** | 能过滤敏感数据再喂进去 |
| **灵活性** | 按你的场景调格式 |
| **token 效率** | 为 token 优化，而不是为「符合协议」优化 |

**其中最容易忽略的是第二条**：解决了的错误应该移出上下文。留着它，模型会反复为一件已经解决的事道歉或重试。

---

## 四、多方收敛的三条判据

把 Anthropic、Simon Willison、12-factor 三家的说法压成三条可执行判据：

### 判据 1 · 上下文是有限资源，不是越大越好

**Attention budget ≠ context window size。** 窗口装得下不代表模型都「看见」了；中段信息会被系统性忽略（lost in the middle）。

**可执行动作**：
- 长材料放**头尾**，最短的放中间
- 一份材料只在一处出现，不重复贴
- 超过窗口 50% 时主动压缩，不等到爆

**本库对应物**：`40-methods/记忆分层架构.md`

### 判据 2 · 最小高信号 token 集

目标不是「把知道的都告诉它」，是**「给到刚好够它做对这一件事」**。

**可执行动作**：
- 每次调用前问：这段材料，缺了它输出会变差吗？不会就删
- 用「标识符 + 按需加载」代替预加载（原文叫 JIT context）：给它文件名和一句描述，让它自己决定要不要读

### 判据 3 · 上下文污染是不可逆的

一旦错误的路径进了上下文，模型会被它带着走。这就是「同一个问题纠正两次就该重开」的根据——**不是模型笨，是上下文里堆满了错误路径**。

**本库对应物**：`01-core/rules/05-主线锚与长任务纪律.md`（支线隔离）

---

## 五、本库自己的做法（可对照）

| 做法 | 落在哪 |
|---|---|
| 一页定位替代全量加载 | `60-patterns/一页定位法.md`（权威源地图，只给指针不给内容） |
| 长文件分块读 + 三关验收 | `01-core/运行时配置范式.md` §10.7 |
| 记忆分层：该往哪写、该从哪读 | `40-methods/记忆分层架构.md` |
| 支线不进主线清单 | `01-core/rules/05-主线锚与长任务纪律.md` |
| 纠正两次就重开 | `60-patterns/agentic-工程模式.md`（模式：纠正两次重开） |

---

## 编者注

**1. 「上下文是接口」这个提法比「上下文是资源」更准确。**
资源是「省着用」的思路；接口是「设计好」的思路。**省着用会越用越保守，设计好会越用越准。**

**2. Factor 3 里那句「解决了的错误要移出上下文」，是全网讲上下文工程最少提、但最实用的一条。**
大多数人的做法是「错误信息留着，方便追溯」。但在 agent 上下文里，**留着等于持续提醒它「你刚才失败了」**，会诱发过度补偿（反复重试、反复道歉、把简单事做复杂）。

**3. 三方收敛的部分才是可信的。**
「上下文有限」「最小高信号」「污染不可逆」这三条，Anthropic、Simon、12-factor 都说过。**说法不同、结论相同 = 行业共识**，不是某家的个人偏好。本库只收这种。

**4. 未收录**：各家给的 token 计数技巧与具体压缩算法。它们依赖具体模型与工具链，写进来半年就过期。
