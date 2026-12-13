---
name: skill-orchestrator
description: "全局路由引擎 v16.19（DeepSeek V4.1）。非闲聊任务的第一步：资产前置检索→意图提取→领域匹配→语义召回兜底→链路激活→NOT-for 终审→收尾核销。含 25 条链路索引、领域映射、误路由防护、学习回路。触发：任何非闲聊任务。不用于：单点小任务（改一行字/查一个数）；闲聊。"
default-enabled: false
---

# Skill Orchestrator v16 — 路由引擎

> **v16.19（2026-12-10）**：三仓吸收的 **65 个技能全部登记路由**（此前只靠向量召回命中，链路与领域表均未写）——①安全三簸（DSH-home）：CTF 12 个 `ctf-*`、技术手册 28 册 `hs-*`、逆向实操 8 个 `rev-*`，链路 23 扩为四段（授权渗透 / CTF / 逆向实操 / 报告）+ 领域段三条防护位；②制造与前端（Hana-company）：`fea`（有限元）/ `pcb`（电路板）/ `robot-simulation`（URDF/SRDF/MJCF 整合）入链路 25，`design-taste-frontend` 入链路 7，`superpowers` 入链路 3，`neon-method` 入任务与记忆段。
> **v16.18（2026-11-12）**：登记 `modern-web-guidance`（GoogleChrome 官方现代 Web 平台技能，209 篇 guide + Baseline 兼容与降级判据）——设计与前端域、链路 7 第二位；`frontend-suite` 同步增「现代 Web 平台写法」路由行与「平台知识先行」选择规则；`chrome-extensions` 同仓附带（Chrome 扩展开发全套参考）待启用后补登记。来源：googlechrome/modern-web-guidance。

> **v16.17（2026-10-19）**：路由流程新增两个硬步——**①.5 资产前置检索**（开工前必跑 `asset-find.py`，命中技能/工具/知识三类，无果先 `--rebuild` 再查，仍无才判能力缺口）与 **⑨ 收尾核销**（回复里交命中清单，逐项交代用没用上）。原「⑧ 资产检索」降为开工前经验库复检。配套规则：`rule:"资产调度走索引"`；总入口 `ASSET-MAP.md`。

> **v16.14（2026-10-14）**：新增《链间交接总表》`references/chain-handoffs.md`——跨链协奏（主链判定/协奏模式）与多任务拆解纪律，从 7 条域链边界节收拢归并。
> **v16.15（2026-10-15）**：登记 CAD 与制造套件（text-to-cad 12 技能），新增链路 25「CAD 建模与制造」。
> **v16.16（2026-10-16）**：登记 `apple-design-system`（苹果设计体系：八原则/判据/字体动效参数/Liquid Glass Web 规则）——设计与前端域；`aesthetic-core` 同步 v1.2.0（苹果线接入 + 指令写法新证据）；`code-engineering` 增补长任务协议与验证形态（能力蒸馏批次）。
> **v16.11（2026-09-27）**：新增领域段「Agent 系统工程」——引入 17 个「上下文工程 / agent 系统」方法论技能，**全 17 启用**（evaluation / advanced-evaluation / self-improvement-loops / harness-engineering / memory-systems / multi-agent-patterns / context-fundamentals / context-degradation / context-compression / context-optimization / tool-design / filesystem-context / long-horizon-prompting / project-development / hosted-agents / latent-briefing / bdi-mental-states）。
> **v16.10（2026-09-27）**：路由准确率升级——把已就绪但未接入的 **`skill_router.py` 向量语义召回归接入主流程**（路由流程新增 ③.5 步）；废弃 3 个月空转的 `routing-cache.json`。
> **v16.11（2026-10-14）**：登记 voice-transfer / fresh-reader（写作与沟通域，安装确认后生效）；能力对标缺口 A-G 批次落地。
> **v16.10（2026-10-14）**：视觉前置增补执行内核 `aesthetic-core`（判断层+执行层叠加）；设计与前端领域登记 aesthetic-core；配套档案 design-systems\opus55\机制档案\。
> **v16.9（2026-09-27）**：路由体检修复——清理 11 处悬空引用（改指已启用技能 / 标按需 read）；登记 `multi-engine-search`；description 版本号同步；新增收尾悬空校验钩子。
> **v16.8（2026-09-24）**：补登记 7 个技能——`mcp-builder`/`mermaid-diagrams`/`canvas-design`/`algorithmic-art`（设计与前端）、`huaban-image-crawler`（网页抓取）、`rmtpt-publish`（文档/融媒体）、`data-analysis`（研究与分析）。这批此前因 SKILL.md frontmatter 为非法 YAML 而未被宿主注册（磁盘存在却不进系统提示），已修复 frontmatter 并完成注册启用。
> **v16.7（2026-09-20）**：撤销 v16.6 对 `megasearch`/`metacognition` 的登记——二者据退役映射表（references 下的 retired-map）属**已退役**（替代分别为 deep-research-pro / agent-memory），已回滚出 skills/ 与 enabled。保留 4 个真新技能：`creative-voice` / `deck-apprentice` / `deepseek-adapter` / `vision-assist`。
> **v16.6（2026-09-20）**：登记新技能——`creative-voice`（创作立场，链路7入口）/ `deck-apprentice`（PPT 拆解学习，链路5）/ `deepseek-adapter`（视觉判断转量化）/ `vision-assist`（脚本化视觉调用）。
> **v16.5（2026-09-17）**：新增领域段「老页游站 / Flash 资源抓取」→ `legacy-game-site-scraping`（oldswf / 17yy / 7k7k 三站下发链路实测打通，含统一抓取器与对照表）；链路 10 增对应分支。
> **v16.4（2026-09-14）**：链路 23「安全测试与渗透」→ `kali-pentest`（漏洞库 `offensive-*` 按需 read）；领域段加「安全测试与渗透」；平台开发补 C#/.NET→`csharp-developer`。
> **v16.3（2026-09-14）**：链路 10 增「批量/反爬抓取」分支 → `scrapling-official`；新增「网页抓取与反爬」领域段、工具路径查表分双行、NOT-for 边界。
> **v16.2（2026-09-12）**：新增「抽象与发散思维」领域段 + 链路 22；补新簇中文触发与 NOT-for 边界。
> **v16.12（2026-10-12）**：并入源端迁移包 77 个新技能（安全审查/PPT 套件/前端设计/研究增强/品牌三件套等），补登记至领域映射 §三末尾。
> **v16.13（2026-10-13）**：整合修复——补齐 14 个 default-enabled 漏启用技能（移动开发/音频/代码/工程/写作等），补登记 §三；4 条域链入口确认启用。
> **本文件是技能路由与链路的唯一权威源**，AGENT-CONFIG 只保留指针。

