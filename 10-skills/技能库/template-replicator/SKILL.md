---
default-enabled: true
name: template-replicator
description: '模板格式提取与复刻：从 DOCX/PPTX/XLSX 提取全部格式规则（字体/字号/颜色/样式/布局/间距/边框/数字格式）→ 生成格式规格 JSON → 驱动同规格输出。也支持从参考文档提取结构规则。触发：按模板生成、套模板、格式复刻、一模一样做一份、文档 SOP。不用于无模板的自由创作。'
license: MIT
metadata:
  version: "1.0.0"
  category: document-intelligence
  depends_on:
    - office-format-analyzer
    - minimax-docx
    - minimax-xlsx
    - pptx-pro
---

# Template Replicator

三步闭环：提取 → 规格化 → 驱动生成。
## 工作流总览

```
模板文件 ──Phase 1──→ 格式规格 JSON ──Phase 2──→ 验证 ──Phase 3──→ 生成引擎 ──→ 新文件
                        │
                        ├── fonts: { 标题: {name,size,bold,color}, 正文: {...}, ... }
                        ├── styles: { Normal: {...}, Heading1: {...}, ... }
                        ├── layout: { margins, orientation, columns, ... }
                        ├── elements: { 封面: {...}, 正文页: {...}, ... }
                        └── rules: { 结构层, 内容层, 表达层, 工作流层 }   ← 提取相扩展（文本类参考源）
```

## Phase 1: 提取格式规格

### 1.1 判断文件类型

```powershell
$ext = [IO.Path]::GetExtension($templatePath).ToLower()
$type = switch ($ext) {
    ".docx" { "word" }
    ".pptx" { "ppt" }
    ".xlsx" { "excel" }
    default { throw "不支持: $ext" }
}
```

### 1.2 DOCX 模板规格提取

