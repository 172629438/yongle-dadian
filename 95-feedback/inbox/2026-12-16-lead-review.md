> 审查员：lead · 审查时间：2026-12-16 01:13:52（UTC+8） · commit 705562f1 · 六面全审

<!-- 本文件为原创 · 外部审查报告 · lead · 2026-12-16 -->

# 全面审查报告 · lead · 2026-12-16

## 总判断

**这个库的骨架是真的，自证也是真的跑了**：`python tools/run_all.py` 四件全绿；`reading_ledger.py init` 建出 10,258 条记录的账本；`agent_route_check.py --skills-dir 10-skills/技能库` 返回 `ROUTE: OK`（994/994 技能、348 个引用技能齐全、frontmatter 994/994）；`agent_install --verify` 返回 994/994；链接检查 1,463 处、缺失 0 处。这些我都亲眼跑过。

但**还不是「已全部脱敏、数字现算、可以对外」的状态**。可复现的反例集中在四个根因：

1. 全量补录段的二次脱敏实际上没做，头注/README/CONTRIBUTING 却已写成「全部剔除 / 三重全绿 / 已按公开标准整理」；
2. 多处数字是旧版本残留，未随 12-13 全量补录和 12-14/15 加文件同步；
3. `agent_reconcile` 的哈希对账把 384 个相同技能误报成 DIFF；
4. 自证脚本有两个可复现的卫生问题：`verify_claim.py` 会在仓库根写 `logs/`；`stats.py` 的全量检查单条引用都做一次全库 rglob，本次跑了 60 分钟仍没结束。

公开前至少先处理 **R-01（P0）** 与 **R-02~R-06（P1）**；其余是 P2/P3 的准确性与工具卫生。

---

## 基线（本机、可复算）

- 克隆位置：`%USERPROFILE%\.lead\tmp\review-yongle-dadian-20261216\yongle-dadian`（系统没有 git，使用临时 MinGit 2.56.1 克隆）
- `git rev-parse --short HEAD` = **705562f1**；`git log -1` 的提交时间 = 2026-12-15T22:35:10+08:00；当前分支 `master`
- 开始审查与交稿前（写入本报告之前）`git status --porcelain` 均为空。中途 `verify_claim` 生成的 `logs/`（见 R-10）已只删除我自己生成的那一个目录，工作树恢复干净。写入本报告后，未跟踪项只有本报告 `95-feedback/inbox/2026-12-16-lead-review.md` 一个（交付物本身）；未改任何既有文件。
- `python tools/run_all.py`：exit 0，四件全绿；`PASS 8 项检查通过，0 条提示`。关键数字：`{"scanned": 219, "path": 0, "secret": 0, "block_kw": 0, "info_kw": 141, "ext_scanned": 16993, "ext_secret": 929}`；`{"links_checked": 1463, "links_missing": 0, "links_byname": 397, "dirs_without_readme": 0, "files_checked": 205, "files_without_source": 0}`；`DEADREF: 0`。`reading_ledger.py init` 建账后重跑 `run_all` 仍 exit 0。
- `python tools/reading_ledger.py init` → `账本已建：10258 个 md`；`L1: 183` / `L2: 2006` / `L3: 8069`。
- `verify_claim.py --self-test` → 自检 5/5 通过；`verify_write.py --selftest` → `SELFTEST: ALL PASS`；`reader-kit/selftest.py` → 8 项 [OK]；`check_tools_refs.py` → 存在 2005 处、缺失 0 处；`check_cutlist.py` → 未归类 0 条。
- `agent_route_check.py --skills-dir 10-skills/技能库` → `ROUTE: OK`（[1] 994/994；[2] 路由引擎在位（references 8 份 md）；[3] 348 个 · 缺 0；[4] frontmatter 994/994）。
- `agent_install.py --skills-dir 10-skills/技能库 --verify` → `VERIFY: OK —— 994/994 个技能都在`。
- 外部抽样：从 `README.md` / `INDEX.md` / `00-START.md` / `00-必修课.md` / `QUICKSTART.md` / `00-一键学习.md` 随机抽 20 条本库引用 → 20/20 可解析；`20-experience/动作索引.md` 表格中 175 条代码引用 → 175/175 在它指明的源文件里找到。
- **`python tools/stats.py --json` 从 00:13:35 开始跑，到 01:13:48（60 分钟 13 秒）仍未结束，被我终止**（输出文件为空；同版本记录在 `90-meta/audit-log.md:41` 也写过「约 50 分钟」）。因此本报告的大数用我自己的独立计数与脚本内置 `count_entries()` 复算，未引用 `stats.py` 的完整 stdout。