---

## 一、路由流程

```
① 分诊   闲聊/问候 → 不路由，自然回复
         简单问答 → 直接用自身能力，0-1 个技能
         动作/分析/创作 → 继续

①.5 资产前置检索（强制，不可跳过；2026-10-19 立为硬步）
         先判能力形态（内置 / 技能 / 插件·MCP / 才新建）→ `%HANAKO%\tool-routing.md` §0 四类决策树
         跑 `python %HANAKO%\tools\asset-find.py <任务关键词>`（640 条统一索引）
         多域任务 → 逐域各跑一次，不因主域命中就跳过次域
         命中分三类：**技能**（能力）/ **脚本与工具目录**（可执行的活）/ **知识与成果**（资料与既有产出）
         检索无果 → 先 `--rebuild` 重建再查；仍无 → 判定「能力缺口」，显式说明缺什么并给出补法（自研 / find-skills / 装扩展）
         索引与磁盘不符 → 当场重建并修 INDEX，不拿旧索引进下一步

①.6 经验召回（强制；2026-10-22 立为硬步）
         **召回 ≠ 路由**：①.5 查「用什么技能/工具」，本步查「这类事我踩过什么坑」——两件事，不能合成一句“查过了”
         跑 `python %HANAKO%\tools\recall.py "<任务描述>"`（关键词+域过滤，非语义；局限见脚本头部）
         命中 → **必须 read 返回的行号**（snippet 只是线索，不是结论）；只看 snippet 不 read = 没召回
         返回多条时先读命中词最多的那几条，核对前提是否仍成立再应用
         未命中 → 明说「无相关经验」，当新场景处理（不硬凑、不装懂）
         结果必须**出现在当轮回复**（哪怕一行「召回：N 条相关经验…」）；静默跑等于没跑
         召回是辅助判断，不是代替判断——旧经验的前提可能已失效
         命中多条时必 read 后分辨：对象词（发电/Excel/路径）命中讲业务本身，问题词（乱序/丢精度/失效）命中的才是要找的坑——目标可能排第 2、第 3，别只看分数
         索引体检：`recall.py --check`（文件数 vs 索引条目，不一致就重建）
② 意图提取  动作类型 × 领域 × 复杂度 × 输出物 × 约束
②.5 分派判定（2026-10-22 增）  选完技能、动手前先判“要不要分身”：
         规模度量 O/D/C/P/U/N/B → 过阈值才分派；算不出规模就自做（细则见 `references/dispatch-gate.md`）
         层次：自做 → subagent/workflow（这一次）→ agent-fission（长期角色）→ flow-engine（正式工单），能用左边就不用右边
         分派时：model 只允许 `deepseek-*`（单模型红线）；结果契约五段写进任务书（subagent 无 schema 字段）
③ 领域匹配  查下方映射表 → 候选 1~3 个（**优先 1 个**）
         用 ①.5 的技能命中做校正：映射表漏了但索引命中的 → 补进候选
         用户说“用 X” → 直接用 X，不再匹配 Y
③.5 语义召回兜底（未命中 / 多候选 / 低置信时）
         跑 `python %HANAKO%\skill_router.py "<任务简述>" 10` → GTE 向量召回 Top-10
         与领域映射交叉验证：向量高分 ∩ 映射候选 = 强化；映射漏掉的语义相近技能 = 补入考虑
         距离参考：<0.35 强相关 / 0.35-0.5 相关 / >0.5 弱
         ⚠️ **向量召回的已知偏差（2026-09-27 实测）**：对**领域**识别强（隆基参数 0.241、技术规范 0.326），
         对**任务类型**识别弱（“储能产品汇报 PPT” Top1 会召回 ess-report 而非 PPT 技能）。
         故：**领域以向量召回为准，任务类型以领域映射为准**，二者交叉才是最终候选。
         （模型加载首次 10-20 秒；仅在需要时调，不每轮跑）
         （注：models\iic 已于 2026-10-19 清理，重跑前需先重下 embedding 模型；此时以 ①.5 的索引检索为准）
④ 链路检查  候选是不是某条链路的入口 → 是则激活整条链路并向用户声明
⑤ NOT-for 终审  过边界表，命中则换技能
⑥ 读 SKILL.md  **动手前必须读**（铁律零，见 AGENT-CONFIG §2）
⑦ 研究补充检查（2026-10-13 自 `intent-router` Phase 4.5 并入）  任务涉标准/法规/政策、价格/市场数据、技术对比/竞品、最新动态、陌生领域 → 执行前先 web_search + web_fetch 补知识；纯代码执行/闲聊/已走 research-suite 的不补
⑧ 资产复检  开工前再查一次经验库 `recall_experience`（相似任务踩过的坑）+ 下方「资产指针表」对应档案卷

⑨ 收尾核销（2026-10-19 增）  回复里交「命中清单」：①.5 查到的技能 / 工具 / 知识，各用了哪几条、剩下的为什么不用
         — 空口“我查了”不算；没用上的资产也要说明一句（避免“查了但没看”）
         本轮有分派 → 同时交「分派账」：片数 / 各片 model / 成败 / 失败归因（规模估错·上下文不足·任务模糊），格式见 `references/dispatch-gate.md` §6
```

**三条禁止**：不加载 3 个以上技能；不因关键词命中就路由（"测试"可能是 bug 验证）；不在上轮上下文未结束时切换技能。

**跨链与多任务**：任务跨 2+ 链（如"储能方案→胶片"）或一句含多个独立任务时 → 先读 `references/chain-handoffs.md`（主链判定/协奏模式/拆解纪律）。

---

## 二、25 条技能链路（索引）

