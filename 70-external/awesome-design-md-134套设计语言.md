# awesome-design-md · 134 套品牌设计语言

> **来源**：`VoltAgent/awesome-design-md` · 快照 2026-12-21 · commit `990a5dcc` · **MIT**
> **收录**：Hana-home `reports/awesome-design-md-20261228/awesome-design-md-整合报告.md` 摘编（2026-12-29 引入）
> **一句话**：134 份品牌级 DESIGN.md——做 PPT/界面没有品牌规范时，从这里**选 1 套**当 `style_ref`，不许凭感觉配色。

---

## 一、里面有什么

- **134 个品牌**的设计语言（`design-md/<slug>/DESIGN.md` → `references/brands/<slug>.md`，3.98 MB）。
- 两种格式：**121 份** YAML frontmatter + tokens（色板/字号/间距）· **13 份**九节正文（plain）。
- 分类（11 类）：AI 23 · 开发者 18 · 数据/DevOps 18 · 效率 15 · 设计 8 · 金融 13 · 电商 7 · 消费 19 · 企业 3 · 汽车 7 · 复古 2。

## 二、怎么用（跟 PPT 链的接法）

| 阶段 | 改了什么 |
|---|---|
| 第 2 阶段「定语言」 | 有品牌规范 → 客户体系；**其它 → 从 134 选 1 个 `style_ref`（兜底 design_tokens）** → 交接物写 `style_ref: <slug>` + 6 个 style_tokens |
| 冲突裁决表 | 新增一行：没品牌规范时必须从 134 选 1 个写进 brief，不行就写 `style_ref: none` + 理由 |
| 第 9 阶段视觉验收 | 对照 `style_ref` 的 **Do's and Don'ts** 逐条核（Do 至少 5 条 / Don't 为 0） |
| flow 的 style 步 | 验收加一条「风格参照已定」 |
| flow 的 review 步 | 验收加一条「对照 Do's and Don'ts」 |

**6 个 style_tokens**：`canvas` / `surface` / `ink` / `ink_muted` / `hairline` / `accent`——选完立刻把色值写进 brief。

## 三、转译规则（DESIGN.md → PPT）

- 颜色按**角色**（canvas/surface/ink…）转，不按原色值照抄。
- **px → pt**、单位换算、字体替换：有转译文档（`ppt-translation.md`）。
- **专有字体本机没有**（SF Pro / Söhne / Linear Display 等）→ 换「字体可信度清单」里的 A/B 级字体，不许写一个本机没有的字体名。
- 丢掉什么、brief 模板、验收清单——都在转译文档里。

## 四、选型方法

- **气质选型，不是自动语义匹配**：先想「这份材料要什么气质」（深色科技 / 高端编辑 / 金融 / 咨询 / 汽车 / 消费 / 设计 / 复古 / 中文）→ 查 `selection-guide.md` 或 `designmd.py list <英文词>`。
- `designmd.py brief <slug>` 给一页摘要（主色 + 字号阶梯 + Do/Don't）。

## 五、来源与许可

- 原样拷入（134 份 DESIGN.md 不改），`PROVENANCE.md` + `LICENSE-upstream.txt` 记来源/commit/许可。
- 134 套的 Do's and Don'ts 是它的原文，转译时可以引用、不要覆盖。

## 编者注

**这一条真正的方法论是「把外部资产接进链，而不是装完就完」。**
整合报告自己那句：「关键不是装 skill，而是把『非品牌必选 1 个 style_ref』写进阶段 + 裁决表 + flow 验收，并在 SKILL 里给出转译规则，否则 134 套只是躺在硬盘上。」——物尽其用的判据是：**它在链上哪一步被强制点名**。
