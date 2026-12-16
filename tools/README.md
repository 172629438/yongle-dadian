# tools/ · 本库自带的检查器

> **本文件为原创。** 这些工具只服务于本库，不依赖任何宿主平台。
>
> **触发规则只有一套**：`90-meta/AUTONOMY.md` 第三节。本文件不再另立"按需跑"的口径——
> 2026-12-13 复核指出过：三套并存的触发规则会让"只跑一部分"变得合法。

## 一、自证四件套（每次提交前必跑，由 hook 强制）

```bash
python tools/run_all.py      # 一条命令跑完下面四件，任一失败整体返回 1
```

| 脚本 | 查什么 | 通过判据 |
|---|---|---|
| `sanitize_check.py` | 脱敏三重：路径白名单 / 凭据正则 / 关键词分级 | 路径 0 / 凭据 0 / 必挡词 0 |
| `link_check.py` | 断链 / 缺 README / 缺来源标注 / 裸文件名引用 | 全部 0 |
| `deadref_check.py` | 正文里提到已删文件的地方（`link_check` 抓不到裸文件名） | `DEADREF: 0` |
| `selfcheck.py` | 结构完整 / 数字可复算 / 空壳 / 台账 / 章程结构 / **检查器是否受管辖** | 退出码 0 |

`run_all.py` 是这四件的唯一入口。**没有"只跑一部分"这个选项**——那是把刹车拆了。

## 二、按动作触发（不在四件套里，但该做）

| 脚本 | 干什么 | 什么时候 |
|---|---|---|
| `intake.py` | **收录器**：从源仓取文件 → 加来源头 → 机械脱敏 → 写目标 → 报台账 | 每次收录 |
| `verify_remote.py` | **远方自证**：clone 远端逐文件比 SHA-256 | 每次推送后（**依赖网络，失败先看是不是 SSL/代理问题，别急着认定内容不符**） |
| `compare_source.py` | **反向校验**：库内每条经验回源库比对，逐条算相似度并列出偏离最大的条目 | 大批量收录后（验证是原文照录还是摘要改写） |
| `fix_counts.py` | **数字校准**：按实际编号数重算各域文件的「收录/剔除」数字，保持「原文 = 收录 + 剔除」自洽 | 新增或删减条目后（数字行禁止手写） |
| `check_cutlist.py` | **漏账校验**：展开剔除表里的范围写法，列出「既没收也没在表里」的编号 | 每次收录后（应报 0 条未归类）。**基线前提**：`HANA_SRC` 必须指向收录当时的源快照；源库漂移时它退出码 2 报「基线不匹配」，不是漏账 |
| `build_cut_index.py` | **逐条索引**：把 500+ 条剔除项拆成一行一条，注明理由在哪份文件的哪一行 | 剔除表变动后（生成 `90-meta/cut-index.md`） |
| `sample_audit.py` | **抽样人工审**：把相似度最低的一批条目与源文并排打出，逐条看是「改写」还是「失真」 | 大批量收录后（脚本只能算相似度，失真得人判） |

## 三、提交闸门

| 文件 | 作用 |
|---|---|
| `.githooks/pre-commit` | 跑 `run_all.py`，红了就拦提交 |
| `.githooks/commit-msg` | 校验提交信息三要素：改了什么 / 凭什么 / 怎么验的 |

启用（新环境第一次）：

```bash
git config core.hooksPath .githooks
```

## 四、跑法

```bash
# 自证四件套（提交前）
python tools/run_all.py

# 收录（需先把源仓克隆到某目录，用环境变量指过去）
export YD_REPOS_DIR=/path/to/repos
python tools/intake.py --list 90-meta/specs-batch1.txt

# 脱敏三重检查（写报告）
python tools/sanitize_check.py --report

# 远方自证（推送后）
python tools/verify_remote.py
```

## 五、五个脚本共同的三个设计决定

