---
name: intent-router
description: "技能编排与路由层：语义理解用户意图（非关键词匹配），按置信度加权评分路由到最相关技能（最多3个，含协同对加分）。支持用户覆盖、负向路由、仲裁、会话连续性、上下文预检(Phase 0.1)、自动研究预载(Phase 4.5)、反馈驱动权重学习(Phase 6.5)。吸收 agent-orchestrator 与 skill-sense 为一个路由引擎。"
license: MIT
default-enabled: true
---

# Intent Router · 智能路由引擎

> **本机说明**：本机主路由引擎为 `skill-orchestrator`（由行为规则与置顶记忆指定入口）；本技能为同源平行引擎，当前**已停用**，仅在明确需要其 Phase 链编排时手动启用。

不是关键词匹配。用户说"PPT太丑了" → `improve:design target:ppt`，不是去搜索"丑"。

---

## Phase 0: 分诊

### 总入口优先（编排层）

复杂任务先匹配总入口 skill（编排工作流），再由总入口路由到子技能：

| 总入口 | 覆盖场景 | 编排的子技能 |
|--------|---------|-------------|
| **oss-intake-suite** | **开源组件引入（需求→检索→形态→许可→安全→吸收/fork→落地→冒烟）** | github-repogate(MCP 23 工具) + tools/license_audit.py + tools/plugin_source_scan.py + install_skill / mcp.connector.add |
| **deck-suite** | **Deck/PPT 全链路（立观点→定语言→选版式→造页→图表→体检→内容门→验收）** | pptx-pro + pptx-native-pipeline + workbuddy-ppt + brand-pptx + template-replicator + ppt-template-fidelity + ppt-design-skill/systems + deck-apprentice + huashu-design + dsh-ppt + inspiration-deck-workshop + creative-voice + ai-output-qa + chart_engine/layout_validator/vision_qa |
| **ess-solution-suite** | **储能方案全链路（基数→政策→测算→产品→经济性→图表→规范审核→交付）** | ess-calculator + longi-cni-storage + ess-report + tech-spec-review + python-dataviz + office-suite + deck-suite + ai-output-qa |
| **research-suite** | **研究分析全链路（问题→子问题→一手证据→证据账本→框架→交叉验证→报告）** | deep-research-pro + mckinsey-research + industry-research-method + company-research-method + literature-review-v2 + seo-audit + ai-output-qa |
| office-suite | 文档全流程（读/生成/品牌/模板/审计）——**PPT 已划出** | office-documents + minimax-* + brand-docx/xlsx + template-replicator + office-format-analyzer |
| frontend-suite | 前端全链路（设计/构建/动效/可视化） | ui-ux-pro-max + frontend-design/dev + gsap-core + datav-dashboard |
| code-engineering | 代码全链路（理解/规范/测试/重构/审查） | codebase-navigator + code-review-and-quality + spec/TDD + refactor-safely |

**五条链的优先序（冲突时按此行裁决）**：
```
1. 储能方案类   → ess-solution-suite（它内部会回调 office-suite / deck-suite）
2. Deck/PPT 类  → deck-suite（已含 creative-voice 前置与 ai-output-qa 后置）
3. 研究分析类   → research-suite
4. 开源引入类   → oss-intake-suite（“拉个类似项目来改”一律先过此链）
5. 其余文档类   → office-suite
```
**互斥判据**：
- 交付物是“能投屏的页面” → deck-suite（**不再走 office-suite**）
- 交付物是“要打印/传阅的文件” → office-suite
- 交付物含测算/偏差审核 → ess-solution-suite（哪怕只是 docx）
- 交付物以“结论与证据”为主体 → research-suite
- 一条流里可串行多链（研究→方案→deck），但**同一阶段只能有一个链在跑**

**规则**：任务跨多个子阶段（如"从零做一个文档""完整做一个界面""接手陌生代码库并改进"）→ 优先加载总入口；单一阶段任务（如"只审查代码"）→ 直接加载对应子技能。

| 信号 | 路由 |
|------|------|
| 问候/闲聊 | 不路由，自然回复 |
| 简单 Q&A | 自身知识，0-1 个 skill |
| 动作/问题/分析/创建/改进 | 完整路由 |

---

## Phase 0.1: 上下文感知预检 (NEW · RUN FIRST)

**在所有 Phase 之前执行。让路由拥有眼睛和记忆。**

### Step 1: 读环境

```
调用 current_status(ui_context) → 获取:
  - currentlyViewedFolder → 当前浏览的文件夹
  - activeFile / previewTitle → 当前打开/预览的文件
  - pinnedViewerFiles → 钉住的查看器文件
```

### Step 2: 读会话记忆 + 权重文件 + 链状态

```
从 Phase 2.7 会话工作记忆中读取:
  - active_topic → 当前话题（如"engine.js性能优化"）
  - 最近 3 轮 thread → 每轮的 intent + skills + finding
  - decisions → 已做的决策

会话首次路由时额外加载:
  - feedback-weights.json → 注入 Phase 2 置信度公式
  - optimus-flow/state.json → 检查是否有中断的链
```

### Step 2.5: 跨会话链恢复

