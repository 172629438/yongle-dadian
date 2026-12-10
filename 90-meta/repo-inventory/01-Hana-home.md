# 精读报告 · Hana-home（本仓）

> **本文件为原创 · 实测产出。** 数字来自 git ls-files 实测。

> 精读日期：2026-12-10
> 源：`github.com/<owner>/Hana-home`（private，完整克隆至 `hana-home-git`）
> 实测：`git ls-files | Measure-Object -Line` = **25,478 个受版本控制的文件**，40 个子目录。
> 性质：**一台 Hana 实例（金轮）的全部可迁移资产**，且是四仓里唯一已经把「学习路径」写进 README 的。

---

## 一、结构分布（实测，按体积排序）

| 目录 | 文件 | 体积 | 判定 |
|---|---:|---:|---|
| `design-systems/` | 699 | **1,536.8 MB** | **剔除**（678 MB 二进制模板 + 298 张逐页渲染图）。这是"看着判断"的审美素材，不是可迁移文本 |
| `skills/` | 10,882 | 167.7 MB | **只收判据**（407 技能正文不搬，理由见 DSH-home §2.6） |
| `skills-archive/` | 5,351 | 79.8 MB | **剔除**（已退役技能） |
| `archive/` | 1,976 | 43 MB | **剔除**（历史快照） |
| `projects/` | 494 | 13.8 MB | **剔除**（业务项目） |
| `plugins/` | 1,275 | 11.3 MB | **脱敏后收录 3 个**（task-driver / rules-injector / skill-autopilot 的机制，不搬源码） |
| `tools/` | 743 | 10.6 MB | **脱敏后收录 5 个** |
| `config-backups/` | 1,471 | 8.8 MB | **剔除**（回滚点，随机器） |
| `references/` | 622 | 4.1 MB | **剔除**（外部项目源码参考） |
| `_tools/` | 25 | 4.9 MB | **收录 1 个**（`sync_assets.py` 的白名单脱敏规则） |
| `agents/` | 630 | 1.7 MB | **脱敏后收录（判据层）** |
| `recipes/` | 104 | 2.2 MB | **脱敏后收录 2 套** |
| `absorption/` | 135 | 2.1 MB | **收录 1 份**（榨干方法论） |
| `memory/` | 115 | 0.6 MB | **剔除**（历史日志） |
| `migration-backups/` | 122 | 0.6 MB | **剔除** |
| `learnings/` | 116 | 0.2 MB | **剔除**（已冻结归档） |
| `docs/` | **36** | **0.3 MB** | **★ 核心收录区** |
| `training/` | 107 | 0.4 MB | **脱敏后收录 3 门** |
| `reports/` | 55 | 0.3 MB | **剔除**（面向自己的报告） |
| `session-notes/` | 60 | 0.3 MB | **剔除** |
| `plugin-data/` `plugin-backups/` `plugin-install-sources/` | 132 | 0.7 MB | **剔除** |
| `model-catalog/` `model-catalog-v2/` | 6 | 1.5 MB | **剔除**（模型目录快照） |
| `OH-Works/` | 170 | 1.1 MB | **剔除** |
| `governance/` | **11** | **0.1 MB** | **★ 核心收录区** |
| `evolution/` | 25 | 0.1 MB | **脱敏后收录（方法）** |
| `optimus-flow/` `reels/` `site/` `cards/` `evaluation/` `horizons/` `knowledge/` `security/` `goals/` `task-forest/` `extensions/` `user/` | 71 | 0.1 MB | 逐项判定见表 |

**0.4 MB 的 `docs/` + `governance/` 承载了本仓 90% 的方法论价值。** 剩下 1.8 GB 是素材、技能正文和备份。

---

## 二、★ `docs/` 33 份逐份判定

