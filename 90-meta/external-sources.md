# 外部来源判定表

> **本文件为原创 · 实测产出。** 2026-12-11 全网检索后逐个判定。
> 判据见 `70-external/README.md`：一手 / 有判据 / 不重复，三道全过才收。

---

## 一、总账（修正一处口径）

| 项 | 数 |
|---|---:|
| 检索到的外部来源 | **21 行**（其中 3 行是聚合行，实际触达来源数高于 21） |
| 收录（进 `70-external/`） | **4** |
| 作索引（进清单，不搬正文） | **6** |
| 剔除 | **11** |

**收录率 19%。** 大多数「awesome 清单」进不来——它们是索引，不是判据。

> **“逐个”的字面折扣**（第四轮复核指出）：21 行里有 3 行是聚合行——一行并了三个 GitHub Topics、一行并了五家二手 context-engineering 解读、一行是「目录站」。所以「21 个来源逐个判定」严格讲是「21 行逐个判定」。**行数不等于独立来源数。**

---

## 二、收录（4）

| # | 来源 | 类型 | 去处 | 为什么收 |
|---|---|---|---|---|
| 1 | **HumanLayer · 12-Factor Agents**（Dex Horthy） | 工程原则 | `70-external/12-factor-agents.md` | 访谈 100+ 团队后收敛；12 条里没有一条与本库重复 |
| 2 | **Anthropic · Building effective agents** | 架构模式 | `70-external/anthropic-agent-workflows.md` | 「workflow vs agent」的分界线 + 五种模式的适用条件 |
| 3 | **agents.md 标准**（Agentic AI Foundation / Linux Foundation） | 格式约定 | `70-external/agents-md-standard.md` | 60k+ 项目在用；冲突优先序与本库的 L0–L4 独立收敛 |
| 4 | **上下文工程**（12-factor F3 + Anthropic + Simon Willison 三方收敛） | 判据 | `70-external/context-engineering.md` | 三方说法不同、结论相同 = 行业共识 |

---

## 三、作索引（6，不搬正文）

| # | 来源 | 规模 | 处置理由 |
|---|---|---|---|
| 5 | `sickn33/agentic-awesome-skills` | 约 3,000–3,400 个 SKILL.md | 库存不是判据。只记链接与「怎么挑」 |
| 6 | `VoltAgent/awesome-agent-skills` | 1000+ | 同上 |
| 7 | `heilcheng/awesome-agent-skills` | 教程 + 清单 | 同上，偏教学 |
| 8 | `JackyST0/awesome-agent-skills` | 目录 + 在线检索 | 同上 |
| 9 | `anthropics/skills`（官方） | 数十 | 同上；`skill-creator` 值得单独看，但不入库 |
| 10 | `promptingguide.ai` · Context Engineering Guide | 1 篇指南 | 与已收的 context-engineering 重叠，只留链接 |

全部落在 `70-external/外部技能库清单.md`。

---

## 四、剔除（11）

| # | 来源 | 剔除理由 |
|---|---|---|
| 11 | GitHub Topics（`agent-skills` / `agentic-skills` / `awesome-agent-skills`） | 是**入口**不是**来源**，噪声最大；已在清单里提一句 |
| 12 | sourcegraph / mastra / packmind / ovaledge / taskade 的 context engineering 实践文 | **二手解读**。观点与 Anthropic/12-factor 一致，但都是转述；按「一手」门剔除 |
| 13 | arxiv《A Two-Dimensional Framework for AI Agent Design Patterns》 | 学术框架，**未读原文全文**。按本库规矩：没读过的不收，也不假装读过 |
| 14 | `tallesborges/agentic-system-prompts` | 生产级 agent 的系统提示与工具定义。**版权属各厂商**，且属别人产品的内部实现 |
| 15 | `Leonxlnx/agentic-ai-prompt-research` | 同上（对 Claude Code 工具提示的逆向） |
| 16 | 「700 个系统提示」合集 | 同上，且多为泄露内容。**研究与分发是两件事** |
| 17 | `modelcontextprotocol/servers`（官方） | MCP 是**接入层**不是**判断层**。agent 缺的不是更多工具 |
| 18 | `mcpservers.org` 目录站 | 同上 |
| 19 | `patriksimek/awesome-mcp-servers-2` | 同上 |
| 20 | `agentsllm.dev` 等目录站 | 聚合站，无一手内容 |
| 21 | AI Scientist skills（177 skills for science） | 领域专用技能库，与「通用 agent 判断力」不同层 |

---

## 五、这轮检索的四个发现

### 1. 「awesome 清单」与「方法论」是两种东西，比例悬殊

21 个来源里，清单类 10 个、方法论类 5 个、其余 6 个。

**清单能快速铺量，方法论才改变行为。** 一个库如果全是清单，读它的人只会收藏，不会变强。

### 2. 技能库的体量已经到了「负债」级别

最大的两个库加起来超过 4,000 个技能。**这个数字说明写技能的门槛太低，而不是能力太强。**

真有用的技能长得慢，且每条都能说出「解决什么具体问题」。

### 3. 两个独立来源收敛的地方，才是可信的

| 结论 | 谁说过 |
|---|---|
| 大多数「agent」其实是确定性代码 + 少量 LLM | 12-factor · Anthropic |
| 该先用简单方案，复杂度只在需要时加 | 12-factor · Anthropic |
| 自己拥有 prompt / 控制流，别交给框架黑盒 | 12-factor · Anthropic |
| 用户当场指令 > 最近配置 > 上层配置 | agents.md · 本库 L0–L4 |
| 上下文有限、要最小高信号、污染不可逆 | Anthropic · Simon · 12-factor |

**五条全部至少两家收敛。** 本库只收这种。

### 4. 中文生态：补搜一轮后仍无一手方法论（2026-12-11 复查）

首轮检索以英文关键词为主，被标为「未穷尽」。这轮用中文关键词专项补搜，命中五篇：

| 来源 | 性质 | 判定 |
|---|---|---|
| jishuzhan.net《Agent 智能体全面深入教程》 | 汇编：感知-思考-行动 + AutoGen/LangGraph 示例 | **剔除**（二手，无原创判据） |
| juejin.cn《AI Agent 工作流设计模式》 | 汇编：ReAct / Plan-and-Execute / Multi-Agent | **剔除**（同上；模式名均源自英文原论文） |
| developer.cloud.tencent.com《如何设计生产级智能体架构》 | 可能含工程细节，未读全文 | **未收**（未读，不假装读过） |
| 其余两篇 | 课程/引介 | **剔除** |

**结论（改口径，不改结论）**：不是「没找到」，是「找到的全是英文原论文的中文转述」。

这条差异很重要：前者暗示「可能漏了」，后者是**实证结论**——中文生态现在的产出以**教程与框架介绍**为主，一手工程原则仍集中在英文圈（Anthropic / HumanLayer / 各框架官方文档）。

**同时也得承认一个局限**：我只搜了一轮、只看了摘要。中文技术社区里深度长文存在但不下沉到搜索前排，这是真缺口——**标为「未穷尽」，不标「不存在」**。

---

## 六、没做到的

1. **未逐个读完四家收录来源的全部正文**。12-factor 只精读了 README + Factor 3；Anthropic 两篇读了前 2/3；agents.md 读了整页。其余按摘要与结构判定。
2. **中文来源检索不充分**。只用英文关键词为主，中文一手方法论可能漏了。
3. **arxiv 那份框架未读**，判为「未收」而不是「已剔除」——两者不同，前者是没看，后者是看了不要。
4. **没有验证这些来源的时效性**（除 Anthropic 那篇官方声明过时）。