```powershell
Expand-Archive -Path $templatePath -DestinationPath "_template_work" -Force

# 1. 样式提取
[xml]$styles_xml = Get-Content "_template_work\word\styles.xml"
[xml]$theme_xml = Get-Content "_template_work\word\theme\theme1.xml"

# 提取默认字体（来自文档默认设置）
$docDefaults = $styles_xml.styles.docDefaults
$defaultFont = $docDefaults.rPrDefault.rPr
$defaultFontName = $defaultFont.rFonts.ascii ?? "Calibri"
$defaultFontSize = if ($defaultFont.sz.val) { [int]$defaultFont.sz.val / 2 } else { 11 }
$defaultColor = $defaultFont.color?.val ?? "000000"

# 提取所有样式 → 格式规格
$wordSpec = @{
    document = @{
        defaultFont = $defaultFontName
        defaultSize = $defaultFontSize
        defaultColor = "#$defaultColor"
    }
    styles = @{}
    layout = @{}
}

# 从第一个 section 提取页面设置
[xml]$doc_xml = Get-Content "_template_work\word\document.xml"
$sectPr = $doc_xml.document.body.sectPr
if ($sectPr) {
    $wordSpec.layout = @{
        pageWidth = $sectPr.pgSz.w       # DXA
        pageHeight = $sectPr.pgSz.h
        marginTop = $sectPr.pgMar.top
        marginBottom = $sectPr.pgMar.bottom
        marginLeft = $sectPr.pgMar.left
        marginRight = $sectPr.pgMar.right
        orientation = if ([int]$sectPr.pgSz.w -gt [int]$sectPr.pgSz.h) { "landscape" } else { "portrait" }
    }
}

# 逐样式提取
$styles_xml.styles.style | ForEach-Object {
    $s = $_
    $sid = $s.styleId
    if (-not $sid) { return }
    
    $rPr = $s.rPr
    $pPr = $s.pPr
    
    $styleSpec = @{
        name = $s.name.val
        type = $s.type                              # paragraph / character / table / numbering
        basedOn = $s.basedOn.val
        nextStyle = $s.next.val
    }
    
    # 文字格式
    if ($rPr) {
        if ($rPr.rFonts) {
            $styleSpec.font = @{
                ascii = $rPr.rFonts.ascii ?? $defaultFontName
                eastAsia = $rPr.rFonts.eastAsia
                hAnsi = $rPr.rFonts.hAnsi
                cs = $rPr.rFonts.cs
            }
        }
        if ($rPr.sz.val) { $styleSpec.fontSize_pt = [int]$rPr.sz.val / 2 }
        if ($rPr.b) { $styleSpec.bold = $true }
        if ($rPr.i) { $styleSpec.italic = $true }
        if ($rPr.color.val) { $styleSpec.color = "#$($rPr.color.val)" }
        if ($rPr.u.val) { $styleSpec.underline = $rPr.u.val }
        if ($rPr.spacing.val) { $styleSpec.charSpacing = $rPr.spacing.val }
        if ($rPr.smallCaps) { $styleSpec.smallCaps = $true }
    }
    
    # 段落格式
    if ($pPr) {
        if ($pPr.jc.val) { $styleSpec.alignment = $pPr.jc.val }
        if ($pPr.spacing) {
            if ($pPr.spacing.before) { $styleSpec.spaceBefore_pt = [int]$pPr.spacing.before / 20 }
            if ($pPr.spacing.after) { $styleSpec.spaceAfter_pt = [int]$pPr.spacing.after / 20 }
            if ($pPr.spacing.line) { $styleSpec.lineSpacing = [int]$pPr.spacing.line / 240 }
            if ($pPr.spacing.lineRule) { $styleSpec.lineRule = $pPr.spacing.lineRule }
        }
        if ($pPr.ind) {
            if ($pPr.ind.firstLine) { $styleSpec.firstLineIndent_dxa = $pPr.ind.firstLine }
            if ($pPr.ind.left) { $styleSpec.leftIndent_dxa = $pPr.ind.left }
        }
        if ($pPr.outlineLvl.val) { $styleSpec.outlineLevel = [int]$pPr.outlineLvl.val }
        if ($pPr.keepNext) { $styleSpec.keepWithNext = $true }
        if ($pPr.keepLines) { $styleSpec.keepLinesTogether = $true }
    }
    
    $wordSpec.styles[$sid] = $styleSpec
}

# 转为 JSON 规格文件
$wordSpec | ConvertTo-Json -Depth 8 | Out-File "template_spec.json" -Encoding UTF8
"DOCX 规格已提取: $(($wordSpec.styles.Keys | Measure-Object).Count) 个样式"
```

### 1.3 PPTX 模板规格提取

