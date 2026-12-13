# 链间交接总表（跨链协奏 · 多任务拆解）

> 2026-10-14 建立。来源：从 7 条域链与相关技能的「边界 / 分工 / 衔接」节收拢归并（原条款仍各留在技能中，本表是全局视图，不替代它们）。
> 用途：跨链任务（一个需求跨 2+ 链）的编排参考——定主链、定顺序、定交接物；一句多任务时的拆解纪律。

## 一、主链判定（交付物形态定归属）

| 交付物形态 | 主链 | 配套 |
|---|---|---|
| 能投屏的页面（deck / 胶片 / 演示稿） | **deck-suite** | 视觉前置 + aesthetic-core 终检 |
| 要打印 / 传阅的文件（Word/Excel/PDF/模板） | **office-suite** | docling-parser / office-format-analyzer |
| 网页 / 落地页 / 大屏 / 前端界面 | **frontend-suite** | aesthetic-core（审美子模块）+ creative-voice（方向） |
| 储能方案（测算 + 规范审核） | **ess-solution-suite** | 测算 ess-calculator / 产品 longi-cni-storage / 规范 tech-spec-review |
| 研究结论（落点未定时） | **research-suite** | 落点确定后转对应链 |
| 代码工程 / 审查 / 重构 | **code-engineering** | 按链路 2/3 细分 |
| 开源组件引入 | **oss-intake-suite** | 许可证/安全硬门 |
| 平台开发（WinUI / 鸿蒙） | **winui-app / harmonyos 族** | — |
| 只出数据图 | **python-dataviz** | 组 deck 时归 deck-suite |

**核心判据（office-suite 语）**：交付物里出现"能投屏的页面"→ deck-suite；出现"要打印/传阅的文件"→ office-suite。两者可在一条流里前后调用，但**归属分工不重叠**。

## 二、跨链协奏模式（高频组合）

| # | 场景 | 顺序与交接 | 交接物 |
|---|---|---|---|
| 1 | 储能方案 → 胶片 | ess-solution-suite（第 1 阶段后）**回调** deck-suite 十阶段 | 立场卡 + 测算结果 + 方案要点 |
| 2 | 储能方案 → 文档 | ess → office-suite | 方案稿 |
| 3 | 研究 → 落点（三选一） | research-suite → ess / deck / office | 证据账本 + 结论 |
| 4 | 净负荷 → 测算 | netload-prep → ess-calculator（前者为上游） | 净负荷曲线 |
| 5 | 产品参数 → 规范审核 | longi-cni-storage ⇄ tech-spec-review（联动节） | 参数基准与偏差表 |
| 6 | 从零创作 → 落地 → 终检 | creative-voice → frontend/deck → aesthetic-core | 立场卡 → 成品 → 终检单 |
| 7 | 任意产物 → 质检硬门 | 交付前 → ai-output-qa（五维）| — |
| 8 | 抓取 / 浏览器 | browser-automation ⇄ 内置 browser 工具（分工节）| — |

## 三、链间纪律（归并）

1. **投屏 vs 打印判据**（见上）——两链可同流前后调用，归属不重叠（office-suite）。
2. **一条链只允许一个造页者**；混产出（字体/母版/尺寸不一致）→ 整份重做（deck-suite 铁律 2）。
3. **"只要 X 不要 Y"走降链**：只要文档不要测算 → office；只要胶片不要方案 → deck；只要研究不落方案 → research；只出数据图 → python-dataviz（ess / deck / research 边界语）。
4. **单次查询不下链**："XX 是多少" → 直接 web_search（research-suite 边界语）。
5. **链外任务不硬塞**：代码/平台类不走 ess 链；纯代码质量审查不走 oss 链——各归其主。

## 四、多任务拆解纪律（一句多义时的处置）

1. **识别与列项**：一句话含多个独立动词/产出物（"把 A 做了，顺便看看 B"）→ 拆成任务项清单，每项一行（含各自验收标准）。
2. **主次识别**：语气含主次（"顺便""顺手""来得及的话"）→ 主任务完整交付、次任务轻量处置；**不得合并为一件混着交**。
3. **串行 or 并行**：任务间有依赖 → 串行（声明顺序）；相互独立 → 可并行（subagent / workflow，按 opt-in 纪律）或按用户关注度排序。
4. **各自走链**：每个任务项独立过路由（本引擎），不因合并在同一请求就共用一个技能/一条链。
5. **一处收口**：所有产出汇总在一条回复里交付（每项一句状态 + 去处），不各说各的、不烂尾留线头。