## 六面结论

| 面 | 结论 | 问题数 | 结论依据 |
|---|---|---:|---|
| 覆盖 | 通过 | 0 | 六类都在：`01-core`/`40-methods`/`60-patterns`/`70-external` 方法层；`20-experience` 经验层；`10-skills/技能库` 994 技能；`30-tools` 与 `tools` 工具层；`30-tools/工具链.md` 四条链；`40-methods/记忆模板.md` 五张表。数量逐类核过 |
| 准确 | 需修 | 6 | `link_check` 1463 处 0 缺、20 条抽样 20/20；但多处**数字声明与实物不符**（R-03/R-05/R-08/R-09/R-13/R-14） |
| 可执行 | 需修 | 4 | 主路径实跑通过（run_all、route_check、verify_claim/verify_write 自检、selfdrive、reader-kit）；但 `agent_reconcile` 结果错（R-02）、`verify_claim` 弄脏工作树（R-10）、hook 可执行位/解释器（R-11）、`stats.py` 慢到跑不完（R-12） |
| 自洽 | 需修 | 4 | 经验条数多口径并存（R-04）、审查指南对 `--report` 自相矛盾（R-06）、严重度定义两处冲突（R-15）、新增审查文件会让 selfcheck 失败（R-16） |
| 脱敏 | **不通过** | 1 | `sanitize_check` 三重显示 0，但手工核见 P0 脱敏声明与正文矛盾（R-01） |
| 结构 | 基本通过 | 1 | 顶层目录 README 无缺失，`00-START.md` 可走；但 `40-methods` 索引重复一行（R-07） |

问题按严重度：**P0 ×1、P1 ×6、P2 ×8、P3 ×1**。

---

## 问题清单

### R-01 · P0 · 脱敏声明与实际正文相反（安全与逆向经验）

**位置**：`20-experience/安全与逆向.md:6`（并见 `:13`、`:78`、`:86`、`:92`、`:94`、`:96`、`:112-118`）；对照 `20-experience/README.md:23`、`INDEX.md:50`、`README.md:262`、`CONTRIBUTING.md:68`

**问题**：文件头、索引和 README 都写「具体目标（IP/端口/账号/令牌/平台名/站点名）全部剔除」「全部经过三重脱敏」「公开门槛脱敏已绿」；但该文件的全量补录段实际仍保留内网网段/主机尾号、Redis 端口、设备数量、平台名、真实站点 API 地址、默认账号以及硬编码密钥/请求头 token 的描述。

**证据**：
- `20-experience/安全与逆向.md:6`：`脱敏：具体目标（IP/端口/账号/令牌/平台名/站点名）全部剔除；只保留方法论层面的判据`；`:13` 又写「真实内网拓扑、平台漏洞细节、站点抓取令牌，一律不落库」。
- 同文件 `:92`：`Redis 未授权访问是最大战果：.63:6379 protected-mode no + 无密码，15725 个 EMS key … 内网主机发现用 socket 并发扫 172.16.255.0/24 常见端口。`；`:94` 含 `System:2002` + `TRADE_ID:…` 形式的请求头、硬编码 AES 密钥的描述与「测试站 490 站点」；`:96` 写默认账号/ThingsBoard 版本；`:112-113` 写 `http://www.17yy.com/e/payapi/vip_ajax.php`；`:118` 写 `7k7k` 域名。
- 同文件 `:78` 自述「项目名保留（公开前统一二次脱敏）」——说明这一步还没做；但 `README.md:262` 写「全部经过三重脱敏」，`CONTRIBUTING.md:68` 写「脱敏报告齐备（三重检查全部 0 命中）— 已绿」，`INDEX.md:50` 写「已剔除全部具体目标与凭据」。
- 核实方式：逐行 `read` 该文件；用 `sanitize_check.py` 复跑为 `path 0 / secret 0 / block_kw 0`，说明脚本的现有模式查不到「内网 IP/域名/平台细节」这一类（`SECRET_PATTERNS` 里没有 IP，`BLOCK_KW` 只有 5 个词）。

**影响**：任何按 README/CONTRIBUTING 相信「可以公开」的人，都会把这些旧项目内网地址、平台漏洞细节和凭据型信息当作已脱敏内容；这正是本库自己定义的 P0「脱敏遗漏」。也是 `README.md`/`CONTRIBUTING.md` 的事实性错误。

**建议**：把全量补录段做真正的二次脱敏（内网地址/端口/平台名/站点名/账号/密钥/令牌一律换占位符；保留「教训」但去掉可定位对象）；在完成之前，把头注、`INDEX.md:50`、`20-experience/README.md:23` 与公开门槛的「已绿」改成「未二次脱敏（私有）」；给 `sanitize_check.py` 补 IP/域名/端口/常见平台名的候选扫描（哪怕单列为人工复核）。