```powershell
Expand-Archive -Path $templatePath -DestinationPath "_template_work" -Force

[xml]$theme_xml = Get-Content (Get-ChildItem "_template_work\ppt\theme\theme*.xml" | Select -First 1).FullName

# 提取主题配色
$colorScheme = @{}
$theme_xml.'a:theme'.'a:themeElements'.'a:clrScheme'.ChildNodes | ForEach-Object {
    $name = $_.LocalName
    $hex = $_.'a:srgbClr'?.val ?? $_.'a:sysClr'?.lastClr
    if ($hex) { $colorScheme[$name] = "#$hex" }
}

# 提取字体方案
$fontScheme = @{}
$majorFont = $theme_xml.'a:theme'.'a:themeElements'.'a:fontScheme'.'a:majorFont'
$minorFont = $theme_xml.'a:theme'.'a:themeElements'.'a:fontScheme'.'a:minorFont'
$fontScheme.major = @{ latin = $majorFont.'a:latin'.typeface; ea = $majorFont.'a:ea'.typeface }
$fontScheme.minor = @{ latin = $minorFont.'a:latin'.typeface; ea = $minorFont.'a:ea'.typeface }

# 提取母版和布局信息
$slideSize = @{}
[xml]$pres = Get-Content "_template_work\ppt\presentation.xml"
$slideSize.width = $pres.presentation.sldSz.cx    # EMU
$slideSize.height = $pres.presentation.sldSz.cy

$layouts = @()
Get-ChildItem "_template_work\ppt\slideLayouts\slideLayout*.xml" | ForEach-Object {
    [xml]$layoutXml = Get-Content $_.FullName
    $name = Select-Xml -Xml $layoutXml -XPath "//p:cSld/@name" | % { $_.Node.Value }
    
    # 提取占位符信息
    $placeholders = @()
    Select-Xml -Xml $layoutXml -XPath "//p:sp[p:nvSpPr/p:nvPr/p:ph]" | ForEach-Object {
        $sp = $_.Node
        $ph = $sp.nvSpPr.nvPr.ph
        $type = if ($ph.type) { $ph.type } else { "custom" }
        $idx = $ph.idx
        $name = Select-Xml -Xml $sp -XPath ".//a:r/a:t" | % { $_.Node."#text" }
        
        $placeholders += @{
            type = $type
            idx = $idx
            name = $name
        }
    }
    
    $layouts += @{ name = $name; placeholders = $placeholders }
}

$pptxSpec = @{
    slideSize = $slideSize
    colors = $colorScheme
    fonts = $fontScheme
    layouts = $layouts
    defaultTextStyle = @{}         # 从母版提取
}

$pptxSpec | ConvertTo-Json -Depth 6 | Out-File "template_spec.json" -Encoding UTF8
"PPTX 规格已提取: $($layouts.Count) 个布局, $($colorScheme.Count) 个颜色, 字体方案已提取"
```

### 1.4 XLSX 模板规格提取

```powershell
Expand-Archive -Path $templatePath -DestinationPath "_template_work" -Force

[xml]$styles_xml = Get-Content "_template_work\xl\styles.xml"

# 构建格式索引
$fontList = @()
$styles_xml.styleSheet.fonts.font | ForEach-Object {
    $fontList += @{
        name = $_.name.val
        size = if ($_.sz.val) { [int]$_.sz.val } else { 11 }
        bold = [bool]$_.b
        italic = [bool]$_.i
        underline = $_.u.val
        color = if ($_.color.rgb) { "#$($_.color.rgb)" } else { "#000000" }
    }
}

$fillList = @()
$styles_xml.styleSheet.fills.fill | ForEach-Object {
    $fillList += @{
        type = $_.patternFill.patternType
        fgColor = if ($_.patternFill.fgColor.rgb) { "#$($_.patternFill.fgColor.rgb)" } else { $null }
        bgColor = if ($_.patternFill.bgColor.rgb) { "#$($_.patternFill.bgColor.rgb)" } else { $null }
    }
}

$numFmtMap = @{}
$builtin = @{
    0="General"; 1="0"; 2="0.00"; 3="#,##0"; 4="#,##0.00"; 
    9="0%"; 10="0.00%"; 14="m/d/yyyy"; 22="m/d/yyyy h:mm";
    37="#,##0 ;(#,##0)"; 39="#,##0.00;(#,##0.00)"; 49="@"
}
foreach ($k in $builtin.Keys) { $numFmtMap[$k] = $builtin[$k] }
$styles_xml.styleSheet.numFmts.numFmt | ForEach-Object {
    $numFmtMap[[int]$_.numFmtId] = $_.formatCode
}

# 提取单元格格式组合
$cellFormats = @()
$styles_xml.styleSheet.cellXfs.xf | ForEach-Object {
    $xf = $_
    $font = $fontList[[int]$xf.fontId]
    $fill = $fillList[[int]$xf.fillId]
    $numFmtId = [int]$xf.numFmtId
    
    $cellFormats += @{
        numFmtId = $numFmtId
        numFmt = $numFmtMap[$numFmtId]
        font = $font
        fill = $fill
        hAlign = $xf.alignment?.horizontal
        vAlign = $xf.alignment?.vertical
        wrapText = [bool]$xf.alignment?.wrapText
        indent = $xf.alignment?.indent
    }
}

# 逐列分析格式（从实际数据推断表格结构）
[xml]$sheet1 = Get-Content "_template_work\xl\worksheets\sheet1.xml"
$columnStyles = @{}
Select-Xml -Xml $sheet1 -XPath "//c" | ForEach-Object {
    $r = $_.Node.r
    $col = $r -replace '\d+', ''
    $s = $_.Node.s
    if ($s -and -not $columnStyles.ContainsKey($col)) {
        $columnStyles[$col] = $cellFormats[[int]$s]
    }
}

$xlsxSpec = @{
    fonts = $fontList
    fills = $fillList
    cellFormats = $cellFormats
    columnDefaults = $columnStyles
    numFmts = $numFmtMap
}

$xlsxSpec | ConvertTo-Json -Depth 8 | Out-File "template_spec.json" -Encoding UTF8
"XLSX 规格已提取: $($fontList.Count) 字体, $($fillList.Count) 填充, $($cellFormats.Count) 单元格格式"
```

