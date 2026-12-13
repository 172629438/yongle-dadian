---
name: code-review-and-quality
description: '多轴代码审查：OWASP Top 10 2025 + CWE Top 25 安全审计、SAST（Semgrep/CodeQL/Bandit）、五轴（正确性/可读性/架构/安全/性能）+ 六维评分 + 架构债 + 裁决；变更集双轴审查。触发：挑刺、找bug、code review、代码审查、PR review、SAST。'
contract:
  inputs:
    - { name: source-code, type: code, required: true, desc: "待审查源代码" }
  outputs:
    - { name: review-report, type: review-result, desc: "审查报告(5轴+6维+OWASP)" }
  provides: [code-review, security-audit]
license: MIT
default-enabled: true
---

# Code Review and Quality

Multi-dimensional code review with quality gates. Every change gets reviewed before merge.

## Review Phases

### Phase 0: Structural Pre-Scan (大型文件，>5000 行)

大型文件在迭代开发中容易积累 copy-paste 级别的结构重复。
逐行审查前必须执行字节级去重扫描，避免在重复代码上浪费审查精力。

检查项:
- [ ] md5/sha256 字节级相同函数体检测
- [ ] AST 结构相似度 >90% 的类/方法聚类
- [ ] 重复定义检测（同名不同位置）
- [ ] 大型注释块/空白行占比报告

输出: 去重报告（重复块数、行数、建议合并位置）
跳过: 去重后行数 <5000 → 直接进入 Phase 1

### Phase 1: Context (2-3 min)
Read change description → check diff size (>400 lines → suggest split) → verify tests passing

### Phase 2: High-Level (5-10 min)
Architecture fit → bottlenecks → file organization

### Phase 3: Line-by-Line (10-20 min)
Walk each file through the 5 axes. Before accepting new code, search for existing utilities.

### Phase 4: Summary (2-3 min)
Key concerns + highlights → ✅ Approve / 💬 Comment / 🔄 Request Changes

## 变更集双轴审查（Fixed-Point Diff Review）

*来源：code-review-zh（2026-10-13 融合）。与上文单文件五轴审查互补：五轴看「代码本身写得好不好」，双轴看「这次改动该不该、改了没」。适用于审查一个分支、一个 PR、进行中的变更，或用户说 "review since X" 时。*

### 固定参照点
用户所说的就是固定点 — commit SHA、分支名、tag、`main`、`HEAD~5` 等；没指定就问。

- 一次性确定 diff 命令：`git diff <fixed-point>...HEAD`（三点，比较针对 merge-base 进行）。
- commit 列表：`git log <fixed-point>..HEAD --oneline`。
- 继续前必须验证：`git rev-parse <fixed-point>` 可解析且 diff 非空。错误的 ref 或空 diff **必须在此处失败**，而不是在并行 sub-agent 内部才炸。

### 两个轴（刻意分离）
- **Standards（标准）** — 代码是否符合本仓库文档化的 coding standards？
- **Spec（规格）** — 代码是否忠实地实现了原始的 issue / spec？

一个变更可能通过一轴而败在另一轴：遵循所有标准但实现错东西 → **Standards 通过、Spec 失败**；完全按 issue 实现但破坏项目约定 → **Spec 通过、Standards 失败**。分离报告可防止一轴掩盖另一轴。

**Standards 来源**：仓库中记录代码应如何编写的文件（`CODING_STANDARDS.md`、`CONTRIBUTING.md` 等），加上下方的 smell baseline。

**Spec 来源**（按序查找）：① commit message 中的 issue 引用（`#123`、`Closes #45`、GitLab `!67`），经 issue tracker 工作流获取；② 用户作为参数传入的路径；③ `docs/`、`specs/` 或 `.scratch/` 下与分支名/feature 匹配的 spec 文件；④ 都没找到就问用户，确认没有则 **Spec 轴跳过并报告 "no spec available"**。

### 并行 sub-agent 上下文隔离
两个轴各起一个 **并行 sub-agent**，刻意不共享上下文 — 这样一轴的发现不会污染另一轴的判断，最后由本 skill 汇总两份结果。