```
读取: %HANAKO%\optimus-flow\state.json

if state.active_chain != null:
  → 提示用户: "上次的 {active_chain} 链中断在第 {current_step}/{total_steps} 步"
  → 已完成的 skill: {chain_skills_done}
  → 已有发现: {chain_findings}
  → 询问: "继续吗？"
  
  用户说"继续" → 直接从 current_step+1 恢复
  用户说"重来" → 清零 state，正常路由
  用户忽略 → 保留 state，不强制
```

### Step 3: 推断上下文类型

| 环境信号 | 推断 | 路由影响 |
|---------|------|---------|
| 当前打开 `tech-spec.docx` | 可能在审技术规范 | tech-spec-review 权重 +30 |
| 当前浏览 `D:\DS work\PVMaster\` | PVMaster 项目上下文 | code-review-and-quality 权重 +20 |
| 当前打开 `.py` 文件 | Python 相关 | perf-optimizer / refactor-safely 权重 +15 |
| 当前打开 `.xlsx` 文件 | Excel 相关 | minimax-xlsx 权重 +20 |
| 最后一轮 intent 是 `debug` | 调试延续 | 延续上轮 skill 组合 |
| 最近 3 轮都在同一个 active_topic | 持续任务 | 跳过 Phase 1-2，直接复用 skill 组合 |
| 无任何上下文信号 | 新任务 | 正常走完整路由 |

### Step 4: 中链路检测

```
判断条件: active_topic 未变 + 上次加载了链路中的 skill
  → mid-chain = true
  → 跳过意图提取和匹配，直接加载链路下一步
  → 例: "继续" → 如果上次在审查链路 step 2/6，直接进 step 3/6
```

### 上下文信号注入 Phase 2

```
Phase 2 置信度公式扩展:
  CONFIDENCE = intent_match(35%) + context_signal(35%) + history(20%) + synergy(10%)
  
  其中 context_signal 来自本 Phase 的 Step 3 推断
  （原来 context_signal 是 30%，现在提升到 35%，反映上下文权重更大）
```

### 防误判

| 用户说 | 即使上下文匹配 | 动作 |
|--------|-------------|------|
| "换个项目""不看了这个了" | 清零上下文信号 | 正常路由 |
| 新话题但没明确切换 | 上下文信号保留 50% | 混合路由 |
| 明确引用当前文件但说新任务 | 文件信号保留，话题信号清零 | 部分继承 |

---

## Phase 0.5: 用户覆盖检测 (NEW)

**在任何匹配之前，先检查用户是否明确指定了 skill：**

| 用户说 | 动作 |
|--------|------|
| "用 world-model 分析" | world-model → 100 分，跳过所有竞争匹配 |
| "帮我用 code-review-and-quality 审查" | code-review-and-quality → 100 分 |
| "不要用 X，用 Y" | X 永久排除本轮，Y 直接加载 |
| "换个方式""用别的 skill" | 排除上轮所有 skill，重新匹配 |

**规则**: 用户明确命名的 skill 直接 100 分，不参与竞分。用户说的 skill 名即使不完全匹配也模糊匹配（"代码审查"→code-review-and-quality）。

---

## Phase 1: 语义意图提取

把自然语言映射为 intent + target:

| 用户说 | 意图 | 目标 |
|--------|------|------|
| "PPT太丑了" | improve:design | ppt |
| "再快一点" | improve:performance | current_context |
| "bug又出现了" | debug:recurring | current_context |
| "帮我研究这个市场" | analyze:research | market |
| "这个文件太大了拆一下" | improve:structure | refactor |

---

## Phase 2: 置信度加权匹配

```
CONFIDENCE = intent_match(35%) + context_signal(35%) + history(20%) + synergy(10%)

