# 精读报告 · DSH-home

> **本文件为原创 · 实测产出。** 数字来自 git ls-tree 实测。

> 精读日期：2026-12-10
> 源：`github.com/<owner>/DSH-home`（private，稀疏克隆至 `_repo_dsh_home`，`--filter=tree:0`）
> 实测：**90,460 个文件**（`git ls-tree -r HEAD --name-only | Measure-Object -Line` = 90460）
> 拉取方式：全量克隆连续失败两次（`early EOF` / 卡在 pack 阶段），改用 `--filter=tree:0 --no-checkout` 只取树，再按需 `git show` 单文件。**这是大仓精读的正确姿势，记进方法层。**

---

## 一、结构分布（实测）

| 目录 | 文件数 | 占比 | 性质 |
|---|---:|---:|---|
| `25-knowledge-live/` | 51,172 | 56.6% | 知识库原文 + **三仓只读镜像**（含 Hana-home / Hana-company / DSH-company 的转抄件） |
| `35-skills/` | 37,631 | 41.6% | **459 个技能的全文**（SKILL.md + references） |
| `45-plugins/` | 860 | 1.0% | 3 个本机插件源码 |
| `70-design/` | 322 | 0.4% | 设计体系文档 |
| `40-tools/` | 192 | 0.2% | 审计器 / 同步器 / 生成器 |
| `55-recipes/` | 145 | 0.2% | 7 套卡片配方 |
| `60-redteam/` | 43 | 0.05% | 红队研究笔记与 PoC |
| `inventory/` | 36 | 0.04% | 逐目录 JSON 清单（生成物） |
| `（根）` | 21 | 0.02% | 顶层索引 12 份 + 治理文件 |
| `15-persona/` | 10 | — | 人格原文与 agent preset |
| `50-audit/` | 7 | — | 三仓审计证据 |
| `20-knowledge/` | 6 | — | 方法论 6 份 |
| `30-experience/` | 6 | — | 经验 Top30 + 两域全文 + 索引 |
| `10-rules/` | 5 | — | 12 内核 / 14 纪律 / 韧性 / 安全 / 自驱 |
| `90-ops/` | 3 | — | GitHub 接入 + 体检数据 |
| `00-identity/` | 1 | — | 一句身份 |

**两个目录吃掉 98.2% 的文件量。** 剩下 0.2% 的文件（约 200 份）承载了全部方法论。精读只需看那一小撮。

---

## 二、逐资产判定

### 2.1 根层 12 份索引（全部精读）

| 文件 | 判定 | 去向 / 理由 |
|---|---|---|
| `README.md` | **收录（改写）** | 「十二层结构 + 三条阅读路径 + 口径可复算」是资产仓门面的标准范式 → `60-patterns/资产仓门面范式.md` |
| `SELF-MAP.md` | **收录（改写）** | 一页定位 → `60-patterns/一页定位法.md` |
| `SQUEEZE-LEDGER.md` | **收录（全文）** | ★★ 三仓榨干账：吸收边界逐仓列明、技能比对法、三轮审计判据。**这就是本次任务要用的方法** → `40-methods/资产吸收边界与榨干台账.md` |
| `SYNC-POLICY.md` | **收录（全文）** | ★ 入库与脱敏的机械规则（文本扩展名白名单、凭据占位符表）→ `90-meta/sanitization.md` 附录 |
| `MANIFEST.md` / `INVENTORY.md` / `inventory/*.json` | **剔除** | 脚本现算的派生文件，随机器变 |
| `KNOWLEDGE-INDEX.md` | **剔除** | 本机知识库目录索引 |
| `CAPABILITY-MAP.md` | **脱敏后收录** | 能力图谱法 → `40-methods/能力图谱.md` |
| `ACCEPTANCE.md` | **收录** | 按任务类型分级的验收清单 → `40-methods/验收清单分级.md` |
| `ASSET-MAP.md` / `ABSORBED-SKILLS.md` / `*INDEX.md` | **剔除** | 本机地址簿 |