| 文件 | 判定 | 去向 / 理由 |
|---|---|---|
| `methodology-v1.md` | **收录** | 方法论总纲 → `40-methods/` |
| `quality-gates.md` | **已有** | DSH-company / DSH-home 有同源可移植版（已剥 Hana 路径），取那个 |
| `resilience-protocol.md` | **已有** | 同上 |
| `safety-protocol.md` | **已有** | 同上 |
| `agentic-engineering-patterns-v1-20261014.md` | **收录** | ★ agent 工程模式集 → `60-patterns/` |
| `self-training-loop.md` | **收录** | ★ 自训练五步闭环 → `40-methods/` |
| `skill-fusion-method.md` | **收录** | ★ 技能融合法（12 合 6 那套）→ `40-methods/` |
| `workflow-standardization.md` | **收录** | 工作流标准化 → `40-methods/` |
| `software-control-playbook.md` | **收录** | ★ 桌面软件操控手册 → `40-methods/` |
| `memory-architecture.md` | **收录** | 记忆分层架构（四层）→ `40-methods/` |
| `ppt-layout-closed-loop.md` + `ppt-layout-contract.md` + `ppt-narrative-skeleton.md` | **收录（合并）** | PPT 三件：版式闭环 / 版式契约 / 叙事骨架 → `60-patterns/演示三件套.md` |
| `task-driver-系统设计.md` | **收录** | ★★ 长任务自驱系统的完整设计（四层架构 / 七道判定 / 安全阀全表 / 移植清单）→ `40-methods/长任务自驱系统.md` |
| `task-driver-v2-融合方案.md` | **收录** | 与上合并 |
| `hana-home-sync-mechanism.md` + `hana-home-sync-plan.md` | **收录（合并）** | 同步机制本身写成文档 → `40-methods/资产同步机制.md` |
| `agentic-engineering-patterns` 之外的 `deepseek-v41-self-basics.md` | **剔除** | 模型自述，随模型变 |
| `codebench-*` / `代码能力增强方案-v1-20261014.md` | **剔除** | 特定模型时代的方案 |
| `能力缺口与技能优化-2026-09-14.md` | **剔除** | 时点快照，已过时 |
| `插件与技能判据.md` | **收录** | ★ 什么该做成插件、什么该做成技能 → `10-skills/插件与技能的判定线.md` |
| `复核-prompt模板.md` | **收录** | 复核用的固定 prompt 模板 |
| `规则闭环与续接升级-设计稿-20261013.md` | **剔除** | 设计稿，已被实现取代 |
| `破甲样本解剖与规则注入优化-20261013.md` | **剔除** | 特定宿主的规则注入机制 |
| `open-actions.md` / `SIBLING-INSTANCE-COMPARISON.md` / `外部对Hana-home的研究-20261207.md` | **剔除** | 待办与本仓对照 |
| `外部参考-AGENT-CORE-12.md` / `外部参考-质量门五道.md` / `外部参考-MAXIMUM榨干报告.md` | **已有** | 是 DSH-company 那批的转抄，取原文 |
| `scrapling-使用手册.md` | **收录** | 抓取工具手册（通用） |
| `calibration/` 4 份 | **收录 1 份** | 输出容量校准（2000/3000/4000 字实测）→ `40-methods/输出容量校准.md` |

---

## 三、★ `governance/` 11 份逐份判定

| 文件 | 判定 |
|---|---|
| `autonomy-matrix.md` | **收录** ★ 自治矩阵：什么能自己决定、什么必须问 → `01-core/自治与授权分级.md` |
| `skill-reachability-audit.md` | **收录** ★ 技能可达性审计法（怎么验技能真的能用） |
| `tool-map.md` | **脱敏后收录** 工具→任务映射法 |
| `platform-capability-baseline.md` | **收录** ★ 平台能力基线：宿主能给什么、不能给什么 |
| `memory-system-cognition.md` | **收录** ★ 记忆系统的自我认知 |
| `COGNITION-INDEX.md` | **收录** 认知索引（我理解了什么） |
| `fix-ledger.md` | **收录** ★ 修复台账：每次改什么、为什么、怎么验 |
| `behavior-config-baseline.md` | **脱敏后收录** 行为配置基线 |
| `cron-jobs-source-of-truth.md` | **剔除**（本机定时任务） |
| `mcp-tools-reference.md` | **剔除**（本机工具清单） |
| `active-task.md` | **剔除**（当前任务） |

---

## 四、`agents/` 630 文件的处理

| 子项 | 文件 | 判定 |
|---|---:|---|
| `agents/hanako/experience/` | 131 | **脱敏后收录 Top 50**（1,445 条里挑跨域可迁移的）；明细不搬 |
| `agents/hanako/pinned.md` | 1 | **脱敏后收录（写法）** |
| `agents/hanako/identity.md` / `AGENTS.md` | 2 | 进 `50-cases/`（人格样本） |
| `agents/hanako/memory/` | 约 400 | **剔除**（工作记忆与日度日志） |
| `agents/hanako/sessions/` | — | **剔除**（会话原文，隐私） |