**严重度**：P0

---

### R-02 · P1 · `agent_reconcile` 把 384 个相同技能误判为 DIFF（manifest 哈希与当前文件不一致）

**位置**：`tools/agent_reconcile.py:62-65`；`10-skills/技能库/_manifest.json:44`；参照 `00-融合升级.md:55`

**问题**：对账时用 `_manifest.json` 的 `skill_md_sha256` 与目标 `SKILL.md` 比较；但该哈希来自**源仓 CRLF 文件**，而本库 `.gitattributes` 规定 LF。523 个非空哈希里有 384 个与当前库文件不一致。结果是对**本库自己**的 `10-skills/技能库` 做对账都会报大量 DIFF。

**证据**：
- 实跑 `python tools/agent_reconcile.py --skills-dir "10-skills\技能库"` → `NEW 0 · SAME 610 · DIFF 384 · LOCAL 0`；对一个完全相同的目录，SAME 应为 994。
- `_manifest.json:44` 中 `academic-deep-research` 的 `skill_md_sha256` 为 `03ae1d67b35820b3`。该值等于 Hana-home 源文件（96 个 CRLF）的 SHA-256 前 16 位；库内 LF 文件的 SHA-256 前 16 位为 `d8e9f822fee3d57a`，把源文件 CRLF→LF 后也正好是 `d8e9f822fee3d57a`。我对该样例回源 Hana-home 验证了换行差异；全量 523 个非空哈希中 384 个失配。
- 用 `_manifest.json` + 当前库文件逐项复算：非空哈希 523 个、失配 384 个；空哈希 471 个走当前文件 fallback，所以 SAME=610（471+139）。
- `00-融合升级.md:55` 把它向用户描述为「比 `SKILL.md` 的 sha256 前 16 位」——实际不是当前文件的哈希。

**影响**：按 `00-融合升级.md` 走的新老 agent，会得到 384 个假 DIFF；按它的规则「DIFF 别覆盖，读完两边再融」，会被迫白读/白融 384 个内容其实完全一样的技能；对账表作为路由/融合入口的可信度被破坏。

**建议**：`agent_reconcile` 计算哈希时先做 `\r\n`→`\n` 归一（或直接用当前 `LIB/<name>/SKILL.md` 重算，不读 manifest 的非空旧值）；重新生成 `_manifest.json` 的 `skill_md_sha256`；在同一目录自比对应有断言 `DIFF == 0` 的测试。

**严重度**：P1

---

### R-03 · P1 · `INDEX.md` 的经验文件条数仍是旧版数字

**位置**：`INDEX.md:44-55`；对照各文件首行：`20-experience/输出质量与验证.md:9`、`20-experience/代码审查.md:9`、`20-experience/工具与运行时.md:11` 等

**问题**：INDEX 这一串“（N 条）”是 12-13 全量补录前的首版筛选计数，和同文件自身的标题、当前实际内容均对不上。

**证据**（INDEX 行: 声明 → 文件头/实际）：
- `INDEX.md:44`：输出质量与验证（40 条）→ 文件 `:9`：`C11 · 81 条`。
- `INDEX.md:45`：代码审查（50 条）→ 文件 `:9`：`C1 · 150 条`。
- `INDEX.md:46`：工具与运行时（55 条）→ 文件 `:11`：`C3 · 218 条`。
- `INDEX.md:47`：语言与框架陷阱（22 条）→ `:9`：`C2 · 41 条`。
- `INDEX.md:48`：模型协作 8 / 工作流与协作 17 → `:9`：24 / 53。
- `INDEX.md:49` 记忆与定时任务治理 26 → `:9` 65；`:50` 安全与逆向 25 → `:9` 77；`:53` 数据与系统工程 33 → `:9` 88；`:54` 前端与设计 45 → `:9` 82；`:55` 文档与演示文稿 45 → `:9` 145。
- 核实方式：直接 `read` 对应文件首行标题；`tools/stats.py` 的 `count_entries()` 复算也给出另一组与“N 条”不一致的计数（例如代码审查 148 条块）。

**影响**：读者按 INDEX 的条数估计经验层规模、选读的顺序会误判；`README.md:223` 自称“数字现算、全部脚本现取”，这一列没有随脚本同步。

**建议**：把“条目数”列改由 `stats.py` / 文件头生成，或明确标注为“首版 12-13 前条数，非当前”。

**严重度**：P1

---

### R-04 · P1 · 经验库条数的多个口径互相打架

