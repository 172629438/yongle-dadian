# Agentic 工程模式手册

> **来源仓**：Hana-home · `docs/agentic-engineering-patterns-v1-20261014.md`
> **收录方式**：原文（删去 §3「金轮落点」与 §4 的安装命令，其余全文照录）
> **原始来源**：Simon Willison《Agentic Engineering Patterns》＋ Anthropic 官方文 2 篇 ＋ Claude Code 官方文档 ＋ Anthropic 40 万会话研究
> **性质**：这是一份**二手汇编**，不是原创。按本库编辑原则，二手转抄一般不收——但这一份例外，理由见编者注第 1 条。

---

## 0. 为什么是这一册

> "LLMs don't learn from their past mistakes, but coding agents can, provided we deliberately update our instructions and tool harnesses to account for what we learn along the way." —— Simon Willison

本册就是这个「deliberately update」的产物：把一线团队与观察者验证过的模式，固化成工作流。

## 1. 四条原则

1. **执行是定义性能力**：agent = 在循环里用工具达成目标；代码执行让「迭代到可证明能跑（demonstrably works）」成为可能。一切为「能跑起来验证」。
2. **上下文是有限资源**：context window ≠ attention budget；目标永远是「最小高信号 token 集」；context rot 是物理现象。
3. **验证闭环自闭合**：给回路一个能产出 pass/fail 的检查，它就自己转；没有检查时，「看起来完成了」是唯一信号，人会成为验证器。"If you can't verify it, don't ship it."
4. **刻意更新装备**：错误不白犯——每次教训落成指令、规则、工具、脚本的更新。

## 2. 模式库

### 2.1 测试与验证

| 模式 | 一句话 | 要点（出处） |
|---|---|---|
| First run the tests | 对既有项目，新会话头一句先让它跑测试 | 四词换三重收益：逼它学会跑测试、项目规模信号、测试心态（Simon） |
| 红绿 TDD | 先写失败测试再实现 | 对 agent 同样有效；Prove-It：先复现再修（Simon / 本地技能） |
| 对抗审查（防过度工程版） | fresh context 的 subagent 审 diff | 只标「影响正确性或既定需求」的缺口；追每个 finding = 过度工程；审查模板：给工作物 + 给计划 + 给判定标准（Claude Code 官方文档） |
| 验证四层级 | prompt 内 → /goal → hook → 独立验证者 | 越往上越不用人盯；hook 是确定性门（Claude Code 官方文档） |
| 证据交付 | 展示测试输出 / 命令结果 / 截图，而非声称成功 | 看证据比重新验证快（Claude Code 官方文档） |
| 不能验证就不发 | trust-then-verify gap 是首要失败模式 | 看似合理的实现常缺边缘处理（Claude Code 官方文档） |

### 2.2 上下文管理

| 模式 | 一句话 | 要点（出处） |
|---|---|---|
| 压缩 Compaction | 近上限时摘要重启 | 保架构决策 / 未决 bug / 实现细节；丢冗余工具输出；规则里定制「压缩时必保 XXX」（Anthropic） |
| 结构化笔记 | 进度与决策定期落盘到上下文外 | context reset 后读自己的笔记继续（Anthropic；实例：Claude 玩宝可梦） |
| 子代理调查 | 读大量文件的研究交给 subagent | 主上下文只收 1–2k token 蒸馏摘要（Anthropic） |
| JIT 上下文 | 轻量标识符 + 运行时按需加载 | 避免预加载全部；文件树/命名/时间戳都是信号（Anthropic） |
| 纠正两次重开 | 同一问题纠正 >2 次 → 重开 | 上下文已被失败方案污染；重开 + 更好的初始提示（Claude Code 官方文档） |
| 侧问不沉淀 | 不需要留史的小问题走轻量通道 | /btw 类：答案不入历史（Claude Code 官方文档） |

### 2.3 协作与编排