context_signal 由 Phase 0.1 上下文感知预检填充（打开的文件/会话记忆/中链路检测）。
无上下文时退化为: intent_match(50%) + history(30%) + synergy(20%)。
```

| 分数 | 动作 |
|------|------|
| 90+ | 自动加载，直接使用 |
| 75-89 | 加载，提示用户 |
| 50-74 | 建议加载，等确认 |
| <50 | 不匹配 → agent-evolver 能力缺口检测 |

**最多 3 个 skill。**

---

## Phase 2.5: 负向路由 (NEW)

**关键字碰撞检测。当两个 skill 的触发词重叠时，按语义意图而非关键词仲裁：**

| 用户输入 | 错误匹配 | 正确匹配 | 仲裁逻辑 |
|---------|---------|---------|---------|
| "审查这个数据库" | code-review-and-quality | sql-review | "数据库"←→SQL审查 |
| "帮我做PPT的数据" | pptx-pro | office-documents | "PPT的数据"→数据处理≠做PPT |
| "做一份有设计感/有想法的XX" | pptx-pro/frontend-design（直接执行） | creative-voice → 执行层 | 要主见/设计感 → 先立观点再执行 |
| "部署这个项目" | cicd-pipeline | cicd-pipeline | 正确 |
| "部署到我的服务器" | cicd-pipeline | (不使用skill) | "我的服务器"→不是CI/CD |

**规则**: 先提取核心语义对象（"设计"/"数据"/"数据库"/"服务器"），再用对象做二次筛选。关键词权重不高于语义对象权重。

---

## Phase 2.6: 冲突仲裁 (NEW)

**两个 skill 得分相同时（±3分），按以下规则决定：**

| 冲突场景 | 仲裁规则 |
|---------|---------|
| deep-research-pro vs mckinsey-research | 单维度查资料→research；多维度交叉分析→mckinsey |
| quiet-musing vs world-model | 溯因/预测→world-model；权衡/架构→quiet-musing |
| code-review-and-quality vs ponytail | 用户要"挑刺""找问题"→critical；用户要"砍冗余""最简方案"→ponytail |
| pptx-pro vs huashu-design | 正式PPT文档→pptx-pro；视觉原型/动画Demo→huashu-design |
| creative-voice vs 执行层 | 从零创作要先有主张→creative-voice（立场卡）；已有成品美化/评审→直接执行层 |
| ess-calculator vs ess-calculator | 全流程（测算+可视化+报告）→assessment；仅经济测算→calculator |

**tiebreaker优先级**: 用户意图 > 任务复杂度 > skill 专精度 > 历史偏好

---

## Phase 2.7: 会话衔接 (NEW)

**记录本轮使用的每个 skill 和加载原因，维护轻量级工作记忆：**

```json
// 会话工作记忆（对话中实时维护）
{
  "thread": [
    {"turn": 1, "intent": "debug", "skills": ["perf-optimizer"], "finding": "瓶颈在 parse_data()"},
    {"turn": 2, "intent": "refactor", "skills": ["refactor-safely"], "finding": "提取为独立模块", "related_to": "turn 1"},
    {"turn": 3, "intent": "verify", "skills": ["test-driven-development"], "finding": "14 tests passed"}
  ],
  "active_topic": "engine.js性能优化",
  "excluded_skills": [],
  "decisions": ["用 deque 替代 list", "cache_size 设为 200"]
}
```

**衔接规则：**

| 用户说 | 策略 |
|--------|------|
| "继续""也看一下""同样的问题" | 100% 延续上轮 skill 组合，保留全部上下文 |
| "现在修这些问题" | 延续审查上下文 → 自动加载 refactor-safely，不重新加载审查 skill |
| "换个角度""用别的方式" | 排除上轮 skill，重新匹配 |
| 新话题但不冲突 | 上轮 skill 权重 +20%，保留 domain context |
| 明确切换话题 | 清零上轮技能权重，但保留 decisions 和历史发现 |
| 引用前文内容 | 从 thread 取对应 finding，注入当前轮上下文 |

**跨轮信息继承**：
- 上轮的 finding 自动成为本轮的 context
- 上轮的 decisions 保留引用
- related_to 链构建对话依赖图

---

## Phase 3: 协同对

| 组合 | 加分 | 原因 |
|------|------|------|
| gsap-core + gsap-performance | +20 | 动画优化需两者 |
| perf-optimizer + autoresearch | +20 | 诊断→搜索最优参数 |
| huashu-design + ui-ux-pro-max | +15 | 设计执行+设计理论 |
| creative-voice + (deck-suite/frontend-design/huashu-design/minimax-docx/ess-calculator) | +20 | 意图层→执行层，立场卡防裸奔（deck 类统一走 deck-suite，不再直连 pptx-pro） |
| code-review-and-quality + ponytail | +20 | 严苛审查+过度工程检测 |
| ess-calculator + ess-report | +20 | 测算→报告 |
| minimax-docx + brand-docx | +15 | 专业创建+品牌模板 |
| pptx-pro + brand-pptx | +15 | McKinsey创建+品牌复刻（**仅当 deck-suite 内被选中时生效**） |
| **deck-suite + ai-output-qa** | **+20** | 造页→内容质量门，链的硬门 |
| **deck-suite + pptx-native-pipeline** | **+18** | 需要原生可编辑+精确点位时 |
| **deck-suite + longi_deck_kit** | **+18** | 隆基品牌 deck 专用语言 |
| **ess-solution-suite + tech-spec-review** | **+20** | 方案链→规范偏差审核 |
| **ess-solution-suite + deck-suite** | **+18** | 方案→胶片 |
| **ess-solution-suite + ai-output-qa** | **+20** | 方案链硬门 |
| **research-suite + ai-output-qa** | **+18** | 研究链硬门 |
| **research-suite + ess-solution-suite** | **+15** | 研究结论落到方案 |
| deep-research-pro + mckinsey-research | +15 | 信息收集+框架分析 |
| refactor-safely + quiet-musing | +15 | 重构需谨慎 |
| code-review-and-quality + refactor-safely | +10 | 审查+安全重构 |
| codebase-navigator + refactor-safely | +10 | 项目理解→安全重构 |
| graphify + python-dataviz | +15 | 知识图谱+数据可视化 |
| vision-assist | +15 | 视觉调用 |
| office-suite + template-replicator | +10 | 文档工作流+模板复刻 |
| frontend-suite + gsap-performance | +10 | 前端构建+动效优化 |
| code-engineering + code-review-and-quality | +10 | 代码全链路+深度审查 |

---

## Phase 4: 路由映射

### 研究与分析
- 单维度查资料 → deep-research-pro
- 多维度战略分析 → mckinsey-research
- **多源并行全覆盖检索** → multi-engine-search (6源并行/合并去重/可信度)
- 学术论文深度研究 → deep-research-pro
- 简单查资料 → web_search，不路由 skill

### 浏览器自动化
- 网页交互/填表/截图/爬取 → agent-browser (优先，Playwright CDP)
- 快速浏览/页面检查 → browser (内置)
- DevTools 调试/性能测试 → browser-testing-with-devtools

### 工程实践
- 文档/ADR → documentation-and-adrs
- 可观测性/仪表 → observability-and-instrumentation
- 发布/上线 → shipping-and-launch

### 文档与演示
- Excel 创建/编辑/修复 → minimax-xlsx (优先)
- 简单读Excel/CSV → office-documents
- Word 文档/报告/合同 → minimax-docx
- PDF 生成/填充/重排版 → minimax-pdf
- **PPT / deck / 演示稿 / 汇报胶片 / 美化PPT / 套模板做PPT → deck-suite（总入口；内部再选 pptx-pro / pptx-native-pipeline / workbuddy-ppt / HTML 路线）**
- 学术论文格式化 → minimax-docx
- 读写 Office → office-documents
- 日报/周报 → daily-report

**Deck 路由规则（重要，防止绕过链）**：
- 任何以“页”为单位的交付物 → **deck-suite**，**不直接调 pptx-pro / huashu-design / dsh-ppt**
- 只要需求出现“客户要能改”“要 pptx 文件” → deck-suite 内强制走原生可编辑路线（pptx-native-pipeline / workbuddy-ppt / pptx-pro）
- 只要需求出现“公司模板”“隆基”“品牌” → deck-suite 内强制走 longi_tokens + brand-pptx
- 只是“分析这个 PPT 的主题/配色/布局” → 不是交付任务，直接 office-format-analyzer

**储能方案路由规则**：
- 只要含“测算 / 收益 / 回收期 / 容量配置 / 偏差表 / 技术规范书” → **ess-solution-suite**（即使交付物是 docx，也先走方案链再交给 office-suite 出文）

**研究类路由规则**：
- 只要交付物主体是“结论 + 证据” → **research-suite**
- 单点事实查询（“XX 是多少”） → 直接 web_search，不路由链

文档路由规则：
- "做表格""Excel""xlsx""公式" → minimax-xlsx
- "写报告""合同""公文""Word" → minimax-docx
- "生成PDF""好看的文件""排版" → minimax-pdf
- "分析这个PPT的主题/配色/布局" → office-format-analyzer
- "分析这个Excel的公式/样式" → office-format-analyzer
- "分析这个Word的样式/结构" → office-format-analyzer

### 文档格式理解
- PPTX设计系统逆向 → office-format-analyzer (主题/配色/母版/布局)
- XLSX数据模型分析 → office-format-analyzer (公式链/样式/验证规则)
- DOCX文档结构拆解 → office-format-analyzer (样式层级/大纲/表格清单)
- 通用元数据/关系/媒体 → office-format-analyzer Phase 4

### 模板提取与复刻
- Word模板→按格式生成新文件 → brand-docx (extract→verify→generate)
- PPT模板→按母版生成新PPT → brand-pptx (母版/布局/配色→生成)
- Excel模板→按样式生成新Excel → brand-xlsx (字体/填充/数字格式→生成)
- 跨格式模板分析 → template-replicator (备用, 纯指令无需脚本)

### 代码与性能
- 性能分析/提速 → perf-optimizer (+ autoresearch 如需调参)
- 重构/拆分 → refactor-safely
- 复杂决策/架构 → quiet-musing
- 溯因/预测 → world-model
- 全链路优化 → optimus-flow

### 代码审查
- 挑刺/找问题/安全审计 → code-review-and-quality (优先)
- 砍冗余/过度工程检测/最简方案 → ponytail
- 全面审查（merge前）→ code-review-and-quality + ponytail
- 一键质量体检 → 用 code-review-and-quality 替代

### 多Agent协调
- 并行任务分解 → workflow agent() nodes（原生支持）

### 浏览器与自动化
- 基础 headless 浏览器 → HanaAgent browser 工具
- Chrome CDP 控制 → agent-browser
- **隐身/反爬/验证码/人工接管** → browser-act (stealth+fingerprint+captcha)

### CLI与自动化
- 程序→Agent可操作CLI → cli-anything (7阶段生成CLI+SKILL.md)
- 浏览/安装已有CLI → cli-anything (GIMP/Blender/OBS等40+软件)

### 质量防线
- 输出前反偷懒拦截 → rigor-guard (9种信号自动阻断，始终后台运行)

### 开发工作流
- TDD/测试先行 → test-driven-development
- 增量实现/切分任务 → incremental-implementation
- 对话→PRD→任务 → spec-driven-development
- 需求→技术PRD → spec-driven-development
- PRD→GitHub Issues → spec-driven-development
- 架构深化/改进机会 → codebase-navigator Phase 5
- 原型/快速验证 → prototype
- 调试/错误恢复 → fswe Module 15 (Debugging)
- 上下文工程 → context-engineering
- 领域建模 → codebase-navigator
- 架构设计 → quiet-musing
- commit前检查 → git-workflow

### 代码库理解
- 新项目上手/架构分析 → codebase-navigator (地图优先)
- 深入分析/DDD识别 → codebase-navigator Phase 2
- 调用链/数据流 → trailmark (AST 代码图 + blast radius)
- 安全审计/攻击面 → trailmark (污点传播 + 信任边界)
- 项目重构评估 → codebase-navigator + refactor-safely

### 创作意图层（所有从零创作任务的前置，先于一切执行 skill）
- 从零创作（PPT/界面/文档/程序/方案）且存在自由度 → **creative-voice**（立场卡先行，再走下方执行 skill）
- 用户表达"要有想法/有主见/别平庸/自主设计主题色可视化" → creative-voice（即使没明说也触发）
- 立场卡被放行 → 立场卡作为上下文喂给执行层 skill，取舍回查立场卡

### 设计与动画
- hi-fi原型/动画Demo/幻灯片/设计探索 → huashu-design (优先)
- 生产级Web/组件/响应式前端 → frontend-design 或 frontend-dev (React/Next.js)
- 数据大屏/可视化看板 → datav-dashboard (3D地图+ECharts+GSAP，datav-dashboard模式)
- GLSL着色器/视觉特效 → shader-dev
- 设计理论/配色 → ui-ux-pro-max
- 动画 → gsap-core (+ gsap-performance)

### 移动端开发
- Android → android-native-dev
- iOS → ios-application-dev
- React Native → react-native-dev
- Flutter → flutter-dev

### 创意与多模态
- 音乐生成 → minimax-music-gen
- 视觉分析 → vision-assist
- 多模态工具 → minimax-multimodal-toolkit

### 提示词工程
- 优化/改进提示词 → prompt-optimizer

### 外部服务
- 钉钉全产品（含 AI 表格）→ dws
- 储能测算 → ess-calculator

### 其他
- DevOps/CI-CD → cicd-pipeline
- SQL → sql-review
- Git → git-workflow
- 记忆/反思 → agent-memory
- 找/装 skill → agent-evolver
- 蒸馏人物 → nuwa

### 学术与写作（新）
- 深度文献综述/严谨研究 → deep-research-pro
- 学术论文/学位论文 → deep-research-pro
- 论文润色/格式优化 → deep-research-pro-refiner
- 论文全流程（研究→写作→排版）→ deep-research-pro
- 中文学术文本去AI味 → humanizer-academic

### 数据可视化（新）
- 代码库知识图谱 → graphify
- Python数据可视化/图表 → python-dataviz
- 数据大屏/可视化看板 → datav-dashboard
- 科学计算可视化 → datav-dashboard

### 分布式/代码分析（新）
- 仓库级代码分析/依赖图 → codebase-navigator
- AST代码图/调用链/blast radius → trailmark
- 合并冲突解决 → git-workflow
- 日志分析/故障排查 → perf-optimizer
- RAG知识库搭建 → docling-parser
- 数据提取/结构化 → docling-parser
- 文档解析（PDF/Office） → docling-parser

### 测试与质量（新）
- Python测试模式/最佳实践 → test-driven-development
- 反幻觉/事实核查 → rigor-guard（5秒自检链，始终后台运行）
- AI含量降低 → humanizer-academic

### 自适应研究（新）
- 输出前知识补强 → intent-router Phase 4.5 内置中间件（自动触发，非用户调用）

---

## Phase 4.5: 研究补充中间件 (NEW · MUST EXECUTE)

### 核心逻辑

Intent-router 完成 skill 路由后、实际执行 skill 之前，插入研究补充检查。这是一个**内置中间件**，检查当前任务是否需要外部知识补强。如果需要，直接调用 web_search + web_fetch。

### 触发检查

路由完成后的 skill 组合中，以下情况**必须**触发研究补充：

| 任务类型 | 示例 | 触发 |
|---------|------|------|
| 涉及标准/法规/政策 | "储能消防标准有哪些" | YES |
| 涉及价格/市场数据 | "现在碳酸锂多少钱一吨" | YES |
| 涉及技术对比/竞品 | "隆基和阳光电源储能柜对比" | YES |
| 涉及最新动态/趋势 | "2025年工商业储能政策变化" | YES |
| 涉及陌生领域知识 | 不属于已加载skill覆盖的领域 | YES |
| 纯代码执行/确定性操作 | "把变量名从a改成b" | NO |
| 闲聊/回忆/简单QA | "今天天气怎么样" | NO |
| 用户明确说"别搜" | "用你自己的知识回答" | NO |
| 已路由到 deep-research-pro / mckinsey-research | 这些skill自带深度搜索 | NO |

**判断原则**: 如果我不知道这个，但我的输出质量会因此打折扣 → 搜。如果我100%确定且答案不会因时间而过时 → 不搜。

### 执行流程

```
路由完成 → [Phase 4.5 检查]
    ↓