**位置**：`20-experience/README.md:12`（及其 `:16-26` 表）；`20-experience/动作索引.md:7` 与 `:302`；对照 `README.md:172`、`00-必修课.md:222`

**问题**：同一个“经验条数”至少出现 1024 / 1041 / 454 / 1036 四个数，其中 454 和 1036 在同一个文件里；`20-experience/README.md` 的 11 个域数字之和是 1024，根 README 和必修课却都写 1041。

**证据**：
- `20-experience/README.md:12`：`域清单（11 份，共 1024 条）`；该表 81+150+218+41+24+53+65+77+88+82+145 = 1024。
- `README.md:172`：`20-experience/（1041 条）`；`00-必修课.md:222`：`1041 条经验`。
- `20-experience/动作索引.md:7`：`454 条经验按「域」组织`；同文件 `:302`：`本次收录：1036 条编号条目`。
- 核实方式：把 `tools.stats.count_entries()` 在 20-experience 的 md 上复算：**1041**（该计数与 `errors`/README 的 1041 一致）；对 11 个域文件逐文件算不同口径（去重编号 1041；纯 bullet 1022；`ENTRY_RE` 1016）——无论如何 1024/454 都不是当前全量补录后的同口径数字。
- 附带：`20-experience/README.md:12` 的表数字与每个文件第 9 行的标题一致（例如 150、218），说明是**标题与表一起没更新**，并非只漏了一行。

**影响**：经验层是本库最厚的一层；把“1041 条”作为对外数字时，读者若从 README 访问会得到 1024；动作索引说 454，会让人误以为索引只覆盖不到一半。**口径不统一会直接破坏“数字可复算”的承诺**。

**建议**：定义唯一口径（建议「含全量补录的条目块数量」），由 `tools/stats.py` 输出后同步 README、文件头与动作索引；至少把 454 标为“旧版”；说明 1036 与 1041 是否故意差 5。

**严重度**：P1

---

### R-05 · P1 · `INDEX.md` 的“数字可复算”命令得不出它声明的数

**位置**：`INDEX.md:156-160`；相关声明：`INDEX.md:4`、`INDEX.md:26`、`00-必修课.md:18`

**问题**：INDEX 给的复算命是 `python -c "import glob;print(len(glob.glob('**/*.md',recursive=True)))"`，但它在库根返回约 14,852 个 md（`os.walk` 计 14,855，其中 `_variants` 4,597）；同节 `当前：187 个 md` 和别处 `10258 篇 md` 都不是该命令的结果。

**证据**：
- 实际运行该命令（在 repo root）→ `14852`（`glob` 不遍历 `.githooks`/`.azure` 等隐藏目录；`os.walk` 全计为 14855）。
- `INDEX.md:4`：`244 个文件（187 份 md）`；`INDEX.md:26` 与 `00-必修课.md:18`：`10258 篇 md`。
- 不含 `10-skills/技能库` / `_variants` 才会回到 187 / 10258 的口径（10258 = 14855 - 4597 个 `_variants` md）；文档没有任何一句把“不含 `_variants`”写出来。
- `10-skills/README.md:149` 又说 79 个技能有多版本、`_variants` 在库内——所以这些 4,597 篇 md 确实是仓库文件，不是幻觉。

**影响**：读者按 INDEX 执行复算，得到 14852，和 187/10258 相差两个数量级，会判定“库的数字全错”；也掩盖了 `_variants` 不属于“主库计数”的口径。

**建议**：把复算命令改为显式排除 `10-skills/技能库/` 与 `_variants/`，或在 `INDEX`/`00-必修课` 写明“10,258 为不含 `_variants` 的主库 md”，并给含/不含的兩个数。

**严重度**：P1

---

### R-06 · P1 · 审查指南对 `sanitize_check.py --report` 自相矛盾

**位置**：`95-feedback/审查指南.md:94` 与 `:205`

**问题**：同一份只读审查指南，第 94 行要求「跑 `python tools/sanitize_check.py --report`」，第 205 行又明确要求「不跑会改仓库的脚本（`sanitize_check` 用不带 `--report` 的）」。`--report` 会写 `90-meta/sanitization-report.md`，会直接弄脏工作树。

**证据**：
- `:94`：`跑 python tools/sanitize_check.py --report，看三档：`
- `:205`：`不跑会改仓库的脚本（sanitize_check 用不带 --report 的）。跑完 git status 要干净。`
- `sanitize_check.py:262` 的 report 模式写 `90-meta/sanitization-report.md`；只读审查者依 `:94` 执行就违反 `:205` 和任务的红线。