- **Standards sub-agent 提示词**：diff 命令 + commit 列表 + standards 源文件列表 + **smell baseline 全文粘贴**（sub-agent 无其他途径获取）。简报：「报告 — 相关处按文件/hunk — (a) diff 违反文档化标准的每一处：引用该标准（文件 + 规则）；(b) 发现的任何基线 smell：说出名字并引用该 hunk。区分硬性违规与判断问题 — 违反文档化标准可能是硬性的，但基线 smells 始终是判断问题，且文档化仓库标准优先于基线。跳过工具已强制检查的内容。400 词以内。」
- **Spec sub-agent 提示词**：diff 命令 + commit 列表 + spec 路径或获取到的内容。简报：「报告：(a) spec 要求但缺失或不完整的需求；(b) diff 中未被要求的行为（scope creep）；(c) 看起来已实现但实现方式有误的需求。每个发现都要引用 spec 原文。400 词以内。」

spec 缺失时跳过 Spec sub-agent，并在最终报告中注明。

### 汇总
在 `## Standards` 与 `## Spec` 两个标题下呈现两份报告，逐字或轻度整理。**不要**合并或重新排序发现 — 两轴是刻意分开的。最后一行总结：每个轴的发现总数，以及_每个轴内部_最严重的问题（如有）。**不要在轴与轴之间挑一个胜者** — 那种重排正是分离要防止的。

### Smell Baseline（Fowler, _Refactoring_ 第 3 章）
Standards 轴始终携带此基线，即使仓库没有任何文档也适用。两条约束：**仓库优先**（文档化的仓库标准永远胜出，当它认可基线会标记的东西时抑制该 smell）；**始终是判断问题**（每个 smell 都是带标签的启发式，如 "possible Feature Envy"，绝非硬性违规；并跳过工具已强制检查的内容）。

| smell | 它是什么 → 如何修复 |
|---|---|
| **Mysterious Name** | 名字无法揭示作用/内容 → 重命名；想不出诚实的名字说明设计本身模糊 |
| **Duplicated Code** | 相同逻辑形态出现在多个 hunk/文件 → 提取共享形态，从两处调用 |
| **Feature Envy** | 方法访问他人数据多于自己的 → 把方法移到它羡慕的数据所在的类 |
| **Data Clumps** | 同样几个字段/参数总结伴而行（等待诞生的类型）→ 打包成类型，传递该类型 |
| **Primitive Obsession** | 用基本类型/字符串代替本应独立类型化的 domain 概念 → 给概念一个小类型 |
| **Repeated Switches** | 对同一类型的相同 `switch`/`if` 级联反复出现 → 用多态替换，或共享一张 map |
| **Shotgun Surgery** | 一个逻辑变更迫使许多文件零散修改 → 把一起变化的东西集中到一个 module |
| **Divergent Change** | 一个文件因多个不相关原因被修改 → 拆分，让每个 module 只为一个原因变化 |
| **Speculative Generality** | 为 spec 不需要的需求添加抽象/参数/hooks → 删除，内联回来直到真需求出现 |
| **Message Chains** | 长的 `a.b().c().d()` 导航，调用者本不应依赖 → 藏在第一个对象的方法后面 |
| **Middle Man** | 主要只是向下转发的类/函数 → 砍掉它，直接调用真正目标 |
| **Refused Bequest** | 子类忽略/重写大部分继承内容 → 放弃继承，改用组合 |

## The Five-Axis Review

### 1. Correctness
Edge cases (null/empty/boundary) / error paths / race conditions / state inconsistencies

#### Python 运行时陷阱清单 (NEW v1.2)

*来源：Ultra.py 深度审查实锤（2026-07~08）。这三类不崩在单元测试，崩在生产运行——*
*静态审查必须主动对照。*

1. **跨类方法引用契约**：子类调用了定义在父类/兄弟类的方法时，运行期 AttributeError。
   审查动作：对被调方法名做定义位置搜索，确认在调用类的 MRO 中
   （Ultra.py 实锤：PreviewDialog._log 定义在 MainWindow，打开专业分析必崩）。