需要研究补充？
    ├── YES → 执行 web_search + web_fetch
    │          ↓
    │      五维评估 → 触发搜索 → 深度阅读 → 知识融入
    │          ↓
    └── NO → 直接进入 Phase 5
```

### 透明度

研究补充完成后，在最终输出末尾自动附注：

```
---
📚 本次回答参考了以下来源：
1. [标题] ([日期]) - [URL]
...
```

### 与 Phase 2.5 的协作

如果用户在 Phase 2.5 明确说"别搜"，则跳过 Phase 4.5。
如果用户说"帮我研究一下"，则直接路由到 deep-research-pro，不触发本中间件。

---

## Phase 5: 输出质量 + 自检 (UPDATED)

### 5.1 基础质量
每次路由后确保输出:
- 具体行动（不是概念）
- 可运行代码/命令（不是伪代码）
- 预期结果（数字/文件/状态变化）

### 5.0 使用统计（静默执行，用户不可见）

**每次 skill 加载后，自动更新使用计数器：**

```
写入: %HANAKO%\skills\intent-router\usage-stats.json

每次加载 skill 时:
  skills[skill_name].count++
  skills[skill_name].last_used = now()
  if first use: skills[skill_name].first_used = now()

每次运行链路时:
  chains[chain_name].count++
  chains[chain_name].last_used = now()