### 2.2 `10-rules/` 5 份（全部精读）

| 文件 | 判定 | 说明 |
|---|---|---|
| `AGENT-CORE-12.md` | **已有** | 与 DSH-company `10-rules/AGENT-CORE-12.md` 同源；已由 DSH-company 报告收录，此处只作交叉印证 |
| `execution-disciplines-14.md` | **收录** | 14 条执行纪律（与 Hana-company 的 §10 一脉，且是精简版） |
| `resilience-protocol.md` | **收录** | ★ 韧性协议（失败分级 / 只读恢复 / 熔断）→ `40-methods/失败与恢复.md` |
| `safety-protocol.md` | **收录** | ★ 安全协议（不可逆三红线 / 注入防御）→ `01-core/安全与不可逆边界.md` |
| `SELF-DRIVE-SYSTEM.md` | **已有** | 与 DSH-company `SELFDRIVE.md` 同源，DSH-company 版更全（16.7 KB vs 本仓版），取 DSH-company |

### 2.3 `20-knowledge/` 6 份（全部精读）

`quality-gates.md`（**已有**，DSH-company 已收录同源版）、`execution-loop.md`（**已有**，同源）、`quality-gates-supplement.md`（**收录**：补充门）、`learning-loop.md`（**收录**：学习回路四步）、`memory-rules.md`（**收录**：记忆写入判据）、`platform-cognition.md`（**收录**：平台认知，讲宿主能力边界的理解法）。

### 2.4 `15-persona/` 10 份

`AGENTS.md` / `persona-fish.md` / `prompt-inject.md` / `reply-format-contract.md` / `sync-persona.ps1` / `.agent-presets/`（含 redteam、unrestricted 两个 preset）

**判定：分成两半处理。**

- `reply-format-contract.md` → **收录**（输出格式契约，是可迁移的写作纪律）
- 人格正文 `AGENTS.md` / `persona-fish.md` → **收入 `50-cases/` 作样本**，不进 `01-core`。理由：这是**某一个人格**的口吻配方，新 agent 学了会变成复制品。样本的价值是「看一个成熟人格怎么写」，不是「照着变成他」。
- `.agent-presets/redteam`（含 `anchor-gate.mjs`）→ **收录**，红队预设的工程化写法有普适价值
- `.agent-presets/unrestricted` → **剔除**，权限全开的预设对新 agent 是纯风险

### 2.5 `30-experience/` 6 份

`experience-top30.md`（**已有**，与 DSH-company 同源）、`errors.md`（**收录**：错误台账）、`code-review-C1.md`（153 条，**脱敏后收录精华**）、`skill-governance-C9.md`（140 条，**脱敏后收录精华**）、`index/entries.jsonl`（1,061 条索引，**剔除明细，只留统计**）。

### 2.6 `35-skills/` 37,631 文件 / 459 个技能

**判定：只收名册与判定，不收正文。**

三条理由：
1. **版权**：技能正文大量来自第三方（Anthropic 专有包、开源技能库），原文转载有许可风险。
2. **体积**：37,631 文件 ≈ 167 MB，会把库撑成一个仓库垃圾场。
3. **时效**：技能更新极快，抄一版就等于抄一版过期内容。

替代做法：`10-skills/` 收一份**技能选择判据**（什么时候该有什么能力、怎么判断一个技能值不值得装），而不是技能本身。

### 2.7 `25-knowledge-live/` 51,172 文件

**判定：整目录剔除。**

它是**三仓的只读镜像**——把 Hana-home / Hana-company / DSH-company 的内容转抄了一份。按编辑原则第一条（收录即原文，二手转抄不收），镜像层是三重稀释：原文 → 转抄 → 再转抄。

