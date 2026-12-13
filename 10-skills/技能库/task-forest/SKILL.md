---
default-enabled: true
name: task-forest
description: "维护工作区任务 DAG（长期目标/依赖/进度/会话历史）。触发：初始化任务森林/更新任务图/任务进度追踪/task-forest/任务DAG。"
---
# 任务森林 · Task Forest

## 角色

维护 repo-local 任务结构。记录长期目标、子任务、依赖、进度、偏差、待办、会话历史，导出离线 HTML 任务图。
## 核心原则

1. 内部模型是 DAG。默认呈现是森林：每个节点一个 `child_of` 父节点，`contributes_to` 辅助归属，`depends_on` 执行前置
2. 如果用户意图不清晰，先用 `$task-clarifier` 澄清
3. 将未确认的假设保留在提案中，只在确认后写入正式图变更
4. 执行偏离用户要求时，记录偏差并标记 `review_needed`
5. 存储在 `.agent-workbench/task-forest/` 下
## 强制执行规则

- **MUST** 每次会话结束时检查是否需要更新任务森林
- **MUST** 新增任务前检查是否与现有节点重复（同名检测）
- **MUST** 估算附带置信度（high/medium/low），不能裸写数字
- **NEVER** 直接编辑 `.agent-workbench/task-forest/` 下文件——只通过规范接口
- **NEVER** 删除节点——用 `deprecated` + 废弃原因替代

## 节点类型

| 类型 | 用途 |
|------|------|
| `global_task` | 顶层目标 |
| `subtask` | 子任务 |
| `milestone` | 里程碑 |
| `decision` | 决策记录 |
| `deviation` | 偏差记录 |

## 会话关闭工作流
1. 读取当前节点和待办
2. 分析会话并创建候选变更：新节点、更新、边、弃用、偏差
3. 展示提案：每个新节点放哪里、和现有任务的关系、哪些字段会变
4. 只在用户确认后应用
## 输出

```
.agent-workbench/task-forest/exports/task-forest.graph.json
.agent-workbench/task-forest/exports/task-forest.todos.json
.agent-workbench/task-forest/exports/task-forest.html
```

## 边界

- 显式调用是触发此技能的主要方式
- 低置信度的目标推断必须变成问题或留在提案中
- 优先用 `deprecated` 标记移除的任务，保留历史可审计
- 估算必须包含置信区间
