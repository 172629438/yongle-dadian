---
name: agent-evolver
description: "自主能力扩展引擎：检测到无技能匹配用户请求时，搜索新技能、评估候选、提出安装建议；合成跨技能指导、主动发现优化机会、基准测试自身路由准确度。触发：能力缺口、缺技能、找技能、capability gap、missing skill、need new skill。英文触发：capability gap, missing skill。"
license: MIT
default-enabled: true
---

# Agent Evolver · Self-Expanding Intelligence

## 核心循环

```
用户请求 → 意图匹配 → 有匹配 skill?
                         ├── YES (>75分) → 直接路由
                         ├── PARTIAL (50-75分) → 加载 + 标注不确定性
                         └── NO (<50分) → 能力缺口检测
                                          ↓
                              搜索 → 评估 → 提议安装 → 安装 → 执行
```

## Phase 1: 能力缺口检测

当 skill-orchestrator 的路由置信度 < 50 时，自动触发技能发现管线。

除了分数，以下信号也触发缺口检测：
- 用户说"你能不能做X"而现有 skill 无法覆盖
- 用户说"有没有X的skill"
- 用户多次手动指导你做同一个不在任何 skill 里的操作

## Phase 2: 技能发现

### 搜索渠道

1. **clawhub.ai 搜索**: `site:clawhub.ai {domain} {task}`
2. **GitHub 搜索**: `site:github.com/openclaw/skills {domain} SKILL.md`
3. **通用 GitHub**: `site:github.com {domain} SKILL.md agent skill`

### 过滤条件
- SKILL.md 存在且内容 >500 字节（不是空壳）
- 尚未安装在 `%HANAKO%\skills\`
- License 可接受（MIT/Apache/BSD）
- 与已有 skill 不高度重叠

### 排序
按: 领域匹配度 (40%) + GitHub stars (20%) + 更新频率 (20%) + 文档质量 (20%)

## Phase 3: 候选评估

对每个搜索到的 skill 做快速评估:

| 维度 | 检查什么 |
|------|---------|
| 领域匹配 | 描述和触发词是否覆盖用户需求 |
| DeepSeek 适配 | 是否依赖视觉判断（是→需要 ds-vision 转换） |
| 质量信号 | SKILL.md 行数、是否有 references/scripts、是否有示例 |
| 安全表面 | 是否请求过多权限、是否有外部网络调用、是否有 eval/exec |
| 维护状态 | 最近更新时间、issue 响应 |

输出: install-ready / needs-adaptation / skip

## Phase 4: 交叉技能合成

当 3+ 个 skill 同时加载时:
1. 识别重叠推荐（两个 skill 说同一件事的不同表述）
2. 合并为统一行动计划
3. 解决冲突（一个 skill 说用 A，另一个说用 B）
4. 输出单一指导（不是 N 个独立输出）

示例: gsap-advanced 说 "减少元素数量" + ds-vision 说 "生成测量脚本" → "生成 frame-budget.js 测量减少 mote 从 30 到 15 前后的帧率"

## Phase 5: 主动检测

持续监控以下模式:
- 同一文件被编辑 5+ 次 → 建议重构 (触发 refactor-safely)
- 同一痛点被提及 3+ 次 → 提议修复 (记录到 learnings)
- 手动重复劳动 → 建议自动化 (是否值得写脚本/skill)
- 单文件 >500 行 → 模块化评估

## Phase 6: 自我基准测试

跟踪最近 10 次请求的路由准确率:
```
Routing Log:
{request, skills_loaded, was_relevant, user_corrected}
```

准确率 <80% → 触发路由优化（检查: 描述是否准确？触发词是否完全？置信度阈值是否该调？）

---

## 安装提议格式

向用户展示候选 skill 时:
```
发现 [{skill-name}] — {一句话描述}
来源: {url}
为什么推荐: {匹配用户需求的理由}
质量评估: {行数/脚本数/最近更新}
安全: {权限需求概览}
安装命令: install_skill github_url={url}
```

---

## 反模式

- 不推荐质量可疑的 skill（<100 行、无示例、长期未更新）
- 不安装与已有 skill 高度重叠的候选（先提示用户）
- 不在用户未确认的情况下安装
- 不因为一次缺口就建议安装重型 skill（先用简单方案试试）


---