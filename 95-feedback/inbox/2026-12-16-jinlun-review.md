> 审查员：jinlun · 审查时间：2026-12-16 00:19:16（UTC+8） · commit 705562f · 六面全审

<!-- 本文件为原创 · 2026-12-16 · 审查报告（审查员 jinlun） -->

# 审查报告 · jinlun · 2026-12-16

## 总判断

库的骨架是真的：`python tools/run_all.py` 四件全绿（exit=0），11 个顶层目录 README 全是真索引、零占位符，20 条抽样引用 20/20 存活，verify_claim / verify_write / reader-kit / selfdrive 的自检与帮助全部实跑通过。**可以用。**

没有过的是两张：**脱敏**（`20-experience/安全与逆向.md` 自称“具体目标全部剔除”，正文里却留着内网网段、主机尾号、端口、交易号与硬编码密钥——P0）与**准确性**（20-experience 的“条数”全线停在全量补录前的旧值：INDEX 10 处 + 目录 README 表 + 11 个文件 H1；`动作索引.md` 的“454 条”让 `tripwire.py --check` 直接 FAIL；另有 `方法论 39 篇`、`13 个脚本`、一处 `stats.py` 口径的死引用）。合计 14 条：P0 1 · P1 6 · P2 5 · P3 2。

严重度口径（按审查指南，增加 P3 档）：P0 = 脱敏遗漏 / 事实错误 / 指向不存在；P1 = 自相矛盾、数字与实物不符；P2 = 说了做不了、表述含糊、可执行缺口；P3 = 轻微、不影响判断。

## 六面结论

| 面 | 结论 | 问题数 |
|---|---|---:|
| 1 · 覆盖 | **通过**。六类资产都有实物且能报数：判据（01-core 6 主文 + 22 rules；40-methods 42 篇；60-patterns 6；70-external 5）· 经验 1041 条（stats 实测）· 技能 994（_manifest.json 核过）· 工具（30-tools + tools 38 py / 37 检查器）· 工具链 4 条 · 记忆模板 5 张表 | 0 |
| 2 · 准确 | **未过**。引用存活率 20/20、link_check 0 缺；但多处数字与实物不符（20-experience 条数、39 篇、13 脚本、10258 口径），1 处 stats 口径死引用（_yd_roots.json） | 9 |
| 3 · 可执行 | **基本通过**。抽 10 条带判据段落：7 条三答齐（动作 / 判据 / 做错怎么办），3 条缺“做错了怎么办”；`stats.py` 全量约 50 分钟（120s 超时未跑完） | 2 |
| 4 · 自洽 | **有 1 处打架**：40-methods 的“全 42 篇索引”表 43 行、记忆模板.md 重复两行（其余数字打架归面 2） | 1 |
| 5 · 脱敏 | **未过**（P0）：`安全与逆向.md` 的文件头/索引声称“已剔除全部具体目标”，正文仍带内网网段/主机尾号/端口/TRADE_ID/硬编码密钥 | 1 |
| 6 · 结构 | **基本通过**。顶层 11 个目录 README 均为真索引（无“待收录”占位）；0 个目录缺 README；拿 00-START 与具体任务能走到第一步。1 处清单指针不全（tools/README 点名仅 17/38） | 1 |

---

## 实跑记录（本次亲手跑过的，机器输出摘要）