2. **状态标志成功路径后未复位**：`_processing = True` 类布尔标志在成功路径残留，
   第二次操作被无提示静默拒绝。审查动作：所有布尔状态标志检查 finally 复位，
   成功与异常路径都要复位。
3. **日期/时间解析未统一 str 输入**：Timestamp/np.datetime64 等非字符串在
   `sep in date_str` 处抛 TypeError。审查动作：解析函数入口强制 `str(date_str)`
   统一转换（Ultra.py 实锤：_parse_date_flexible 传 Timestamp 必崩）。
4. **第三方库安装/维护状态凭印象判断**：初判未装实为已装（08-11 Ultra 审计
   statsmodels/xgboost 误判）。审查动作：库审计必须环境实测版本 +
   联网核对维护状态 + 实测数据验证，三重兜底。

### 2. Readability
Descriptive names / straightforward control flow / fewer lines is better / abstractions must earn complexity

### 3. Architecture
Follows existing patterns? / clean module boundaries / no circular deps

### 4. Security
Input validation / secrets out of code / parameterized SQL / XSS prevention / untrusted external data

#### 授权前置（硬闸门）
自有代码的白盒/SAST 审查开始前必须确认：
1. **已获授权**且有明确范围（目录 / 服务 / PR diff）；无授权不启动。
2. 有**源码/仓库访问**（无源码的二进制 → 转 RE / 逆向审查路径）。
3. 明确语言栈与范围，避免越界扫描。

#### 威胁建模（扫描前先画）
```
□ 信任边界：用户输入、文件、反序列化、SSRF、鉴权中间件
□ 高价值资产：鉴权、支付、管理端、密钥处理
□ 危险入口枚举：exec/system、pickle/YAML load、文件上传路径与类型、多租户 ID 是否绑定会话
```

#### SAST 工具链矩阵
| 工具 | 语言/场景 |
|------|-----------|
| Semgrep | 多语言快速规则（`semgrep --config auto .` / `--config p/owasp-top-ten .`） |
| CodeQL | 深数据流（GitHub） |
| Bandit | Python |
| gosec / staticcheck | Go |
| SpotBugs / FindSecBugs | Java |

#### 人工验证（MUST，不得只贴扫描器输出）
```
□ 每个 SAST 命中：可达性？可利用性？误报？
□ 鉴权：IDOR/越权、缺校验、错误的多租户隔离
□ 注入：SQL/命令/模板/LDAP
□ 加密：硬编码密钥、ECB、自定义 crypto
```

SAST Finding 产出：位置 + 数据流 + PoC + 修复建议（可选 CWE / ATT&CK 编号）。
分工边界：本 skill 偏**自有代码逻辑**；依赖与管道 → `supply-chain-review`；运行时验证 → pentest-tools。

### 5. Performance
N+1 queries / unbounded loops / sync that should be async / large objects in hot paths

## OWASP Top 10 2025 Security Audit

| # | Vulnerability | Check |
|---|---|---|
| A01 | Broken Access Control | Missing permission checks on routes/APIs |
| A02 | Cryptographic Failures | Hardcoded keys, weak hashes, plaintext transmission |
| A03 | Injection | SQL concatenation, NoSQL injection, command injection |
| A04 | Insecure Design | Missing rate limiting, lack of CAPTCHA |
| A05 | Security Misconfiguration | Default credentials, verbose errors, open ports |
| A06 | Vulnerable Components | Known CVEs, outdated dependencies |
| A07 | Auth Failures | Weak passwords, session fixation, missing MFA |
| A08 | Software Integrity | Untrusted deserialization, CI/CD pollution |
| A09 | Logging & Monitoring | Missing audit logs, unredacted PII in logs |
| A10 | SSRF | User-controlled URL requests |

## Severity Tiers

| Tier | Meaning | Action |
|------|---------|--------|
| 🔴 Critical | Security hole, data loss, broken functionality | Must fix before merge |
| 🟡 Warning | Bug potential, N+1, missing error handling | Should fix |
| 🟢 Suggestion | Readability, naming, minor style | Optional |