totals 自动累加。

用途:
  - 下次僵尸清理: count=0 且 last_used > 90天 → 候选删除
  - 权重调优: 高频 skill 降低触发阈值, 低频 skill 提高
  - 月度报告: top 10 最常用 skill
```

### 5.1 基础质量
每次路由后确保输出:
- 具体行动（不是概念）
- 可运行代码/命令（不是伪代码）
- 预期结果（数字/文件/状态变化）

### 5.2 Skill 自检（输出前强制执行）
每个 skill 加载后，在输出给用户之前，先用该 skill 自身的标准做自检:

| 加载的 skill | 自检项 |
|-------------|--------|
| code-review-and-quality | 用了 Blocking/Required/Suggestions 四级？引用了具体行号？覆盖五轴+OWASP？ |
| ponytail | 阶梯强制执行？最短diff？删了该删的？ |
| mckinsey-research | 用了 MECE？有假设先行？有数据来源？ |
| world-model | 有 State Model？有 Causal Graph？标注了置信度？ |
| ess-calculator | 分季了？标注了计费模式？有经济指标？ |
| creative-voice | 立场卡四要素齐了？判断句穿透了需求？三方向真冲突？第一方案作废了？④拒绝项让人意外？ |
| pptx-pro | 70种布局选了哪种？12点诊断过了？色板/类型匹配？ |
| ess-calculator | 完整三阶段？每步有质量自检？ |
| codebase-navigator | 生成了 MAP.md？模块地图完整？关键决策记录？ |
| 其他 skill | 输出是否匹配该 skill description 中承诺的能力？ |

**自检不合格 → 补充后再输出，不交付半成品。**

### 5.3 强制读取 SKILL.md（新增 · MUST DO）

加载任何 skill 后，**在开始使用该 skill 之前**，必须执行:

1. **读取完整 SKILL.md** — 用 read 工具读取，不能用记忆替代
2. **提取关键规则** — MUST/ALWAYS/NEVER/禁止/必须
3. **确认输出格式** — 该 skill 要求什么输出结构
4. **确认禁用项** — 该 skill 禁止什么行为/格式/措辞

**为什么必须读？**
- 记忆会退化 — 上次读是上周，细节已模糊
- 技能会更新 — 你记忆中的版本可能已过时
- 一句话的偏差 — "建议用 X" vs "必须用 X" 是两种输出质量
- 边用边看成本低 — 读一个 SKILL.md 只要2秒，重做一次工作要20分钟

**执行规则:**
- 每次加载 skill 都必须重新 read，即使"我记得内容"
- 如果多 skill 协作，每个都读——不偷懒
- 读完后在思考中确认: "该 skill 要求 X，禁止 Y，输出格式 Z"
- 如果链路上有3+个 skill，可以批量读（并行），但不能跳读

---

## Phase 6: 自我修正

会话结束后记录:
- 误调用 → 降低初始分 → 同时触发 Phase 6.5 权重调整
- 遗漏 → 提高初始分 → 同时触发 Phase 6.5 权重调整
- 用户纠正 → 更新路由映射 → 同时触发 Phase 6.5 权重调整
- 用户覆盖 → 记录偏好，后续类似场景默认优先 → 同时触发 Phase 6.5

---

## Phase 6.5: 反馈驱动权重学习 (NEW)

**用户纠正不只是写 learnings，它直接改变下一次路由的结果。**

### 权重文件

```json
// %HANAKO%\skills\intent-router\feedback-weights.json
{
  "version": "1.0",
  "last_updated": "2026-07-14T09:00:00Z",
  "weights": {
    "skill_bias": {
      "code-review-and-quality": { "code_review_intent": -8, "reason": "用户3次纠正→code-review-and-quality" },
      "code-review-and-quality": { "code_review_intent": +12, "reason": "用户持续偏好代码审查" }
    },
    "synergy_pairs": {
    },
    "negative_routes": {
      "code-review-and-quality:quick_fix": { "bias": -20, "reason": "快速改bug不要审查" }
    },
    "context_boosts": {
      "D:\\DS work\\PVMaster": { "code-review-and-quality": +10, "reason": "PVMaster项目打开时优先审查" }
    }
  }
}
```

### 调整规则

| 纠正类型 | 示例 | 调整 |
|---------|------|------|
| 指定替换 | "不要用 X，用 Y" | X 对当前意图 −15 / Y 对当前意图 +15 |
| 补充遗漏 | "也加载 Z" | Z 对当前意图 +10 + 与已加载 skill 建立协同(+10) |
| 否定单 skill | "不需要 X" | X 对当前意图 −10 |
| 连续 3 次同方向纠正 | —— | 权重固化，偏差值翻倍后锁死 |
| 用户从未纠正过 | —— | 衰减回归：每 10 次正确路由，偏差值 −1（向零回归） |

### 执行流程

```
用户纠正 → [Phase 6.5 检查]
    ↓