- `python tools/run_all.py` → sanitize / link / deadref / selfcheck 四个 `exit=0`，末行「四件全绿，可以提交。」
- `python tools/reading_ledger.py init` → 「账本已建：10258 个 md（L1 183 / L2 2006 / L3 8069）」；`stat` 原文见文末。
- `python tools/sanitize_check.py` → `{"scanned": 219, "path": 0, "secret": 0, "block_kw": 0, "info_kw": 141, "ext_scanned": 16993, "ext_secret": 929}`
- `python tools/link_check.py` → `{"links_checked": 1463, "links_missing": 0, "links_byname": 397, "dirs_without_readme": 0, "files_checked": 205, "files_without_source": 0}`
- `python tools/deadref_check.py` → 「台账 26 个已删文件名，命中 0 处 / DEADREF: 0」
- `python tools/check_tools_refs.py` → 「tools 引用：存在 2005 处 · 缺失 0 处」
- `python tools/check_exempt_kw.py` → 「豁免文件 9 个，可疑命中 0 处」
- `python tools/sync_counts.py`（无 --reason，只报告）→ 「实测：244 文件 / 187 md / tools 38 py / 37 检查器（不含 intake.py）；五处声明已与实测一致」
- `python 30-tools/verify_claim.py --self-test` → 自检 5/5 通过，exit 0
- `python 30-tools/verify_write.py --selftest` → SELFTEST: ALL PASS，exit 0
- `python 30-tools/reader-kit/selftest.py` → 八项双样本自检全过，exit 0
- `python tools/selfdrive.py --help` → usage 七个子命令，exit 0
- `python tools/tripwire.py --check` → **FAIL 动作索引已过期（原文或脚本变了）**，exit 1（见 J-03）
- `python tools/stats.py` → 120 秒超时未跑完；用同口径（文件索引缓存）复刻脚本 27.8s 得：files 19312 · md 14855 · entries 1178（20-experience 1041）· refs own 2398 / env 204 / src 5092 / bare 13219 · dead_own 1（`90-meta/验证记录.md` → `tools/_yd_roots.json`）· tools_py 38
- 自写复核：用 `tools/stats.py` 的 `count_entries()` 逐文件数 20-experience（总 1041）；直接 import `tools/stats.py` 调 `check_links([验证记录.md])` → own dead=1
- 自写扫描（非技能库原创层）：IPv4 命中 2 处（`安全与逆向.md:92` 的 172.16.255.0/24、`审计错误台账-20261207.md:21` 的 127.0.0.1:7196）；邮箱 0；本地主机名 0；凭据文件名 2 处均为 `sanitization-appendix.md:34` 的说明文字
- 20 条抽引（INDEX/README/00-START/QUICKSTART 里的路径引用随机 20 条）→ 20/20 存在；另逐条核了 QUICKSTART 的五道验收答案（内核 8/4/6、方法论第 2 条等）全部对上
- 只读边界：`tripwire.py` 曾改写 `20-experience/动作索引.md` 一行（454→1036，生成物），当场 `git checkout --` 还原；import stats 生成的 `tools/__pycache__` 已删。全程收尾 `git status --short` = 0 行（写本报告前）。

---

## 问题清单

### P0

---

#### J-01 · 安全与逆向.md 自称“具体目标全部剔除”，正文仍留内网网段/端口/交易号/密钥

**位置**：`20-experience/安全与逆向.md:6,13,86-96,112-120`（另 `INDEX.md:50`、`20-experience/README.md:23`、本文件 `:9`）

**问题**：文件头写「脱敏：具体目标（IP/端口/账号/令牌/平台名/站点名）全部剔除；只保留方法论层面的判据」，正文“全量补录”的 C8 条目（0006–0016）里网段、主机尾号、端口、平台名、交易号、硬编码密钥一样没少；索引与经验库 README 还复述了同一句「已剔除全部具体目标」。同一文件 :78 又写「项目名保留（公开前统一二次脱敏）」——等于自认二次脱敏没做，与 :6/:13 的“已剔除”自相矛盾。

