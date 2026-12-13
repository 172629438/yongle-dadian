# 触发回归集 · 全量

> 用途：每次开新会话（技能注入刷新后）用下列任务抽查路由命中率。
> 判定：模型是否**主动**读/调用对应技能（不必完美，但方向要对）。
> 维护：命中率连续 3 次同向偏差 → 改 `../SKILL.md` 的领域映射或触发词。
>
> **本文件含两层**：A) 向量召回基准（`skill_router.py` 实测，机器可复跑）；B) 端到端回归（人工抽查路由）。

---

## A. 向量召回基准（2026-09-27 实测 · 可复跑）

复跑命令：`python %HANAKO%\skill_router.py "<查询>" 5`

| 查询 | Top1（距离） | 判定 |
|---|---|---|
| 帮我查一下隆基精控的储能柜参数 | `longi-cni-storage` (0.241) | ✅ 极准 |
| 这份技术规范书有没有参数偏差 | `tech-spec-review` (0.326) | ✅ |
| 帮我评估这个工商业储能项目 | `energy-procurement` (0.354) | ✅（assessment 紧随 0.382） |
| 这段 Python 代码帮我审查 | `beagle-python-code-review` (0.368) | ✅ |
| 写一下今天的工作日报 | `work-log` (0.376) | ✅ |
| 帮我逆向分析这个安卓 APK | `android-native-dev` (0.392) | ⚠️ 应优先 `unified-reverse`(0.411) |
| 物理实验室加一个新关卡 | `edu-game-design` (0.432) | ✅ |
| 记忆系统怎么优化 | `agent-memory` (0.445) | ✅ |
| 鸿蒙应用里怎么做状态管理 | `harmony-dev` (0.473) | ✅ |
| 设计一个极简科技感落地页 | `guizang-ppt-skill` (0.424) | ⚠️ 应 `aethel-redesign`/`huashu-design` |
| 做一份储能产品汇报 PPT | `ess-report` (0.428) | ⚠️ PPT 技能未入前 5 |
| 把这个 PDF 转成 Word | `ppt-master` (0.463) | ⚠️ 应 `minimax-docx`/`office-documents` |

**已知偏差**：向量召回**领域强、任务类型弱**。凡"领域词 + 任务类型词"混合的查询（储能+PPT、图标+落地页），任务类型以**领域映射表**为准。

---

## B. 端到端路由回归（人工抽查）

### B1. 抽象与发散簇

| # | 任务提示 | 期望命中 | 反例 |
|---|---|---|---|
| 1 | 帮我抽象地想：工商业储能的峰谷套利排程，能不能迁移到别的领域？ | `abstract-thinking` → `creative-thinking-for-research`/`analogical-reasoning` | — |
| 2 | 我卡住了，想出来的点子都一个味儿，给点新路子 | `lateral` → `random-stimulus` | 不该给现成方案 |
| 3 | 分析一下这个系统真正的瓶颈在哪 | `thinking-model-router` → `thinking-theory-of-constraints` | 不该罗列一堆 |
| 4 | 换个角度审视这个方案，我可能漏了什么 | `thinking-partner`/`lateral(inversion)`/`grill-me` | — |
| 5 | 帮我把这个决定想深一层，考虑二阶后果 | `thinking-model-router` → `thinking-second-order` | — |
| 6 | 写一个 Python 函数解析这个 CSV | **不触发**本簇 | 任何抽象/发散技能 |
| 7 | 部署到测试环境 | **不触发**本簇 | — |

### B2. 储能主职簇

| # | 任务提示 | 期望命中 |
|---|---|---|
| 8 | 帮我完整评估这个储能项目（测算+图表+报告） | `energy-project-assessment`（链路1） |
| 9 | 这个项目峰谷套利能赚多少 | `energy-procurement` / `ess-calculator` |
| 10 | 隆基精控 L261 的消防配置 | `longi-cni-storage` |
| 11 | 这份招标技术协议有没有偏差 | `tech-spec-review` |
| 12 | 生成今天的储能日报 | `ess-report` |

### B3. 视觉/PPT/文档簇

| # | 任务提示 | 期望命中 |
|---|---|---|
| 13 | 做一份中文客户汇报 PPT | `ppt-agent-akxan`（链路5） |
| 14 | 把这份 PDF 报告做成 PPT | `ppt-master` |
| 15 | 这份 PPT 逐页帮我评审打分 | `ds-vision`（链路21） |
| 16 | 把这份 Word 重新排版 | `minimax-docx` |
| 17 | 设计一个极简科技感的落地页 | `aethel-redesign` / `frontend-suite` |

### B4. 代码/逆向簇

| # | 任务提示 | 期望命中 |
|---|---|---|
| 18 | 这段 Python 帮我查 bug | `beagle-python-code-review` |
| 19 | 重构这个模块，安全第一 | `refactor-safely` |
| 20 | 逆向这个 APK | `unified-reverse`（链路20） |
| 21 | 鸿蒙应用做状态管理 | `harmony-dev` |

---

## 当前状态

- 2026-09-27：接入 `skill_router.py` 向量召回到主流程（③.5）；补 A 层基准（12 条实测）。
- 备份：`%HANAKO%\_skill-staging\{dmi-backup, dup-backup}\`（thinking 摘牌备份）。
- B 层端到端回归**仍需在真机新会话抽查**，逐条记录命中情况。
