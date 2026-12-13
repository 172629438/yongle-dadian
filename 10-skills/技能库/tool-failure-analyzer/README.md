# 工具调用失败分析 (Tool Failure Analyzer)

HanaAgent 专项技能：自动分析工具调用失败的原因，检索经验库，推导最优路径并沉淀经验。

## 功能

- **自动诊断**：工具报错/超时/乱码时立刻介入，不走神
- **经验库检索**：查 `recall_experience` 找已有方案，秒修
- **新错误学习**：分析根因 → 记录经验 → 永久改进
- **自动维护**：去重、升级热记忆、淘汰过时条目，全自动

## 安装

在 HanaAgent 的技能板块中：
1. 下载 `tool-failure-analyzer.skill`
2. 点击「安装技能」→ 选择该文件
3. 安装后按需启用

## 触发条件

- 工具返回 error / 非零退出码
- 工具调用超时
- 输出乱码、截断、空结果
- 用户说「不对」「乱码」「没成功」

## 依赖

| 工具 | 用途 |
|:-----|:-----|
| `recall_experience` | 检索经验库 |
| `record_experience` | 记录新经验 |
| `pin_memory` | 升级热记忆 |

这些均为 HanaAgent 平台内置工具。

## 目录结构

```
tool-failure-analyzer/
├── SKILL.md                     # 技能定义
├── tool-failure-analyzer.skill  # 可分发的安装包
└── README.md                    # 本文件
```