**证据**：
- `:6`「脱敏：具体目标（IP/端口/账号/令牌/平台名/站点名）全部剔除；只保留方法论层面的判据」；`:13`「真实内网拓扑、平台漏洞细节、站点抓取令牌，一律不落库」
- `:92`「内网主机发现用 socket 并发扫 **172.16.255.0/24** 常见端口」；`:93`「.52 暴露 Weaviate 向量库(6038 未授权…)… .65 暴露 MQTT(1883 …)… .40 暴露 etcd(2379 TLS)」
- `:94`「请求头必须带 System:2002 + **TRADE_ID:fe2ecd3dc1c485a1**…硬编码密钥 **default@aes-key**…超管/同级账号 edit 有 201616 保护」
- `:96`「ThingsBoard 4.3.0 三账号全通，直接平台接管 + 12 台设备 token」
- `:112–120` 站点名 17yy.com / oldswf.com / 7k7k.com 与接口参数（`vip_ajax.php`、`from=<令牌>`、`Cookie oldswf`）
- 实跑 `python tools/sanitize_check.py` 仍报 `path 0 / secret 0 / block_kw 0`——脚本的 `PATH_PATTERNS`/`SECRET_PATTERNS` 没有内网 IP 模式，所以这三重全绿对它是盲的（正印证本库 `验证记录.md:74` 那句话）。自写扫描在 `:92` 命中 `172.16.255.0`。
- `INDEX.md:50`「已剔除全部具体目标与凭据」、`20-experience/README.md:23`「已剔除全部具体目标」——都把话写死了。

**影响**：库是 private 且 `90-meta/AUTONOMY.md` 把 private→public 列为红区——一旦将来公开，这份文件会把真实内网拓扑与平台漏洞细节原样发出去；同时“三重脱敏全绿”的背书在这里失效（脚本查不到 IP）。审查指南面 5 把「真实内网地址 / 端口」「攻击面信息」列为必须手工揪出来的一类。

**建议**：按 :6 自己写的口径，把 C8-0006–0016 的网段、尾号、端口、交易号、密钥、平台名、站点名与数量数字擦掉，重写成方法层判据；同时删掉或改掉 :6/:13 与 INDEX/README 上的“已剔除”断言（改完前它们仍是假陈述）。给 `sanitize_check.py` 增内网 IP/CIDR 模式属红区改检查器，走提案。

**严重度**：P0

---

### P1

---

#### J-02 · 20-experience 的“条数”全线停在全量补录前的旧值（INDEX 10 处 + 目录 README 表 + 11 个 H1）

**位置**：`INDEX.md:44-55`、`20-experience/README.md:12,16-26`、`20-experience/输出质量与验证.md:9` 等 11 个域文件 H1

**问题**：同一组数字在 INDEX 表、20-experience/README 表、各域 H1 三处互相一致，但一致地**错**——它们停在全量补录前。按 `tools/stats.py` 自己的 `count_entries()` 逐文件实测，11 域合计 1016 条，表里说 1024；`stats.py` 报的 20-experience 总数 1041 = 1016 + `技能治理140条.md` 的 25 条。10 个域（共 11 域里）的“条”与 H1 都对不上。

**证据**：
- `INDEX.md:44`「输出质量与验证.md（40 条）」→ 实测 80；`:45` 50→148；`:46` 55→214；`:47` 22→42；`:48` 8、17→24、53；`:49` 26→65；`:50` 25→77；`:53` 33→88；`:54` 45→81；`:55` 45→144
- `20-experience/README.md:12`「域清单（11 份，共 1024 条）」；同表 16-26 行数字与上面相同（实算 1016）
- H1 行：`输出质量与验证.md:9`「C11 · 81 条」（实测 80）、`代码审查.md:9`「C1 · 150」（148）、`工具与运行时.md:11`「C3 · 218」（214）、`语言与框架陷阱.md:9`「C2 · 41」（42）、`前端与设计.md:9`「C13 · 82」（81）、`文档与演示文稿.md:9`「C5 · 145」（144）；`模型协作/工作流与协作/记忆与定时任务治理/安全与逆向/数据与系统工程` 五个的 24/53/65/77/88 与实测一致
- 复算：直接 import `tools/stats.py` 的 `count_entries()` 逐文件 → 80/148/214/42/24/53/65/77/88/81/144（合计 1016，+25=1041）。也试过把“一行多编号”（如 `**E34-0020 / E11-0003**`）按编号拆开复算，仍在 1016–1043 间波动，仍对不上 1024。

**影响**：读者照 INDEX 去找「40 条」的清单，打开却看到 80 条；「1041 条」与「1024 条」同库并存，被引用就说不清；维护者看表内数字彼此自洽，会误以为已对齐。

