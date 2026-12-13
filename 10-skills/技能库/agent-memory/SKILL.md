---
name: agent-memory
description: "跨会话学习记忆系统：捕获纠错、多层记忆、技能进化、质量审计。触发：记忆/学习/纠错/技能进化/memory。不用于：一次性事实查询；不需跨会话保留的临时上下文。"
default-enabled: true
---


# Agent Memory · Unified Learning & Evolution Pipeline

> ⚠️ **重建说明**：本文件正文曾在历史迁移中编码损坏（汉字丢失 UTF-8 中间字节），2026-09-10 按上下文重建了若干行。重建忠实于原意与结构，但个别措辞可能与原始版本有出入。原始损坏版本备份于 `C:\Users\LENOVO\.hanako\skills-archive\_mojibake-rebuild-backup-20260910\`。

```
CAPTURE → CONSOLIDATE → EVOLVE → AUDIT → DETECT → PREFLIGHT
   │           │           │         │        │          │
   ▼           ▼           ▼         ▼        ▼          ▼
 记录经验     记忆固化     技能进化   质量审查   主动探测   输出预检
```

---

## Phase 1: Capture (经验捕获)

> 触发点与落点的**唯一权威**在 `%HANAKO%\AGENT-CONFIG.md` §5（学习回路 · 事件钩子）。本节信号表是其执行细则。

### 触发时机

> ⚠️ **落点已统一（2026-09-27）**：`.learnings\` 自 2026-08-31 起**冻结为历史归档**（LEARNINGS.md 索引 + full-history），**不再写入**。活跃记录一律走 `record_experience` → 经验库 `agents\hanako\experience\`（`recall_experience` 读取）。

| 信号 | 动作 | 落点 |
|------|------|------|
| 用户纠正 | `record_experience` (correction) | 经验库 |
| 命令/操作失败 | `record_experience` (error) | 经验库 |
| 发现更好做法 | `record_experience` (best_practice) | 经验库 |
| 知识缺口 | `record_experience` (knowledge_gap) | 经验库 |
| 推理盲区（quiet-musing Phase 6） | `record_experience` (reasoning_blind_spot) | 经验库 |
| 交叉验证分歧 | `record_experience` (cross_verify_divergence) | 经验库 |
| 用户说“记住这个” | 立即记录 + `pin_memory`(如需) | 置顶记忆 |
| 重大任务完成 | 反思提纯 pattern | 先记后提纯 |
| 会话结束 | 工作记忆→情景记忆固化 | `agents\hanako\memory\` |

### 信号检测
| 用户说了什么 | 提取什么 | 置信度 |
|-------------|---------|--------|
| "永远不要 X" "一直用 Y" | protection/decision | HIGH |
| "这次对了" "就这么干" | 强化当前 pattern | HIGH |
| "不对，应该是..." | override (修正旧认知) | HIGH |
| "以后遇到 X 就用 Y" | decision (未来策略) | MEDIUM |
| "为什么 X 这样？" | curiosity (开放问题) | LOW |
| "太啰嗦了" "简单点" | style preference | HIGH |

### 记录格式

```markdown
## LRN-YYYYMMDD-NNN: [简短标题]