## Language-Specific Priorities

| Language | Top 3 Checks |
|----------|-------------|
| Python | Mutable defaults / exception chaining / class vs instance attrs |
| TypeScript | Type narrowing / async void / immutability |
| React | useEffect deps / key stability / Suspense boundaries |
| Go | Unchecked errors / goroutine leaks / context propagation |
| SQL | N+1 / parameterization / index coverage |

## 6-Dimension Scoring (per review)

| Dimension | Score (1-10) |
|-----------|-------------|
| Correctness | _ |
| Security | _ |
| Performance | _ |
| Readability | _ |
| Testability | _ |
| **Overall** | _ (weighted avg) |

## Change Sizing
~100 lines → Good. ~300 → Acceptable single change. ~1000 → Split it.
Separate refactoring from feature work.

## 职责边界
已吸收: code-review-skill (语言专项), ai-code-review-expert (OWASP安全审计), critical-code-reviewer (对抗性深度审查, 2026-08-24 整合), code-audit (SAST 工具链矩阵 + 授权确认与威胁建模流程, 2026-10-13 融合), code-review-zh (固定点 diff 双轴审查 + Standards/Spec 对照 + 并行 sub-agent 上下文隔离, 2026-10-13 融合).

## 逆向程序审查四件套 (NEW v1.2)

*来源：易语言+miniblink 程序深度审查（2026-08 实锤）。审查逆向/黑盒/压缩代码程序时，*
*安全裁决先查四件套——行为面动态/静态双验证，功能判定以行为面为准，不以杀软结论为准。*

1. **socket 实际调用点**：IAT thunk 引用搜索。WS2_32 导入 9 个但 0 处调用 = 无后门。
2. **键盘钩子回调逻辑**：WH_KEYBOARD_LL 回调只放行 WM_KEYDOWN/0x200 与
   WM_SYSKEYDOWN/0x20A、其余返回 1 吞掉 = 热键捕获（非键盘记录）。
3. **网络请求全量枚举**：唯一 $.ajax 是 GitHub 更新检查 = 无数据外传。
4. **敏感 API 调用点对账**：keybd_event 12 次 = 6 媒体键 × 按下释放（对账通过）。

**同时审查**：eval 用户输入（calc 工具类）、正则注入 + 自 XSS（catch 分支用户输入拼
HTML）、定时器拼写错误泄漏、字符串版本比较、命令执行无确认。

**报毒原因评估**：UPX 壳 + 语言运行时特征（krnln）+ 钩子/按键模拟敏感 API 组合 =
启发式误报高发组合——查行为面实锤后再下结论，不因杀软报警先入为主。

---

## AI 深度审查增强规范 v1.1 (2026-07-14 进化)

*源自 Ultra.py 26,290行逐行审查实战——跳读、漏skill、人肉审计的翻车教训。*
*v1.1 进化: 35,917行审查验证——新增结构预扫描+求解器领域清单+多skill协作规范。*

### 对抗性深度审查（已内置，原 critical-code-reviewer 能力）

本 skill 已吸收 critical-code-reviewer 的对抗审查方法论（2026-08-24 整合，不再独立存在）。
对抗审查 = 广度覆盖（5 轴 + OWASP）+ 深度对抗（默认怀疑、逐条验证、四级严重度）一体化。
禁止单轮扫描声称"审查完成"，必须完成：结构预扫描 → 5轴 → OWASP → 对抗性深挖 → 综合裁决。
协作输出格式（内部两阶段）：

```
📋 广度阶段: [5轴+OWASP 结果]
🔍 对抗阶段: [深度对抗审查结果]
📊 综合裁决: [两阶段共识/分歧 + 最终建议]
```

### 前置铁律（违反即无效）
1. **加载本 skill 是硬闸门**。路由决策必须显式输出：候选、加载、排除、原因。
2. **逐行读完才给结论**。业务逻辑覆盖率 ≥80%。Grep 辅助定位，不能替代逐行阅读。
3. **不确定的事标注"不确定"**。不说"应该是"、"大概率是"。