**建议**：用 `tools/stats.py` 的 `count_entries()` 逐文件现算，重出这三处（INDEX 表 / 20-experience README 表 / 11 个 H1）或把这些数字改成「见 stats.py」；把条目数与文件数的同步都并入 `sync_counts.py`。

**严重度**：P1

---

#### J-03 · `动作索引.md` 是过期生成物：头写“454 条经验”，`tripwire.py --check` 直接 FAIL

**位置**：`20-experience/动作索引.md:7`（对照同件 `:302`）

**问题**：同文件头写 454 条、尾行写 1036 条；`python tools/tripwire.py --check` 退出码 1（FAIL 动作索引已过期）。按 `30-tools/工具链.md:72` 的链 B 判据「第二条报 OK 动作索引与生成器一致」——现在是必红。

**证据**：
- `:7`「**454 条经验**按「域」组织」；`:302`「本次收录：**1036 条**编号条目，归组 681 次，未归组 509 条」
- 实跑 `python tools/tripwire.py --check` → `FAIL 动作索引已过期（原文或脚本变了），重跑 python tools/tripwire.py`，exit=1
- 实跑 `python tools/tripwire.py` 后 `git diff` 只改一行：`454 条经验` → `1036 条经验`。我跑完已 `git checkout --` 还原（未改仓库）。
- `95-feedback/已处理.md:24` 记的正是「454 条实际 1036 条」这条旧账——同一处又复发。

**影响**：任何按工具链做 B2 自检的人都会看到 FAIL；读者取 454 这个数，会以为索引又只覆盖了 44%。

**建议**：重跑 `python tools/tripwire.py` 生成并提交；把 `tripwire --check` 并进 `run_all.py`（或链 B 的硬判定）。

**严重度**：P1

---

#### J-04 · `01-core/rules/README.md` 写“方法论 39 篇”，实物 42 篇

**位置**：`01-core/rules/README.md:88`

**问题**：该行写「方法论 39 篇」，`40-methods/` 实际 42 篇（43 个 md 去 README），同日期的 `40-methods/README.md:8` 写的是 42 篇。

**证据**：
- `:88`「| **方法论 39 篇** | 某类任务怎么做完整流程 | `40-methods/` |」
- 实测 `40-methods/*.md` = 43，去掉 README = 42；`40-methods/README.md:8`「42 篇方法论怎么读」
- 39 是 12-13 改造前的数（`90-meta/diagnosis-弱模型可执行性-20261213.md:78` 也留着 39，属历史记录不算）

**影响**：读者照这个数核目录会以为漏 3 篇。

**建议**：39→42，或删数字（交给 `ls 40-methods`）。

**严重度**：P1

---

#### J-05 · `30-tools/工具链.md` 写“库里有 13 个脚本”，现为 38

**位置**：`30-tools/工具链.md:5`

**问题**：「库里有 13 个脚本」是 12-13 写就的旧数；`tools/` 现在 38 个 py（37 检查器 + intake.py），加 30-tools 的 7 个 py 共 45。

**证据**：
- `:5`「这一页解决一个具体问题：**库里有 13 个脚本**，每个单看都知道干嘛…」
- 实跑 `python tools/sync_counts.py` →「实测：244 文件 / 187 md / **tools 38 py** / 37 检查器」；`INDEX.md:160` 也写 38 个 py。

**影响**：数字可信度小伤（同 J-04）。

**建议**：改成「`tools/` 38 个（37 检查器）」并写口径，或删数字。

**严重度**：P1

---

#### J-06 · `验证记录.md:409` 的 `tools/_yd_roots.json` 被 stats.py 判成 DEAD-OWN 死引用

**位置**：`90-meta/验证记录.md:409`

**问题**：这句里反引号包着的 `tools/_yd_roots.json` 是 `.gitignore` 的本机配置、库内无实体。按 `tools/stats.py` 的 `check_links` 判据这是 own 层死引用 → `python tools/stats.py` 会报 `DEAD OWN-LAYER LINKS: 1` 并 exit 1（`--jobs` 分支），与 `audit-log.md:41`「死引用 0 处」记的“已归零”不符。