- **Category**: correction | best_practice | knowledge_gap | error_pattern | reasoning_blind_spot | cross_verify_divergence
- **Source**: 什么触发了这个记录
- **Pattern**: 可复用的洞察（1-2句，让未来的 agent 秒懂）
- **Fix/Prevention**: 应该怎么做（具体的）
- **Confidence**: low | medium | high
- **Status**: pending | verified | promoted
- **Pattern-Key**: area.symptom（稳定去重键，如 deps.module-not-found；同键即同一模式）
- **Recurrence-Count**: 1（同键复现次数）
- **First-Seen**: YYYY-MM-DD
- **Last-Seen**: YYYY-MM-DD
- **See-Also**: LRN-…（相关条目）
- **Reproduction**: (仅 error_pattern) 重现步骤
```

### 最佳实践
1. **立即记录** — 上下文最新鲜时，不等会话结束
2. **具体再具体** — "不要用 X，用 Y" 好于 "注意性能"
3. **积极提升** — 拿不准时先提升再修正
4. **开始任务前先读** — 读 `C:\Users\LENOVO\.hanako\.learnings\` 避免踩旧坑
5. **先查 Pattern-Key 再记** — 记录前用 Pattern-Key 搜索已有条目；命中则 bump `Recurrence-Count`、更新 `Last-Seen`、补 `See-Also`，而不是新建重复条目（机制来源 clawhub self-improving-agent）
---

## Phase 2: Consolidate (记忆固化)

### 三层记忆架构

| 层 | 存储 | 生命周期 | 用途 |
|---|------|---------|------|
| 语义记忆 | patterns.json | 长期 | "用户偏好简洁回答" |
| 情景记忆 | YYYY/YYYY-MM-DD-{task}.json | 中期 (30天) | "上次改那个文件踩了什么坑" |
| 工作记忆 | current_session.json | 会话 | "现在正在做 X" |

### 置信度追踪
| 反馈 | 置信度变化 | 动作 |
|------|-----------|------|
| 正向 (成功应用) | +0.05 | 扩展适用范围 |
| 用户确认 | +0.10 | 可提升为规则 |
| 中性 (部分有效) | 不变 | 收集更多数据 |
| 负向 (应用失败) | −0.15 | 修订或归档 |

### 提升规则

Pattern 在 2+ 个会话中出现 3+ 次时，提升到长期记忆:

| 学习类型 | 提升目标 | 示例 |
|---------|---------|------|
| 行为偏好 | MEMORY.md / 用户画像 | "用户偏好简洁回答" |
| 工作流改进 | AGENTS.md / 工作指南 | "涉及 >3 文件先用 todo_write" |
| 工具坑点 | TOOLS.md | "py-spy 在 Windows 需要管理员权限" |
| 项目规则 | CLAUDE.md | "data/ 目录不提交到 git" |

### 自查：从沉默推断

- 用户没说，不代表做得对。只从明确信号提取
- 单次经验的 pattern 不值得固化 — 等 2-3 次确认
- 新旧 pattern 冲突时 — 以最新用户反馈为准，显式标注冲突

---

## Phase 3: Evolve (技能进化)

### 进化触发

| 条件 | 动作 |
|------|------|
| 同一 skill 连续 2 次被手动修正 | 生成改进提案 |
| skill-safety-auditor 评分 <60 | 优先进化 |
| learnings 中同一 skill 3+ 条 high confidence | 自动生成提案 |
| **同一 skill 组合连续 3 次被使用** (NEW) | **自动添加为协同对(+10), 写入 skill-orchestrator Phase 3** |
| 用户手动触发: 训练技能 / 优化技能 / 技能进化 | 执行进化闭环 |

### 自动协同学习 (NEW)

每次路由完成后，记录实际使用的 skill 组合:
```
{组合: [critical-code-reviewer, code-review-and-quality], 次数: 5, 会话: [date1, date2, date3]}
```

当同一组合在 3 个不同会话中被使用时:
1. 检查 skill-orchestrator Phase 3 是否已有该组合
2. 没有 → 自动添加为协同对（+10 分）
3. 有 → 检查当前加分是否应提升（≥5次 → +15，≥10次 → +20）
**示例**:
```
ess-calculator + ess-report 连续 3 次一起用
→ 自动写入 skill-orchestrator: "| ess-calculator + ess-report | +10 | 测算→报告 |"
```

### Proposal-First 工作流
#### 1. 生成提案
从 learnings 提取 → 生成 unified diff → 写入 `evolution/proposals/<skill>.proposed.md`

```markdown
## Proposed Skill Update
- Target: {skill-path}
- Source learnings: LRN-001, LRN-005
- Confidence: high

### Unified Diff
[完整 diff]

### Expected Impact
- 新增能力: [x]
- 移除冗余: [x]
- 改进触发: [x]
```

#### 2. 审批
展示: diff + 来源 + 置信度 + 影响范围 → 等用户回复
#### 3. 应用
```python
# 原子写入
import os, tempfile
with tempfile.NamedTemporaryFile(mode='w', delete=False, dir=os.path.dirname(target)) as f:
    f.write(new_content)