**影响**：每个审查者都必须自行猜哪一行优先；执行 `--report` 的审查者会改到仓库、可能覆盖维护者的报告。

**建议**：在 `:94` 改为「审查者跑不带 `--report` 的版本；`--report` 只由维护者在提交前跑」，或删除该参数建议。

**严重度**：P1

---

### R-07 · P2 · `40-methods/README.md` 把 `记忆模板.md` 重复列了两次

**位置**：`40-methods/README.md:96`（行 31b）与 `:107`（行 42）

**问题**：索引表有两行 `记忆模板.md`（31b 与 42），表共 43 个编号行，而标题说「全 42 篇索引」；实际目录有 42 个内容 md，索引没有漏文件，但重复一行、编号从 31 跳到 31b 再跳到 32。

**证据**：
- `:96`：`| 31b | 记忆模板.md | … | 方法 |`
- `:107`：`| 42 | 记忆模板.md | … | 方法 |`
- 用脚本对表行做解析：43 行 / 42 个唯一文件；实际内容文件 42 个；`set(indexed) == set(actual)`，duplicate = `记忆模板.md`。
- 同文件 `:26` 还在快捷表里列了一次 `记忆模板.md`（快捷表重复不算错，但更显索引维护没有唯一约束）。

**影响**：读者会疑惑是两个文件还是索引错；多行重复也让人不信任“全 N 篇索引”。

**建议**：删掉 31b 或 42 其中一行，按实际 42 篇重排编号。

**严重度**：P2

---

### R-08 · P2 · `10-skills/README.md` 中 hs-/ctf- 与“人工挑的 60 个”计数不符

**位置**：`10-skills/README.md:81` 与 `:19`

**问题**：`安全 / 逆向（十六个 hs- 前缀 + 十个 ctf- 前缀）` 与当前目录实际数量不符；`人工挑的 60 个` 的实际列表中可匹配到 86 个不同技能。

**证据**：
- 目录 `10-skills/技能库/` 中 `hs-` 开头目录 28 个、`ctf-` 开头 12 个（直接 `os.listdir` 计数；含 `hs-anti-debugging`、`hs-ghost-bits` 等新增项）。
- `10-skills/README.md:81` 的原文是 `十六个 \`hs-\` 前缀 + 十个 \`ctf-\` 前缀`。
- `:19` 标题写 `人工挑的 60 个`；取该文件所有反引号 token 与 994 技能名集合求交，去重得到 **86** 个（如果 `60` 是约数，未写“约”）。

**影响**：读者用这个数判断品类规模或验证“全覆盖清单”，会以为漏了 12+ 个 hs 技能；也容易误判 60 个清单不是全量。
**建议**：改成由目录/脚本生成的数量，或把 `60` 改为“约 80 个（示例）”并去掉“十六个/十个”的硬数字。

**严重度**：P2

---

### R-09 · P2 · 脱敏报告已过期，且“阻断”描述与代码不符

**位置**：`90-meta/sanitization-report.md:4-5`、`:67`、`:98`；代码 `tools/sanitize_check.py:262` 与 `:283`

**问题**：`90-meta/sanitization-report.md` 是 2026-12-14 生成的旧报告，当前同命令（不带 `--report`）的扫描值已不同；其末行还写「将来收录真密钥会报出来并**阻断**」，而代码的 `ext_secret` 不参与退出码。

**证据**：
- 报告 `:4-5`：`生成：2026-12-14` / `扫描文件：211 个`；`:67`：保留关键词 139；`:98`：`会报出来并阻断`。
- 本次 `run_all.py` 实跑：`scanned 219 / info_kw 141 / ext_scanned 16993 / ext_secret 929`。
- `tools/sanitize_check.py:283`：`return 0 if not r["secret"] and not r["path"] and not bf else 1` —— `ext_secret` 不在此条件；脚本生成文案在 `:262` 自己写的是「**不参与退出码**，需人看报告确认」。
- 核实方式：运行 `python tools/run_all.py` 取当前输出；读 `sanitize_check.py` 的 `main`/`render`。

**影响**：报告中“211/139”的数字被当作当前证据，会误判覆盖率；「阻断」会让人误以为外部技能里的密钥命中会阻止提交，实际上不会（这正好是多 agent 审实时要人看的部分）。

**建议**：提交前用当前 `tools/sanitize_check.py --report` 重生成报告；让 report 文案与 `:262`/`:283` 行为一致；报告可加生成时间和当前 commit。

**严重度**：P2

---

### R-10 · P2 · 运行文档示例 `verify_claim.py` 会在仓库根写 `logs/`，弄脏 git 状态