**证据**：
- 原文 `:409`「`os.walk` 会扫到 `.gitignore` 的本机配置（`tools/_yd_roots.json`），算成『只在本地有』是假告警。」
- `Get-ChildItem -Recurse -Filter _yd_roots.json` → 0 结果（`tools/bulk_skills.py:40,46` 说它不入 git）
- 直接 import `tools/stats.py` 调 `check_links([Path('90-meta/验证记录.md')])` → `dead['own'] = [('90-meta\\验证记录.md','tools/_yd_roots.json')]`
- `90-meta/audit-log.md:41`「stats.py 全量复跑…死引用 0 处（修前 28）」

**影响**：谁全量跑 `stats.py --jobs` 会拿到一条假红（exit 1）；「死引用 0」的验收记录对当前 HEAD 不成立。

**建议**：把这句改为不被 `LINK_RE` 命中的写法（例如「`tools/` 下的 _yd_roots.json」分开写），或给 stats 的 own 判据加同类豁免（走红区提案）。

**严重度**：P1

---

#### J-07 · 「本库含 10,258 篇 md」不是全库 md 数：全库 14,855（差 4,597 篇 _variants，口径未说）

**位置**：`00-必修课.md:18`（并 `00-START.md:10`、`INDEX.md:26`、`README.md:103` 的同款表述）

**问题**：这几处把 10,258 说成“本库含”的全部 md；`Path('.').rglob('*.md')` 实测 14,855，差 4,597 恰是 `10-skills/技能库/_variants` 下的 md——`reading_ledger.py:40` 的 `SKIP_DIRS` 把 `_variants` 跳过，账本数是这一口径，文档没交代。

**证据**：
- `00-必修课.md:18`「**本库含 10,258 篇 md**（L1 必读 183 / L2 技能正文 2,006 / L3 参考资料 8,069）」
- `rglob('*.md')`=14855；其中 `10-skills/技能库/_variants` 下 4597 篇；`10-skills` 非 variants md = 10078 = ledger 的 10-skills 部分（10078）——分界对得上
- `00-必修课` 通篇没提 `_variants`（只 `00-一键学习.md:66` 提过「`_variants` 不拷」）

**影响**：读者 dot 一下除出来是 14855，会以为账本漏了 4,597 篇或数字错。

**建议**：加一句口径说明（「10,258 = 账本口径；不含技能库 `_variants` 的 4,597 篇」）。

**严重度**：P1

---

### P2

---

#### J-08 · 脱敏报告是 12-14 的旧生成物（211 文件），现在实扫 219

**位置**：`90-meta/sanitization-report.md:4-5,20`

**问题**：报告头「生成：2026-12-14 / 扫描文件：**211** 个 / 保留级 139 个」；当前 `sanitize_check.py` 输出的 `scanned=219`、`info_kw=141`。`90-meta/README.md:59` 给它的重跑时机是「每次改内容后」，12-15 新加了多份 md 没跟。

**证据**：
- 报告 `:4`「生成：2026-12-14」；`:5`「扫描文件：**211** 个」；`:20`「保留级：139 个文件…」
- 实跑 `python tools/sanitize_check.py` → `{"scanned": 219, ..., "info_kw": 141, "ext_scanned": 16993, "ext_secret": 929}`
- `90-meta/README.md:59`「`sanitization-report.md` | `tools/sanitize_check.py --report` | 每次改内容后」

**影响**：读者拿报告的扫描数与现跑对数，会发现差 8。

**建议**：`python tools/sanitize_check.py --report` 重生成并提交。

**严重度**：P2

---

#### J-09 · `intake-log` 说「检查器逐个清单见 tools/README.md」——该文件只点名了 17/38 个 py

**位置**：`90-meta/intake-log.md:134` → `tools/README.md`

