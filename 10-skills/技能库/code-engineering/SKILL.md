---
name: code-engineering
license: MIT
metadata:
  version: "1.0.0"
  category: software-engineering
  author: hanako
description: "代码工程总入口：理解/审查/重构/规范/测试/迭代全流程编排。触发：代码开发/审查/重构/测试/规范/质量。不用于：纯文档排版（走 office-suite）/纯前端视觉（走 frontend-suite）/一次性脚本。"
triggers:
  - 代码
  - 开发
  - 审查
  - 重构
  - 测试
  - 规范
  - 质量
  - 找bug
  - code review
  - refactor
  - TDD
  - bug
  - 代码质量
default-enabled: true
---

# code-engineering · 统一代码工程体系

## 定位

把代码相关技能融合为**理解→规范→开发→测试→重构→审查→交付**全链路，按阶段路由子技能。

## 执行循环（默认强制 · 2026-10-14 增）

> 对标前沿编码 agent 的公开机制（可验证奖励 / maker-checker / 持久笔记）。除一行级小改外的代码任务默认走六步：

1. **定验收（先于动手）**：一句话写清「什么算做完」+ 可执行的验收方式（命令 / 检查点 / 见证物）。写不出验收就先澄清任务再动。
2. **小步实现**：切片推进、每片独立可验；跨轮任务把进度与关键决策即时落盘（备忘 / session-notes），不赌上下文。
3. **自审**：按 `AGENT-CONFIG.md` §6.2 分档执行；关键产物必过「交付前清单」。
4. **独立复查（maker-checker）**：多文件改动 / 逻辑变更 / 对外交付，用 subagent 以全新上下文按清单复查（口径幻觉 / 边界条件 / 可复现性 / 影响面）——写的人不给自己打分；只标影响正确性与既定需求的缺口，勿追风格偏好（防过度工程）。
5. **证据交付**：报告附可复现证据（命令 + 输出 / 路径 + 行号）；禁止「声称已改」。
6. **回流**：失败与教训按 §5 钩子落盘；同一模式 ≥3 次 → 提案升级技能或规则。

**验证的正确形态（2026-10-16 增）**：靠"叮嘱多检查"不产生质量（会触发过度验证、白烧 token）——要建**可运行的检查回路**（测试/构建/截图/回读）与**确定性门**（hook / 脚本门，不过不放行）。

## 长任务协议（跨多轮 / 长时间无人值守 · 2026-10-16 增）

> 来源：官方长任务 harness 实战 + 系统卡数据（详见 `design-systems\opus55\能力蒸馏\01、04`）。

- **四失败模式对策**：想一次做完 → 拆功能清单逐项做（**清单用 JSON 不用 Markdown**——模型不易"顺手改"）；留烂摊子 → 进度文件 + 每阶段 git commit；没验完就宣布完成 → 强制端到端验证；环境不会跑 → 备一个一键启动脚本。
- **做评分离**：做的人不给自己打分——独立评估器（新上下文）按可交互验收（像真实用户一样操作）打分，硬阈值不达标打回。
- **反作弊**：禁止删除/编辑测试来"通过"（写进任务规则）。
- **无人值守**：进度汇报 ≠ 完成；还有未完成项就追问继续；自动续跑设上限（2-3 次）防死循环。
- **上下文卫生**：同一问题纠正 ≥2 次 → 清上下文重开（失败方案会污染后续）；**回退重来 > 堆纠正**；压缩时带焦点提示（"保留 X，丢弃 Y"）。
- **效率线**：中等档 + 验证回路 = 最优性价比区；警惕超范围改动——"帮倒忙"的高质量改动也算越界（克制即能力）。

## 验收速查（最小验收方式）

| 场景 | 最小验收 |
|---|---|
| Python 脚本 / 数据处理 | ast.parse 或 py_compile 过语法；最小样例跑通；数值类补边界值（0 / 负 / 极值），校验脚本把「错误哨兵值」显式判为失败 |
| 前端 HTML | 浏览器打开无 console 报错；关键交互手测；资源与断链检查 |
| 插件 / 工具脚本 | 冒烟：一次冷启动 + 一条真实输入走通 |
| 重构 / 大文件手术 | golden master 行为基线比对（见 `tools\guard-toolkit-NOTE.md`） |