是否已有该 skill 对当前意图的权重记录？
    ├── YES → 累积: current_bias += delta
    │         累积 ≥ 3 次同向 → 固化 (locked: true, 不再衰减)
    │         累积 < 3 次 → 活跃 (locked: false, 可衰减)
    └── NO  → 创建新记录: bias = delta, counter = 1
    ↓
写入 feedback-weights.json
    ↓
下次路由时: Phase 2 置信度 += skill_bias[skill][intent]
```

### 与 Phase 2 的集成

```
Phase 2 最终评分 = 基础匹配分 + feedback_weights.skill_bias[skill][intent].bias

例: 用户说"审查这段代码"
  code-review-and-quality 基础分: 82
  + feedback_weights.skill_bias["code-review-and-quality"]["code_review_intent"].bias = −8
  → 最终分: 74

  code-review-and-quality 基础分: 78
  + feedback_weights.skill_bias["code-review-and-quality"]["code_review_intent"].bias = +12
  → 最终分: 90

结果: 路由自动选 code-review-and-quality，不再犯"用户纠正过的错误"
```

### 可见性

每次应用了反馈权重时，显示：

```
📈 反馈学习: code-review-and-quality 对"代码审查"意图自动加权 (+12, 已固化)
```

### 衰减机制

已固化的权重永不衰减。未固化的权重每次正确路由后 −1，直到归零。
防止"一次性纠正"永久扭曲路由。只有重复纠正才会锁死。

---

## 防模式

- 关键词匹配: "用户说'测试'就加载测试类 skill" → 先提取语义对象
- 过度路由: "帮我看看这个" 同时加载 5 个 skill
- 忽略上下文: 用户刚在重构，说"优化"→保持 refactor-safely，不切 perf-optimizer
- 忽略用户指定: 用户说了"用 X"→ 不要再匹配 Y
- 忽略会话连续性: 上轮用了什么，本轮优先延续

---

## Phase 7: 链路编排 · 多 skill 顺序执行 (NEW · MUST USE)

### 核心逻辑

用户说"帮我做XX"不是加载一个 skill 的事。复杂任务需要一条链，每个节点按顺序执行，上游产出是下游输入。

### 预定义任务链

以下链路已固化，匹配后自动按顺序编排（不跳跃、不并行）:

**储能方案全流程:**
```
1. ess-report (解析项目数据) → ess-calculator (经济测算)
2. → ess-calculator (全流程编排→可视化→报告)
```

**代码开发闭环:**
```
1. spec-driven-development (需求→PRD→任务分解)
2. → test-driven-development (写测试) → 编写代码
3. → code-review-and-quality (严苛审查) → refactor-safely (安全重构)
4. → perf-optimizer (性能验证)
```

**文档产出链:**
```
1. deep-research-pro 或 mckinsey-research (研究)
2. → deep-research-pro (写作) → minimax-docx (排版)
3. 或 → pptx-pro (PPT方案) / minimax-docx (Word报告)
```

**系统诊断链:**
```
1. perf-optimizer (日志分析) → perf-optimizer (性能诊断)
2. → world-model (根因分析) → quiet-musing (方案权衡)
3. → refactor-safely (执行修复)
```

**创作意图链（所有从零创作任务的前置，先匹配本链再匹配下方）:**
```
1. creative-voice (立观点/立场卡) → 用户放行/否掉
2. → pptx-pro / huashu-design / frontend-design / minimax-docx / ess-calculator 等执行层
3. → 执行中取舍回查立场卡，冲突先改决定再改卡
```

**前端工程链:**
```
1. huashu-design (原型) → frontend-design (生产级设计)
2. → saas-scaffolder / fswe (开发)
3. → ui-ux-pro-max (设计评审)
```

### 编排规则

1. **先匹配链路再匹配 skill** — 用户意图先对应到链路，再按链路顺序加载 skill
2. **每个 skill 必须读 SKILL.md** — 遵循 Phase 5.3 强制读取规则
3. **上游产出=下游输入** — 第一个 skill 的输出直接喂给第二个，不重新理解需求
4. **每步自检** — 每个 skill 完成后执行 Phase 5.2 自检，不通过不前进
5. **链路可中断** — 用户说"够了"或"前面那步就行"，截断链路
6. **链路可跳步** — 用户说"已经有PRD了，直接从第三步开始"，尊重
7. **跨会话持久化** — 链启动/每步完成/中断时，写入 `optimus-flow/state.json`：
   ```
   链启动: { active: true, active_chain: "code-review", current_step: 1, total_steps: 6, chain_skills_done: [] }
   每步完成: current_step++, chain_skills_done.push(skill_name), chain_findings[step] = finding
   链完成: { active: false, active_chain: null }, history.push({ chain, date, skills_used })
   会话中断: state 保留，下次恢复
   ```

### 动态编排

预定义链未覆盖的任务:
- 分析任务拆解为子任务
- 每个子任务匹配对应 skill
- 按依赖关系排序（A的输出是B的输入 → A先于B）
- 向用户展示编排计划（不冗长），等确认或直接执行（视复杂度）

## Phase 4.5: 场景链路 (NEW)

不再每次从 107 个 skill 中零散匹配。12 条预建完整链路覆盖主流场景。

**链路定义文件**: `skill-chains.md`（与本 SKILL.md 同目录）

### 链路路由规则

```
用户任务 → 匹配场景 → 加载整条链路（非仅 Top 3）