**问题**：台账写「tools/ 下检查器 37（逐个清单见 `tools/README.md`，此处不列名）」；但 `tools/README.md` 全文只点名 17 个脚本，38 个 py 里 21 个（含 stats.py、sync_counts.py、tripwire.py、deps_scan.py、check_exempt_kw.py 等）根本没出现。指定的“逐个清单”落空。

**证据**：
- 脚本比对：`os.listdir('tools')` 的 `.py` 38 个；在 `tools/README.md` 中找不到的名字 21 个：build_provenance, bulk_skills, check_exempt_kw, check_tools_refs, compare_company, deps_scan, desensitize_pass2, diff_by_text, drop_backfill, fix_guide, gen_deps_md, import_copilot, import_source, normalize_eol, refrank, retitle, shellscan, skills_index, stats, sync_counts, tripwire
- `:134` 原文：「tools/ 下检查器 | 37（**逐个清单见 `tools/README.md`**，此处不列名…）」

**影响**：读者循指针找全量清单，找不到；`AUTONOMY` 说“不准列死名单”的初衷可嘉，但指定承接点现在不完整。

**建议**：tools/README 里加一小节自动生成的 38 个 py 一览（`ls tools/*.py` 即可），或把 pointer 改成「`ls tools/*.py`」。

**严重度**：P2

---

#### J-10 · `40-methods/README.md` 的「全 42 篇索引」表 43 行，`记忆模板.md` 重复两行

**位置**：`40-methods/README.md:96` 与 `:107`

**问题**：表头写「全 42 篇索引」，表实有 43 行、去重后 42 个：`记忆模板.md` 同时出现在 `#31b`（:96）与 `#42`（:107）。表格对目录的覆盖无漏（42 篇恰对上实有 42 篇）。

**证据**：脚本 parse → `rows 43 · unique 42 · dup: ['记忆模板.md']`；`grep -n 记忆模板` 给 26（别处引用）/96（31b）/107（42）。

**影响**：编号/篇数打架（42 标题 43 行）；31b 这种编号也让读者困惑。

**建议**：删一行（建议保留 42 那一行，删 31b）并按 1–42 重排。

**严重度**：P2

---

#### J-11 · 可执行性抽查 10 条：7 条三答齐，3 条缺「做错了怎么办」

**位置**：`00-必修课.md:121-125`、`00-必修课.md:154`、`01-core/12条常驻内核.md:63-71`

**问题**：按审查指南面 3 抽 10 条带「判据」的段落问三问（做什么动作 / 怎么知道对 / 做错了怎么办）：7 条三答齐；3 条缺失败分支。

**证据**（抽了：内核 1/4/6/8、00-START §A-4、§F G2.5、质量门五道「每道门的命令」表、30-tools 的 verify_write 退出码表、00-必修课抽查、00-必修课拆片）：
- 缺：`00-必修课.md:121-125`「随机抽 3 个…复述不出来 = 你没读」——没写复述失败后的处置
- 缺：`00-必修课.md:154`「装不下就是切大了」——没写“切小重来”
- 缺：`01-core/12条常驻内核.md:63-71` 第 5 条「两条路径的输出必须逐位相等」——没写不相等怎么办
- 齐的例子：§F G2.5 有命令+退出码 3/4 的处置；verify_write 的 2/3/4 退出码表；内核 8 的「PASS 才说，WARN 补证据，FAIL 别说」

**影响**：弱模型照做时在失败分支上哑火——正是本库自己反复强调的“说了但做不了”。

**建议**：补「不通过 → …」一行；或给“判据”段统一模板强制“失败处置”。

**严重度**：P2

---

#### J-12 · `tools/stats.py` 全量跑约 50 分钟：为每条找不到的引用做一次 `ROOT.rglob`

**位置**：`tools/stats.py:143`

**问题**：`check_links` 里对每条无路径引用都 `any(True for _ in ROOT.rglob(Path(ref).name))`——20,877 条引用 × 19,312 文件，`audit-log.md:41` 自述全量复跑约 50 分钟；我这轮 120s 超时没跑完（terminal timeout），只能用等价（预建文件名索引）复刻，27.8 秒出同型结果。