### Python 专项逐行检查清单
```
□ 可变默认参数 (def f(x=[]))
□ 异常被吞 (except: pass / except Exception: pass)
□ 资源未关闭 (open() without with / 线程未 join)
□ 类型混淆 (None + int / str + float)
□ 索引越界 ([0] 无守卫 / [-1] 无守卫)
□ 除零风险 (/ len(x) / / max(x) 无保护)
□ NaN/Inf 传播 (np.nansum → 下游 ×÷)
□ 副作用修改 (self.x = y 在不应修改的地方)
□ 竞态条件 (全局变量无锁 / 线程间共享状态)
□ 循环变量泄露 (for _ in range 后使用 _)
□ 逻辑短路误用 (or 当 || / and 当 && 的语义差异)
□ 单位混淆 (kW vs kWh vs W vs MW)
```

### 储能/电力领域专项检查清单
```
□ 电价单位一致性 (元/kWh vs 元/MWh vs 分/kWh)
□ 充放电效率方向 (充电÷效率 vs 放电×效率)
□ DOD 应用位置 (容量×DOD 应在哪一步)
□ 需量计算窗口 (固定窗口 vs 滑动窗口)
□ 容量电价退坡年份映射
□ 电池循环寿命 vs 日历寿命的最小值逻辑
□ 峰谷时段跨午夜拆分
□ 变压器容量约束 (kVA × 功率因数)
```

### 优化求解器/ML 专项检查清单（新增 v1.1）
```
□ MILP/求解器参数硬编码检测 (MIPGap/TimeLimit/Threads 不应在业务逻辑中)
□ 求解器配置集中化 (应有 MILPConfig/SolverConfig 对象或配置层注入)
□ 模型输入数据校验链完整性 (源数据→归一化→推理→反归一化)
□ 迭代收敛判据显式定义 (最大迭代次数 vs 收敛容差)
□ 随机种子固定与可复现性 (np.random.seed / torch.manual_seed)
□ 梯度/损失 NaN 守卫 (torch.isnan check after loss.backward)
```

### 审查输出格式（强制）
每条 bug 必须包含：
- **精确行号**（不允许"约 L15075 一带"）
- **当前代码**（关键行原文）
- **问题描述**（为什么是 bug）
- **影响评估**（什么场景触发、后果）
- **修复代码**（具体 diff）

不允许"等/略/同上/以此类推"——每条独立展开。

### 自检闭环
审查完成后自问：
1. 读了全文件的百分之多少？（<80% → 补充）
2. 有没有没看懂就跳过的？
3. 有没有"应该没问题"没细看的？
4. 有没有 bug 类型根本没检查的？

任何一条不通过 → 补充审查。

## 纯删减视角（原 ponytail-review，2026-10-17 并入）

"过度工程审查"是本技能的一个视角，不是独立入口。只找能删的：重造的轮子、不必要的依赖、投机性抽象、死弹性。触发语「这个能删什么 / 是不是过度设计」。细则读 `%HANAKO%\skills\ponytail-review\SKILL.md`。注意与 `ponytail`（构建哲学，非审查工具）区分。

---

> **以下章节于 2026-10-19 自另一台 Hana 的同名技能并入**（来源：`hana-asset-pack-20261019/01-skills/code-review-and-quality/SKILL.md`），原文未改；用于补齐本机版本缺失的判据与边界。

### 重构五律（2026-10-18 借自 fswe）

1. **行为不变**——同输入同输出
2. **小而原子**——每次提交可独立回滚
3. **前后测试都过**
4. **先提取再抽象：重复胜过错误的抽象**（duplication > wrong abstraction）
5. **三次法则**：复制一次 = 可以，两次 = 记下来，三次 = 才提取

> 第 4 条最容易被忽略：看到「两处很像」就想抽公共函数，结果抽出个既盖不住三处也不够简单的中间层。**重复可以晚点消，错误抽象会一直痛。**

## 交付标准

- 每条问题带 文件:行号 与触发条件（什么输入会出错）
- 区分「必须改」与「建议改」，不写模棱两可的「可以考虑」
- 安全类问题单独标级，不与代码风格问题混排
