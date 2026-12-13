---
name: thesis-docx
description: "Format thesis/dissertation Word docs: normalize styles, captions, page numbers, section levels, Mermaid figures, LaTeX listings. Triggers: Word formatting, thesis formatting, Word, docx formatting."
---

## Rules

- Prefer Microsoft Word desktop automation over WPS. WPS degrades layout fidelity for thesis formatting.
- **Audit first, edit second.** Never make broad formatting changes before understanding the document's internal state.
- **Styles are the single source of truth.** Reduce direct formatting; bring the document under style control.
- Edit content only from user-provided facts. Never invent experimental data, system structure, or results.
- Write in normal thesis voice, not AI-workflow voice. Forbidden: "based on existing code", "per the provided outline", "according to your requirements", or any wording that sounds like prompt notes.
- **Verify page-level output** before claiming completion. Export to PDF and review every page.

## Workflow

1. **Check Word availability**: Run `powershell -ExecutionPolicy Bypass -File scripts/check_word_com.ps1 -Json`. If Word/COM/DOM is unavailable, stop and tell the user to install desktop Microsoft Word.
2. **Collect constraints**: Thesis template, school formatting guide, screenshots, existing document, sample pages, explicit chapter rules. Classify into:
   - `must enforce`: school guide, template, user-confirmed rules
   - `preserve current state`: anything the guide does not define
3. **Audit OOXML**: Run `scripts/audit_docx_ooxml.py` before bulk edits. Detect hidden indentation, section drift, stale REF display text, style-ID mismatches.
4. **Standardize via styles**: Reuse and repair existing styles. Create missing styles only when no match exists. Logical style buckets: `Body Text`, `Heading 1/2/3`, `Figure Caption`, `Table Caption`, `References`, `Abstract`, `Keywords`, `Appendix Title`. Before changing any style globally, inspect for direct paragraph formatting overrides.
5. **Generate figures**: Use Mermaid for architecture, E-R, flow, and state diagrams. Every node/field/relation must trace to user-provided material (code, schema, docs). If materials are insufficient, refuse and ask.
6. **Typeset code**: Use LaTeX conventions. Keep only code relevant to the argument. Preserve real identifiers. No synthetic filler code.
7. **Final audit**: Structure audit (styles, captions, references, page numbers, cross-references, hidden paragraph overrides). Export to PDF. Review page by page. Only then claim completion.

## High-Risk Pitfalls

- Style names that look correct but map to wrong style IDs
- Paragraph-level direct formatting that overrides intended style
- `firstLineChars` or numbering indentation creating invisible extra indents
- TOC/cross-reference fields showing stale display text
- Section-level first-page settings silently removing headers or page numbers
- Word vs. WPS differences in table row height, vertical alignment, code box clipping
- Punctuation normalization accidentally rewriting DOIs, URLs, code, or English references

## Quality Gates

Before claiming completion:
- [ ] Document is style-driven after all edits
- [ ] Captions, numbering, page breaks, TOC are coherent
- [ ] Cross-references display correct target labels, not stale field text
- [ ] Section settings don't silently remove page headers/numbers
- [ ] References match school rules; DOI/English references undamaged
- [ ] Every diagram and code block is grounded in user material
- [ ] PDF exported and inspected page by page
- [ ] If Word automation or PDF verification was unavailable, explicitly warn about unverified layout fidelity

---

> **以下章节于 2026-10-19 自另一台 Hana 的同名技能并入**（来源：`hana-asset-pack-20261019/01-skills/thesis-docx/SKILL.md`），原文未改；用于补齐本机版本缺失的判据与边界。

## 视觉与样式读数矛盾时：查这 8 个隐藏项（2026-10-19 从 `references/paper-format-workflow.md` 提炼）

`python-docx` 读到的样式参数**不等于** Word 实际渲染。看着不对但对不上样式时，逐个查：
1. `firstLine` / `firstLineChars`（首行缩进的两种表示，单位不同）
2. 段落上的**直接** `w:ind`（覆盖了样式缩进）
3. 编号（numbering）自带的缩进
4. `titlePg`（首页不同）
5. `differentFirstPageHeaderFooter`（首页页眉页脚独立）
6. REF 域的**显示文本**（域值与缓存显示可能不一致）
7. run 级**直接**格式（字体/字号被逐字覆盖）
8. 节（section）设置与分页行为

**三类范围先分开再动手**：校方明确要求 / 用户自定家常 / **未指定但必须原样保留的区域**。第三类最常被“全局规范化”误伤。

**顺序不能乱**：审计现状 → 映射目标样式 → **只规范化有依据的部分** → 再修页码/目录/节/参考/图号 → 从 Word 导 PDF 逐页看 → PDF 过了才算完成。

**五条禁止**：重手工格式与样式驱动混用 · 模板证据缺失时自己编校规 · 把 WPS 渲染当最终结果 · 审计未完成就全局规范化 · PDF 未逐页看就宣称检查完。