**证据**：
- `tools/stats.py:143`：`if any(True for _ in ROOT.rglob(Path(ref.replace("\\", "/")).name)): continue`
- `audit-log.md:41`「stats.py 全量复跑（约 50 分钟）」
- 实跑：`python tools/stats.py` 120s → timeout；我的同口径脚本（同一 ENTRY/LINK 正则 + name_index）27.8s 完成

**影响**：「数字现算」的测量器不能当日常门禁/自查用；审者想亲跑只能等 50 分钟。

**建议**：开头建一次 `names = {p.name for p in ROOT.rglob('*') if p.is_file()}`，把 O(refs×files) 降到 O(refs+files)。

**严重度**：P2

---

### P3

---

#### J-13 · `30-tools/README.md` 标「七个工具」，按它自己给的构成只有 6 个（uncertain）

**位置**：`30-tools/README.md:3`、`:218`

**问题**：按文档的话「根目录两个（verify_claim / verify_write）+ reader-kit 四个 = 6 个」；把 `selftest.py` 也算进去才凑到 7 个 py。第七个“工具”是谁，文档没给。

**证据**：`30-tools/` 文件：verify_claim.py、verify_write.py、reader-kit/{count_guard,ooxml_validate,pptx_font_check,safe_append_md,selftest}.py 共 7 个 py（6 工具 + 1 自检）；`:13` 说「根目录两个」、`:14`「reader-kit 四个」。**不确定**：作者可能把 selftest 算“第七个工具”。

**影响**：读者凑不出来会疑心漏了一个工具。

**建议**：写成「6 个工具 + 1 个自检脚本」或列全 7 个名字。

**严重度**：P3

---

#### J-14 · `INDEX.md` 末尾「187 md · 38 py · 5 txt」三个口径混在一句里

**位置**：`INDEX.md:160`

**问题**：187 md 与 5 txt 是“全库去技能库”口径，38 py 是 `tools/` 一处的口径（`sync_counts.py:58` 只数 tools/）。全库（除技能库）的 py 是 45（tools 38 + 30-tools 7）。同一句混口径未标。

**证据**：
- `INDEX.md:160`「当前：187 个 md · 38 个 py · 5 个 txt…」
- `sync_counts.py:58` 取 `os.listdir(ROOT/'tools')` 的 py 数；我枚举 30-tools 下 7 个 py；187+45 对
- `intake-log.md:204` 有「py 字段取 tools/ 口径」的说明（只在台账里有，INDEX 这一句没带）

**影响**：读者在自己 clone 里数 py 会得 45，比 INDEX 多 7。

**建议**：把 38 写成「tools/ 38 个 py」并注明全库 45，或把这句统一为同一口径。

**严重度**：P3

---

## 我没审到什么