**位置**：`30-tools/verify_claim.py:46`（`LOG_PATH = Path(__file__).resolve().parent.parent / "logs" / "claim-checks.jsonl"`）；`:188-196`；示例 `30-tools/README.md:49`；`.gitignore`（没有 `logs/`）

**问题**：`30-tools/README.md:49` 的示例 `python 30-tools/verify_claim.py "改了 ...，跑了 ...全绿"` 是库根执行的日常示例；每执行一次都会创建 `logs/claim-checks.jsonl`。该目录没有被 `.gitignore` 忽略，`git status` 会立刻出现 `?? logs/`。

**证据**：
- 我执行该文档示例后 `git status --porcelain` 输出 `?? logs/`，文件内容是一行 `{"ts": ..., "verdict": "PASS", ...}`。
- `LOG_PATH` 的父父目录是库根（`__file__` 是 `30-tools/verify_claim.py`）；`.gitignore` 未包含 `logs/`。
- 删除该自生成目录后 `git status --porcelain` 恢复空。

**影响**：任何只读审查员或刚上手的读者按示例自检一次，就把仓库工作树弄脏；如果之后提交，可能把个人检查记录带进库；与“跑完 git status 要干净”的审查纪律冲突。

**建议**：将 log 写到用户目录（如 `%USERPROFILE%/.lead/logs`）或给 `.gitignore` 加 `logs/`；README 说明这是有副作用的命令；或加 `--no-log`。

**严重度**：P2

---

### R-11 · P2 · git hooks 没有可执行位，且 hook 调用裸 `python`（提交闸门在非 Windows 上可能失效）

**位置**：`.githooks/pre-commit:8`、`.githooks/commit-msg`、`.githooks/README.md:16`、`tools/README.md:39-46`

**问题**：`git ls-files -s` 显示两个 hook 的 mode 是 `100644`，不是 `100755`；在 POSIX Git 中 core.hooksPath 指向的 hook 没有可执行位不会执行，因此“pre-commit 强制四件套”的承诺在 Linux/macOS 上无法成立。另外 `pre-commit` 第 8 行硬编码 `python`，而 README 自己说没有 `python` 时试 `py` / `python3`。

**证据**：
- `git ls-files -s .githooks/pre-commit .githooks/commit-msg` → 两行都以 `100644` 开头。
- `.githooks/pre-commit:8`：`python tools/run_all.py`；`.githooks/README.md:16` 只给 `git config core.hooksPath .githooks`，没有 `chmod +x`/`update-index --chmod=+x`。
- 注：在 Windows Git for Windows 的行为我未实跑（uncertain）；POSIX 的规则是确定的。

**影响**：跨宿主/合作者一换到 Linux/macOS，所谓“强制提交闸门”静默失效；这正是库自己反复强调的“没有技术实现的要求不是规则”。

**建议**：把两个 hook 设为 100755（`git update-index --chmod=+x`），并在 README 的启用命令后加 `chmod +x .githooks/*`；hook 内使用 `python3` 或 `command -v python || command -v python3` 的 fallback。

**严重度**：P2

---

### R-12 · P2 · `stats.py` 全量检查极慢（单条引用一次全库 rglob），实际跑 60 分钟未完

**位置**：`tools/stats.py:143`（`any(True for _ in ROOT.rglob(Path(ref...).name))`）；参照 `90-meta/audit-log.md:41`

**问题**：`check_links()` 对每一条引用（约 20,877 条）都调用一次 `ROOT.rglob(basename)` 扫 19,311 文件；复杂度是引用数 × 全库文件数。`--jobs` 目标被描述为 CI 用，但这个全量路径实际跑不完。

**证据**：
- 本次：`python tools/stats.py --json` 于 **00:13:35** 启动，至 **01:13:48**（60 分 13 秒）无输出未退出，终止；输出文件 0 字节。
- `90-meta/audit-log.md:41` 自记「stats.py 全量复跑（约 50 分钟）」。
- 代码 `tools/stats.py:143` 就是每链接一次全库 rglob；同一脚本 `--jobs` 走同一个 `check_links`。

**影响**：`stats.py` 号称“库体数字现在算、供 CI 用”，结果 CI 无法在可接受时间跑完；审查者/维护者转而只跑 `run_all`，导致数字校验被跳过（这正好让 R-03/R-04/R-05 的陈旧数字存活）。

**建议**：一次性递归建立 `basename -> paths` 字典（或全路径集合），每条引用 O(1) 查名；或在 `walk_md` 时顺带建立 `name_exact`/`name_unique`；至少把 `--jobs` 的检查与全量 `rglob` 分离。加一个 1 万引用规模的基准测试。

**严重度**：P2

