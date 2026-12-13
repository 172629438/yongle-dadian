# NOT-for 全表（历史参考 · 176 skills）

> **来源**：另一台 Hana `hana-asset-pack-20261019/00-identity/not-for-complete.md`（生成于 2026-06-25）。
> **定位**：**参考层，不是当前路由依据**。表内含大量已退役/已合并技能名（如 agent-browser / critical-code-reviewer），当前 NOT-for 边界以 `skill-orchestrator/SKILL.md §四` 为准。
> **用法**：遇到路由歧义、怀疑某技能不该用时，来这里补一条历史边界；不要直接照表执行。

---

| Skill | NOT for |
|-------|---------|
| abstract-thinking | 纯执行任务（改代码 / 跑脚本）、单点事实查询、闲聊 |
| academic-deep-research | Quick lookups (use web_search), simple fact confirmation |
| academic-writing | Non-academic writing (daily reports/blogs/tech articles), content-only-refinement (use refiner) |
| academic-writing-refiner | Creating new content from scratch (use academic-writing), non-academic text polishing |
| advanced-evaluation | Basic eval scaffolding (use evaluation) |
| agency-agents | Tasks not requiring specialized domain perspective, casual chat |
| agent-browser | Simple web fetch (use web_fetch), tasks not requiring browser interaction |
| agent-evolver | Existing skill covers the need, user already knows which skill to use |
| agent-memory | Real-time operations not requiring learning, one-time tasks |
| agent-safety | Non-security contexts, performance optimization, general task execution |
| ai-code-review-expert | Python-specific reviews (use beagle-python-code-review), already loaded critical-code-reviewer |
| aigc-reduce | Non-academic text, English papers (use humanizer-academic), draft not yet complete |
| android-native-dev | Flutter (use flutter-dev), React Native (use react-native-dev), iOS (use ios-application-dev), web |
| anti-hallucination | Casual chat without factual assertions, output already verified by 4-question-self-check + doubao audit |
| api-and-interface-design | Implementation details, code review, simple function signatures |
| ask-matt | Task already has clear skill match, non-engineering tasks, agent-invoked routing |
| auto-research-preloader | Tasks with confirmed knowledge (>80% confidence), simple factual queries |
| autoresearch | Single parameter tuning, manual exploration preferred, code not ready for automated experiments |
| beagle-python-code-review | Non-Python code, already loaded critical-code-reviewer or ai-code-review-expert |
| brand-docx | No saved brand profile, one-off Word edits (use minimax-docx), non-docx formats |
| brand-pptx | No saved brand profile, one-off slide edits (use pptx-pro), non-pptx formats |
| brand-xlsx | No saved brand profile, one-off spreadsheet edits (use minimax-xlsx), non-xlsx formats |
| browser-testing-with-devtools | Static page analysis, non-browser testing, simple HTML validation |
| buddy-sings | General music generation, non-buddy contexts, tasks unrelated to singing |
| chrome-extensions | 非 Chrome 平台；普通网页开发（→ modern-web-guidance / frontend-*）；浏览器自动化测试（→ browser-automation） |
| cicd-pipeline | Non-CI/CD contexts, local development setup, simple git pushes |
| cli-anything | Non-CLI tasks, GUI applications, tools already have direct API access |
| cli-hub-meta-skill | General software recommendations, non-CLI tools, programming language selection |
| code-qc | Single-check needed (ruff/mypy alone), code not yet complete, already loaded critical-code-reviewer |
| code-simplification | Code that is already clear, performance-critical code where simplification hurts, behavior changes needed |
| codebase-design | Quick code reviews, single-file analysis, codebase too small for architectural analysis |
| codebase-navigator | Simple file inspection, non-Python projects, already familiar codebase |
| context-degradation | General context-engineering concepts (use context-fundamentals) |
| context-engineering | Simple one-off tasks, no project context needed, casual conversation |
| context-fundamentals | Diagnosing an actual degradation failure (use context-degradation); token-efficiency work (use context-optimization) |
| context-optimization | Conceptual explanation of context engineering (use context-fundamentals) |
| critical-code-reviewer | Simple formatting checks, already-reviewed code, non-code reviews |
| daily-report | Formal reports/papers (use academic-writing), long-form articles (use article-writing) |
| data-extractor | Simple document reading (use office-documents), production academic precision (use docling-parser), creating documents |
| datav-dashboard | Static charts (use python-dataviz), non-dashboard visualizations, simple single-chart needs |
| debugging-and-error-recovery | Non-error scenarios, proactive optimization, feature development |
| deck-apprentice | Generating or beautifying a deck (use deck-suite / pptx-pro); only for dissecting an existing deck |
| deck-suite | Dissecting or learning from an existing deck (use deck-apprentice); only for producing decks |
| deep-research-pro | Simple lookups (use web_search), PPT output needed (use mck-ppt-design), single-source queries |
| deepseek-adapter | Skills already outputting scripts, simple text-only tasks, skills handling computation natively |
| deepseek-reasoning-boost | Simple daily tasks, casual conversation, non-DeepSeek models |
| defense-preparation | Paper not yet complete, non-defense scenarios (daily reports, interview prep) |
| dfam-check | 不做几何生成（走 cad）；非打印 / 增材问题 |
| dfm | 不做几何生成（走 cad）；非制造问题 |
| dingtalk-ai-table | Full DingTalk product operations (use dws), non-DingTalk scenarios |
| docling-parser | Simple file reading (use office-documents), low-precision 8-format scenarios (use data-extractor), creating documents |
| documentation-and-adrs | Code review, performance optimization, inline code comments |
| domain-modeling | Pure code changes without domain concepts, projects without CONTEXT.md tradition |
| doubt-driven-development | Low-stakes changes, urgent hotfixes, tasks where correctness is already verified |
| ds-vision | 像素级测量 / 帧率 → 走脚本，不是「因为模型看不见」 |
| dws | DingTalk AI table only (use dingtalk-ai-table), non-DingTalk scenarios |
| dxf | 3D 输出 → cad；非 2D 图纸场景 |
| energy-project-assessment | Single-step energy tasks (use sub-skill directly), non-energy projects |
| engineering-drawing | 3D 输出 → cad；非机械工程图场景 |
| ess-calculator | No tariff/load data, macro-level analysis only, already loaded energy-procurement for full flow |
| ess-report | No calculation results, single-page summary only |
| evaluation | LLM-as-judge, rubric calibration, evaluator-bias work (use advanced-evaluation) |
| find-skills | Tasks already covered by existing skills, one-time simple operations, creating new skills (use skill-creator) |
| flutter-dev | React Native (use react-native-dev), native Android (use android-native-dev), native iOS (use ios-application-dev), backend |
| format-thesis-docx | No template file, content-only review without format fix needed |
| frontend-design | Backend logic, simple HTML snippets, mobile apps |
| frontend-dev | Design exploration (use huashu-design), simple static pages, backend code |
| fullstack-dev | Frontend-only or backend-only tasks, simple single-service apps |
| gcode | 未装 OrcaSlicer 或非 FDM 切片场景；几何建模（→ cad） |
| gif-sticker-maker | Non-GIF media, video editing, static images without animation needs |
| git-workflow | Non-Git projects, code review (use critical-code-reviewer), CI/CD setup (use cicd-pipeline) |
| graphify | Directories without code files, quick manual review (use repo-analysis) |
| grill-with-docs | Code review, simple Q&A, no documentation output needed |
| gsap-advanced | Common plugin scenarios (covered by gsap-core/plugins), basic tweens |
| gsap-core | Timeline sequencing (use gsap-timeline), ScrollTrigger (use gsap-scrolltrigger), framework integration (use gsap-frameworks) |
| gsap-frameworks | React (use gsap-react), core tween creation, non-framework projects |
| gsap-performance | No animation performance issues, design-only changes, non-GSAP animations |
| gsap-plugins | Basic tweens/timelines, ScrollTrigger basics (covered by gsap-scrolltrigger), no premium plugin needed |
| gsap-react | Vue/Svelte (use gsap-frameworks), core tween creation, non-React projects |
| gsap-scrolltrigger | Non-scroll animations, timeline-only sequences without scroll, basic CSS scroll effects |
| gsap-timeline | Single tweens, ScrollTrigger without sequencing, simple one-shot animations |
| gsap-utils | Animation creation itself, timeline management, standard Math suffices |
| hana-plugin-creator | Tasks not involving plugin creation, simple feature requests, non-HanaAgent platforms |
| harmony-next | 写业务代码（→ harmonyos-next-dev）；架构分层与测试（→ harmonyos-practices） |
| harmonyos-development | 逐行查 API 速查（→ harmonyos-next-dev）；DevEco/hdc 实操（→ harmony-next） |
| harmonyos-next-dev | Toolchain automation (use harmony-next), spec/migration review flow (use harmonyos-development), architecture or hypium test setup (use harmonyos-practices). **主力编码库，但不要四件同时载** |
| harmonyos-practices | 新建应用或查 Kit API（→ harmonyos-next-dev）；工程配置与迁移评审（→ harmonyos-development） |
| harness-engineering | Evolutionary or population search over scaffolds (use self-improvement-loops) |
| huashu-design | Production frontend code (use frontend-design/dev), simple text layouts, brand assets already exist (use aethel-redesign) |
| humanize-chinese | English text (use humanizer-academic), non-academic/informal Chinese text, pure colloquial rewriting |
| implement | Quick single-file changes, exploration/prototyping, no specification exists (use prototype or to-prd first) |
| improve-codebase-architecture | Quick code reviews, single-file analysis, codebase too small for architectural analysis |
| incremental-implementation | Single-file quick fixes, pure research/analysis tasks, prototyping |
| intent-router | Direct skill invocation known, simple single-skill tasks, casual chat |
| ios-application-dev | Flutter (use flutter-dev), React Native (use react-native-dev), Android (use android-native-dev), web |
| kali-pentest | 未授权目标（仅授权测试）；非安全任务；纯源码审计走 trailmark / code-review-and-quality |
| lateral | 分析类工作（debug / code review / 实现）→ 走对应分析技能 |
| log-analyzer | Non-log analysis scenarios, production real-time monitoring (use with caution) |
| longi-cni-storage | Non-Longi products, general energy storage theory without product specifics |
| lora-fullstack | Non-fine-tuning tasks, inference-only, simple prompt engineering |
| mckinsey-research | Single-dimension research, simple factual Q&A, casual industry trivia |
| metacognition | Active task execution, real-time operations, non-reflective contexts |
| minimax-docx | One-off edits with no design concern, non-docx formats, simple text files |
| minimax-multimodal-toolkit | Non-MiniMax ecosystem tasks, simple text generation, non-media creation |
| minimax-music-gen | Music playback of existing files, music theory questions without generation, non-music content |
| minimax-music-playlist | Music generation, simple music recommendations, non-music preferences |
| minimax-pdf | Simple text PDFs without design concern, non-PDF formats, when brand-pptx handles the case |
| minimax-xlsx | Simple CSV/TSV (use office-documents), non-tabular data, brand-aware needs (use brand-xlsx) |
| modern-web-guidance | 后端与数据层（SQL/ORM/API 路由）；CI-CD/Docker/构建配置/语言工具链；框架专有语法（React/Vue 组件写法）；纯审美方向判断（→ aesthetic-core） |
| neo-py-test-creator | Complex mock strategy + boundary analysis needed (use sovereign-test-generator), complex dependency scenarios |
| nuwa | Directly using existing thinking frameworks, non-thinking-advisor scenarios |
| observability-and-instrumentation | Code review, local debugging, non-production environments |
| offensive-osint | 需系统化 OSINT 战役 / 框架 / 时间线 / 报告 → offensive-osint-methodology（互补：前者工具实操、后者流程框架） |
| office-documents | Format-checking needed for papers (use paper-check/format-thesis-docx), chart generation |
| office-format-analyzer | Content reading (use office-documents), simple formatting questions, non-Office formats |
| optimus-flow | Single-point optimization, simple improvements, tasks not needing full pipeline |
| paper-quality-loop | 从零撰写、纯润色、单篇文献查询 |
| perf-optimizer | No performance issues, code quality optimization only (use python-optimization-master) |
| perf-profiler | No obvious performance issues, code quality optimization only, quick informal profiling |
| plan-pipeline | Single-step tasks, already-planned work, simple ad-hoc actions |
| ponytail | Performance-critical code, complex domain logic requiring abstractions, user explicitly wants extensible architecture |
| ponytail-audit | Code review, performance optimization, feature development |
| ponytail-review | General code review, security audit, performance review |
| pptx | Creating from scratch (use pptx-pro), design beautification (use aethel-redesign), non-pptx formats |
| pptx-pro | Low-level editing (use pptx), design-only changes (use aethel-redesign), non-pptx formats |
| pptx-structure | Creating PPTs from scratch, content writing (use academic-writing) |
| precommit-setup | Already-configured projects, non-Git projects, single tool config only |
| prompt-optimizer | Generating prompts from scratch, non-AI prompt scenarios, simple instructions |
| prototype | Production code, features needing tests, question answerable on paper |
| python-code-surgeon | 单点任务（仅审查 / 仅重构 / 仅测试 / 仅性能 / 仅初始化） |
| python-dataviz | Interactive dashboards (needs Plotly/Dash), 3D geo visualization (use sc-datav), existing charts just for display |
| python-dev | Already-configured projects, non-Python projects, single tool config only |
| python-testing-patterns | Users already proficient in testing, quick test generation needed (use neo-py/sovereign) |
| quiet-musing | Simple Q&A, single-step operations, urgent decisions needing quick action |
| rag-workspace | Real-time web info (use web_search), knowledge internalization (use lora-fullstack), no local documents to search |
| react-native-dev | Flutter (use flutter-dev), native Android (use android-native-dev), native iOS (use ios-application-dev), web |
| refactor-safely | New feature development, greenfield projects, non-code restructuring |
| repo-analysis | Line-by-line code review (use critical-code-reviewer), formatting-only checks |
| resolving-merge-conflicts | Code review, merge strategy planning before conflicts, non-Git scenarios |
| resume-optimizer | 用户未提供原始简历材料 |
| rigor-guard | Casual conversation, creative exploration, tasks where strictness harms flow |
| rmtpt-export | The submission workflow (use rmtpt-publish) |
| rmtpt-publish | Exporting already-submitted articles (use rmtpt-export) |
| sc-datav | Pure 2D static charts (use python-dataviz), no geographic data scenarios |
| scrapling-official | 单页普通取文（用 web_fetch）；页面对话式交互（用 browser）；非抓取任务 |
| self-improvement-loops | Governing a single autonomous loop (use harness-engineering) |
| session-resume | Single-session tasks, real-time operations, simple Q&A |
| setup-matt-pocock-skills | Ongoing work, existing configured repos, non-repo tasks |
| shader-dev | 2D CSS animations, business UI, non-GPU visual tasks |
| shipping-and-launch | Development phase, pre-production environments, non-deployment tasks |
| skill-creator | Tasks covered by existing skills, temporary one-off tasks, non-skill-creation contexts |
| source-driven-development | Simple tasks not needing official docs, well-known patterns, experimental code |
| sovereign-test-generator | Quick test skeleton (use neo-py), non-Python code, just running existing tests |
| spec-driven-development | 需求明确的小改动；已知解法的 bug 修复；已有 spec 的功能（→ 直接 coding-harness） |
| sql-review | Non-SQL code, simple queries without optimization needs, non-database tasks |
| task-clarifier | Already-clear tasks, casual chat, simple single-step commands |
| task-forest | Single-step tasks, simple queries, completed tasks |
| tdd | Exploration/prototyping, throwaway code, already-tested codebase |
| tech-doc-writer | Blog posts and articles (use technical-blog-writing) |
| tech-spec-review | Commercial/legal terms, non-technical-spec documents, general code review, document format checking |
| technical-blog-writing | API docs, README, changelog (use tech-doc-writer) |
| template-replicator | Creating from scratch without template, simple format copying, non-Office formats |
| test-driven-development | Exploration/prototyping, already-tested codebase, quick experiments |
| thesis-research-workflow | Single literature search (use literature-review-v2), existing draft just needs polishing |
| to-issues | Creating new plans from scratch, coding without issue tracking, single-task decomposition |
| to-prd | Creating PRDs from scratch without discussion, lightweight task descriptions not needing formal spec |
| trailmark | Simple code review, non-security analysis, small codebases without complex paths |
| translation | Code translation, casual conversation translation, terminology explanation (use domain skill) |
| triage | Simple code reviews, tasks without issue tracker, casual prioritization |
| ui-ux-pro-max | Standalone design tool, creating designs directly, non-visual tasks |
| user-guide | Code generation, development tasks, agent skill documentation (use find-skills) |
| vision-analysis | Code generation, document parsing, tasks not involving images |
| web-design-guidelines | Creating new designs (use frontend-design), simple styling tweaks, non-web platforms |
| windows-diagnostics | Actually changing config / cleaning / tuning (use windows-system-maintenance); application-level errors; network-only faults |
| windows-system-maintenance | Read-only diagnostics report only (use windows-diagnostics); application-level errors; network-only faults |
| world-model | Simple tasks not needing modeling, deterministic tasks with known input-output mapping, daily decisions |

## 2026-11-12 补登（主表新增却没同步到这里的三组）

