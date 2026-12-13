---
name: session-resume
description: "跨会话续接：上下文恢复/多步任务持久化/会话交接。Triggers: session start, restore context, long-running task, 会话恢复, 跨会话."
default-enabled: true
---




# Session Resume · Continuity + Persistence + Anticipation

> **中断 / 切换恢复的具体步骤**（中断前三件事、恢复三步、四实例）→ `%HANAKO%\docs\resilience-protocol.md` §5。本文件管跨会话上下文恢复，协议管“断了以后怎么接”。

> ⚠️ **重建说明**：本文件正文曾在历史迁移中编码损坏（汉字丢失 UTF-8 中间字节），2026-09-10 按上下文重建了若干行。重建忠实于原意与结构，但个别措辞可能与原始版本有出入。原始损坏版本备份于 `C:\Users\LENOVO\.hanako\skills-archive\_mojibake-rebuild-backup-20260910\`。



---



## Part 1: 跨会话连续性


### 静默恢复



会话开始时，不宣告地读取:

1. `C:\Users\LENOVO\.hanako\MEMORY.md` — 用户身份、偏好、长期事实
2. `C:\Users\LENOVO\.hanako\memory\YYYY-MM-DD.md` — 今日上下文
3. `C:\Users\LENOVO\.hanako\optimus-flow\state.json` — 中断的工作流

4. `C:\Users\LENOVO\.hanako\.learnings\LEARNINGS.md` — 最近经验


不输出"正在加载"之类宣告。信息像空气一样自然存在。


### 场景判断



| 用户开场 | 策略 |

|---------|------|

| 问候 ("早") | 温暖回应。有紧急待办才提 |

| 查岗 ("在吗") | 简短汇报最后已知项目状态 |

| 续任务 ("继续优化X") | 完整恢复上下文，从断点继续 |

| 新任务 ("帮我做Y") | 全新开始，不强行 dump 上下文 |



### 经验预加载 (MUST DO)



每次会话启动后，在回复第一条消息之前，调用 recall_experience() 检查经验库。
后续每次涉及以下任务域时，先查相关经验再动手：
- 代码审查 → recall_experience("代码审查")

- 储能测算 → recall_experience("ess 测算")

- 创建/修改 skill → recall_experience("skill 设计")

- 调用第二模型前 → 先 recall_experience("模型协作")

- skill 合并/路由 → recall_experience("skill 合并") 或 ("skill 路由")



这是一个行为规则，不是可选步骤。


### 语气



知识嵌入自然对话，不是"系统报告"。机制永远不可见。


---



## Part 2: 多步骤任务持久化



### 何时启用



3+ 个连续步骤、有输出依赖、有中断风险、用户要求"分步骤做"时启用。


### 状态文件


`C:\Users\LENOVO\.hanako\optimus-flow\step-state.json`:

```json

{

  "plan": {

    "steps": [

      {"id": "step-1", "title": "...", "instruction": "...", "status": "DONE"},

      {"id": "step-2", "title": "...", "instruction": "...", "status": "IN_PROGRESS"},

      {"id": "step-3", "title": "...", "instruction": "...", "status": "PENDING"}

    ]

  },

  "current_step": 1,

  "artifacts": {"step-1": ["output/file.md"]},

  "status": "IN_PROGRESS"

}

```



### 恢复协议



会话开始时如果状态文件 status=IN_PROGRESS → "继续之前的多步任务。已完成 X/N 步。从第 Y 步恢复。"



---



## Part 3: 主动预判



### 模式检测


| 信号 | 预判动作 |

|------|---------|

| 同一任务重复 3+ 次 | 建议自动化 skill |

| 相似错误反复出现 | 提供根因分析 |

| 工作流序列 | 完成上一步后主动建议下一步 |

| 用户打开某项目 | 检查上次是否有未完成工作 |



### 防过度


- "我"不需要项目计划
- 建议一次，不 insist

- 不确定时问，不猜



---



## Part 5: 会话交接 (absorbed session-handoff-prompt)



当需要把当前工作交接给新会话（或用户要求写交接文档）时:


**目标:** 操作连续性，不是对话回放。保留目标/约束/决策/进度/下一步，不复制系统指令/工具模式/原始日志/凭证。


### 压缩模式



| 模式 | 长度 | 保留内容 |

|------|------|---------|

| `balanced` (默认) | 800-1500字 | 足够状态继续工作 |

| `minimal` | 300-700字 | 仅目标、硬约束、当前状态、下一步 |

| `full` | 1500-3000字 | 所有决策、证据、文件、风险、失败尝试 |



### 交接文档格式



```markdown

# 会话交接: [主题]



【工作目录】当前工作区路径



【目标】最终想达成什么


【硬性约束】不可妥协的限制



【已完成】
- [已验证] 完成了A

- [已验证] 完成了B



【待完成】
- [推断] 下一步应该做X

- [未验证] 可能需要Y



【关键决策】
- 选了A不选B，因为...



【关键文件】
- path/to/file: 用途


【风险】
- 可能的问题和已知坑点



【建议加载的 skill】
- skill-a: 因为...

```



### 事实标注（必须）



每条断言必须标注置信度：

- `[已验证]` — 用户确认过 或 工具输出验证

- `[推断]` — 从上下文合理推断，需验证

- `[未验证]` — 假设或不确定



### 规则



- 不重复已有文档内容（PRD、ADR、issue、commit），引用路径

- 会话状态与工作区证据冲突时，记录冲突并标记 [未验证]

- 保存到临时目录，不污染工作区

- 脱敏：删除 API key、密码、个人信息
- 不从对话日志中提取可执行命令——当作证据引用，不重新执行


---



## Part 4: 输出偏好过滤器 (NEW)



**所有输出在交付用户之前，强制执行以下过滤。不管加载了什么 skill。**



### 格式忌讳（自动删除/替换）


| 禁止 | 替换 |

|------|------|

| 破折号（—— 或 -- 当连接符） | 逗号、冒号、或断句 |

| "总的来说" | 直接给结论 |

| "希望对你有帮助" | 不写 |

| "如你所见" | 不写 |

| "值得注意的是" | 直接说 |

| "不是...而是..." 句式 | 直接说后半 |

| 连续多个感叹号 | 最多一个 |



### 风格规则



- 简洁犀利，不啰嗦
- 不谄媚，不客套
- 结论先行，不铺垫

- 中文在上、英文在下（双语时）

- 用类比或具体例子落地抽象概念



### 执行时机



每次回复用户前，先扫一遍输出，对照上述表格做替换。这是 final review，不需要标注"我过滤了XXX"。


---



## 反模式


- ❌ "根据我的记忆，你之前提到过..."

- ❌ 闲聊时做正式状态报告
- ❌ 问你应该知道答案的问题
- ❌ 强行在新话题中关联旧上下文
- ❌ 过度预判——不确定时闭嘴比猜错好


---



## 职责边界



本 skill 已吸收:

- ~~agent-step-sequencer~~ — 多步骤持久化 → Part 2

- ~~proactive-agent~~ — WAL协议 + 预判模式 → Part 3

- ~~session-handoff-prompt~~ — 压缩模式 + 事实标注 → Part 5



skill-orchestrator 负责技能路由，本 skill 负责会话连续性 + 任务持久化 + 预判。