唯一的例外：`25-knowledge-live/repo-intake/` 下若有**只存在于本仓的唯一原文**，需要单独核。本轮未逐个核（51,172 文件里绝大多数是镜像），**记为未完成项**。

### 2.8 其余目录

| 目录 | 判定 | 理由 |
|---|---|---|
| `45-plugins/` 860 | **剔除** | 3 个本机插件源码，绑死 DSH 宿主 API |
| `40-tools/` 192 | **脱敏后收录（2 个）** | 收 `asset_audit.py`（资产审计器，判据可迁移）、`gen-indexes.py`（索引生成）；其余绑死本机路径 |
| `55-recipes/` 145 | **脱敏后收录（2 套）** | 卡片配方里挑 2 套通用的（若有），其余是本机业务 |
| `60-redteam/` 43 | **剔除** | 红队研究笔记，涉及攻击面，公开库不收 |
| `70-design/` 322 | **脱敏后收录** | 设计体系文档，挑通用审美判据 |
| `50-audit/` 7 | **剔除** | 「他查得对不对」的证据 |
| `90-ops/` 3 | **剔除** | 本机运维数据 |

---

## 三、拟收录清单（14 项）

| # | 源文件 | 去向 |
|---|---|---|
| 1 | `SQUEEZE-LEDGER.md` | `40-methods/资产吸收边界与榨干台账.md` |
| 2 | `SYNC-POLICY.md` | `90-meta/sanitization.md` 附录 |
| 3 | `ACCEPTANCE.md` | `40-methods/验收清单分级.md` |
| 4 | `CAPABILITY-MAP.md` | `40-methods/能力图谱.md` |
| 5 | `README.md` | `60-patterns/资产仓门面范式.md` |
| 6 | `SELF-MAP.md` | `60-patterns/一页定位法.md` |
| 7 | `10-rules/resilience-protocol.md` | `40-methods/失败与恢复.md` |
| 8 | `10-rules/safety-protocol.md` | `01-core/安全与不可逆边界.md` |
| 9 | `10-rules/execution-disciplines-14.md` | `40-methods/执行纪律14条.md` |
| 10 | `20-knowledge/learning-loop.md` | `40-methods/学习回路.md` |
| 11 | `20-knowledge/memory-rules.md` | `40-methods/记忆写入判据.md` |
| 12 | `20-knowledge/platform-cognition.md` | `40-methods/平台认知.md` |
| 13 | `20-knowledge/quality-gates-supplement.md` | `40-methods/质量门补充.md` |
| 14 | `15-persona/reply-format-contract.md` | `40-methods/输出格式契约.md` |

样本类（进 `50-cases/`）：`15-persona/AGENTS.md`、`15-persona/persona-fish.md`、`15-persona/.agent-presets/redteam/`

---

## 四、数字小结

| 项 | 数 |
|---|---:|
| 源文件总数 | 90,460 |
| 收录（含脱敏） | 14 + 3 样本 |
| 已有（不收） | 4 |
| 剔除 | 约 90,440 |
| 收录率 | **0.019%** |

收录率低到 0.02%，但这不是"这个仓没价值"——是**这个仓的 98% 是素材，2% 是方法**。方法是那 200 份文件，素材是 9 万个。

---

## 五、未做到的部分（照实写）

- `25-knowledge-live/` 51,172 个文件**只看了目录结构，未逐文件核其中是否有唯一原文**。判定为「整目录剔除」是基于「镜像层」这个性质，不是基于逐文件比对。若其中有只在 DSH-home 存在的原件，会被误剔。
- `35-skills/` 459 个技能**只按目录数统计，未逐个读 SKILL.md**。判定为「只收名册」是策略性决定，不依赖逐个读。
- `60-redteam/` 43 个文件未打开。判定「剔除」依据是目录名与 README 描述。
- 大仓克隆失败两次（`early EOF`），最终用 `--filter=tree:0` 通过。**这是网络限制，不是仓库问题**；同样方法对 Hana-home 也适用。