## 延伸参考

- `%HANAKO%\docs\agentic-engineering-patterns-v1-20261014.md`：agentic 工程模式手册（上下文管理 / 对抗审查 / 失败模式，2026-10 学）
- `%HANAKO%\design-systems\opus55\能力蒸馏\01-代码能力蒸馏.md`：Opus 5.5 代码能力全量（长任务架构 / 审查分离 / 效率杠杆 / 25+ 信源）
- `%HANAKO%\design-systems\opus55\能力蒸馏\04-ClaudeCode编码机制.md`：编码 agent 机制（计划模式 / 审查契约 / Workflow opt-in 纪律）
- `%HANAKO%\evaluation\codebench\`：重跑对照集（§5.4 评测门支撑）

## 工作流路由表

| 任务阶段 | 路由到 | 说明 |
|---------|--------|------|
| 理解代码库 | codebase-navigator | 结构地图、数据流、入口定位 |
| 开发规范 | source-driven-development | 官方文档驱动，避免过时写法 |
| 需求规范 | spec-driven-development | 先写 spec 再编码 |
| 测试驱动 | test-driven-development | Red-Green-Refactor |
| 迭代交付 | incremental-implementation | 小步安全交付 |
| 代码审查 | code-review-and-quality | 5 轴审查 + OWASP + 6 维评分 |
| 简化 | refactor-safely | 不改变行为的简化（`code-simplification` 已归档） |
| 安全重构 | refactor-safely | 小步提交、可回滚 |
| 性能 | perf-optimizer | 性能分析优化 |

## 典型工作流

### 场景 1：接手陌生代码库 + 改 bug
```
1. codebase-navigator 理解结构/定位入口
2. code-review-and-quality 审查定位 bug
3. test-driven-development 写失败测试
4. 修复 + 测试通过
5. refactor-safely 清理
```

### 场景 2：新功能开发
```
1. spec-driven-development 写规格
2. source-driven-development 查官方文档确认写法
3. test-driven-development TDD 实现
4. incremental-implementation 分步交付
5. code-review-and-quality 最终审查
```

### 场景 3：代码质量提升
```
1. code-review-and-quality 全面审查（5 轴）
2. refactor-safely 简化复杂处
3. refactor-safely 重构
4. perf-optimizer 性能优化（如需）
5. 回归验证
```

## 选择规则

1. **先理解再改**：陌生代码先 codebase-navigator，不盲改
2. **测试先行**：有逻辑变更用 TDD；纯重构用 refactor-safely
3. **审查必做**：交付前 code-review-and-quality（硬约束）
4. **查证来源**：框架/API 用法用 source-driven-development 查官方文档

## 注意事项

- 审查铁律：先加载 code-review-and-quality 再审查，不加载不输出修复代码
- 重构铁律：小步提交、每次可回滚（refactor-safely）
- 领域专项：储能/电力代码（ess-calculator 等）有领域检查清单

---

> **以下章节于 2026-10-19 自另一台 Hana 的同名技能并入**（来源：`hana-asset-pack-20261019/01-skills/code-engineering/SKILL.md`），原文未改；用于补齐本机版本缺失的判据与边界。

## 本机补充（2026-10-18 自旧版并入）

> 原文 frontmatter 已省略（与文件头部重复；2026-10-20 清理）。

## 质量门（2026-10-20 建）

改完代码按改动规模选门：

| 规模 | 跑什么 | 判据 |
|---|---|---|
| 单文件小改 | `ruff check` + 语法编译 | 0 error |
| 多文件/重构 | **`code-qc` 五阶段**（测试→导入→静态→类型→文档） | 无 FAIL |
| 对外交付 | 上两档 + `code-review-and-quality` 五轴审查 | 安全轴无高危 |

`code-qc` 的输出是 PASS/WARN/FAIL 判定；FAIL 项必须修完再交。
审计类任务（不是改代码）走 `agent-safety` 或 `code-review-and-quality`，不走五阶段。