> **视觉前置（2026-09-27 解绑；2026-10-14 增补执行内核）**：链路 5（PPT）、链路 7（UI）、链路 14（出图）及任何“视觉产出”任务，
> **开工前先读** `deck-apprentice/design_lib/审美机制-视觉判断的操作系统.md`——它是**跨风格通用的判断层**
> （五原理 + 六步链 + 廉价感十信号），**不属于隆基**，做非隆基设计同样适用。
> **配套执行内核**：`aesthetic-core` 技能（视觉决策树/立方向/两遍工作法/反 AI 味五域清单/关键数字速查）——
> 判断层管“凭什么说它好”，执行内核管“怎么做到 + 交付前终检”，两者叠加使用；深挖档案 `design-systems\opus55\机制档案\`。
> 配套：反面样本库 `design-systems/anti-patterns/README.md`。
>
> **技能全量索引（2026-09-27）**：系统提示里**只放核心常备技能**；未在提示中的技能，查 `%HANAKO%\skills-full-index.md`（全量名 + 一句话），再按需 read 其 SKILL.md。
> **路由没命中时，先去索引里找——别以为技能不存在。**

> 本索引只管“串哪几个”，各技能约束见其 SKILL.md；退役/替代映射 → `references/retired-map.md`

**资产指针表（2026-10-14 增 · 开工前按行查）**：

| 链路 | 必查资产（档案：`design-systems\opus55\` · 经验：`recall_experience` 按域调） |
|---|---|
| 1 储能 | 档案 增量-14（数据源一等公民）｜经验域：储能与市场测算、数据源 |
| 2/3 代码 | 档案 增量-15（workflow 质量模式库）｜经验域：代码审查、重构安全、防误报 |
| 4 学术写作 | 档案 增量-16（AI 腔基线·开屏测试）｜经验域：输出质量与验证 |
| 5 PPT | 档案 增量-20/22（deck 工艺·Office 双件）｜反 AI 味清单（机制档案 07）｜经验域：文档与演示文稿、设计任务 |
| 6 文档 | 档案 增量-22（红线工作流·样式保真）｜经验域：交付规范、文件与编码 |
| 7 UI 设计 | 档案 增量-17（Imagine 坐标数学·流式）｜经验域：前端调试、动效设计、视觉设计 |
| 8 研究 | 档案 增量-17（研究澄清三律·版权细则）｜经验域：研究方法、事实核查 |
| 9 Bug | 经验域：防误报、代码审查、工具与运行时 |
| 10 抓取 | 经验域：网页抓取、爬虫与逆向、浏览器探针 |
| 11 任务管理 | 档案 增量-21（协作协议：收据系统）｜经验域：工作方法 |
| 12 记忆学习 | 档案 增量-19（[stated] 测试·写入时机）· 增量-16（文风学习）｜经验域：知识管理 |
| 13 质量门 | 档案 增量-26（watcher 四判据）｜经验域：输出质量与验证、核验方法 |
| 14 出图 | 档案 增量-17（Imagine 三模式）｜经验域：动效设计、视觉设计 |
| 15 提示词 | 《提示词工程参照系》· 增量-13（人格工程）｜经验域：技能工程 |
| 21 视觉理解 | 经验域：视觉审查、视觉验证、视觉能力 |
| 22 抽象发散 | 经验域：工作方法、研究方法 |
| 24 鸿蒙 | 经验域：鸿蒙开发、arkts-严格模式 |
| 全局常备 | 《提示词工程参照系》· 机制档案 07（反 AI 味）· 跨链任务查 `references/chain-handoffs.md` |

1. **储能全流程**：ess-solution-suite（唯一入口：基数核实/政策核验/容量测算/产品匹配/经济性/图表/规范审核/文档/胶片/双质量门；测算走 ess-calculator，财务走 financial-statement-analyzer，地理走 datav-dashboard）；**正式交付 → `flow_start` 建 `ess-full` 单**
2. **代码修改与审查**：ponytail → test-driven-development → beagle-python-code-review → code-review-and-quality →（涉模块边界）codebase-navigator
3. **代码理解与架构**：codebase-navigator（含速读/架构/接手三模式，已并入原 repo-analysis）→ graphify →（架构深化）improve-codebase-architecture →（新项目/领域术语）codebase-design / domain-modeling；（**从零造功能的完整流程**）superpowers（规格→计划→TDD→评审→验证）
4. **学术写作**：literature-review-v2 → academic-deep-research → academic-writing → **paper-quality-loop（验收硬门：机器体检 + 引文核验 + 独立审稿）** → academic-writing-refiner → humanizer-academic →（需）translation →（答辩）defense-preparation
5. **PPT 全流程**：creative-voice（创作立场）→（中英直接生产）pptx-pro →（文档转）ppt-master →（设计风/网页 deck）guizang-ppt-skill → pptx-native-pipeline（数轴/模板）→ aethel-redesign → ai-image-prompts-skill；**参考/学习一份 deck → deck-apprentice（链路5配套）**；**正式交付 → `flow_start` 建 `ppt-full` 单，按 9 道工序走**（停用：原 `ppt-agent-sunbigfly`，2026-10-22 起观察期）
6. **文档全流程**：office-suite / office-documents → docling-parser（深度解析）→ office-format-analyzer（格式逆向）→ minimax-docx / minimax-xlsx / minimax-pdf
7. **UI 设计与动画**：**creative-voice（创作立场，入口）** → **modern-web-guidance（写 HTML/CSS/客户端 JS 前先查平台写法与 Baseline 降级）** → **design-taste-frontend（高级感审美判断与执行纪律）** → huashu-design → aethel-redesign → gsap-core → gsap-advanced → shader-dev →（**3D / WebGL 场景交付与验收**）web3d-delivery →（大屏）datav-dashboard
8. **深度研究**：deep-research-pro →（学术级）academic-deep-research → brainstorming（发散）/ grill-me（压测）
9. **Bug 诊断**：log-analyzer → diagnosing-bugs →（性能问题）perf-optimizer
10. **浏览器与网页**：内置 browser 工具（交互/填表/截图/页面机制调试）→ 页面视觉判断走 ds-vision →（**批量 / 反爬抓取**）scrapling-official →（**老页游站 / Flash 资源站**）legacy-game-site-scraping →（**搜索跑偏 / 多引擎**）multi-engine-search
11. **任务管理**：task-clarifier → task-forest →（仅当有 issue tracker）triage（**未启用**·按需 read）→（代码项目）cicd-pipeline
12. **记忆与学习**：agent-memory → session-resume → `%HANAKO%\agents\hanako\experience\` →（能力缺口自造，五步闭环）self-training
13. **质量保障门（交付前）**：rigor-guard → 交付前清单（AGENT-CONFIG §6.2）→（涉外部操作）agent-safety
14. **出图与可视化**：python-dataviz →（地理大屏）datav-dashboard →（AI 生图/视频）ai-image-prompts-skill / seedance
15. **提示词工程**：prompt-optimizer →（自造技能）hanako-skill-forge / skill-improver
16. **部署与发版**：github-repo-workflow（含提交/分支/changelog 规范）→ cicd-pipeline → python-dev → code-review-and-quality
17. **专家视角注入**：hanako-skill-forge（按需 nuwa）→ agent-evolver
18. **技能管理**：find-skills → skill-improver → agent-evolver → skill-orchestrator（本引擎）
19. **WinUI / .NET 桌面**：winui-app →（Python 侧）beagle-python-code-review / code-engineering
20. **逆向工程**：unified-reverse（唯一入口，先过路由矩阵）→（源码图审计）trailmark
21. **视觉理解与 QA**：ds-vision（唯一入口：看图/图表分析/UI 评审/多图对比）→（脚本化/批量）vision-assist →（批量 PPT/PDF）`ppt_vision_qa.py` →（密集小字 OCR）`ocr_layer.py` →（视频）`video_vision.py` →（像素级）vision-toolkit 工具链
22. **抽象与发散**：abstract-thinking（协议入口）→（选引擎）creative-thinking-for-research / analogy →（选技术）lateral →（收敛/压测）brainstorming / grill-me
23. **安全测试与渗透**：kali-pentest（授权执行入口，需 Kali 环境）→（按需 read 漏洞库）`skills\offensive-*`（sqli/xss/ssrf/jwt/idor/rce/… 58 册）+ `skills\hs-*`（28 册技术手册：AD 攻防 / 内存取证 / 内网横向 / 免杀 / 隧道 / 反调试 / 符号执行…）→（**CTF 竞赛**）ctf-solve-challenge（解题入口）→ 按题型分派 ctf-web / ctf-crypto / ctf-pwn / ctf-reverse / ctf-forensics / ctf-misc / ctf-osint / ctf-malware / ctf-ai-ml → ctf-writeup（产出）→（**逆向实操**）rev-frida / rev-idapython / rev-unicorn-debug / rev-dex-dumper / rev-u3d-dump / rev-struct / rev-symbol → offensive-reporting（报告）→（源码图谱）trailmark
24. **鸿蒙原生应用开发（HarmonyOS NEXT）**：harmony-next（**文档查询入口**：先 grep 其文档索引 `INDEX` 定位 → read 命中 md；原 harmonyos-docs 的官方文档离线库职责已并入此处，快照见其 references/）→ harmonyos-development（**写码前必读**：ArkTS 严格模式 / 状态管理 V2 / API 24+ 规范与陷阱）→ harmonyos-next-dev（**建项目 / 构建排错**：模板 + common-build-errors）→ harmonyos-practices（**专题实操**：分层架构 MVVM / 布局排错 / 单元与集成测试）→ harmonyos-next-dev/references/harmony-dev-manual.md（**项目手册·实战**：StockMind 专用 + 构建踩坑 9 条）→（模拟器 / 自动化）harmony-next
25. **CAD 建模与制造（text-to-cad 套件）**：cad（3D 建模/STEP 主入口）→ 2D 走 dxf ／ 工程图 PDF 走 engineering-drawing ／ 标准件走 step-parts → **结构强度校核 fea** ／ **电路板与原理图 pcb** → 制造审查 dfm ／ 打印性 dfam-check → 切片与打印发送 print3d → 渲染出图与动画 render；（切割）SendCutSend 预检按需 read；（机器人描述）**robot-simulation（URDF/SRDF/MJCF 整合入口）** ／ urdf ／ srdf ／ sdf

### 链路降级
| 信号 | 降级 |
|---|---|
| 23:00–05:00 + 单文件 + 无"正式" | 只跑链路入口技能 |
| "看看""扫一眼" | 链路 3 只走 codebase-navigator 速读 |
| 报错日志 + 无"审查/优化" | 链路 9 快速模式 |
| "随便做做""内部用" | 只跑骨架，不做设计打磨 |
| 仅附件无说明 | 按文件类型选极简链路 |
| 用户说"不对/不是这样" | 停当前链路，先澄清再重路由 |

---

## 三、领域路由映射（**只含可加载技能**）

> 不在本表 = 未注入系统提示；启用走 `extensions.skill.<name>.enabled`（设置页 / 扩展管理），不再手改 config。

**储能与电力（核心业务）**：全流程评估→ess-solution-suite｜价格/电价数据→energy-procurement｜MILP容量→ess-calculator｜产品参数→longi-cni-storage｜技术规范偏差→tech-spec-review｜方案报告→ess-report｜财务→financial-statement-analyzer｜隆基视觉体系/储能胶片→longi-visual-system｜**光伏降粒度/净负荷合成/需量对比/倒送分析→netload-prep**

**研究与分析**：多源市场/技术研究→deep-research-pro｜**研究总链（问题→子问题→证据→报告→质量门）→research-suite**｜**输出前知识把握度评估/该不该搜→auto-research-preloader｜新闻早报晚报日报简报→news-briefing**｜**战略/市场进入/竞品格局/定价/GTM→mckinsey-research**｜spec-workflow 后台研究（结果写 repo，按需）→`deep-research`（已归档·并入 deep-research-pro）｜学术级→academic-deep-research｜文献检索→literature-review-v2｜研究全流程→thesis-research-workflow｜实验调参→autoresearch｜结论压测→grill-me｜创意发散→brainstorming｜数模/数值/随机过程/优化/仿真→math-modeling｜数据清洗/统计检验/探索性分析(pandas/numpy/scipy)→data-analysis｜行业研究方法论（产业链拆分/供需框架/政策跟踪/来源纪律）→industry-research-method（按需）｜公司研究方法论（业务/财务/风险框架/行号标注）→company-research-method（按需）｜**SEO/站点技术审计→seo-audit**｜**近 30 天全网舆论/社区实证（X/Reddit/YouTube/HN）→last30days｜近 30 天中文互联网（微博/小红书/B站/知乎/抖音/公众号/百度/头条）+ 全网热榜→last30days-cn**

**抽象与发散思维**：抽象/发散/举一反三/跨域迁移/想深一层/换个角度→abstract-thinking（入口）｜**因果推理/根因/反事实/干预预测→world-model**｜**设计文档/方案的断言核验与状态机验证→logicprobe**｜**多步骤高不确定性的深度推理→quiet-musing**｜跨域结构映射/双联/问题重述→creative-thinking-for-research｜结构平行识别/类比验证→analogy｜卡住/兜圈/没新意/输出趋同→lateral（路由）→random-stimulus / analogy / 以及横向思维工具箱余量（provocation / inversion / scamper 及另外三件均已降层，按需 read）｜分析类选框架→thinking-model-router→thinking-* 族（first-principles/systems/second-order/triz/pre-mortem/thought-experiment/theory-of-constraints…）｜心智模型陪练/挑战我→thinking-partner

**代码**：代码任务作业程序（开工三件套→定位→小步→必跑→验证→交付）→coding-harness｜严苛审查→code-review-and-quality｜**Python 质量全量审计（测试/导入/静态/类型/文档五阶段）→code-qc**｜Python专项→beagle-python-code-review｜架构速读→codebase-navigator｜依赖图谱→graphify｜安全重构→refactor-safely｜简化→ponytail｜债务台账→ponytail-debt｜全流程改造→code-engineering（按需 python-code-surgeon）｜**按已批 spec/工单编排实现→spec-do**｜性能→perf-optimizer｜全链路优化→optimus-flow｜需求不规范/新项目先写规格→spec-driven-development｜TDD→test-driven-development｜测试生成→test-generator｜深模块设计→codebase-design｜领域建模→domain-modeling｜API设计→codebase-design（按需 api-and-interface-design）｜怀疑驱动→doubt-driven-development｜增量实现→incremental-implementation｜**官方文档为准的写法→source-driven-development**｜**ADR/架构决策记录→documentation-and-adrs**｜**需求拆工单→to-tickets**｜**多步改造先写实现计划→writing-plans**｜**按计划逐任务执行（inline）→executing-plans**｜**声称完成前必须验证（证据先于断言）→verification-before-completion**｜**并行派发多子代理→dispatching-parallel-agents**｜**请求代码审查→requesting-code-review**｜**接收审查意见并修复→receiving-code-review**｜**隔离工作区 git worktree→using-git-worktrees**｜**开发分支收尾（合并/清理）→finishing-a-development-branch**｜可观测性→（按需 observability-and-instrumentation）｜源码图安全审计→trailmark｜项目初始化→python-dev｜Git规范→github-repo-workflow｜CI/CD→cicd-pipeline

**系统维护（Windows）**：**系统体检/性能诊断/启动慢归因/垃圾清理/电源方案审计（CPU 限速与睿频）/启动项与服务分级/备份回滚→windows-system-maintenance（主入口，含八步诊断链与判据表）**｜十类系统数据采集+HTML 报告→windows-diagnostics｜磁盘清理与空间回收→win-disk-cleaner

**文档与 Office**：读改→office-documents｜总入口→office-suite｜深度解析→docling-parser｜格式逆向→office-format-analyzer｜Word→minimax-docx｜Excel→minimax-xlsx｜PDF→minimax-pdf｜**品牌化三件套→brand-docx / brand-pptx / brand-xlsx**（引擎 `%HANAKO%\scripts\brandkit\` 实测就位，L0 确定性 QA 可用；视觉 QA 需补 soffice/pdftoppm）｜**套模板/格式复刻/提取编制规范→template-replicator**｜钉钉→dws｜日报→work-log｜AI产出质检→ai-output-qa｜RMTPT融媒体投稿→rmtpt-publish｜RMTPT稿件导出→rmtpt-export｜API文档/README/ADR→tech-doc-writer｜运维告警日报→ops-alert-report

**PPT**：中英生成→pptx-pro（生产）/ deck-suite（编排）｜文档转→ppt-master｜数轴/主题/多页复用→pptx-native-pipeline｜杂志/瑞士风→guizang-ppt-skill｜**拆解学习一份 deck**→deck-apprentice｜大纲/演讲备注→deck-suite（第 0-1 阶段内容规划）｜停用：原 ppt-agent-sunbigfly（2026-10-22 起观察期）

**设计与前端**：**创作立场卡（从零创作先立观点）→creative-voice**｜**设计执行内核（立方向/反AI味终检/视觉终检协议）→aesthetic-core**｜**设计标准军火库（反配方库/对标手册/质量门，对标 Opus 5.5）→opus-design-standards**｜**苹果设计体系（八原则/判据/字体动效参数/Liquid Glass Web 规则）→apple-design-system｜品牌站/产品台/AI 工作台/H5 的"绝不廉价"界面工程（register 分流 + 反 AI 味审计 + 32 份 reference）→finesse-ui｜Apple HIG 原文 124 页评审（iOS/macOS/跨平台）→apple-design**｜**现代 Web 平台写法（HTML/CSS/客户端 JS 具体能力怎么用、Baseline 兼容与降级；CLI `npx -y modern-web-guidance@latest search|retrieve`，209 篇 guide 本地在 `skills\modern-web-guidance\guides\`）→modern-web-guidance**｜**Chrome 扩展开发（manifest/service worker/消息传递/CSP/DN/商店审核，23 篇 references）→chrome-extensions**｜**前端设计→frontend-design**｜**前端全栈（设计+动效+素材）→frontend-dev**｜**风格/配色/字体参考数据→ui-ux-pro-max**｜**无障碍/WCAG/响应式审计→web-design-guidelines**｜**架构图/时序图/生命周期图（可探索 HTML+SVG）→archify**｜**快速可交互原型→prototype**｜**SaaS 脚手架→saas-scaffolder**｜**上线清单/灰度/回滚→shipping-and-launch**｜设计执行→huashu-design｜设计方法论+程序化验证→aethel-redesign｜动画→gsap-core/gsap-advanced｜着色器→shader-dev｜配色理论→color-expert｜出图提示词→ai-image-prompts-skill｜视频提示词→seedance｜前端总入口→frontend-suite｜全栈Web→fswe｜**数据大屏/3D可视化→datav-dashboard｜**3D/WebGL 交付规范与验收（单文件自包含、seek(t) 确定性、真解算、剪影测试、性能预算、浏览器实测清单）→web3d-delivery**｜Python 静态图表（matplotlib/seaborn）→python-dataviz**｜教学互动/仿真游戏设计→edu-game-design（表现层 huashu-design，数值 math-modeling）｜流程图/架构图/时序图/ER图→mermaid-diagrams｜静态视觉设计(海报/艺术 PDF/PNG)→canvas-design｜生成艺术(p5.js)→algorithmic-art｜风格参考素材（按需 read）→glassmorphism / dark-saas / apple-minimal

**写作与沟通**：代笔/像本人语气→voice-transfer｜交付前盲点审查（fresh-reader 测试）→fresh-reader｜学术论文全流程→（链 4 学术写作）

**平台开发**：WinUI/.NET→winui-app｜**移动端 Android→android-native-dev｜iOS→ios-application-dev｜Flutter→flutter-dev｜React Native/Expo→react-native-dev**｜C#/.NET/ASP.NET/Blazor→csharp-developer｜鸿蒙ArkTS→harmonyos-development（知识包·API 24/26·规范+陷阱）／harmonyos-next-dev（模板+构建错误指南·内含项目手册 harmony-dev-manual.md）／harmonyos-practices（架构分层/布局排错/单元测试/集成测试 实操）／harmony-next（离线 API 12–26 + DevEco 模拟器自动化；亦承接原 harmonyos-docs 的官方文档离线镜像，先 grep 其文档索引再 read）

**学术写作**：撰写→academic-writing｜**定稿验收/查重自查/AIGC自查/引文核验/独立审稿→paper-quality-loop**｜润色→academic-writing-refiner｜去AI味→humanizer-academic｜翻译→translation｜答辩→defense-preparation｜长文/博客→article-writing（按需 resume-optimizer / technical-blog-writing）

**任务与记忆**：需求澄清→task-clarifier｜**自我反思/模式提炼/人格参数进化→metacognition｜执行纪律（思考档位/工具预算/双向自检/领域三段闭环）→neon-method｜高成本或需授权技能预警→skill-advisor**｜任务DAG→task-forest｜状态机→triage（**未启用**·无 issue tracker·按需 read）｜跨会话恢复→session-resume｜记忆引擎→agent-memory｜技能发现→find-skills｜技能改进→skill-improver｜能力缺口→agent-evolver｜技能蒸馏→hanako-skill-forge（按需 nuwa）｜知识沉淀入库→knowledge-distiller｜卡片配方提炼→recipe-creator｜**能力缺口自训练（五步闭环：缺口诊断→课程→压测→独立验收→固化）→self-training**

**AI 与推理**：推理增强→deepseek-reasoning-boost｜推理深度自适应→adaptive-reasoning｜**提示词创建/优化/迁移→prompt-optimizer**｜工作区RAG→rag-workspace｜反幻觉/反偷懒→rigor-guard｜安全审查→agent-safety｜依赖面审计（漏洞/license/投毒/锁文件漂移）→dependency-audit｜依赖/密钥/OWASP/配置审计→agent-safety（Layer 4；深度密钥扫描委托 secret-scan）｜构建MCP server(TS/Python FastMCP)→mcp-builder｜**推理服务内部机制（调度流水/KV 缓存命中/推测解码/约束解码/控制数据分离）→llm-serving-internals**｜（按需 lora-fullstack，需 GPU）

**Agent 系统工程（元·构建与治理 agent 系统本身）**：上下文退化→context-degradation｜上下文压缩→context-compression｜上下文优化→context-optimization｜上下文基础→context-fundamentals｜**上下文工程（配置/分层/预算设计）→context-engineering**｜多 agent 架构→multi-agent-patterns｜记忆架构→memory-systems｜工具设计→tool-design｜文件系统上下文→filesystem-context｜评测框架→evaluation｜LLM-as-Judge→advanced-evaluation｜harness 治理（锁定面/回滚/审批边界）→harness-engineering｜自进化回路（优化阶梯/回路外不变量）→self-improvement-loops｜长程任务简报→long-horizon-prompting｜项目开发→project-development｜托管 agent→hosted-agents｜潜在简报→latent-briefing｜BDI 心智模型→bdi-mental-states｜**主动型 agent 授权（准入表/授权凭据/observe 默认/阶段判定）→proactive-agent-authority**

**诊断与运维**：硬bug→diagnosing-bugs｜日志→log-analyzer｜浏览器调试与DOM/console/network观察→内置 browser 工具（2026-10-13 起无独立技能，browser-testing-with-devtools 因 chrome-devtools MCP 未配置退役）

**工程与环境（2026-09-28 补登·消除未登记）**：配置生成→config-generator｜**数据库 schema 设计/索引策略/迁移规范→database-design**｜开发环境→dev-environment｜容器部署→docker-deploy｜包管理→package-management｜项目脚手架→project-init｜正则→regex-builder｜Shell脚本→shell-scripting｜GitHub仓库→github-repo-workflow｜代码库架构改进→improve-codebase-architecture｜浏览器自动化→browser-automation｜**工具调用失败/超时/乱码/空结果→tool-failure-analyzer**｜**SQL 审查（安全/可维护性/注入防护）→sql-review**

**专项补充（2026-09-28 补登）**：学术套件→academic-suite｜论文 Word 格式→thesis-docx｜期刊图/机制图→journal-figures｜翻译→translation｜B站视频学习→bilibili-learner｜化工文献→chemeng-literature-search｜知网/维普→cnki-vip-reader｜深度文献研究→hana-research｜数据格式转换→data-format｜科学图表→data-visualization｜视频制作(HyperFrames)→agent-video-production｜需求对齐+文档→task-clarifier｜鲁迅视角→lu-xun-perspective

**网页抓取与反爬**：批量爬取/反爬(Cloudflare)/JS渲染抓取/站点改版自适应/写爬虫代码→scrapling-official｜老页游站/小游戏站/Flash游戏/SWF直链/oldswf/17yy/7k7k/4399/怀旧游戏归档→legacy-game-site-scraping（只取公开资源；账号级闸门不绕）｜（单页普通取文优先 web_fetch，不路由）｜花瓣网(huaban.com)画板图片批量下载→huaban-image-crawler｜**搜索跑偏 / 需中文搜索 / 需搜索算子 / 多引擎交叉验证→multi-engine-search**

**安全测试与渗透**：授权渗透/信息收集/漏洞利用/渗透报告→kali-pentest（入口）｜**逆向工程中枢（APK/PE/ELF/.NET/JS/协议/固件/游戏）→unified-reverse**｜**LLM 应用安全测试（提示注入/工具滥用/记忆投毒/系统提示词提取）→llm-security｜注入面审查（技能目录/工具描述/MCP/网页内容）→prompt-injection-review**｜**新增依赖的 PR 供应链评审→supply-chain-review**｜**开源组件引入（检索→许可证→安全→落地）→oss-intake-suite**｜漏洞类速查→按需 read `skills\offensive-*`（**58 个**：Web 注入族 SQLi/XSS/SSRF… + 无线/蓝牙/ZigBee/Z-Wave 族 + Windows 边界/缓解 + 漏洞利用开发/EDR 规避；2026-10-13 自公司增量包补齐 32 个）｜源码攻击面/污点→trailmark｜AD 侦察→kali-pentest（AD 认证侦察专章）｜**CTF 竞赛（题目求解 / Writeup）→ctf-solve-challenge（入口，按题型分派 12 个 ctf-*）**｜**逆向实操脚本（Frida hook / IDA 脚本 / Unicorn 调试 / DEX 脱壳 / U3D 解包 / 结构体还原）→rev-***｜**安全技术手册（AD 攻击族 / 内网横向 / 取证 / 免杀 / 隧道 / 无线）→按需 read `skills\hs-*`（28 册，300+ 行级手册，不是薄卡片）**

**视觉**：看图/图表/UI评审/多图对比→ds-vision（唯一入口，链路21）｜**脚本化/批量视觉调用→vision-assist**

**CAD 与制造（2026-10-15 装 text-to-cad 套件 · 链路25；2026-11-12 上游同步至 v0.11.9，新增 print3d / render）**：3D建模/STEP/参数化建模/结构件→cad（入口，运行时 cadgen）｜DWG图纸复刻/PDF转DWG/图像+尺寸重建→autocad-dwg-redraw｜2D图纸/DXF/垫片/板件/切割布局→dxf｜工程图PDF/尺寸标注/车间图→engineering-drawing｜标准件(螺丝/轴承/电机/连接器)→step-parts｜钣金/CNC/注塑制造审查→dfm｜3D打印可打印性(FDM/SLS/SLA/金属)→dfam-check｜切片/G代码/OrcaSlicer/拓竹打印发送→**print3d**（OrcaSlicer 机型预设 + Bambu Connect）｜渲染出图/产品图/转台动画/Blender→**render**｜机器人描述URDF/SRDF/SDF→urdf / srdf / sdf｜SendCutSend 预检→**设备类已降层**（无服务账号，按需 read）

> 历史变更日志、任务收尾自检、按需加载技能说明：见 `references/scope-notes.md`。

---

## 四、NOT-for 边界（活跃技能）

| 技能 | NOT for |
|---|---|
| ponytail | 不是审查工具（构建哲学）；审查走 code-review-and-quality / beagle |
| test-driven-development | 无测试需求时（纯文档、闲聊） |
| beagle-python-code-review | 非 Python 语言 → 走 code-review-and-quality |
| python-code-surgeon | 单点任务（仅审查/仅重构/仅测试/仅性能/仅初始化） |
| energy-procurement | 非工商业场景、居民用户 |
| ess-calculator | 无电价/负荷数据、仅需宏观分析 |
| ess-report | 无测算结果、仅需单页摘要 |
| tech-spec-review | 商务/责任条款、通用代码审查 |
| translation | 术语解释（走领域技能）、代码翻译 |
| rigor-guard | 纯闲聊无事实断言 |
| academic-writing | 非学术写作（日报/博客/技术文章） |
| humanizer-academic | 非学术文本 |
| paper-quality-loop | 从零撰写、纯润色、单篇文献查询 |
| resume-optimizer | 用户未提供原始简历材料 |
| rag-workspace | 个人记忆检索（走内置 search_memory / recall_experience） |
| minimax-xlsx | 复杂公式模型 → 走 office-documents |
| ds-vision | 像素级测量 / 帧率 → 走脚本，不是"因为模型看不见" |
| scrapling-official | 单页普通取文（用 web_fetch）；页面对话式交互（用 browser）；非抓取任务 |
| kali-pentest | 未授权目标（仅授权测试）；非安全任务；纯源码审计走 trailmark / code-review-and-quality |
| deepseek-reasoning-boost | 简单日常问答 |
| lora-fullstack | 无 GPU 环境 / 无训练数据 |
| offensive-osint | 需系统化 OSINT 战役/框架/时间线/报告 → `offensive-osint-methodology`（互补：前者工具实操、后者流程框架） |
| office-format-analyzer | 非 OOXML 旧格式（.doc/.xls/.ppt） |
| modern-web-guidance | 后端与数据层（SQL/ORM/API 路由）；CI-CD/Docker/构建配置/语言工具链；框架专有语法（React/Vue 组件写法）；纯审美方向判断（→aesthetic-core）；不落代码的问答 |
| chrome-extensions | 非 Chrome 平台（鸿蒙/WinUI 走各自技能）；普通网页开发（→modern-web-guidance / frontend-*）；浏览器自动化测试（→browser-automation） |
| abstract-thinking | 纯执行任务（改代码/跑脚本）、单点事实查询、闲聊 |
| cad | 非 3D 任务（2D 图纸→dxf；流程图/架构图→mermaid-diagrams） |
| dxf / engineering-drawing | 3D 输出→cad；非机械图形（海报/网页→设计链路） |
| dfm / dfam-check | 不做几何生成（走 cad）；非制造/打印问题 |
| lateral 及其技术 | 分析类工作（debug / code review / 实现）→ 走对应分析技能 |
| harmony-* 四件套 | 分工：**harmonyos-next-dev = 写代码主力**（API 24/26 基线 + 全 Kit 速查）｜harmony-next = 工具链侧（DevEco / 模拟器 / hdc·uitest / ArkWeb CDP / 私有接口 / 离线审计）｜harmonyos-development = 开发评审与迁移流程（Stage / UIAbility / 工程配置全景）｜harmonyos-practices = 专项（分层架构 / MVVM / ArkUI 布局排错 / hypium 测试）。写业务代码先 next-dev，**不四个同时载** |
| windows-system-maintenance / windows-diagnostics | 要**动手改**（清垃圾 / 启动项 / 电源方案 / 驱动 / 回滚）→ windows-system-maintenance；只要**诊察报告**（CPU / 内存 / 磁盘 / 网络 / 安全 / 服务全盘盘点）→ windows-diagnostics。两者都叫「体检」，差别在改不改配置 |
| thinking-* 框架族 | 日常简单决策（凭直觉即可）；与本地**让位**：steel-manning/socratic→grill-me，red-team→doubt-driven-development，scientific-method/five-whys-plus/kepner-tregoe→diagnosing-bugs（这 6 个已摘牌，不注入，仅可被 router 读取） |

> 退役映射（归档原因/替代）→ `references/retired-map.md`

---

## 五、防误路由

- **关键词陷阱**：用户说"测试"→ 先判断语义对象，可能是 bug 验证而非写测试
- **过度路由**：一次加载 3+ 技能
- **忽略上下文**：用户刚在重构，说"优化" → 保持 refactor-safely
- **忽略用户指定**：用户说"用 X" → 不要再匹配 Y
- **忽略会话连续性**：上轮用了什么，本轮优先延续
- **忽略协同**：perf-optimizer 诊断出的参数没传给 autoresearch

---

## 六、学习回路

| 写什么 | 写到哪 | 时机 |
|---|---|---|
| 路由决策 / 纠正 / 复盘 | `%HANAKO%\routing-decisions\YYYY-MM.md` | 每次非闲聊任务 |
| 当次反思（含预判失误、新发现、偏好） | `%HANAKO%\reflections\YYYY-MM.md` | 任务结束后，不补写 |
| 可复用轨迹 | `%HANAKO%\trajectories\` | 非平凡任务交付后（触发钩子见 AGENT-CONFIG §5） |
| 技能加载统计 | `%HANAKO_SKILLS%\skill-orchestrator\usage-stats.json` | **skill-autopilot 插件自动记录**（读到 `skills/<名>/SKILL.md` 即计一次，无需自觉） |

**规则**：账本别混用：`usage-stats`（技能加载次数，插件自动记）≠ `%HANAKO%\usage-ledger.json`（token 用量，宿主自动写）≠ `routing-decisions\`（路由决策）。
**【停用·2026-10-11】** `feedback-weights.json` 路由权重机制停用——自建立零数据、从未通电（`routing-feedback.md` 亦确认），收益存疑，故精简掉；文件已改 `.retired`。

> ⚠ 路径一律用符号，见 `%HANAKO%\path-registry.md`。禁止写死绝对路径。

---

## 七、工具路径查表

任务定后、动手前查 `%HANAKO%\tool-routing.md`（十类场景唯一路径 + 降级链）。高频四条：

| 场景 | 唯一推荐 | 降级 |
|---|---|---|
| 读 docx/xlsx/pptx/pdf | `file extract` | `office_read-document` |
| 读纯文本/图片 | `read` | — |
| 个人记忆 / 经验 / 工作区文档 | `search_memory` / `recall_experience` / `rag-workspace` | 三者不互替 |
| 网页（普通取文） | `web_search` → `web_fetch` → `browser` | 逐级升级，不越级 |
| 网页（反爬/批量/JS渲染） | `scrapling-official`（CLI：`get`→`fetch`→`stealthy-fetch`，必带 `--ai-targeted`） | 本机用 `--real-chrome`，不下载内核 |

目标：把“该用哪个”变成查表，出错在判断而非执行。

---

## 八、UI 上下文感知

调用 `current_status(ui_context)`，按可见界面调整权重：

| 环境信号 | 推断 | 权重 |
|---|---|---|
| 打开技术规范文档 | 可能在审技术规范 | tech-spec-review +30 |
| 浏览 `%PROJ:ULTRA%` | Ultra 项目上下文 | code-review-and-quality +20 |
| 打开 `.py` | Python | perf-optimizer / refactor-safely +15 |
| 打开 `.xlsx` | 表格 | minimax-xlsx +20 |
| 无信号 | 新任务 | 正常完整路由 |

---

## 九、跨会话链恢复

读取 `%HANAKO%\optimus-flow\state.json`，检测中断链路并提示恢复。长程任务结束时在 `task-forest\` 留节点。

---

## 十、新增技能即登记（维护铁律）

> 悬空引用的根源是"装了不登记"。装 / 新建技能后**当场**完成四步，否则不许收尾：

1. 启用：设置页 / 扩展管理（`extensions.skill.<name>.enabled`）
2. 登记本文件**领域映射**（必要时加 / 改链路）
3. 若涉及工具路径，登记 `tool-routing.md` 对应场景
4. 跑两个校验器（均在 `%HANAKO%\scripts\`）：
   - `skill_frontmatter_check.py`（frontmatter 合法）
   - `check_routing_refs.py`（悬空引用 / 未登记 / 回路新鲜度）

**退役技能**同理：从 enabled 移除后，同步清理两处引用（改指替代或标"按需"）。

**收尾钩子（学习回路机制化）**：任务收尾跑一次 `check_routing_refs.py`；它同时报 `routing-decisions` 与 `usage-stats` 的新鲜度，发现断更当场补记。

**系统健康度台账（系统级改动前后）**：凡系统级变更（技能库 / 路由 / 记忆 / 治理），用 `python %HANAKO%\scripts\system_health.py` 做**改前基线 → 改后对比**：
- **改前**：先跑一次，记下总分与各维度（此时落盘的就是基线）。
- **改后**：再跑一次，看 `+/-`——**用数据验证“变好了”，不靠感觉**。
- 5 维加权（技能库 / 路由 / 学习回路 / 治理 / 记录），落盘 `evaluation\health-*.json`。
- **边界**：只对“系统级改动”要求；单文件 / 小修**不必**跑，避免仪式感。
- 方法论来源：`evaluation` 技能（多维 rubric / 建基线 / 追趋势）。

---

## 十一、流程引擎编排（全流程自动）

流程引擎（flow-engine）的编排方式、已建流程、以 PPT 任务为例的用法与扩展：见 `references/flow-engine.md`。

## 十二、会话衔接（2026-11-12 增）

**维护轻量工作记忆**，避免每轮从零路由：

```json
{"thread":[{"turn":1,"intent":"debug","skills":["perf-optimizer"],"finding":"瓶颈在 parse_data()"}],
 "active_topic":"engine.js 性能优化", "decisions":["用 deque 替代 list"], "excluded_skills":[]}