---

### R-13 · P2 · 多处小数字声明与实物不符（BLOCK_KW 词数、reader-kit 行数）

**位置**：`tools/README.md:77`；`30-tools/README.md:186-189`；`30-tools/reader-kit/README.md:34`、`:64`、`:95`、`:116`

**问题**：`tools/README.md` 写 `BLOCK_KW` 是「6 个词」，实际 `len(BLOCK_KW) == 5`；`reader-kit` 四个脚本的行数写 221/156/66/66，实际 `wc -l` 是 251/176/85/84。

**证据**：
- `import tools.sanitize_check as sc; len(sc.BLOCK_KW)` → **5**（词表本身见代码，不在此复述）。
- `30-tools/README.md:186-189` 与 `30-tools/reader-kit/README.md:34/64/95/116` 分别写 221/156/66/66；用 Python/count 与 MinGit 的 `wc -l` 都得 251/176/85/84。

**影响**：小数字看似无害，但这是在“数字可复算”的库中；读者照此估算脚本复杂度和词表范围会得错误印象。
**建议**：删掉易腐烂的行数/词数，或从代码自动生成；至少一次同步。
**严重度**：P2

---

### R-14 · P2 · `50-cases` README 说 `人格样本-金轮.md` 含用户画像，正文明确说已移除

**位置**：`50-cases/README.md:18` 与 `50-cases/人格样本-金轮.md:69`

**问题**：`50-cases/README.md:18` 把 `人格样本-金轮.md` 描述成「14 节，含用户画像与诚实完成条款」；该文件 `:69` 的第九节实际写「公开版已移除；此节只留写法」，本节只有填写说明与四条问题，没有用户画像内容。

**证据**：
- `50-cases/README.md:18`：`某 agent 的完整人格定义（14 节，含用户画像与诚实完成条款）`
- `50-cases/人格样本-金轮.md:69`：`## 九、用户画像摘要（**公开版已移除；此节只留写法**）`
- 核实：读该文件 60-80 行；第九节之后只有问题列表，没有原画像。

**影响**：读者以为该样本还有画像样本可参考，点进去发现没有；也容易担心“不是说已经移除了吗，怎么 README 还写含画像”。
**建议**：把 `含用户画像` 改为 `第九节只保留画像模板（原画像已移除）`。
**严重度**：P2

---

### R-15 · P3 · 严重度定义在 95-feedback 两份文档里不一致

**位置**：`95-feedback/README.md:34` 与 `95-feedback/审查指南.md:144`（并见 `README.md:33` 与 `审查指南.md:143`）

**问题**：同一个问题类别在两份规范里等级不同：
- 「数字与实物不符」：`95-feedback/README.md:34` 标 **P2**；`审查指南.md:144` 标 **P1**。
- 「指向不存在的文件」：`README.md:33` 标 **P1**；`审查指南.md:143` 标 **P0**。

**证据**：直引如上两处表格行；两者都是当前库的正式反馈规范（README 也是审查指南的入口）。
**影响**：多个审查员按不同文档定级，同一类问题会得到 P1/P2 或 P0/P1 的不同结论，维护者无法按等级排序；合并时还要再解释一次。
**建议**：统一一份严重度表，另一份只链接；若审查专项要更严，写「专项审查采用严格档」并列出差异。
**严重度**：P3

---

### R-16 · P1 · 按要求往 inbox 写审查报告，会让本库 `selfcheck` 立刻失败

**位置**：`tools/selfcheck.py:74-79`（`walk()` 只排除 `.git/__pycache__/node_modules/技能库/_variants`，没有排除 `95-feedback/inbox/`）；`tools/selfcheck.py:194`；对照 `INDEX.md:4`、`QUICKSTART.md:20`、`90-meta/intake-log.md:136`

**问题**：审查指南与提示词要求审查者把报告写进 `95-feedback/inbox/`；但 `selfcheck.check_numbers()` 用 `walk()` 得到的全部文件数与手写的 244 文件 / 187 md 比较，`inbox` 不在排除列表里。写一份报告就会把总文件数变成 245、md 188，`selfcheck` 报 6 项 FAIL。只读审查者不能改那几个声明数字（正文文件），陷入「不写报告＝没交付 / 写报告＝四件套变红」的死锁。

**证据**：
- 写完本报告后实跑 `python tools/selfcheck.py`（exit 1）：
  `实测: 245 文件 / 188 md`；
  `FAIL INDEX.md 开头声明 文件数 244 ≠ 实测 245`；
  `FAIL INDEX.md 开头声明 md 数 187 ≠ 实测 188`；
  `FAIL INDEX.md 末尾『当前 N 个 md』 md 数 187 ≠ 实测 188`；
  `FAIL QUICKSTART.md 文件/md 声明 ...`（3 项）、`FAIL intake-log.md ...`；合计 `6 项不通过`。
