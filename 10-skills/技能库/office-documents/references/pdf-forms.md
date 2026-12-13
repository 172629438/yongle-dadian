# PDF 表单：字段提取与填写

> **来源等级分级：**
> - A 路（可填字段）：**官方文档 + 本机实测**——check / extract / fill / 回读四步跑通，中文值警告为实测所得。
> - B 路（坐标填表）：**仅官方转写，未实跑**——结构提取与包围盒校验未在本机用真实表单验证过。
> - 依赖表：**本机实测**（pypdf 6.13.2 / pdfplumber 0.11.9 / Pillow 12.2.0 已装；pdf2image 缺）。
>
> 来源：Anthropic 官方 `skills/pdf`（`forms.md` + 表单脚本，2026-10-21 落盘并做过本机依赖实测）。
> 脚本位置：`scripts/pdf_forms/`。知识范围：**可填写表单**（AcroForm）与**不可填写表单**（扫描件/印刷体，靠坐标定位写注释）两条路。
> 不覆盖：PDF 任意文字替换（文本是绘制指令，不是文档流）、扫描件 OCR。

---

## 零 · 先判走哪条路

```bash
python scripts/pdf_forms/check_fillable_fields.py <input.pdf>
```

- 输出「This PDF has fillable form fields」→ 走 **A 路：可填字段**
- 输出「does not have fillable form fields」→ 走 **B 路：坐标定位 + 文字注释**

判错了会白干：A 路的 PDF 底层有 AcroForm 字段对象，值写进字段；B 路的 PDF 只是画上去的格子，只能在指定坐标贴文字。

---

## A 路 · 可填写表单

### A.1 提取字段结构

```bash
python scripts/pdf_forms/extract_form_field_info.py <input.pdf> field_info.json
```

输出一个字段列表，每个字段含：

| 键 | 含义 |
|---|---|
| `field_id` | 字段唯一 id，填写时按它匹配 |
| `page` | 页码，**从 1 开始** |
| `rect` | `[left, bottom, right, top]`，**PDF 坐标，y=0 在页面底部** |
| `type` | `text` / `checkbox` / `radio_group` / `choice` |

按类型附加：

- `checkbox`：`checked_value`（设为该值即勾选）、`unchecked_value`（设为该值即取消）
- `radio_group`：`radio_options: [{ value, rect }]`，取值用其中某个 `value`
- `choice`：`choice_options: [{ value, text }]`，`value` 是写进去的值，`text` 是给人看的显示文本

### A.2 弄清每个字段是干什么的

字段 id 常是 `Text1`、`Checkbox12` 这种无语义命名，必须看页面才知道该填什么：

```bash
python scripts/pdf_forms/convert_pdf_to_images.py <input.pdf> <output_dir>
```

拿到逐页 PNG 后，用 `rect` 换算到图片坐标去定位该字段（换算时注意 `rect` 的 y 是从页底算的）。

### A.3 写值文件

```json
[
  { "field_id": "last_name", "description": "用户姓氏", "page": 1, "value": "张" },
  { "field_id": "Checkbox12", "description": "是否年满 18", "page": 1, "value": "/On" }
]
```

- 复选框的 `value` 用它的 `checked_value`（常见是 `/On`），不是 `true`/`"是"`。
- 单选组用 `radio_options` 里的某个 `value`。
- `page` 必须与 `field_info.json` 一致。

### A.4 填写并自检

```bash
python scripts/pdf_forms/fill_fillable_fields.py <input.pdf> field_values.json <output.pdf>
```

脚本会校验 id 与值合法性，报错就改值文件重跑——**不要改脚本绕过校验**。

---

## B 路 · 不可填写表单（坐标 + 注释）

### B.1 先试结构提取（更准）

```bash
python scripts/pdf_forms/extract_form_structure.py <input.pdf> form_structure.json
```

产出四类东西：`labels`（每个文本元素的精确坐标）、`lines`（定义行边界的横线）、`checkboxes`（小方框及其中心点）、`row_boundaries`（由横线算出的行上下边界）。

**看图判断走哪条**：`labels` 里有语义正常的文字 → 走 **B-A 结构定位**；全是 `(cid:X)` 这种乱码（扫描件/图）→ 走 **B-B 视觉估位**。

### B.2 坐标系统（这里最容易翻车）

| 来源 | y 轴方向 | 在 fields.json 里声明 |
|---|---|---|
| `extract_form_structure.py` 输出 | **y=0 在页面顶部，向下增大** | `pdf_width` / `pdf_height` |
| `pypdf` 的 `rect` | y=0 在页面**底部**，向上增大 | 同上，但数值要自己换算 |
| 页面图片像素 | y=0 在图片顶部 | `image_width` / `image_height` |

两套 y 方向相反，混用会把字贴到页面另一头。**同一份 fields.json 里只允许一套坐标系**。