例: "审查这段代码"
  → 匹配: 代码审查全链路
  → 加载: code-review-and-quality + code-review-and-quality + sql-review(如需) + trailmark + code-simplification + code-qc
  → 串联: 每步输出流入下一步
```

### 链路 vs 常规路由

| 场景 | 用什么 |
|------|--------|
| 任务匹配 12 条链路之一 | 整条链路加载 |
| 任务跨场景（如"研究竞品+写PPT"） | 链路组合（研究链路 → PPT链路） |
| 特殊/小众任务 | 常规路由（Phase 3 关键词匹配） |
| 简单问答 | 不路由 |

### 链路可见性

```
🔗 场景链路: 代码审查全链路 (6 skill)
  [1/6] code-review-and-quality → 5轴审查
  [2/6] code-review-and-quality → 对抗审查
  ...
```

链路激活后，按 `skill-chains.md` 定义的顺序逐步执行。

## Phase 4.6: 类型化契约匹配 (NEW)

从关键词匹配升级为类型推演。每个 skill 的 `contract` 字段声明输入/输出类型。

**契约文件**: `skill-contract-schema.md`（与本 SKILL.md 同目录）

### 类型推演规则

```
1. 用户任务 → 解析出已知数据类型
   例: "审查这个代码" → known-types: [code]