```

| 用户说 | 策略 |
|---|---|
| “继续”“也看一下”“同样的问题” | 100% 延续上轮技能组合 |
| “现在修这些问题” | 延续审查上下文 → 直接加载执行类技能，不重载审查技能 |
| “换个角度”“用别的方式” | 排除上轮技能，重新匹配 |
| 新话题但不冲突 | 上轮技能权重 +20%，保留 domain context |
| 明确换话题 | 清零技能权重，保留 decisions 与历史发现 |
| 引用前文 | 从 thread 取对应 finding 注入当前上下文 |

**中链路判定**：`active_topic` 未变且上轮已加载链路中技能 → 跳过意图提取，直接进链路下一步。

---

## 十三、冲突仲裁（2026-11-12 增）

两个技能得分相近（±3）时按表裁决，不靠感觉：

| 易混对 | 裁决 |
|---|---|
| deep-research-pro vs mckinsey-research | 单维度查资料→research；多维度交叉分析→mckinsey |
| quiet-musing vs world-model | 溯因/预测→world-model；权衡/架构→quiet-musing |
| code-review-and-quality vs ponytail | “挑刺找问题”→review；“砍冗余最简”→ponytail |
| pptx-pro vs huashu-design | 正式 PPT 文档→pptx-pro；视觉原型/动效 Demo→huashu |
| creative-voice vs 执行层 | 从零创作先立观点→creative-voice；已有成品美化→直接执行层 |
| deck-suite vs pptx-pro | 需全流程编排→deck-suite；仅需原生可编辑单件→pptx-pro |

**tiebreaker 优先级**：用户意图 > 任务复杂度 > 技能专精度 > 历史偏好。

---

## 十四、路由质量审计（2026-11-12 增）

任务有明显交付物或用户确认完成后，自问四向：

| 问 | 查什么 | 发现后怎么动 |
|---|---|---|
| Q1 加载的技能真用到了吗 | 每个已加载技能有无引用标注 | 有标注无引用 = 误加载，记下误触发原因 |
| Q2 被排除的候选里有没有该用的 | 回顾产出有无“当时加了 X 会更好”的缺口 | 遗漏就扩触发词 + 协同对加分 |
| Q3 结果和用户反馈一致吗 | 用户说“也看看 X”/“不需要 Y” | 前者记协同，后者记负向路由 |
| Q4 评分准吗 | 高分的是否真比低分有用 | 倒挂就调权重 |

**频率**：中等以上任务每任务审一次；闲聊跳过。审计结论只记内部，不往用户眼前推。

---