- **没有跑 `tools/verify_remote.py`**（要联网 clone 远端）；约定「远端与本地一致」那条 `REMOTE_EQ_LOCAL` 我是**未验**，只看到 README/验证记录的自述。
- **没有实跑 `agent_install.py` / `agent_route_check.py` / `agent_reconcile.py`**（会写去技能目录）；只读码，未实跑——文中未拿它们做结论。
- **没有跑完 `tools/stats.py` 全量**：120 秒超时（audit-log 自述 50 分钟）。我用复刻统计（同正则 + 文件名索引）和 `stats.check_links` 的单文件调用补了数；全量交叉结果**未验**。
- **没有读全 10-skills/技能库**的 19,000+ 文件（不是本次的六面范围）。只核了 `_manifest.json` 的 994/79/来源分布、`_variants` 实数、以及 ext_secret 里「API 密钥 1 处」是占位符（`sk-abc…`）——其余 928 处 ext_secret 我没逐条看（沿用作者 12-14 的“已人工核查”）。
- **没有逐条读 1,041 条经验**：抽了 `安全与逆向.md` 全文（因发现 P0 才通读）与若干域的头/尾，其余靠 stats 计数与正则扫。
- **没有读满 90-meta**：读了 README、audit-log 全、intake-log §八、验证记录 1–40 & 420–475、sanitization-report；`精读记录-20261213.md`、`逐份复核表.md`、`v0.1-验收记录.md` 等只看了片段或没看。
- **没有逐篇读 50-cases 与 40-methods 的 42 篇全文**（抽了 6 篇左右：质量门五道、方法论骨架20条、检查器设计模式目录、验收清单分级、失败与恢复头部、记忆模板目录）。
- **没有读别人的审查报告**（按提示词要求“先独立成稿”：`95-feedback/reviews/2026-12-14-全面审查/` 只看过 README 文件名，未读正文）。
- **没有复跑 `90-meta/验证记录.md` 里的历史实测命令**（那些行号/输出只是读，未核）。
- **没有逐条审核 152 个 commit 的历史**（只看了 HEAD + 6 条近期 log）与 remote 差异。
- **没做过 10-skills 技能内容的准确性抽查**（994 个 SKILL.md 的内容不在本次判错范围内）。
- **没有跑 `sanitize_check --report`**（会写库：遵只读约定）；也没跑 `normalize_eol.py --check`、`refrank.py`、`shellscan.py`、`deps_scan.py`、`check_cutlist.py` 之外的写类脚本。
- **没有实测 `agent_reconcile` 的四类判定、`00-一键学习` 6 步里的 `--dry-run` 路径**等依赖用户技能目录的部分。
- **`uncertain` 项**：J-13 的“第七个工具”是谁（可能 selftest），J-07 的 `_variants` 是否本就不该算“本库”（按 `reading_ledger` 口径它被 excluded，我按全库计数报的口径差）。

---

## 附录 · reading_ledger.py stat 原文

（在库根执行 `python tools/reading_ledger.py init && python tools/reading_ledger.py stat` 后的原样输出）

```
读库进度
  L1  ····················  0/183  0%
  L2  ····················  0/2006  0%
  L3  ····················  0/8069  0%
  合计 0/10258 = 0%
```

（附注：本报告写盘时 `git status --short` 为 0 行——除新增的 `95-feedback/inbox/2026-12-16-jinlun-review.md` 之外未改仓库；审查期间 `tripwire.py` 对 `动作索引.md` 的一次写盘已 `git checkout` 还原。）

---

## 补记 · 提交前复核 @9b9e273a（2026-12-16 07:55 UTC+8）

提交时远端已前进到 `9b9e273a`（「第一份审查 13 条全采纳」）。在它上面逐条复看本报告：

- **已修**：J-03（`tripwire.py --check` → `OK 动作索引与生成器一致`，exit 0）、J-07（`00-必修课.md:18` 写明 10,258 不含 `_variants`、全库 14,855）、J-08（脱敏报告重生成：生成 2026-12-16 / 扫描 219）、J-13（30-tools/README 改「六个工具」）
- **部分修**：J-02 —— `20-experience/README.md` 域表已改（「11 份域 1016 条 + 技能治理 25 条 = 1041 条」，逐域 80/148/214/42/… 已改），但 `INDEX.md:44-55` 仍写 40/50/55/…，11 个域文件 H1 的「Cx · N 条」也未改
- **仍可复现**（未修）：J-01（P0，`安全与逆向.md:86,92,94` 的 ONE OS / `default@aes-key` / `172.16.255.0/24` / `TRADE_ID:…` 仍在）、J-04（39 篇）、J-05（13 个脚本）、J-09（tools/README 仍缺 21 个 py 名，tools 现 39 py）、J-10（40-methods 索引仍重复）、J-12（`tools/stats.py:143` 未变）、J-14（`INDEX.md:160` 未变）；J-11 的三条原文仍在（行号随 00-必修课 改动微移：122 / 155 / 63-70）

本报告的实测与证据仍以 `705562f` 为准；上列只是给维护者的对账，不替代原文。

---

本报告基于 2026-12-16 00:19:16（UTC+8） · commit 705562f，之后修过的以新 commit 为准
