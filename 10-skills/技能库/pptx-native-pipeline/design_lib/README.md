# design_lib · LONGi PPT 设计系统库

> ⚠️ **本库只是隆基设计资产之一（共 6 处）**。总入口见 `%HANAKO%\design-systems\隆基设计资产索引.md`。
> **冲突时以 `deck-apprentice/design_lib`（实测）为准**；本库 `longi_dark.json` 的 `gold` 为早期值，
> 其 `gold_note` 字段记录了 2026-09-26 实测的金家族（`F9F2CF` / `8A643E` / `C08B2F`）。

> 每验收一套好看的模板，就把它的设计 token 存进来。做 PPT 时从这挑最贴近的，自动对齐品牌语言。
> 使用：`python design_lib/../theme_extract.py 源.pptx -> token.json`，或直接引用本目录 `*.json`。

## 现有两套（LONGi 品牌）

### longi_dark · 高端暗夜（intro 版）
来源：`LONGi ESS intro-V1.3(3).pptx`（premium/corporate 英文版）
- **背景**：深藏青→近黑**渐变 + 左上淡蓝光晕**；封面/章节用**全幅摄影**
- **色板**：`bg0 070D1A / bg1 101F3A / bloom 2B4A73 / card 14233E / border 2A3D5C / txt FFFFFF / body AEBBD0 / gold D8A948 / red E60012`
- **字体**：Nunito Sans（标题 ExtraBold / 正文 Regular）
- **版式**：`18.9×10.63` 大画布；`margin 0.95`
- **特征**：白色大字标题+灰引导段；圆角细边框卡片+顶部图标框；页脚面包屑+金色章节行+页码；白/金/红细线数据
- **参考** `design_lib/../SKILL.md` 细节清单

### longi_light · 商务浅色（价格会议版）
来源：`2026年9月储能产品月度价格会议汇报PPT` / `工商业储能产品价格会议.pptx`（中文汇报）
- **背景**：浅蓝灰 `F4F6F9` + 白卡片 `FFFFFF`（1px `DCE3EA` 边框、圆角）
- **色板**：`red E60012 / gold F8B62D / orange EA5514 / title 1F2430 / sub 404655 / gray 6B7280 / highlight_bg FBE9E9`
- **字体**：Arial（中文回退）
- **版式**：`13.33×7.5`；`margin 0.7`
- **特征**：左上**红竖条+加粗标题**、右上 **logo + 商密 AA**；卡片**左红/金竖条 + 大数值(GP≥45%)**；红色箭头流程；胶囊 chip；**粉红高亮条**装结论；页码右下；表格**表头跨列居中**、交替行色
- **要点**：表格只做表头跨列/对齐/字号统一；**禁止硬改行列宽高**（会溢出）

## 通用铁律（两者共用）
1. 主题色**只从源文件/用户指定**提取（theme1 + 形状填充双跑，以形状为准）
2. 每点/产品标签**必须含产品名**，标签不互盖、不被边缘裁（右缘左移右对齐）
3. 输出**原生可编辑**（python-pptx 形状+文本框），不贴图
4. 交付前 **preview 渲染 + audit**（越界/溢出/重叠/表头对齐），12 条细节清单见 `SKILL.md`