### 1.5 规则维度扩展：文本类参考源的规则提取

1.1–1.4 面向“格式复刻”，抽的是版式/导出层的样式规格。当参考源是 `docx`/`md` 底稿、历史成品或既有 Skill，目的从“长得一样”升级为“照它编后续文档”时，在格式规格之外追加以下四类规则，一并写入 `template_spec.json` 的 `rules` 段：

1. 结构规则 — 有哪些章节、章节顺序是否固定、是否存在常用子章节
2. 内容规则 — 每章要求写什么、哪些内容必须展开、哪些只是补充说明
3. 表达规则 — 公文/技术/汇报/宣传语气、固定称呼与衔接语、固定标题口径、应避免的表达
4. 工作流规则 — 先改 `md` 再导出、先结构确认还是先版式确认、内容确认后才进入导出

两条提取原则：

- 区分显性要求（文档直接写明）与隐性要求（从成品排版/措辞/结构重复中推断），逐条标注来源是“原文直述”还是“分析归纳”。
- 内容规则与版式规则分开沉淀：同一参考文件里的内容要求与导出样式，可能分别适用于不同场景。

### 1.6 沉淀可复用规范

规则抽出来之后，别让它停在一次性经验上。按需产出一种或多种资产：

1. `章节编写要求.md`（结构层 + 内容层）
2. `导出模板与格式要求.md`（版式层 + 导出层）
3. `编制工作流.md`（工作流层）
4. 项目级 `SKILL.md`（承载复用接口：适用文档类型 / 输入材料 / 结构规则 / 内容规则 / 版式规则 / 导出规则 / 与其他写作 Skill 的协同关系）

只有当“该类文档未来还会重复编制 + 结构与格式规则较稳定 + 用户明确要求长期复用 + 已完成至少一次真实项目验证”四条同时满足时，才正式沉淀为项目级 Skill；否则先留在本次提取产物里，不必急于成 Skill。

---