### B.3 B-A 结构定位：用标签推输入区

1. **合并标签组**：相邻文本元素拼成一个标签（`Last` + `Name` → `Last Name`）
2. **认行**：`top` 相近的标签属于同一行
3. **定输入区**：入口 `x0 = 标签 x1 + 5`（留一点间隙），`x1` 取下一个标签的 `x0` 或行边界；`top` 与标签一致，`bottom` 取下一行边界线
4. **复选框**：直接用它检测出的方框坐标

结构提取会漏东西：圆形复选框、复杂图形、颜色很淡的元素通常抓不到——这些单独走 B-B 补。

### B.4 B-B 视觉估位：裁切放大再定坐标

1. 先在图上看个粗略位置
2. 用 ImageMagick 裁一块（比估计区域各边多留约 50px）：`magick page_1.png -crop 300x80+50+120 +repage crops/name_field.png`
3. 在裁切图上读出精确边缘，再换算回整页：`full_x = crop_x + crop_offset_x`
4. 每个字段重复，邻近字段合并进同一块裁切

### B.5 fields.json 格式

```json
{
  "pages": [ { "page_number": 1, "pdf_width": 612, "pdf_height": 792 } ],
  "form_fields": [
    {
      "page_number": 1,
      "description": "姓氏输入区",
      "field_label": "Last Name",
      "label_bounding_box": [43, 63, 87, 73],
      "entry_bounding_box": [92, 63, 260, 79],
      "entry_text": { "text": "Smith", "font_size": 10 }
    }
  ]
}
```

### B.6 混合模式

结构提取能拿到大部分字段时：结构来的字段用 `pdf_width/pdf_height`，视觉估的字段先换算成 PDF 坐标再写（`pdf_x = image_x × pdf_width / image_width`），最后统一成 PDF 坐标系。

### B.7 填之前必验包围盒

```bash
python scripts/pdf_forms/check_bounding_boxes.py fields.json
```

查两类致命错误：**框与框相交**（文字会互相压）、**框太小装不下该字号**。报错就改 fields.json，不要调小字号蒙过去。

### B.8 填写与复核

```bash
python scripts/pdf_forms/fill_pdf_form_with_annotations.py <input.pdf> fields.json <output.pdf>
python scripts/pdf_forms/convert_pdf_to_images.py <output.pdf> <verify_dir>
```

脚本会按声明的坐标系自动换算。复核方式就是**看图**：转成图片确认文字落位。

---

## 三 · 本机依赖实测（2026-10-21）

| 包 | 状态 | 被谁用 |
|---|---|---|
| pypdf 6.13.2 | 已装 | check_fillable_fields / extract_form_field_info / fill_fillable_fields / fill_pdf_form_with_annotations |
| pdfplumber 0.11.9 | 已装 | extract_form_structure |
| Pillow 12.2.0 | 已装 | create_validation_image |
| pdf2image | **未装** | convert_pdf_to_images（还需要 Poppler 二进制） |

`convert_pdf_to_images.py` 在本机跑不起来，除非补装 `pdf2image` + Poppler。替代路径：

- 只要看图：用平台截图/渲染能力，或 `office-documents` 既有的 pdfplumber 文本层 + 页面尺寸做坐标核对
- 需要整页位图：`pip install pdf2image` 并从 Poppler 发行版补 `pdftoppm`

**不要因为这一步缺依赖就跳过 B 路的坐标核验**——A 路不需要它。

**自检**：改过脚本或换环境后跑 `python scripts/pdf_forms/selftest.py`——它会现造一份带字段的 PDF，跑通 check → extract → fill → 回读全链，通过时打印 `SELFTEST PASS`。不依赖外部样本。

---

## 四 · 常见坑

- **`page` 从 1 开始**（pypdf 内部 0 基，脚本已经替你转了，自己写别转错）。
- **复选框值不是布尔**：写 `true` 不会勾上，要用 `checked_value`。
- **字段 id 大小写敏感**，`Text1` 与 `text1` 是两个字段。
- **把 AcroForm 当普通文本编辑**：直接改 PDF 文本流会破坏表单对象，A 路必须走字段写入。
- **中文值**：字体嵌入受限的字段可能显示成方块，填完必须看图确认，不要只看脚本无报错。
  **本机实测（2026-10-21）**：往字段写「张」时 pypdf 会直接警告 `Text string '张' contains characters not supported by font encoding. This may result in text corruption.`——返回值能读回来，但**外观流可能没跟上**。处置：改用 `update_page_form_field_values(..., auto_regenerate=True)` 重建外观流，或换嵌入中文字体的字段；无论哪种，最终验收一律转图看。
- **加密/签名 PDF**：字段写入会失败或使签名失效；投标类文件填完再签，顺序不能反。
