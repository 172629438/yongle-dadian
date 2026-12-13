# 退役技能映射表（历史记录 · 不参与路由）

> 用途：当你突然找不到某个旧技能名时，来这里查它被谁取代了。
> **本表不参与路由决策**——退役技能已移出 `skills\`，物理上不可路由。
> 归档位置：`%HANAKO%\skills-archive\`
> 最后更新：2026-10-13
> ⚠️ 表中 8 项（`template-replicator` `frontend-design` `web-design-guidelines` `frontend-dev` `nuwa` `ponytail-review` `datav-dashboard` `financial-statement-analyzer`）已于 2026-10-13 复核**复归**（保留启用），行内旧判作废——详见下文「✅ 状态冲突复核结果」。

| 退役技能 | 替代 | 原因 |
|---|---|---|
| intent-router | skill-orchestrator | 引用体系已死 |
| perf-profiler | perf-optimizer | ~90% 重叠已吸收 |
| apk-reverse | unified-reverse | 整合入逆向中枢 §3.1 |
| js-reverse | unified-reverse | 整合 §3.4 |
| ida-reverse / ghidra-reverse / radare2 / go-rust-reverse | unified-reverse | 整合 §3.2 |
| dotnet-reverse | unified-reverse | 整合 §3.3 |
| mobile-reverse | unified-reverse | 整合 §3.5 |
| protocol-reverse | unified-reverse | 整合 §3.6 |
| binary-diff | unified-reverse | 整合 §3.9 |
| game-hacking / reverse-engineering-tools / game-engine-resources | unified-reverse | 整合 §3.7 |
| research-rigor | unified-reverse | 整合 §4 |
| browser-act / agent-browser | 内置 browser 工具 | 损坏 + 付费云依赖 / 二进制缺失 |
| data-extractor | docling-parser | 三层解析链最弱环 |
| dingtalk-ai-table | dws | 完全重叠 |
| template-replicator | minimax-docx Scenario C | 三重重叠 + 依赖悬空 |
| megasearch | deep-research-pro | 损坏不可恢复 |
| format-thesis-docx | 无（方法论降级） | 脚本全缺 |
| frontend-design / web-design-guidelines | aethel-redesign | 方法论被吸收 |
| frontend-dev | huashu-design | 损坏 + 能力已并入 |
| gsap-timeline / utils / frameworks / plugins / react | gsap-core | 100% 吸收 |
| gsap-scrolltrigger / gsap-performance | gsap-advanced | 100% / 95% 吸收 |
| anti-hallucination | rigor-guard | 核心已吸收 |
| implement | incremental-implementation | 16 行空壳 |
| plan-pipeline | spec-driven-development | 需求文档 + 任务拆分双写 |
| metacognition | agent-memory | 同一机制两套实现 |
| humanize-chinese / aigc-reduce | humanizer-academic | 超集覆盖 |
| debugging-and-error-recovery | diagnosing-bugs | 四步同构 |
| daily-report | work-log | 重复 |
| mck-ppt-design / pptx / pptx-structure | pptx-pro | 超集 |
| nuwa | huashu-nuwa | 同文重复 |
| dsh-ppt | deck-suite / pptx-pro / guizang-ppt-skill | 已禁用且 428 会话零使用，能力重叠；2026-10-22 归档 |
| agency-agents | huashu-nuwa | 空壳 |
| cli-anything | cli-hub-meta-skill | 损坏 + 同源 |
| ponytail-review / ponytail-audit | ponytail | 【2026-10-17 更新】曾并入本体/空壳 → 2026-10-13 复归启用 → 2026-10-17 降层：作为「纯删减视角」并入 `code-review-and-quality`，技能本体保留磁盘可读、不再启用 |
| code-quality-workflow | python-code-surgeon | 七合一全流程 |
| precommit-setup | python-dev | 配置重叠 |
| tdd | test-driven-development | 旧英文版 |
| prompt-master | prompt-optimizer | 重叠 |
| datav-dashboard | sc-datav | 整文件乱码 |
| setup-matt-pocock-skills | 归档 | 一次性脚手架 |
| critical-code-reviewer | code-review-and-quality | 对抗审查已吸收 |
| financial-statement-analyzer | financial-analysis | 子集 |
| doubao-api / doubao-tester | 无 | 豆包已彻底退役 |
| anti-bot-bypass | scrapling-official | 真浏览器反爬被 scrapling 超集覆盖 |
| apple-minimal-ui | aethel-redesign | Apple 风格已被 aethel 信号表吞并，且 aethel 支持毛玻璃、它却禁止 |
| article-extractor | web_fetch / docling-parser | 单页正文提取已被内置工具与解析链覆盖 |
| workbuddy-ppt | 无（DSH 专用） | **空壳**：正文全部依赖 DSH 内置 PPTD v2 运行时，本机无 |
| ppt-design-skill | pptx-pro | **空壳**：声明引擎 pptx-designer，本机未安装 |
| ultramath | math-modeling（方法论层面） | 数模竞赛专用流水线（含 33 篇模型库），无使用场景 |
| spec-do | task-clarifier / code-engineering | DSH spec-workflow 第 3 阶段，本机无该骨架 |
| do-review | ai-output-qa | DSH spec-workflow 第 4 阶段 |
| llm-security | agent-safety | 【2026-12-06 复归·保留启用】原判「**空壳**（4 处相对引用全缺）+ 与 agent-safety 重叠」；复核时这 4 处失效引用已被改成指向本机 agent-safety 的实际做法，「空壳」判据不再成立，且两者是深浅两层不是重复 |
| prompt-injection-review | agent-safety（Layer 3.5） | 注入面门禁已并入 |
| landify | frontend-dev / huashu-design | 单文件 landing page 生成重复 |
| skill-advisor | skill-orchestrator | 「建议却不执行」的路由职责重复 |
| database-design | sql-review | Schema/索引/迁移清单重复 |
| handoff | session-resume | 对话交接文档能力重复 |
| browser-act（残留清理） | 内置 browser 工具 | 上表已登记退役；本机残留文件于 2026-10-13 清除 |
| gsap-performance | gsap-advanced | 帧预算/合成器/GC 检测与其性能章逐字对应（2026-10-13 复核确证） |
| gsap-scrolltrigger | gsap-advanced | 注册/scrub/pin/timeline 被其滚动章全覆盖（同上） |
| android-native-dev | 无（场景排除） | 用户不涉移动 App 开发；资源完整但触发面为空（2026-10-13 复核） |
| flutter-dev | 无（场景排除） | 同上；Dart/Flutter 与用户技术栈零交集 |
| ios-application-dev | 无（场景排除） | 同上 + Xcode 仅 macOS 可用，链路不可达 |
| react-native-dev | 无（场景排除） | 同上；含 App Store/Play 上架路线，无触发面 |
| cli-anything | 无 | 核心生成器自述 HanaAgent 不可用 + 零在役引用（2026-10-13 复核） |
| minimax-multimodal-toolkit | 平台原生媒体工具 | 平台原生已含 MiniMax image-01 等 provider；mmx CLI 死链 |
| minimax-music-gen | 无（场景排除） | 明确不做音乐生成 + mmx 死链 |
| minimax-music-playlist | 无（场景排除） | 同上 + Apple Music 数据源依赖 macOS |
| browser-testing-with-devtools | 内置 browser 工具 | chrome-devtools MCP 未配置（2026-10-13 实测） |
| auto-research-preloader | 无（被质量强制项覆盖） | 「何时搜索」决策矩阵已被规则「事实必有工具支撑」+ multi-engine-search 覆盖；零引用（2026-10-13 收尾定性） |
| user-guide（2026-10-14 撤回退役·平台种子） | 无 | HanaAgent 用户说明书，文档形态错位于技能位；老用户无入门场景（2026-10-13 收尾定性）。2026-10-14 深审：属应用包种子，启动强制同步、不可移除，改按平台托管处理（见文末「平台种子技能」）|

## ✅ 状态冲突复核结果（2026-10-13 · 已完结）

对下方 33 项冲突逐项复核（**11 路并行取证**：读 SKILL.md + 目录完整性 + 依赖实测 + 在役引用交叉）。

**退役 11 个**（已入 `skills-archive\2026-10-13-skill-prune3\`）：
`gsap-performance` `gsap-scrolltrigger` `android-native-dev` `flutter-dev` `ios-application-dev`
`react-native-dev` `cli-anything` `minimax-multimodal-toolkit` `minimax-music-gen`
`minimax-music-playlist` `browser-testing-with-devtools`

**复归 23 个**（**旧账作废**——旧判「退役/退出提示」不成立，保留启用；`llm-security` 为 2026-12-06 追加）：
`frontend-design` `frontend-dev` `web-design-guidelines` `nuwa` `csharp-developer`
`context-engineering` `documentation-and-adrs` `improve-codebase-architecture` `prototype`
`quiet-musing` `world-model` `vision-assist` `datav-dashboard` `financial-statement-analyzer`
`mckinsey-research` `ponytail-review` `template-replicator` `saas-scaffolder` `shipping-and-launch`
`source-driven-development` `sql-review` `kali-pentest` `llm-security`

复归要旨（逐项证据见 `reports\技能库冲突复核-20261013.md`）：① 被在役链路引用（template-replicator→office-suite、vision-assist→ds-vision 工具表、datav-dashboard→frontend-suite、mckinsey-research→research-suite）；② 是合并**接收方**而非被并走（financial-statement-analyzer、ponytail-review）；③ 职能唯一无替代（web-design-guidelines / world-model / sql-review / nuwa 等）；④ 按需启用设计（prototype / improve-codebase-architecture / kali-pentest）；⑤ 与在役互补非重复（frontend-design 的程序化布局验证、csharp-developer 语言层 vs winui-app 框架层）。

> 核对工具：`scripts\skill_state_reconcile.py`（本轮固化）。

---

## 📜 冲突现场记录（历史 · 复核前）

下表技能**在 retired-map 旧账中已判退役 / 退出提示**，但 `extensions.skill.<name>.enabled` 显示为**启用中**。
成因：本表为 2026-09-24 判定，10-12 源端迁移 + 10-13 漏启用补齐把其中一批**复归**。
**处置：本轮只如实登记，不擅自改启用状态**；下一步逐族复核后再定。核对工具：`scripts\skill_state_reconcile.py`。

**第一组 · 旧退役表判「已移出 skills\，物理不可路由」，实际仍在且启用（11）**：
`cli-anything` `datav-dashboard` `financial-statement-analyzer` `frontend-design` `frontend-dev`
`gsap-performance` `gsap-scrolltrigger` `nuwa` `ponytail-review` `template-replicator` `web-design-guidelines`

**第二组 · 旧「退出提示」表判「不进系统提示」，实际启用中（22）**：
`android-native-dev` `browser-testing-with-devtools` `context-engineering` `csharp-developer` `documentation-and-adrs`
`flutter-dev` `improve-codebase-architecture` `ios-application-dev` `kali-pentest` `mckinsey-research`
`minimax-multimodal-toolkit` `minimax-music-gen` `minimax-music-playlist` `prototype` `quiet-musing`
`react-native-dev` `saas-scaffolder` `shipping-and-launch` `source-driven-development` `sql-review`
`vision-assist` `world-model`

> 注：`kali-pentest` 属「按需启用、默认不广告」，与冲突无关，复核时跳过。

---

## 非退役但已退出系统提示的技能（2026-09-11）

这些技能**仍保留完整文件**，只是不再进 `available_skills`（减少每轮固定 token），要用时在 `agents\hanako\config.yaml` 的 `skills.enabled` 里加回名字或移除 `disable-model-invocation`：

> ⚠️ 表中 14 项（`context-engineering` `csharp-developer` `documentation-and-adrs` `improve-codebase-architecture` `kali-pentest` `mckinsey-research` `prototype` `quiet-musing` `saas-scaffolder` `shipping-and-launch` `source-driven-development` `sql-review` `vision-assist` `world-model`）已于 2026-10-13 复核**撤销退出提示**（保留启用），详见「✅ 状态冲突复核结果」。

| 技能 | 退出原因 |
|---|---|
| flutter-dev / react-native-dev / ios-application-dev / android-native-dev | 用户技术栈为 C# WinUI3 + 鸿蒙 ArkTS + Python |
| saas-scaffolder | Next.js SaaS 脚手架，无使用场景 |
| minimax-music-gen / minimax-music-playlist | 音乐生成，无使用场景 |
| cli-hub-meta-skill（已归档 2026-10-12-asset-review） | CLI 市场浏览，平台已有 install_skill |
| 渗透测试全家桶（offensive-* 21 个 / kali-pentest / active-directory-recon-*） | 按需启用，默认不广告 |
| prototype / improve-codebase-architecture | 引擎侧标记 disable-model-invocation |
| auto-research-preloader / browser-testing-with-devtools / character-creator / context-engineering / documentation-and-adrs / mckinsey-research / quiet-musing / shipping-and-launch / skill-creator / source-driven-development / user-guide / vision-assist / world-model / csharp-developer / minimax-multimodal-toolkit / sql-review | 未列入 config.yaml 的 skills.enabled |
| subagent-driven-development | 依赖“已批准计划→逐任务派子实例→两阶段审”，与当前对话式工作流不匹配（2026-09-24 判断）；文件已修复保留，随时可启用 |
| glassmorphism / dark-saas / apple-minimal | 设计风格参考素材，轻量，需要时按需 read（2026-10-13 评估保留） |
| resume-optimizer | 简历优化，低频 |
| api-and-interface-design / observability-and-instrumentation | 已由 orchestrator 标注「按需」，保持不启用 |
| industry-research-method / company-research-method | 行业/公司研究方法论，需配套 industry_* / company_* 工具 |
| hana-app-creator | Hana v2 App 开发（5.4MB），能力独特、当前无场景（2026-10-13 评估保留） |
| ba-student-creator | 蔚蓝档案角色卡流水线，个人兴趣向 |

> 2026-10-13 收尾定性：本节中 `auto-research-preloader` / `user-guide` 两项已**转为退役**（见上方退役表）；`skill-creator` / `spec-driven-development` 经查证为在役链路的活跃协作方（hanako-skill-forge 评测环节 / code-engineering 流水线首环），**维持保留**；其余维持登记。
>
> **【2026-12-06 复核】**：`spec-driven-development` 已从本节移除——它早于 2026-11-12 就已在 config 启用并在役运行，挂在「退出系统提示」名单里会持续被 `skill_state_reconcile.py` 判为 [D] 类矛盾。同步把 `llm-security` 的退役判作废（见上方退役表行内注）。

---

## 📌 2026-10-14 深审复核注记

对本表遗留的 7 项「退出提示但磁盘无」记录逐项核实（多根搜索：skills-archive / plugins / plugin-data / vision-toolkit 等）：

- `cli-hub-meta-skill`：文件已归档至 `skills-archive\2026-10-12-asset-review\`，按「已归档」定性。
- `code-simplification`：文件已归档至 `skills-archive\2026-10-13-skill-merge\`。
- `mmx-cli`：文件已归档至 `skills-archive\2026-10-12-asset-review\`。
- `vision-skills`：落点为 `vision-toolkit\skills\vision-skills`（工具包内嵌技能，非技能库条目）。
- `ask-matt` / `fullstack-dev` / `hana-plugin-creator`：全盘未见文件，登记废止。

> 处置：上述 7 项已从本表各行的枚举中移出；`skill_state_reconcile.py` 的 [E] 类输出据此归零。核对：2026-10-14 深审。

---

## 🌱 平台种子技能（应用包 skills2set · 启动同步）

2026-10-14 深审发现：应用包（`artifacts\server\<ver>\skills2set\`）内置 6 个种子技能，**每次应用启动**经 ensureFirstRun → 种子同步逻辑强制写入 `skills\`（旧目录备份后替换，本地改动会被覆盖）。此前体系未识别此机制，曾误将 user-guide 当作普通退役技能归档（已撤回）。

治理方式：按「平台托管」处理——不尝试移除、不本地修改、对账工具豁免。

- 种子清单：`character-creator` · `hana-app-creator` · `quiet-musing` · `recipe-creator` · `skill-creator` · `user-guide`
- 证据：`skills\.seed-receipt.v1.json`（种子收据）· 5 技能 mtime 齐为 2026-10-13 10:23:01 · 应用包 `bundle\index.js` ensureFirstRun 逻辑。
- 对账影响：6 技能中未启用者不再报异常（reconcile 已读收据豁免）。
