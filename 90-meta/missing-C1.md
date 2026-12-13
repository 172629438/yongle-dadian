# C1 未收录源条目（4 条）

> **本文件为生成物**，由 tools/build_provenance.py 每次重跑覆盖，不要手工编辑；要改判据请改生成器。
> 由 `tools/build_provenance.py` 生成。相似度阈值 0.55。
> 「最高相似」供人工判断是否其实已收（改写幅度大时会低估）。

- **[C1-0003]** 【2026-09-26 审计注】本文件提到的 `豆包 / doubao / ARK` 已退役（豆包 / ARK 于 2026-09-10 定案彻底退役），相关条目作为**历史来源**保留；执行时不调用豆包，改用 DeepSeek V4.1 自身 + 自建对抗视角。
  - 最高相似 0.14 → C1-0062
- **[C1-0006]** <!-- [环境标注 2026-10-05] 本条含 Hana 平台特定内容（%AGENT_HOME%/%WORKBENCH% 路径符号、Hana 专有工具或宿主行为）；在 DSH 等其它宿主中需替换为等价做法，勿照搬。 -->
  - 最高相似 0.00 → None
- **[C1-0015]** 审查 Python 代码时，critical-code-reviewer(对抗+四级严重度)、code-review-and-quality(五轴框架)、code-review-skill(语言专项) 三个互补使用。【2026-08-24 更新】critical-code-reviewer 与 code-review-skill 均已删除（冗余整合），对抗深度审查方法论已吸收进 code-review-and-quality（SKILL.md 有"对抗审查"章节但残留 4 处 critical-code-reviewer 文本引用，属已知悬空引用，加载时以 code-review-and-quality 本体为准）。现审查标准组合 = code-review-and-quality 单 skill（内含 5 轴 + OWASP + 对抗审查）。 【对象已退役·2026-10-18：critical-code-reviewer 已并入 code-review-and-quality，本条中的"三个互补"现为两个】
  - 最高相似 0.32 → C1-0027
- **[C1-0039]** 2. 审查 Python 代码时，critical-code-reviewer(对抗+四级严重度)、code-review-and-quality(五轴框架)、code-review-skill(语言专项) 三个互补使用。【2026-08-24 更新】critical-code-reviewer 与 code-review-skill 均已删除（冗余整合），对抗深度审查方法论已吸收进 code-review-and-quality（SKILL.md 有"对抗审查"章节）。现审查标准组合 = code-review-and-quality 单 skill（内含 5 轴 + OWASP + 对抗审查）。 【对象已退役·2026-10-18：critical-code-reviewer 已并入 code-review-and-quality，本条中的"三个互补"现为两个】
  - 最高相似 0.30 → C1-0027