## Phase 2: 验证规格完整性
```powershell
$spec = Get-Content "template_spec.json" | ConvertFrom-Json

# 检查关键项
$checks = @()

# DOCX 检查
if ($spec.styles) {
    if (-not $spec.document.defaultFont) { $checks += "⚠️ 缺少默认字体" }
    if (-not $spec.layout.pageWidth) { $checks += "⚠️ 缺少页面尺寸（将用A4默认）" }
    
    # 检查核心样式
    $required = @("Normal", "Heading1", "Heading2")
    foreach ($r in $required) {
        if (-not $spec.styles.$r) { $checks += "⚠️ 缺少样式: $r" }
    }
    
    # 检查每个样式的字体信息完整性
    foreach ($sid in $spec.styles.PSObject.Properties.Name) {
        $s = $spec.styles.$sid
        if (-not $s.font -and -not $s.fontSize_pt) {
            $checks += "⚠️ 样式 $sid 无字体信息，将继承默认"
        }
    }
}

# PPTX 检查
if ($spec.colors) {
    if (-not $spec.colors.dk1) { $checks += "⚠️ PPTX 缺少主色 dk1" }
    if (-not $spec.fonts.major.latin) { $checks += "⚠️ PPTX 缺少标题字体" }
    if ($spec.layouts.Count -eq 0) { $checks += "⚠️ PPTX 未识别到布局" }
}

# XLSX 检查
if ($spec.fonts) {
    if ($spec.fonts.Count -eq 0) { $checks += "⚠️ XLSX 未提取到字体" }
    if ($spec.columnDefaults.Keys.Count -eq 0) { $checks += "⚠️ XLSX 无可分析数据列" }
}

if ($checks.Count -eq 0) {
    "✅ 规格完整"
} else {
    "格式规格验证结果:"
    $checks | ForEach-Object { "  $_" }
    Write-Host "`n规格整体可用，以上项目将使用合理默认值。" -ForegroundColor Yellow
}
```

---

## Phase 3: 驱动生成

### 3.1 DOCX: 用格式规格生成
```
1. 读取 template_spec.json
2. 使用 minimax-docx 的 CREATE 管线
3. 在创建 Document 时注入提取的样式定义：
   - 每个 style → 设置对应的 font/color/bold/size/alignment/spacing
   - 页面设置 → margin/width/height
4. 用户提供新内容后，按样式层级分配（Heading1/2/3 → 标题层级，Normal → 正文）。
5. 输出 .docx 文件
```

**关键规则**：
- 每个段落的样式必须使用模板的 styleId（如 "Heading1"），不是外观模拟
- 所有颜色值使用模板原值（#2E75B6 不是 "blue"）
- 如果有字体缺失，必须警告用户而非静默替换

### 3.2 PPTX: 用格式规格生成
```
1. 读取 template_spec.json（含配色+字体+母版+布局列表）。
2. 新建 pptx，设置 sldSz 匹配模板
3. 注入配色方案到 theme
4. 为每个模板布局创建对应的幻灯片
5. 文本使用模板的字体和大小。
6. 输出 .pptx
```

### 3.3 XLSX: 用格式规格生成
```
1. 读取 template_spec.json（含字体/填充/数字格式/列默认值）
2. 格式化规格映射为样式表数字ID
3. 列默认值 → 整列应用（公式列用公式，数字列用千分位，日期列用日期格式）。
4. 用户提供数据 → 按列格式写入
5. 输出 .xlsx
```

---

## 输出规范

### 完成报告

```
## 模板复刻完成

**模板**: 原文件名.docx/pptx/xlsx
**提取**: N 个样式/ M 个配色/ K 个布局
**规格文件**: template_spec.json (完整格式规则)

### 格式一致性检查
| 检查项 | 模板值 | 新文件 | 一致 |
|--------|--------|--------|-------|
| 默认字体 | Calibri | Calibri | ✅ |
| 默认字号 | 11pt | 11pt | ✅ |
| 标题1字体 | 微软雅黑 16pt Bold #2E75B6 | ... | ... |
| 正文对齐 | both | both | ✅ |
| 页边距 | 2.54cm | 2.54cm | ✅ |

### 差异说明
- (如有不一致，说明原因和替代方案)
```

### 异常处理

- **模板无样式**: 使用字体直出 + 警告
- **字体缺失**: 列出缺失项 → 让用户确认替换 → 不静默替换
- **母版/布局无法完全复刻**: 提取核心视觉属性（配色+字体+间距），结构近似
```

---

## 与现有 skill 的分工
| 场景 | 用哪个 |
|------|--------|
| "分析这个文件的格式" | office-format-analyzer (只读报告) |
| "按这个模板做一份一样的" | template-replicator (提取→生成) |
| "用默认格式做个新文件" | minimax-docx/xlsx 或 pptx-pro |
| "这个模板的配色是什么" | office-format-analyzer Phase 1 |
| "从参考文档提取编制规则/SOP" | template-replicator (1.5 规则维度扩展 + 1.6 沉淀规范) |
