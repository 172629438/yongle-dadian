# C13 未收录源条目（1 条）

> **本文件为生成物**，由 tools/build_provenance.py 每次重跑覆盖，不要手工编辑；要改判据请改生成器。
> 由 `tools/build_provenance.py` 生成。相似度阈值 0.55。
> 「最高相似」供人工判断是否其实已收（改写幅度大时会低估）。

- **[C13-0026]** 隆基设计资产曾散落 6 处且互不知晓（design-systems 文档 / tools/longi_tokens.py / tools/longi_deck_kit.py / pptx-native-pipeline design_lib / deck-apprentice design_lib / longi-visual-system），并存在数据冲突（longi_dark gold=D8A948 vs 实测 F9F2CF）。已建 `design-systems/隆基设计资产索引.md` 作单一入口，裁定权威顺序：实测 > 代码真值 > 规范 > 生成 token。凡多份资产描述同一品牌时，先建索引再改数据。 （2026-10-19 注：pptx-native-pipeline 已并入 pptx-pro，原技能已退役）
  - 最高相似 0.29 → E31-0033