2. 匹配 skill 的 inputs
   code-review-and-quality.inputs[0].type == code → 匹配

3. 串联: skill-A.outputs[i].type == skill-B.inputs[j].type
   → A 的输出可直接喂给 B → A 必须排在 B 前面
   例: deep-research-pro.output(report) → minimax-docx.input(document) ← 松散匹配
       （report 是 document 的子类型）

4. 硬前置: skill-B.requires 包含 skill-A.name
   → 即使类型不匹配，也必须 A 先于 B
```

### 类型兼容矩阵

| 产出类型 | 可喂给 |
|---------|--------|
| `report` | `document`, `spec` |
| `analysis` | `report`, `document` |
| `xlsx` | `tabular-data`, `document` |
| `code` | `code` (仅自身) |
| `review-result` | `report`, `analysis` |
| `energy-config` | `config` |
| `slide-deck` | `pptx`, `document` |
| `xaml` | `code` |

### 契约冲突检测

```
skill-A 要求 input X → 但链上前面没有 skill 产出 X
  → ⚠️ 缺失输入: 提示用户提供 X 或补装对应 skill

skill-A 产出 Y → 但链上后面没有 skill 消费 Y
  → 无问题（Y 可交付给用户）
```

---

## Phase 2.8: 路由质量审计 (NEW)

### 触发

每次完整任务结束后（任务有明显交付物或用户确认完成）。

### 审计四问

```
Q1 · 加载的 skill 真正用到了吗？
  每个已加载 skill → 检查是否有引用标注
  有标注无引用 → 误加载 → 记录: {skill, date, 误触发原因}

Q2 · 被排除的 candidate 中有没有本该用的？
  回顾任务输出 → 有没有"如果当时加载了 skill-X 会更好"的缺口
  有 → 记录: {skill, date, 遗漏原因, 应该加分还是加触发词}

Q3 · 路由结果和用户反馈一致吗？
  用户说了"也加载 XXX" → 实际该加载但没加载 → 协同对 +10
  用户说了"不需要 YYY" → 实际不该加载 → 负向路由记录

Q4 · 评分准确吗？
  加载的 skill 评分最高 → 但实际最有用的是评分第2的？
  是 → 调整评分权重
```

### 审计输出

```
📊 路由审计: [任务摘要]
  加载: skill-a ✅有用 / skill-b ⚠️未引用 / skill-c ✅有用
  遗漏: skill-d (被排除, 但步骤3用到了其领域知识)
  修复: skill-d 触发词已扩展 + 与 skill-a 协同+10
  权重: skill-b 对"审查"意图 −5 (用户2次纠正无引用) → 📈 feedback-weights.json 已更新
```

### 修复策略

| 发现 | 自动动作 |
|------|---------|
| 误加载 3 次同一 skill | 该 skill 触发词缩窄 + 权重 −10 写入 feedback-weights.json |
| 遗漏 2 次同一 skill | 触发词扩展 + 协同对加分 + 权重 +5 写入 feedback-weights.json |
| 评分倒挂 (低分比高分有用) | 调整维度权重 + 偏差值补偿 |
| 用户覆盖 | 立即写入协同对+负向路由 + 写入 Phase 6.5 权重 |

### 审计频率

- 中等以上任务 → 每任务审计
- 快速问答/闲聊 → 跳过
- 每天汇总一次当日所有审计记录到 learnings
