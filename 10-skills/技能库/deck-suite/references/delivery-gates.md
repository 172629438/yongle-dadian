# PPT 交付闸门 · Delivery Gates

> 定位：`deck-suite` 的硬门清单，所有 PPT / 演示稿 / 胶片类交付必经。
> 建立：2026-10-22（模块 03 整合）。唯一事实源——其他 PPT 技能只引用，不另写门。
> 上游：内容规划在 `deck-suite` 前三段（受众 → 故事线 → 大纲）；工程生产走 `pptx-pro`；工具在 `%HANAKO%\tools\`。

---

## 0. 三道门，一句话

```
门 1 内容门（开工前）→ 门 2 版式门（逐页 + 分批）→ 门 3 交付门（全篇）
任一门不过 → 不交付。
```

---

## 1. 门 1 · 内容门（动手前）

判据（逐条答，有一项不过就回内容，不进设计）：

- [ ] 受众、场景（投影/屏幕/打印）、页数、比例已确认
- [ ] 每页一个命题；标题是观点句，不是名词串
- [ ] 标题里出现"和 / 与 / 以及" = 两件事，拆页
- [ ] 每个数字有口径（时间点 / 范围 / 单位）与来源
- [ ] 能拿着大纲逐页说出"这页要对方记住哪一句"

产物：大纲 + 页序 + 演讲备注骨架。落盘位置：任务工作区，不散在聊天里。

---

## 2. 门 2 · 版式门（逐页 + 分批）

### 2.1 每页生成后（秒级，不渲染）

```bat
python %HANAKO%\tools\pptx_deep_dump.py <pptx> <outdir>
```

看本页三条：越界（出画布）、文本溢出（文字框装不下）、元素重叠（超阈值相交）。
`pptx_deep_dump.py` 输出全量 JSON + 逐页可读 report，参数只有 `<in.pptx> [outdir]`，没有 `--help`。

**不过就改，不进下一页。** 几何问题在这一步抓，成本是秒级。

### 2.2 每 4–6 页渲染一次（视觉回读）

```bat
python %HANAKO%\tools\pptx_align_check.py <pptx> --render <outdir> --tol-mil 20
```

或用渲染单一真源：

```bat
python %HANAKO%\tools\pptx_render.py <pptx> <outdir>
```

渲出的 PNG 交 `ds-vision` 逐图看（按读图协议：L1/L4/L5 必读，结论要带动或改的动作）。

### 2.3 全篇收口（定稿前）

```bat
python %HANAKO%\tools\pptx_gate.py <pptx> --tol-mil 20
```

- **硬项**：对齐闸门（`pptx_align_check`）、字体检查（`pptx_font_check`）——任一 FAIL，退出码 1，**不得交付**。
- **提示项**：版式体检（`pptx_layout_audit`）、标题校验（`pptx_action_title`）——只报告，不改退出码，但报告里的问题要逐条处理或写理由。

---

## 3. 门 3 · 交付门（全篇）

- [ ] `design-receipt.md` 八项量化回执填完（`aesthetic-core\references\design-receipt.md`），数值来自成品实测
- [ ] `delivery-checklist.md` A 段 9 条 + B 段 12 条逐条答"是"；答"否"必须有理由
- [ ] 真实打开成品翻一遍（WPS 逐页），不是只看文件生成成功
- [ ] 覆盖范围、数据来源、缺口写进交付说明

---

## 4. 失败处理（止损）

- 同一类问题连续 2 轮仍在（对齐漂、溢出反复）：**停手，判定骨架或预算错了**，回门 1 改页序/密度，不做 ±5px 微调。
- 修复引入新 P0：立刻回滚到备份版本，标记待人工，不在坏版本上叠修。
- 软信号一轮最多修 2 条，修多了会震荡。

---

## 5. 工具表（谁干什么，别重复造）

| 工具 | 形态 | 查什么 |
|---|---|---|
| `tools\pptx_gate.py` | **入口**，退出码 0/1 | 串联四项：对齐 + 字体（硬）、版式 + 标题（提示） |
| `tools\pptx_align_check.py` | CLI，可 `--render` | 五条基准线漂移；渲染 PNG |
| `tools\pptx_font_check.py` | CLI | 字体可信度（A/B/C/D 级，缺字体外发会乱码） |
| `tools\pptx_layout_audit.py` | CLI | 版式体检 |
| `tools\pptx_action_title.py` | CLI | 标题是否为观点句 |
| `tools\pptx_deep_dump.py` | CLI，`<pptx> [outdir]` | 结构/几何/文本/字体/颜色/图片/表格/图表全量解剖 |
| `tools\pptx_render.py` | CLI | 渲染单一真源（WPS COM），`vision_qa.py` 与 `deck-apprentice/render_wps.py` 都委托它 |
| `tools\layout_validator.py` | **库，不是 CLI** | 越界/重叠/溢出/对比度；只能 `from layout_validator import validate_pptx`，命令行跑无输出 |
| `skills\pptx-native-pipeline\*.py` | 库 | 模板解剖（template_analyze）/ 纠正（corrector）/ 主题（theme_extract）/ 绘制（painter）/ 双版本（dual_version）——**是库，不是流程** |

---

## 6. 与其它资产的关系

- 内容规划与叙事：`deck-suite` 前三段。
- 生成与美化：`pptx-pro`（其"交付前必跑"指向本文件）。
- 视觉审美：`aesthetic-core`（回执与清单）、`longi-visual-system`（品牌视觉）。
- 看图：`ds-vision`（按读图协议执行）。
- 品牌模板：`brand-pptx`（有 .pptx 模板时；本机缺 soffice/pdftoppm/tesseract，视觉 QA 降级跑 L0）。
- 拆解学习：`deck-apprentice`（产 design_lib，终不出 deck）。

---

## 7. 变更记录

- 2026-10-22 建立。依据：8 个 PPT 技能证据盘点（428 会话，toolCall 为准）——8 技能全部低频、10-21 真实生产靠现场写生成器、`pptx_gate.py` 已存在但从未被调用。