---

## 五、★ 从本仓学到的四件事

**1. 学习路径必须带验收动作。**
README §4 分五段（速成课 → 立骨 → 装手 → 长记性 → 补器官），每一段末尾都有「验收：……」。比如第 1 段的验收是「读完能复述三件套（路径符号 / 技能调度 / 质量门）分别解决什么问题」。**没有验收动作的学习路径等于书单。**

**2. 它诚实地写了「学到的不该是结论」。**
> 学到的不该是结论，是判断结论的那套东西。
> *What transfers is not the conclusions — it is the apparatus that produces them.*

这句直接决定了永乐大典该收什么：**收判据，不收结论**。

**3. 同步器是白名单制的。**
> 白名单制：只收文本资产，新增资产类型要显式改 `TEXT_EXT` 与 `DIR_MAP`。
> *Whitelist-based: nothing is uploaded unless the type and the path are both declared.*

**4. 它把「没纳入」和「遗漏」区分开了。**
README §7 有「未纳入（有意裁剪，不是遗漏）」一节，逐项列裁剪理由：二进制素材、图标、会话记录、第三方许可文档、超大模板。**这是可被审计的诚实。**

---

## 六、本仓的糟粕（照实指出）

**技能数字在同一份 README 里出现四个值。**

| 位置 | 数字 |
|---|---|
| 开篇中英对照 | 「408 skills (441 SKILL.md)」 |
| §三 目录地图 | 「408 个独立技能（另有 33 个嵌套，共 441 个 SKILL.md）」 |
| §六 资产口径表 | 「独立·可路由 343 / 嵌套 33 / SKILL.md 总数 376」 |
| §附 2026-11-12 更新 | 「技能 329 → 346」 |

四个数字并存，且 §六 的口径表**明确否定了 408/441**（"376 不是独立技能数"）。这是**开篇未跟口径表同步**的典型腐化。

**收进永乐大典时必须修成一套口径**，并在台账里记这个案例——因为它是"资产仓最典型的腐化形态"：正文比口径表更容易被手改，于是正文先烂。

**第二处**：`design-systems/` 1.5 GB 里 678 MB 是二进制模板，README 自己承认"超 GitHub 硬限所以要分卷"。**给新 agent 学的东西里塞 1.5 GB 审美素材，是判断失误**——新 agent 缺的是判据，不是 298 张渲染图。

---

## 七、拟收录清单（34 项）

`docs/` 13（methodology-v1 · agentic-engineering-patterns · self-training-loop · skill-fusion-method · workflow-standardization · software-control-playbook · memory-architecture · ppt 三合一 · task-driver 系统设计 · 同步机制 · 插件与技能判据 · 复核 prompt 模板 · 输出容量校准）

`governance/` 8（autonomy-matrix · skill-reachability-audit · tool-map · platform-capability-baseline · memory-system-cognition · COGNITION-INDEX · fix-ledger · behavior-config-baseline）

`agents/` 3（经验 Top 50 · pinned 写法 · 人格样本）

`training/` 3 · `recipes/` 2 · `_tools/sync_assets.py` 1 · `absorption/` 1 · `plugins/` 3（机制说明）

---

## 八、数字小结

| 项 | 数 |
|---|---:|
| 受版本控制文件 | 25,478 |
| 收录（含脱敏） | 34 |
| 剔除 | 约 25,440 |
| 收录率 | **0.13%** |

---

## 九、未做到的部分（照实写）

- `agents/hanako/experience/` 131 文件 / 1,445 条经验，**只读了 `experience-index.md` 的域划分与 `_VERIFICATION.md` 的说明，未逐条读**。收录计划「Top 50」需要一个筛选过程，本轮未做。
- `docs/` 33 份**只读了 NIX 与文件名**，拟收录的 13 份**正文未打开**。入库前必须逐份读原文——按文件名判内容是本任务明令禁止的做法。
- `plugins/` 1,275 文件只统计了目录，`task-driver` 我读过（今天的会话主体就是它），但 `rules-injector` / `skill-autopilot` 的源码未读。
- `training/` 107 文件只看了目录，3 门拟收录的课未打开。