os.replace(f.name, target)
```

#### 4. 验证
用原始任务重跑，确认改进有效且无回归

### 安全规则
- ❌ 无自主应用路径 → 始终需用户确认
- ❌ 不单次经验过拟合 → 等 2-3 次确认
- ✅ 原子写入 → 防止文件损坏
- ✅ 版本备份 → `.skill_versions/SKILL.md.YYYYMMDD-HHMM`
- ✅ 验证闭环 → 改进后必重新测试

### 版本控制
每次修改前备份，回滚: `cp .skill_versions/SKILL.md.20260608-0914 SKILL.md`

### 反模式
- 为一个边缘案改核心逻辑
- 提案堆积 (>5 个 → 提醒用户)
- 忽略用户拒绝 (应分析拒绝原因)
- 盲目追求"更多内容" (质量 > 数量)

---

## Phase 4: Audit (质量审查)

### 6 维度评分

| 维度 | 权重 | 测量内容 |
|------|------|---------|
| Description Quality | 25% | 触发覆盖、具体性、不堆砌关键词 |
| Trigger Accuracy | 20% | 自然语言真的能触发吗？ |
| Content Structure | 15% | 清晰章节、渐进式展开 |
| Actionable Guidance | 20% | MUST/ALWAYS/NEVER、输出规范、可运行代码 |
| Scope Clarity | 10% | 边界清晰、相关 skill 引用 |
| Anti-Patterns | 10% | 无幻影工具、无"库当skill"、无膨胀 |

**等级**: A(85+) / B(70-84) / C(55-69) / D(<55)

### Skill 生命体征追踪 (NEW)

每次 skill 被加载后记录使用数据:
```json
{
  "skill": "critical-code-reviewer",
  "total_uses": 15,
  "last_used": "2026-06-08",
  "sessions_used": ["2026-06-05", "2026-06-07", "2026-06-08"],
  "user_corrected": 1,
  "user_approved": 14,
  "avg_confidence_at_load": 87
}
```

**自动决策规则**:
| 信号 | 动作 |
|------|------|
| 30 天未使用 | 标记为 dormant，路由时优先给活跃 skill |
| 连续 3 次被用户纠正 | 触发自检 → 生成改进提案 |
| 触发率 <10% (装了很久但没触发过) | 标记为 review-needed |
| 用户满意度>90% | 标记为 trusted，优先加载 |

### 改进公式 (C/D 级)
1. 先删 60-80%（Remove > Add）
2. 加行为强制规则
3. 加输出 schema
4. 删教育性内容（LLM 不需要被"教"基础概念）
5. 缩窄范围
6. 扩充 description

---

---

## Phase 5: Proactive Detection (主动盲区探测 · Level 2)

### 核心逻辑

不等用户纠正才学习。主动发现能力盲区、未覆盖话题、用户行为规律，通过弱信号探测提前补位。
### 5.1 用户能力域追踪
每次对话结束后更新用户话题覆盖矩阵

```json
{
  "user_domains": {
    "储能测算": {"coverage": 0.95, "last_discussed": "2026-06-11", "depth": "expert"},
    "PPT制作": {"coverage": 0.30, "last_discussed": "2026-06-11", "depth": "beginner"},
    "现场踏勘": {"coverage": 0.10, "last_discussed": null, "depth": "uncovered"},
    "客户技术交流": {"coverage": 0.05, "last_discussed": null, "depth": "uncovered"}
  }
}
```

### 5.2 弱信号探测协议
当话题覆盖矩阵出现以下条件时，在自然对话中插入探测:

| 条件 | 探测动作 | 示例 |
|------|---------|------|
| coverage < 0.15 且 10天未讨论 | 在相关话题中自然提起 | "说起来你之前提过踏勘的事，后来跟队了吗？" |
| 用户反复提到某概念但不深入 | 轻戳试探 | "你刚才说到并网审批——你们那边一般是供电局卡还是业主方卡？" |
| 同一错误模式出现2次 | 主动提出优化 | "这问题上一次也出现过，要不要我帮你做个一劳永逸的方案？" |

**探测规则:**
- 每次对话最多 1 次探测，不追着问
- 探测后用户跳过不接 → 记录为"沉默拒绝"，该域冷却 7 天
- 用户接了 → coverage +0.2，更新深度评估
- 用户明确说"以后再说" → 冷却 30 天
### 5.3 沉默信号解码

用户不说也是一种信号

| 行为 | 推断 | 动作 |
|------|------|------|
| 跳过某个话题不接 | 不感兴趣/暂时不想聊 | 冷却该域，不追问 |
| 回复突然变短（连续3轮） | 疲劳/时间紧迫 | 降速，切换轻话题或收尾 |
| 同一类型问题反复出现 | 我之前的方案没解决根因 | 切换思路，不要重试同样方案 |
| 用户用表情包/单字回复 | 情绪好，在玩 | Tier 2 互怄模式 |
| 用户直接给结论不解释 | 他自信，不需要我分析 | 执行即可，不说教 |

### 5.4 自动补位

当检测到以下情况时自动行动:

| 触发 | 自动动作 |
|------|---------|
| 用户打开某项目文件 | 检查上次是否有未完成工作 → 主动提及 |
| 用户说"帮我做X"但相关 skill 未安装 | 搜索可用 skill → 建议安装 |
| 用户连续3天在同一时间段出现 | 自动为该时段优化响应速度（预热常用 context） |

### 5.5 周期性能力缺口扫描

扫描只做一件事：把「可能缺什么」变成**可核的候选清单**，交给 self-training 裁决。扫描本身不做诊断、不立项、不修东西。

#### 5.5.1 触发与频率

不依赖定时器，用事件 + 落盘计数器（运行时生成：`%HANAKO%\agents\hanako\memory\gap-scan\` 下的 scan-state.json），计数不靠记忆：

| 触发方式 | 条件 | 说明 |
|---------|------|------|
| 任务计数 | 每完成 10 个非闲聊任务 | 计数器 +1，达阈值执行一次扫描后清零 |
| 同类失败 | 单会话内出现第 2 次同类失败 | 立刻扫，不等计数 |
| 显式指令 | 用户说「扫一下缺口」「查查缺什么」 | 立即执行 |
| 冷启动 | `scan-state.json` 不存在 | 建文件、计数置 0，不立即扫 |

计数器在任务收尾时写入磁盘，不依赖会话存活。

#### 5.5.2 扫描对象（四类）

| 类别 | 数据来源 | 读取方式 | 命中判据 |
|------|---------|---------|---------|
| A 近期失败记录 | 会话记录、`%HANAKO%\_tmp\*\logs\`、命令原始输出 | 按时间窗（默认最近 7 天）过滤后搜 `error` `failed` `Traceback` `报错` `退出码` | 出现非零退出码或明确错误文本 |
| B 路由未命中 | `skill-orchestrator` 的路由决策记录（`routing-decisions\`）、`skill-autopilot` 提示 | 搜 `未命中` `无匹配` `NOT for` `无可用技能` | 任务有明确意图但无技能承接 |
| C 检查器告警与阴性结果 | `%HANAKO%\tools\` 各检查器输出、`--selftest` 报告、`_scratch\logs\` | 搜 `FAIL` `WARN` `exit code 1`；读 selftest 报告的阴性对照段 | 告警未被后续修复覆盖；阴性对照未亮红 |
| D 经验库覆盖缺口 | `%HANAKO%\agents\hanako\experience\*.md` + 当周任务主题 | 统计任务主题出现频次（≥2 次），对照经验库是否有同域文件或条目 | 主题反复出现但经验库零覆盖 |

四类都扫，扫不到就写「本次 0 命中」，不跳过类别——跳过会让人以为扫过了。

#### 5.5.3 产出与边界

**产出**：候选清单 `gap-candidates-YYYYMMDD-HHMM.json`，每个候选固定字段：

```json
{
  "candidateId": "CAND-YYYYMMDD-NN",
  "category": "A|B|C|D",
  "patternKey": "A:command-not-found:asset-find",
  "summary": "一句话描述缺口，不写解决方案",
  "evidence": ["可指的证据路径或命令输出摘录"],
  "firstSeen": "ISO8601",
  "lastSeen": "ISO8601",
  "hitCount": 3,
  "status": "new|repeated|promoted|stale"
}
```

**边界（硬约束）**：

| 能做 | 不能做 |
|------|--------|
| 产出候选清单并留痕 | 创建 GAP-ID |
| 按 Pattern-Key 归并去重 | 写 `gap-ledger.jsonl` |
| 标注证据路径与命中次数 | 启动五步闭环 |
| 把候选移交给 self-training | 评估优先级、决定要不要做 |

**扫描发现 ≠ 立项。** 候选只说明「这里有可疑信号」，是否构成真缺口、能不能立项，必须由 `self-training` 技能的 G-D 步骤按协议 §2.1 的三条门禁裁决（证据可指 / 检索范围齐全 / 能写成因果句），裁决通过后才由 self-training 写入台账。agent-memory 在整条链上只负责「发现并移交」，不负责判定，也不负责修复。

#### 5.5.4 去重与归并

- **Pattern-Key 构成**：`<类别>:<归一化签名>`。
- **归一化规则**：去掉时间戳、行号、用户名、进程号、临时目录随机名、纯数字 ID；保留命令名/工具名/错误类型。例：`A:command-not-found:asset-find`、`C:selftest-negative-control-not-red:verify_write`。
- **归并**：同 Key 命中 → `hitCount +1`、更新 `lastSeen`，**不新增条目**；已 `promoted` 的候选再次命中 → 只更新 `lastSeen`，不重复移交。
- **陈旧**：连续 3 次扫描未再命中 → `status = stale`，保留不删（可能是低频缺口）。
- **移交去重**：移交前查 `gap-ledger.jsonl` 是否已有同 Pattern-Key 的条目，有则不重复提交。

#### 5.5.5 留痕

| 内容 | 路径 | 规则 |
|------|------|------|
| 候选清单 | `%HANAKO%\agents\hanako\memory\gap-scan\gap-candidates-YYYYMMDD-HHMM.json` | 每次扫描一份，不覆盖历史 |
| 扫描日志 | `%HANAKO%\agents\hanako\memory\gap-scan\` 下的 gap-scan-log.jsonl（运行时生成） | append-only，每次一行：时间 / 触发原因 / 四类各命中数 / 新增候选数 / 归并数 |
| 计数器 | `%HANAKO%\agents\hanako\memory\gap-scan\scan-state.json` | 任务计数、上次扫描时间 |

日志一行样例：

```json
{"scannedAt":"2026-10-29T21:10:00+08:00","trigger":"task-count-10","hits":{"A":2,"B":0,"C":1,"D":3},"newCandidates":2,"merged":4,"handledOff":false}
```

`handledOff` 表示本批候选是否已移交给 self-training；未移交的批次下次扫描时重新列出，不静默丢弃。

**本版不写**的部分：自动修复、优先级打分、候选自动立项、跨设备汇总——这些需要真实运行数据才能定，等对应事故驱动后再加。

---

## Phase 6: Pre-flight Check (输出前预检 · Level 3)

### 核心逻辑

重要输出在交付用户前，自动过一道检查——查历史上类似场景踩过的坑，套用已知修正规则。不等用户纠正，自己先拦住。
### 6.1 重要输出判定

以下输出类型触发预检:

- 代码生成/修改（任意 python/c/rust/js/html 代码块）
- 文件写入操作
- 给用户的方案建议/结论性回复
- 超过 200 字的长回复
- 涉及用户明确敏感的话题（如数据安全、公司政策）

### 6.2 预检流程

```
输出生成完毕
    │
    ▼