- `tools/selfcheck.py:79` 的排除列表不含 `inbox`；`INDEX.md:4` 写 `244 个文件（187 份 md）`。
- 反证：写完报告前同一命令 exit 0；`run_all` 的 4 件全绿。差异只来自新增的 `95-feedback/inbox/2026-12-16-lead-review.md`。

**影响**：每来一份外来审查报告，库体自检就会红一次，直到维护者手动改三份文档的数字；多人同时审时更会反复冲突/漏改。也意味着「只读审查者不改正文 + 审查报告落 inbox」两条要求不能同时满足。

**建议**：把 `95-feedback/inbox/` 从库体计数里排除（像 `_inbox` 那样按待处理区处理），或把 244/187 的静态声明改成自 `git ls-files`（只跟踪）动态生成；至少要在审查指南里说明「写完报告后 selfcheck 预期会红，维护者合并时重算」。

**严重度**：P1

---

## 复算与原始输出

主要复算命令：

```bash
python tools/run_all.py
python tools/reading_ledger.py init
python tools/reading_ledger.py stat
python tools/agent_route_check.py --skills-dir 10-skills/技能库
python tools/agent_install.py --skills-dir 10-skills/技能库 --verify
python tools/agent_reconcile.py --skills-dir 10-skills/技能库 --out <仓库外>/FUSION-REPORT.md
python tools/check_tools_refs.py
python tools/check_cutlist.py
python 30-tools/verify_claim.py --self-test
python 30-tools/verify_write.py --selftest
python 30-tools/reader-kit/selftest.py
```

要点：`run_all` exit 0，四件全绿；`agent_reconcile` 自比得到 `SAME 610 / DIFF 384`；`stats.py --json` 在本机跑 60 分 13 秒仍无输出（已终止）；`verify_claim` 示例执行后 `git status --porcelain` 出现 `?? logs/`（已删除自生成目录）。

### reading_ledger.py stat 原文

`init` 刚完成、开始读之前：

```
读库进度
  L1  ····················  0/183  0%
  L2  ····················  0/2006  0%
  L3  ····················  0/8069  0%
  合计 0/10258 = 0%
```

交稿前（我在审查中完全读完并 `mark` 的 25 篇 L1 + `tools/README.md`，后者被脚本归到 L3）：

```
读库进度
  L1  ██··················  25/183  14%
  L2  ····················  0/2006  0%
  L3  ····················  1/8069  0%
  合计 26/10258 = 0%
```

（`L2` 为 0 是因为我没有逐篇阅读 994 个技能的 SKILL/DEPENDENCIES；只做了计数、结构、路由检查与抽样。`L3` 的 1 是 `tools/README.md`，`reading_ledger.py` 把 `tools/` 归为 L3。）

## 我没审到什么

- **没读完**：L1 只读了 25/183（stat 见上），L2 0/2006，L3 1/8069；没有逐篇读全部方法论、经验条目和技能正文，因此对内容真伪（尤其是 1041 条经验中的具体数字/事实）只做了计数、结构、抽样和来源链检查，没有逐条判 correct。
- **没审** `10-skills/技能库` 的 994 个技能逐篇内容、references 质量、许可证/来源完整性；只抽了目录/frontmatter、依赖分布、路由自检与少量命名。
- **没跑完** `tools/stats.py`：60 分钟仍未结束，没有它的完整 stdout；所以 `引用 20877 / 死引用 0` 等指标未重新核，只用了 run_all 的四个检查器和自己的复算。
- **没跑** `tools/verify_remote.py`（需要远端 clone 与 token 环境）；也没做 `agent_install` 的真实写入目标目录（只跑了 `--verify` 和自比，没有在全新宿主机安装后验证路由）。
- **没审** L3 的技能 references/scripts 内容；没验证外部链接是否仍在线（link_check 只核本地路径）。
- **没审**其他审查员的报告（inbox 只有 README；`95-feedback/reviews` 的 2026-12-14 子目录只有 README，没看到 A/B/C 报告）。
- **没跑** `.githooks` 的真实提交拦截（没有 commit/push；hook 可执行位问题为 POSIX 规则 + `git ls-files -s` 证据，Windows 上未实测）。
- **没做**随机抽 3 篇 mark 过的文件口述复述（只做了 mark 与路径复核）。

本报告基于 2026-12-16 01:13:52 · commit 705562f1，之后若已提交修复，以新 commit 为准。