| 模式 | 一句话 | 要点（出处） |
|---|---|---|
| Writer/Reviewer | 写者与审者分属不同上下文 | fresh context 消除「偏袒自己刚写的代码」（Claude Code 官方文档） |
| Spec 访谈 | 先让 agent 采访你 → SPEC.md → 新会话执行 | spec 自包含：点名文件/接口、声明边界、以端到端验证收尾 |
| Fan-out | 批量先跑 2–3 个样本校准，再全量 | 子任务各自隔离 |
| 隔离并行 | 并行编辑不互踩 | git worktree；对应物 = subagent 独立上下文 |
| maker-checker | 完成条件由独立一方判定 | /goal 评估器或 subagent |

### 2.4 纪律与习惯

| 模式 | 一句话 | 要点（出处） |
|---|---|---|
| 规则文件纪律 | 每行问「删了它 agent 会犯错吗」，不然删 | 膨胀的规则 = 规则被忽略的根因；一条被跳过才加 IMPORTANT |
| hooks > 提示 | 「零例外」的事写成确定性脚本 | pre-commit hook 事例：检查裸调用并注入修正提示（Geoffrey Huntley） |
| 未自审代码不外发 | PR 亲手验过、小到可审、附证据 | agent 写的 PR 描述也要自己读（Simon：反模式） |
| 工具集不膨胀 | 功能重叠/界分不清 = 失败模式 | 「人类都选不清，agent 更不行」（Anthropic） |
| 五条失败模式 | kitchen sink 会话 / 反复纠正 / 规则膨胀 / 信任-验证缺口 / 无限探索 | 每条配修复动作 |

## 3. 结构化搜索工具 ast-grep 速查

```bash
ast-grep -p "pattern" -l lang path           # 结构搜索；$A=单节点，$$$=多节点序列
ast-grep -p "console.log($$$A)" -l js src    # 找出所有 console.log（跳过注释/字符串误报）
ast-grep -p "def $F($$$)" -l py .            # 所有函数定义
ast-grep -r "新写法" -p "旧模式" -l lang path # 结构替换（大规模重构；配 --interactive 预览更稳）
ast-grep scan                                # 用项目规则做 lint（配 sgconfig.yml）
```

边界：需要具体语言的 tree-sitter 支持；模式语法贴近目标语言源码；对「文本级」需求仍用 rg/内置 grep。

**为什么值得单列**：`grep` 只懂文本，会把注释和字符串里的 `console.log` 也算上。**agent 最常犯的"报数不准"错误里，一半是正则误抓注释**（见 12 条内核第 4 条）。结构搜索从语法层解决这个问题。

## 4. 来源

- Simon Willison · Agentic Engineering Patterns — https://simonwillison.net/guides/agentic-engineering-patterns/
- Anthropic · Effective context engineering for AI agents — https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
- Claude Code Docs · Best practices — https://code.claude.com/docs/en/best-practices
- Anthropic Research · Agentic coding and persistent returns to expertise — https://www.anthropic.com/research/claude-code-expertise

---

## 编者注

**1. 为什么收一份二手汇编。**
按本库编辑原则，转抄不收。这一份例外，因为它是**带出处的转抄**——每一条都标了来源（Simon / Anthropic / Claude Code 文档）。带出处的转抄等于一份带链接的索引，读者可以逐条回溯到原文；不带出处的转抄才是稀释。**判据：二手件只要每条都注明出处，就可以作为索引收录；出处丢失则一律不收。**

**2. 「五条失败模式」这一格，是全篇最实用的部分。**
kitchen sink 会话 / 反复纠正 / 规则膨胀 / 信任-验证缺口 / 无限探索——这五条都不需要复杂判断，看到就知道自己在不在里面。

**3. 与其他文件的对应关系。**
- 「纠正两次重开」= Hana-company `AGENT-CONFIG.md` §10.8
- 「规则文件纪律」= 同文件 §10.11 刹车二「先删后加」
- 「对抗审查防过度工程」= 本库 `40-methods/删节补录.md`（杠精的 P0–P3 分级与闸门判据）
- 「证据交付」= 12 条内核第 8 条

**4. 未收录部分**：原文 §3「金轮落点」（本机已装/待装的工具清单）与 §4 的 `npm i -g @ast-grep/cli` 安装命令，都是本机状态，不入库。