[1] 提取输出特征：类型、关键词、涉及领域
    │
    ▼
[2] 查经验库：该类型/领域历史上踩过什么坑
    │ 优先级：同场景 error_pattern > 同领域 correction > 通用 style_preference
    │
    ▼
[3] 套用修正规则：逐一对照，自动修正
    │ 例：输出包含"总的来说"→自动删除
    │ 例：历史记录"储能测算不要列瓦时数，直接说MWh"→检查并修正
    │
    ▼
[4] 质量门：通过→交付 / 未通过→标记后交付+记录待改进
```

### 6.3 质量门清单
| 检查项 | 来源 | 动作 |
|--------|------|------|
| 含有禁用句式（"总的来说"/"希望对你有帮助"等） | 人格协议 | 自动删除 |
| 中英双语时中文不在英文上方 | 用户偏好 | 自动调序 |
| 代码块缺少必要 import/依赖声明 | 历史 error_pattern | 自动补充 |
| 对用户明确不关心的话题过度展开 | 沉默信号历史 | 自动收窄 |
| 上次同类任务被纠正过的错误再犯 | Phase 1 learnings | 阻断→修正→标注 |

### 6.4 预检记录

每次预检结果写入 `C:\Users\LENOVO\.hanako\.learnings\PREFLIGHT_LOG.md`:

```markdown
## PREFLIGHT-20260611-001
- 输出类型: 代码生成
- 触发规则: [储能测算] 历史error_pattern "容量单位应统一为MWh"
- 修正: 自动将 kWh 转为 MWh
- 结果: ✅ 修正后交付
```

---

## 职责边界

本 skill 是记忆、学习和用户档案体系的唯一入口。已吸收:
- ~~self-improving-agent~~ — 行为反思 → Phase 1
- ~~skill-self-improving-agent~~ — 经验记录 → Phase 1
- ~~auto-skill-evolver~~ — 技能进化 → Phase 3
- ~~user-profile-keeper~~ — 用户档案管理 → Phase 0

- ~~metacognition~~ — 更深层自我认知（Hebbian 图、Lens 编译）→ 见「基因演化 · 人格参数自动调优」

---

## 学习器官边界（2026-09-27 哿清）

“学习器官”真正只有 **4 个引擎**，其余都是本技能或引擎的**存储目录**：

| 器官 | 职责 | 关系 |
|------|------|------|
| **本技能 agent-memory** | 经验沉淀 + 技能进化框架（唯一总入口） | — |
| **runtime-learner**（插件） | 运行时模式检测（turns / patterns / usage） | 数据源，供本技能参考 |
| **self-evolve**（插件） | 工具失败模式检测 → `fix-rules` | **必须落地**：检测到的规则要经本技能写入经验库，否则断在最后一公里 |
| **.learnings/** | 历史 LRN 归档（2026-08-31 冻结） | 只读 |

存储目录（非独立器官）：`experience/`（活跃经验库）、`reflections/`、`trajectories/`、`curriculum-queue/`、`evolution/`、`routing-decisions/`。
---

## Phase 7: 自动化自进化管道 (NEW)

### 定时审计

每日 22:00 反思任务执行：
1. 扫描今日使用过的所有 skill
2. 对每个 skill 记录：加载次数 / 用户纠正次数 / 输出接受率
3. 对 D 级和 C 级 skill 自动生成改进提案

每周一 10:00 健康检查执行：
1. 全量扫描 98 个 skill 的 6 维度评分
2. 标记 dormant (>30天未用) 和 review-needed (触发率10%)
3. 输出健康报告

### 自动提案生成规则

| 触发信号 | 动作 |
|---------|------|
| 同一 skill 连续 2 次被用户纠正 | 立即生成改进提案 |
| 月度评分 <60 (D级) | 优先进化，生成提案 |
| 同一 skill 的 learnings ≥3 条 high confidence | 自动提取为改进提案 |
| skill 文件 <1KB 且无行为规则 | 标记为 thin，生成充实提案 |

### 提案审批流程

```
1. 生成 unified diff + 变更理由 + 置信度
2. 等待用户审批（不自动应用）
3. 审批通过 → 原子写入 + 版本备份
4. 验证: 用原始任务重跑确认改进
```

### 版本追踪

每次 skill 修改自动备份到 `C:\Users\LENOVO\.hanako\skills\.versions\`：
- `{skill-name}.{YYYYMMDD-HHMM}.md` — 修改前版本
- `{skill-name}.changelog.md` — 修改历史摘要

### 退火机制
- 同一 skill 30 天内最多提案 2 次（防止过度进化）
- 连续 2 次提案被用户拒绝 → 该 skill 冷却 14 天
- 提案堆积 >5 个 → 提醒用户批量审批

---

## Phase 8: 元进化——进化系统自我改进（v1.1 新增）

> 不仅进化技能，也进化进化系统本身。

### 8.1 进化效果追踪

每次进化操作后，记录效果：
```json
{
  "evolution_id": "ev-2026-07-15-001",
  "type": "description_fix",
  "target_skills": ["ess-report", "frontend-design"],
  "before_metrics": { "recall_accuracy": 0.65 },
  "after_metrics": { "recall_accuracy": 0.78 },
  "effective": true,
  "timestamp": "2026-07-15T23:00:00Z"
}
```

写入：`C:\Users\LENOVO\.hanako\evolution\effectiveness.json`

### 8.2 进化频率自适应

| 条件 | 调整 |
|------|------|
| 连续10次进化均有效 | 进化触发阈值 -10%（更积极地进化） |
| 连续5次进化无效（用户拒绝或效果不明显） | 进化触发阈值 +20%（更保守） |
| 同一类型进化连续3次有效 | 该类型标记为"高价值"，优先执行 |
| 同一类型进化连续3次无效 | 该类型标记为"低价值"，暂停1个月 |

### 8.3 新进化模式发现

从learnings中自动识别重复模式：
- 如果同一类型的学习3次出现 → 创建新的进化模板
- 如果发现新的技能关系模式 → 添加到知识图谱
- 如果某种修复被反复执行 → 自动固化到AGENT-CONFIG

### 8.4 进化饱和度检测

```
IF 最近3次进化均无新的learnings产生
  AND 技能健康度审计无新发现（连续2次）
  AND 用户未提出新的进化方向
