# 聚之凯月度报告 · 文本替换式生成（2026-09 实例）

来源：2026-10-14 生成《聚之凯2026年9月财务数据分析报告》的实跑脚本与实测数据。
适用：以「上一期报告 docx」为模板、同版式换月的场景。当前版式为**六节结构**
（一 整体经营 / 二 盈利能力 / 三 营运能力 / 四 现金流 / 五 所有者权益 / 六 综合评估与展望），
4 张四列表。

## 文件
- `build_work.py` —— 主生成：复制模板 → 文本替换（17 段 + 4 表全格）→ 列宽重设 → 节标题 keepNext → WORK 版
- `clean_final.py` —— 容器清理：重写 core/app.xml、删缩略图 + rels 关系、settings 语言 ja-JP→zh-CN → FINAL 版
- `render_word_pdf.py` —— 本机渲染验收（Word COM；**本机无 LibreOffice**）
- `measure_cols.py` —— 列宽设计：hmtx 预测 + 「均分富余」算法输出四表列宽（合计=版心 9746）
- `calib_gen.py` / `calib_measure.py` —— Word 混排宽度校准实验（生成测试 docx → 渲染 → 实测）
- `calib_widths.txt` —— 2026-09 全部单元格文本的 Word 实测宽度（71 条）

## 下月复用步骤（换 2026-10 数据）
1. 核实新范本同版式（probe_docx_format.py；重点：版心 9746 twips、15/12/10pt 字号、4 张四列表）
2. 数据计算并先判口径：`未分配利润变动 == 净利润` ⇒ 利润表为 1-N 月累计数（脚本见会话历史 jzk_calc_sep 模式）
3. 更新 `build_work.py` 顶部数据块（PARAS / TABLES）；文本长度变化时重跑 `measure_cols.py` 重算 COLW
4. 渲染验收：`render_word_pdf.py`（Word COM）→ PDF → fitz 检查折行 / 页数 / 空白页
5. `clean_final.py` 清理 → 交付（reports 目录）

## 关键事实（2026-10-14 实测）
- **本机无 LibreOffice**；渲染验收走 Word COM（DispatchEx 独立进程，Quit 接口偶发 RPC 警告可忽略）
- **Word 混排自动加宽**：中文与数字直接交界处 Word 会自动加宽（常规≈2.2pt/处、加粗≈3pt/处）。
  列宽设计必须用 **Word 渲染实测宽度**，不能只用字体度量（hmtx/fitz 会少算）
- 模板页边距左右 2.2cm → 版心 **9746 twips**；每张表列宽合计必须 = 9746
- 列宽设计 = 每列 min（实测宽×20+216，含单元格边距）→ 富余均分 → 修尾差
- 分页：节标题需 `keepNext` 防「标题孤立页尾」（本次「五、所有者权益分析」必须加）
- 表格须设 `w:tblLayout type="fixed"` 锁定布局，防 Word 重排
- 范本自身缺陷（表1 折行）不要继承；范本元数据残留（python-docx、缩略图 jpeg、ja-JP）清理后交付