1. **默认拒绝**：凭据模式命中即拦截，不做「看起来像误报就放过」。
2. **不写命中串**：脱敏记录只写「N 类 / M 处已替换」，不把命中内容写进文件头——否则下一轮扫描会把文件头当成残留，形成永远修不完的假阳性。
3. **自指排除**：检查器与它生成的报告不计入自己的统计，因为报告里必然出现被检查的词。报告开头会声明这一点。

## 六、已知边界（不是漏洞，是限制）

| 边界 | 后果 | 处置 |
|---|---|---|
| `_inbox` 不进脱敏扫描 | 往里放未脱敏素材，扫描是盲的 | 见 `_inbox/README.md`：**该目录一律视作未脱敏**，禁止被正文引用 |
| `sanitize_check.py` 豁免 `sanitization.md` / `sanitization-appendix.md` | 这两份最该查的文件靠人工过 | 人工过的结论写进 `sanitization-report.md`，无记录即视为没查 |
| `BLOCK_KW` 是硬编码词表 | "必挡词 0" 只等于"这 5 个词 0"，不等于脱敏干净 | 每收一个新客户/账号，必须同步加词；加词属红区（改检查器） |
| `selfcheck.py` 只判结构与数字 | 内容退化成空话，它查不出来 | 内容质量靠 `link_check` 的来源标注 + 只读复核，不靠自检脚本 |

## 七、一键学习用（不在四件套里）

| 脚本 | 干什么 | 什么时候 |
|---|---|---|
| `agent_install.py` | 把 `10-skills/技能库/` 的 994 个技能拷进 `--skills-dir`（宿主技能目录）；`--verify` 只验、`--dry-run` 只看、`--force` 覆盖 | 新 agent 一键学习第 4 步（`00-一键学习.md`） |
| `agent_route_check.py` | 路由自检：994 技能到位 + `skill-orchestrator` 在位 + 它点到的 348 个都在 + frontmatter 完好 | 一键学习第 5 步；装完技能后 |
| `agent_reconcile.py` | 已有资产的 agent 的对账表：你的技能目录 × 994 技能 → NEW / SAME / DIFF / LOCAL（`--out` 写 md，`--json-out` 写验收要读的快照，`--selftest` 自检；哈希先行尾归一） | 融合升级第 2 步（`00-融合升级.md`） |
| `agent_fusion_check.py` | 融合验收：读 FUSION-REPORT.json + FUSION-LOG.md，核 NEW 真装了 / DIFF 有账且写了融合就真的改过文件 / LOCAL 还在 → `FUSION: OK` | 融合升级第 6 步（没它 = 没融完） |
| `selfdrive.py` | 不依赖平台的任务自驱内核（init / plan / start / done / check / status / finish） | `00-自驱系统.md`；没有 task-driver 的宿主用它 |
| `reading_ledger.py` | 读库账本（init / rescan / stat / next / mark / mark-batch / verify） | `00-必修课.md` 第二件；读库必用 |

---

## 附 · tools/ 下 39 个 py 一览（2026-12-16 快照；以 `ls tools/*.py` 为准）

```text
agent_fusion_check.py     agent_install.py          agent_reconcile.py        agent_route_check.py
build_cut_index.py        build_provenance.py       bulk_skills.py            check_cutlist.py
check_exempt_kw.py        check_tools_refs.py       compare_company.py        compare_source.py
deadref_check.py          deps_scan.py              desensitize_pass2.py      diff_by_text.py
drop_backfill.py          fix_counts.py             fix_guide.py              gen_deps_md.py
import_copilot.py         import_source.py          intake.py                 link_check.py
normalize_eol.py          reading_ledger.py         refrank.py                retitle.py
run_all.py                sample_audit.py           sanitize_check.py         selfcheck.py
selfdrive.py              shellscan.py              skills_index.py           stats.py
sync_counts.py            tripwire.py               verify_remote.py
```

38 个检查器 + `intake.py`（收录工具，不计检查器）。上面表格点过名的看表格；没点名的在文件名里点一下就知道干嘛。