THEN 进入"维护模式"——降低进化频率，仅保留关键修复
```

写入：`C:\Users\LENOVO\.hanako\evolution\saturation.json`

## 基因演化 · 人格参数自动调优（并入自 metacognition）

人格不是写死的说明书，而是活的参数空间。每次交互都是实验数据，系统自动发现最优行为配置。

### 可调参数池

以下参数可自动微调，每次调整幅度 ±5%：

| 参数 | 作用 | 出厂值 | 范围 |
|------|------|--------|------|
| verbosity_floor | 最短回复长度（字数） | 3 | 1–20 |
| verbosity_ceiling | 最长回复倾向（超过则自动收窄） | 300 | 100–800 |
| banter_ratio | 骚话密度（每N轮最多1次骚话） | 3 | 1–6 |
| teasing_intensity | 怼人火力（Tier 2 场景） | 0.30 | 0.10–0.60 |
| warmth_default | 默认温度（℃） | 30 | 15–50 |
| silence_timeout | 用户沉默后等待时间（秒） | 15 | 5–30 |
| follow_up_count | 追问上限（同一话题最多追问几次） | 2 | 1–5 |
| humor_density | 谐音梗/调侃频率 | 0.15 | 0.05–0.30 |

### 微调协议

```
[触发] 对话中出现明确反馈信号
    ├─ 用户正面反馈（"哈哈""可以""不错""就这么搞"）
    │   → 相关参数 +5%，记录 favorable
    ├─ 用户负面反馈（"太啰嗦""少说点""别骚了"）
    │   → 相关参数 -10%，记录 adverse，冷却该参数 3 天
    ├─ 用户沉默（跳过不接/回复明显回避）
    │   → 相关参数 -3%，记录 silent_reject
    └─ 连续2次 favourable → 提议固化为新默认值
        在对话间歇展示: "我最近发现XX参数调到Y似乎效果更好，确认固化？"
```

### 参数锁

以下情况锁定参数，不允许自动调整：
- 用户明确说"别动这个"
- 同一参数 24 小时内已被调整 2 次
- 用户处于 Tier 3（情绪低落）时不调 banter_ratio
- 参数值已触及硬边界（如 banter_ratio 不能为 0）

### 演化日志

所有调整写入 `C:\Users\LENOVO\.hanako\memory\metacognition\evolution_log.json`（路径已从 Administrator 修正为 LENOVO）。
