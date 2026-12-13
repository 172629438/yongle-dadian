# 流程引擎编排（全流程自动）

> 从 SKILL.md 移出，内容完整保留。

# 十一、流程引擎编排（全流程自动）

> 链路是“串哪些技能”的**索引**；流程引擎（flow-engine）是“按工序走、不跳步”的**执行保障**。二者叠加 = “写 PPT 自动走全流程”。

### 已建流程

| flow_id | 名称 | 工序 |
|---|---|---|
| `ppt-full` | PPT 全流程 | 创作立场 → 需求确认 → 资料搜集 → 大纲策划 → 风格决策 → 逐页生成 → 配图 → 视觉评审 → 交付 |
| `ess-full` | 储能全流程评估 | 项目信息 → 电价分析+负荷画像 → 容量测算 → 可视化 → 经济性/财务 → 方案报告 → 自检 → 交付 |
| `harmony-full` | 鸿蒙原生应用开发全流程 | 需求确认 → 查官方文档 → 建项目与构建配置 → 架构分层 → 编码 → 布局校验 → 测试 → 构建与模拟器验证 → 自检 → 交付 |

### 用法（PPT 任务为例）

1. 路由命中链路 5 且属**正式交付** → `flow_start`（flow_id=`ppt-full`，order_id 用 `ppt-YYYYMMDD-001`，project_path 用输出目录）建单。
2. 每道工序开工前 `flow_check` 确认门禁（code 0 放行）；完成后 `flow_sign` 逐条验收签名。
3. 自动保障：建单后 flow-engine 每轮注入当前工序，未建单/前置未签时**拦截派发**。
4. 全签完 `flow_complete`，交付后 `flow_archive`。
5. **鸿蒙开发**：链路 24 且属正式项目 → `flow_start`（flow_id=`harmony-full`，order_id 用 `harmony-YYYYMMDD-001`，project_path 用工程目录）建单，10 道工序不跳步。

### 扩展

其余高频链路可同法流程化——储能全流程、文档全流程、UI 设计，用 `flow_new` 按九项问卷建。轻任务（单文件/探索）**不必走流程**，避免仪式感。

---

> **以下章节于 2026-10-19 自另一台 Hana 的同名技能并入**（来源：`hana-asset-pack-20261019/01-skills/skill-orchestrator/SKILL.md`），原文未改；用于补齐本机版本缺失的判据与边界。

### 七点五、自有产出层查表（2026-10-19 新增）

**任务定后、动手前，除查工具路径，还要查「我以前做过同类东西吗」**——不查就会重写已存在的工具、重做已做过的报告。

| 要查什么 | 唯一入口 |
|---|---|
| 自有产出层全貌（15 层：报告/归档/备份/项目/设计/运行时/临时区） | `%HANAKO%\HANAKO-OUTPUT-MAP.md` |
| 这个题目做过报告吗 | `%HANAKO%\reports\INDEX.md`（按批次+主题） |
| 这个工具造过吗 | `%HANAKO%\tools\TOOLS-INDEX.md`（根层工具 + 子目录，已归档的不列） |
| 有没有现成素材/设计源 | `HANAKO-OUTPUT-MAP.md` §二→`design-systems\` / `workspaces\` |
| 上次改这块前的备份在哪 | `%HANAKO%\config-backups\INDEX-backups.md` |
| 同类任务踩过什么坑 | `agents\hanako\experience.md`（域索引）→ `experience\<中文主题>.md` |

**判据**：说「这个我以前做过」时，必须能在上述索引里指到条目；指不到 = 视为未做过，重新做。
| 网页（反爬/批量/JS渲染） | `scrapling-official`（CLI：`get`→`fetch`→`stealthy-fetch`，必带 `--ai-targeted`） | 本机用 `--real-chrome`，不下载内核 |

目标：把“该用哪个”变成查表，出错在判断而非执行。

**本地脚本工具**（`%HANAKO%\tools\`，19 个目录）——不属工具调用路径，是业务脚本，分五组：
储能测算（`ca_ess` / `canada_ess_model` / `sd-storage-revenue` / `handy_es` / `spot-price` / `energy-demo`）｜
文档转换（`md2docx_cs` / `pdf-to-dxf` / `office-kit`）｜
素材模板（`assets` 隆基素材库 / `templates`）｜
采集（`video-intake` / `wwdc-transcripts`）｜
运维（`migrate` / `vendor` 依赖勿删 / `bin` / `design-selfcheck`）。
**完整映射见 `%HANAKO%\ASSET-INDEX.md` §一**——其中 13 个工具没有任何技能引用，只有这张表认得它们；接类任务（储能测算、文档转换）动手前先查一下有没有现成脚本，别重写。

**经验域查询（动手前 10 秒）**：定链后到 `experience-index.md` 找对应经验域，读该域前 3–5 条。例：储能任务→`储能与市场测算.md`；PPT/文档→`文档与演示文稿.md`；工具报错→`工具与运行时.md`；代码审查→`代码审查.md`。**经验库只有被读取才叫资产**，不读就是一堆 md。

---

