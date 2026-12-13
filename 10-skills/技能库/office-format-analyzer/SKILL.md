---
default-enabled: false
name: office-format-analyzer
description: "Office 文档格式逆向工程：解剖 DOCX/PPTX/XLSX 的 OOXML 结构，逐段逐字体逐单元格分析格式（字体/字号/颜色/对齐/行距/边框/样式继承/条件格式）。触发：分析格式、什么字体、字号多少、格式一致性、样式继承、文字属性、text formatting、font analysis。"
license: MIT
metadata:
  version: "2.0.0"
  category: document-intelligence
  sources:
    - ECMA-376 Office Open XML File Formats
    - Open XML SDK documentation
---

# Office Format Analyzer v2

不读内容，读骨架和皮肤。把 Office 文件的 XML 内脏摊开，逐段、逐行、逐字分析格式。
## 核心认知

OOXML = ZIP 包，每个格式属性都对应 XML 里的具体元素。
```
文字格式对应关系速查:
  字体     → w:rFonts/@w:ascii (DOCX) / a:latin/@typeface (PPTX) / font.name (XLSX)
  字号     → w:sz/@w:val (半磅, DOCX) / a:sz/@val (百分比, PPTX) / font.sz (磅, XLSX)
  粗体     → w:b (DOCX) / a:b (PPTX) / font.b (XLSX)
  斜体     → w:i / a:i / font.i
  颜色     → w:color/@w:val / a:solidFill/a:srgbClr/@val / font.color
  高亮     → w:highlight/@w:val
  下划线   → w:u/@w:val
  对齐     → w:jc/@w:val / a:pPr/@algn / alignment
  行距     → w:spacing/@w:line
  缩进     → w:ind
```

## Phase 1: DOCX 文字级格式分析
### 1.1 准备工作

```powershell
$docxFile = "input.docx"
$workDir = "_docx_analysis"
Remove-Item -Recurse -Force $workDir -ErrorAction SilentlyContinue
Expand-Archive -Path $docxFile -DestinationPath $workDir -Force

# 加载核心文件
[xml]$document = Get-Content "$workDir\word\document.xml"
[xml]$styles = Get-Content "$workDir\word\styles.xml"
```

### 1.2 样式继承链解析
每个样式可以继承另一个样式(`w:basedOn`)，子样式覆盖父样式的部分属性。
```powershell
# 构建样式继承链
$styleMap = @{}
$styles.styles.style | ForEach-Object {
    $sid = $_.styleId
    $base = $_.basedOn.val
    $name = $_.name.val
    $type = $_.type
    
    # 从样式定义提取默认文字格式
    $rPr = $_.rPr
    $font = if ($rPr.rFonts) { 
        @{ascii=$rPr.rFonts.ascii; hAnsi=$rPr.rFonts.hAnsi; eastAsia=$rPr.rFonts.eastAsia} 
    } else { $null }
    $sz = $rPr.sz.val           # 半磅
    $bold = [bool]$rPr.b
    $italic = [bool]$rPr.i
    $color = $rPr.color.val
    $u = $rPr.u.val
    
    # 从样式定义提取段落格式
    $pPr = $_.pPr
    $align = $pPr.jc.val
    $lineSpacing = $pPr.spacing.line
    $spaceBefore = $pPr.spacing.before
    $spaceAfter = $pPr.spacing.after
    
    $styleMap[$sid] = @{
        name = $name
        type = $type
        basedOn = $base
        font = $font
        fontSize = if ($sz) { [int]$sz / 2 } else { $null }  # 半磅→磅
        bold = $bold
        italic = $italic
        color = $color
        underline = $u
        align = $align
        lineSpacing = $lineSpacing
    }
}

# 解析继承链: "Heading1" → "Normal" → null
function Get-StyleChain($sid) {
    $chain = @()
    $current = $sid
    while ($current -and $styleMap.ContainsKey($current)) {
        $chain += @{ id=$current; info=$styleMap[$current] }
        $current = $styleMap[$current].basedOn
        if ($chain.Count -gt 10) { break }  # 防循环
    }
    return $chain
}
```

### 1.3 逐段分析 → 段落格式

```powershell
# 提取每个段落的格式
$paragraphs = Select-Xml -Xml $document -XPath "//w:p" | ForEach-Object {
    $p = $_.Node
    $pPr = $p.pPr
    $pStyle = $pPr.pStyle.val
    
    # 段落级属性
    [PSCustomObject]@{
        StyleId = $pStyle
        StyleChain = (Get-StyleChain $pStyle | ForEach-Object { $_.info.name }) -join " → "
        Alignment = $pPr.jc.val                    # left/right/center/both
        LineSpacing = $pPr.spacing.line             # 240=单倍, 360=1.5倍, 480=双倍
        LineSpacingRule = $pPr.spacing.lineRule     # auto/exact/atLeast
        SpaceBefore = $pPr.spacing.before
        SpaceAfter = $pPr.spacing.after
        FirstLineIndent = $pPr.ind.firstLine
        LeftIndent = $pPr.ind.left
        RightIndent = $pPr.ind.right
        OutlineLevel = $pPr.outlineLvl.val          # 0=正文, 1=一级标题...
        Text = ($p.r.t | ForEach-Object { $_."#text" }) -join ""
        Runs = @($p.r | ForEach-Object { Analyze-Run $_ })
    }
}

# 跑（run）级格式分析函数
function Analyze-Run($r) {
    $rPr = $r.rPr
    $text = ($r.t | ForEach-Object { $_."#text" }) -join ""
    if ([string]::IsNullOrWhiteSpace($text)) { return $null }
    
    [PSCustomObject]@{
        Text = $text.Substring(0, [Math]::Min(60, $text.Length))  # 截取前60字符预览
        Font_Ascii = $rPr.rFonts.ascii
        Font_EastAsia = $rPr.rFonts.eastAsia
        Font_Complex = $rPr.rFonts.cs
        FontSize_pt = if ($rPr.sz.val) { [int]$rPr.sz.val / 2 } else { $null }
        Bold = [bool]$rPr.b
        Italic = [bool]$rPr.i
        Underline = $rPr.u.val
        UnderlineColor = $rPr.u.color
        Color = $rPr.color.val
        Highlight = $rPr.highlight.val          # yellow/green/cyan/red...
        Strikethrough = [bool]$rPr.strike
        SmallCaps = [bool]$rPr.smallCaps
        Superscript = [bool]$rPr.vertAlign.val -eq "superscript"
        Subscript = [bool]$rPr.vertAlign.val -eq "subscript"
        CharacterSpacing = $rPr.spacing.val       # 字符间距
        Kerning = $rPr.kern.val                   # kerning阈值
    }
}
```

### 1.4 找出不一致 → 格式审计

```powershell
# 检查是否有不来自父样式的局部覆盖
$overrides = @()
foreach ($para in $paragraphs) {
    foreach ($run in $para.Runs) {
        if (-not $run) { continue }
        $chain = Get-StyleChain $para.StyleId
        $parentFont = $chain[0].info.font?.ascii
        $parentSize = $chain[0].info.fontSize
        
        if ($run.Font_Ascii -and $parentFont -and $run.Font_Ascii -ne $parentFont) {
            $overrides += "! 字体覆盖: '$($run.Text)' 用了 $($run.Font_Ascii) 而非样式默认值 $parentFont (来自 $($chain[0].info.name))"
        }
        if ($run.FontSize_pt -and $parentSize -and $run.FontSize_pt -ne $parentSize) {
            $overrides += "! 字号覆盖: '$($run.Text)' 用了 $($run.FontSize_pt)pt 而非样式默认值 $parentSize pt"
        }
        if ($run.Bold -and -not $chain[0].info.bold) {
            $overrides += "⚠️ 额外加粗: '$($run.Text)' (样式未定义加粗)"
        }
        if ($run.Color -and $chain[0].info.color -and $run.Color -ne $chain[0].info.color) {
            $overrides += "! 颜色覆盖: '$($run.Text)' 颜色 #$($run.Color)  vs 样式 #$($chain[0].info.color)"
        }
    }
}
```

---

## Phase 2: PPTX 文字级格式分析

### 2.0 ⚠️ 首要铁律：填充色必须连 alpha 一起提取

**只取色值 = 误读设计。** 同一个 XML 片段：

```xml
<a:solidFill><a:srgbClr val="002060"><a:alpha val="30000"/></a:srgbClr></a:solidFill>
```

- 只看 `val` → 记录「深蓝 #002060」，判定为**实心深蓝块**
- 连 `alpha` 一起看 → 「#002060 @ 30% 不透明度」，实为**一层薄雾**

深色底设计里，**alpha 是比色值更重要的变量**。遗漏 alpha 会把「几乎透明的光」
误读成「实心色块」——这是最昂贵的一类提取错误（实战代价：整份 deck 的卡片设计错了 6 轮）。

**三处必查：**

| 位置 | 取值 |
|------|------|
| `a:solidFill/a:srgbClr/a:alpha@val` | 千分比，`30000` = 30% |
| `a:gradFill/a:gs/a:srgbClr/a:alpha@val` | **每个 stop 都要取**，起点常为 0% |
| `a:ln` 下（描边）的填充 | 描边常常是**渐隐**的，不是实线 |

真实案例（隆基卡片）：
```
卡面  grad  #002060 @pos0%   alpha 0     ← 起点完全透明
            #000071 @pos60%  alpha 30%   ← 最高只有三成
      角度  16200000 = 270°（自下而上）
描边  grad  #5B9BD5 @pos40%  alpha 40%   ← 一圈亮蓝
            #000071 @pos100% alpha 0     ← 末端彻底消失
      0.5pt
```
结论：它是「一圈正在消散的光 + 几乎不存在的卡面」，**不是一块色块**。

### 2.0.1 渐变角度单位

`a:lin@ang` 单位是 **1/60000 度**：
- `5400000` = 90°（从上到下）
- `16200000` = 270°（**从下到上**）
- `0` = 从左到右

### 2.0.2 元素密度也要数

同一个形状里装了几个元素，本身就是设计信息。
反面案例：只记录「卡片 = 一个渐变矩形」，漏掉了它里面实际有
图标 + 标题 + 副标题 + 4~6 组数据 + 分隔线共 **10 个元素**。

### 2.0.3 ⚠️ 效果属性必查（第二遍学习补）

**第一遍我只取了「颜色」这一族，把所有非颜色属性当成了不存在**——
结果把一套有光、有深度、有悬浮感的设计，读成了一张平面图纸。
以下属性 **不查就等于没有**：

| 属性 | 位置 | 隆基实测值 |
|------|------|------------|
| `a:effectLst/a:glow@rad` | 形状 | 8pt，色 `#D1E1EF@25%`（13 处全集中在一页） |
| `a:effectLst/a:outerShdw` | 形状 | blur 0.08–0.28in，**带金色 `#8A643E@50%`**（不是黑投影） |
| `a:effectLst/a:softEdge` `a:reflection` | 形状 | 5 处 / 6 处 |
| `a:blip/a:alphaModFix@amt` | 图片 | **43 处**，70000–95000 —— **图片是半透明的！** |
| `a:ln@cap` | 线条 | `rnd`（圆头）418 处 |
| `a:ln/a:gradFill` | 线条 | 134 条渐变线 |
| `a:prstGeom/a:avLst/a:gd@fmla` | 形状 | 圆角半径 adj=10471/16000/42000… |
| `a:rPr@kern` | 文字 | 1200（字距调整开启） |
| `a:pPr/a:lnSpc` | 段落 | 100% / 120% / 150% 三档体系 |
| `a:bodyPr@lIns/tIns/rIns/bIns` | 文本框 | 0（四边内边距清零） |

**判据**：一个设计的高级感常常不在“有什么颜色”，而在**“光怎么落在它上面”**。
只取颜色 = 把三维读成二维。效果属性与颜色同等重要。

### 2.1 准备工作

```powershell
$pptxFile = "input.pptx"
$workDir = "_pptx_analysis"
Remove-Item -Recurse -Force $workDir -ErrorAction SilentlyContinue
Expand-Archive -Path $pptxFile -DestinationPath $workDir -Force

# 读取主题（确定字体、颜色基准）。
[xml]$theme = Get-Content (Get-ChildItem "$workDir\ppt\theme\theme*.xml" | Select-Object -First 1).FullName
```

### 2.2 逐幻灯片逐文本框分析

```powershell
$slides = @(Get-ChildItem "$workDir\ppt\slides\slide*.xml" | Sort-Object Name)
$slideNum = 0

foreach ($slideFile in $slides) {
    $slideNum++
    [xml]$slide = Get-Content $slideFile.FullName
    
    # 获取幻灯片布局
    $layoutName = Select-Xml -Xml $slide -XPath "//p:sldLayout/@type" | ForEach-Object { 
        $_.Node.Value 
    }
    
    Write-Host "`n=== 幻灯片 $slideNum ===" -ForegroundColor Cyan
    
    # 遍历每个形状中的文字
    $shapes = Select-Xml -Xml $slide -XPath "//p:sp" | ForEach-Object { $_.Node }
    foreach ($shape in $shapes) {
        $shapeName = Select-Xml -Xml $shape -XPath ".//p:cNvPr/@name" | ForEach-Object { $_.Node.Value }
        
        # 这个形状是标题还是正文？
        $placeholderType = $shape.nvSpPr.nvPr.ph.type
        $typeLabel = switch ($placeholderType) {
            "title" { "📌 标题" }
            "subTitle" { "📌 副标题" }
            "body" { "📌 正文" }
            "ctrTitle" { "📌 居中标题" }
            default { "" }
        }
        
        # 遍历形状内的每个段落和文字跑
        $paragraphs = Select-Xml -Xml $shape -XPath ".//a:p" | ForEach-Object { $_.Node }
        foreach ($para in $paragraphs) {
            # 段落级别
            $paraAlign = Select-Xml -Xml $para -XPath "a:pPr/@algn" | ForEach-Object { $_.Node.Value }
            $paraBullet = Select-Xml -Xml $para -XPath "a:pPr/a:buChar/@char" | ForEach-Object { $_.Node.Value }
            $indent = Select-Xml -Xml $para -XPath "a:pPr/@marL" | ForEach-Object { $_.Node.Value }
            
            $runs = Select-Xml -Xml $para -XPath "a:r" | ForEach-Object { $_.Node }
            foreach ($run in $runs) {
                $rPr = $run.rPr
                if (-not $rPr) { continue }
                
                $text = ($run.t | ForEach-Object { $_."#text" }) -join ""
                if ([string]::IsNullOrWhiteSpace($text)) { continue }
                
                # PPTX 字号单位: 百分比(/100 = 磅)
                $sizeRaw = $rPr.sz  # 例如 1800 = 18pt
                $sizePt = if ($sizeRaw) { [int]$sizeRaw / 100 } else { $null }
                
                [PSCustomObject]@{
                    Slide = $slideNum
                    Shape = $shapeName
                    Type = $typeLabel
                    Text = $text.Substring(0, [Math]::Min(60, $text.Length))
                    Font_Latin = $rPr.latin?.typeface
                    Font_EA = $rPr.ea?.typeface
                    Size_pt = $sizePt
                    Bold = [bool]$rPr.b
                    Italic = [bool]$rPr.i
                    Color = $rPr.solidFill?.srgbClr?.val ?? $rPr.solidFill?.schemeClr?.val
                    Align = $paraAlign
                    BulletChar = $paraBullet
                    Indent_EMU = $indent
                }
            }
        }
    }
}
```

### 2.3 母版默认格式

```powershell
# 从 slideMaster1.xml 中提取标题、正文的默认格式。
[xml]$master = Get-Content (Get-ChildItem "$workDir\ppt\slideMasters\slideMaster*.xml" | Select-Object -First 1).FullName

$masterStyles = Select-Xml -Xml $master -XPath "//p:titleStyle/a:defRPr" | ForEach-Object {
    [PSCustomObject]@{
        Element = "母版标题默认"
        Font = $_.Node.latin?.typeface
        Size_pt = if ($_.Node.sz) { [int]$_.Node.sz / 100 } else { $null }
        Bold = [bool]$_.Node.b
        Color = $_.Node.solidFill?.srgbClr?.val
    }
}

$bodyStyles = Select-Xml -Xml $master -XPath "//p:bodyStyle//a:defRPr" | ForEach-Object {
    [PSCustomObject]@{
        Element = "母版正文默认"
        Font = $_.Node.latin?.typeface
        Size_pt = if ($_.Node.sz) { [int]$_.Node.sz / 100 } else { $null }
        Bold = [bool]$_.Node.b
        Color = $_.Node.solidFill?.srgbClr?.val
    }
}

Write-Host "`n=== 母版默认格式 ===" 
$masterStyles | Format-Table
$bodyStyles | Format-Table
```

### 2.4 格式冲突检查
```powershell
# 检查哪些幻灯片上的文字偏离了母版默认格式
foreach ($run in $allRuns) {
    if ($run.Size_pt -ne $masterStyles.Size_pt -and $run.Type -eq "📌 标题") {
        "! 标题字号偏离: 幻灯片 $($run.Slide) '$($run.Text)' 用了 $($run.Size_pt)pt, 母版默认 $($masterStyles.Size_pt)pt"
    }
    if ($run.Font_Latin -ne $masterStyles.Font -and $run.Type -eq "📌 正文") {
        "! 正文字体偏离: 幻灯片 $($run.Slide) '$($run.Text)' 用了 $($run.Font_Latin), 母版默认 $($masterStyles.Font)"
    }
}
```

---

## Phase 3: XLSX 单元格级格式分析

### 3.1 准备工作

```powershell
$xlsxFile = "input.xlsx"
$workDir = "_xlsx_analysis"
Remove-Item -Recurse -Force $workDir -ErrorAction SilentlyContinue
Expand-Archive -Path $xlsxFile -DestinationPath $workDir -Force

# 加载样式表。
[xml]$styles_xml = Get-Content "$workDir\xl\styles.xml"
[xml]$shared = Get-Content "$workDir\xl\sharedStrings.xml"
```

### 3.2 样式表解析
```powershell
# 解码数字格式
$numFmtMap = @{}
# 内置格式
$builtin = @{
    0="General"; 1="0"; 2="0.00"; 3="#,##0"; 4="#,##0.00"
    9="0%"; 10="0.00%"; 11="0.00E+00"
    14="m/d/yyyy"; 15="d-mmm-yy"; 16="d-mmm"; 17="mmm-yy"
    18="h:mm AM/PM"; 19="h:mm:ss AM/PM"; 20="h:mm"; 21="h:mm:ss"
    22="m/d/yyyy h:mm"
    37="#,##0 ;(#,##0)"; 38="#,##0 ;[Red](#,##0)"
    39="#,##0.00;(#,##0.00)"; 40="#,##0.00;[Red](#,##0.00)"
    45="mm:ss"; 46="[h]:mm:ss"; 47="mm:ss.0"; 48="##0.0E+0"
    49="@"
}
foreach ($k in $builtin.Keys) { $numFmtMap[$k] = $builtin[$k] }

# 自定义数字格式
$styles_xml.styleSheet.numFmts.numFmt | ForEach-Object {
    $numFmtMap[[int]$_.numFmtId] = $_.formatCode
}

# 解码字体
$fontList = @()
$styles_xml.styleSheet.fonts.font | ForEach-Object {
    $fontList += [PSCustomObject]@{
        Name = $_.name.val
        Size = if ($_.sz.val) { [int]$_.sz.val } else { 11 }    # 磅
        Bold = [bool]$_.b
        Italic = [bool]$_.i
        Underline = $_.u.val
        Color = $_.color.rgb
        Family = $_.family.val
        Charset = $_.charset.val
    }
}

# 解码填充
$fillList = @()
$styles_xml.styleSheet.fills.fill | ForEach-Object {
    $fillList += [PSCustomObject]@{
        PatternType = $_.patternFill.patternType
        FgColor = $_.patternFill.fgColor.rgb
        BgColor = $_.patternFill.bgColor.rgb ?? $_.patternFill.bgColor.indexed
        GradientType = $_.gradientFill.type
        GradientColors = if ($_.gradientFill.stop) { 
            ($_.gradientFill.stop | ForEach-Object { $_.color.rgb }) -join " → " 
        } else { $null }
    }
}

# 解码边框
$borderList = @()
$styles_xml.styleSheet.borders.border | ForEach-Object {
    $sides = @{}
    foreach ($pos in @("left","right","top","bottom","diagonal")) {
        $el = $_.$pos
        if ($el) {
            $sides[$pos] = "$($el.style ?? 'none') #$($el.color.rgb)"
        }
    }
    $borderList += $sides
}

# 解码单元格格式 (cellXfs)
$cellFormats = @()
$styles_xml.styleSheet.cellXfs.xf | ForEach-Object {
    $cellFormats += [PSCustomObject]@{
        numFmtId = $_.numFmtId
        NumFmt = $numFmtMap[[int]$_.numFmtId]
        FontId = $_.fontId
        Font = $fontList[[int]$_.fontId]
        FillId = $_.fillId
        Fill = $fillList[[int]$_.fillId]
        BorderId = $_.borderId
        Border = $borderList[[int]$_.borderId]
        ApplyNumFmt = [bool]$_.applyNumberFormat
        ApplyFont = [bool]$_.applyFont
        ApplyFill = [bool]$_.applyFill
        ApplyBorder = [bool]$_.applyBorder
        ApplyAlignment = [bool]$_.applyAlignment
        HAlign = $_.alignment?.horizontal
        VAlign = $_.alignment?.vertical
        WrapText = [bool]$_.alignment?.wrapText
        TextRotation = $_.alignment?.textRotation
        Indent = $_.alignment?.indent
    }
}

Write-Host "样式表加载完成: $($fontList.Count) 字体, $($fillList.Count) 填充, $($borderList.Count) 边框, $($cellFormats.Count) 单元格格式"
```

### 3.3 逐单元格格式分析

```powershell
# 读取工作表。
[xml]$sheet = Get-Content "$workDir\xl\worksheets\sheet1.xml"

# 获取共享字符串
$sharedStrings = @()
$shared.sst.si | ForEach-Object {
    $sharedStrings += ($_.t | ForEach-Object { $_."#text" }) -join ""
}

$cells = Select-Xml -Xml $sheet -XPath "//c" | ForEach-Object {
    $c = $_.Node
    $ref = $c.r           # 例如 "B3"
    $type = $c.t           # s=共享字符串, n=数字, b=布尔, str=公式字符串, e=错误
    $styleId = $c.s
    
    # 解析单元格值
    $value = $null
    if ($type -eq "s" -and $c.v) {
        $value = $sharedStrings[[int]$c.v."#text"]
    } elseif ($type -eq "inlineStr") {
        $value = $c.is.t."#text"
    } elseif ($c.v) {
        $value = $c.v."#text"
    }
    if ($c.f) { $value = "=$($c.f.InnerText)" }
    
    # 获取格式信息
    $fmt = if ($styleId) { $cellFormats[[int]$styleId] } else { $null }
    
    [PSCustomObject]@{
        Cell = $ref
        Value = if ($value -and $value.Length -gt 30) { $value.Substring(0,30) + "..." } else { $value }
        Type = $type
        StyleId = $styleId
        Font = $fmt.Font?.Name
        FontSize = $fmt.Font?.Size
        FontBold = $fmt.Font?.Bold
        FontItalic = $fmt.Font?.Italic
        FontColor = $fmt.Font?.Color
        NumFormat = $fmt.NumFmt
        FillFg = $fmt.Fill?.FgColor
        FillBg = $fmt.Fill?.BgColor
        FillPattern = $fmt.Fill?.PatternType
        HAlign = $fmt.HAlign
        VAlign = $fmt.VAlign
        WrapText = $fmt.WrapText
        Indent = $fmt.Indent
        Border = $fmt.Border | ConvertTo-Json -Compress
    }
}

# 按列分组统计格式使用情况
$columnFormats = $cells | Group-Object { $_.Cell -replace '\d+', '' } | ForEach-Object {
    $col = $_.Name
    $uniqueFonts = $_.Group.Font | Select-Object -Unique
    $uniqueSizes = $_.Group.FontSize | Select-Object -Unique
    $uniqueNumFmt = $_.Group.NumFormat | Select-Object -Unique
    $uniqueFills = $_.Group.FillFg | Select-Object -Unique
    
    [PSCustomObject]@{
        Column = $col
        RowCount = $_.Count
        Fonts = ($uniqueFonts | Where-Object { $_ }) -join " / "
        Sizes = ($uniqueSizes | Where-Object { $_ }) -join " / "
        NumFormats = ($uniqueNumFmt | Where-Object { $_ }) -join " / "
        Fills = ($uniqueFills | Where-Object { $_ }) -join " / "
    }
}
```

### 3.4 条件格式分析

```powershell
$condFormats = Select-Xml -Xml $sheet -XPath "//conditionalFormatting" | ForEach-Object {
    $cf = $_.Node
    $range = $cf.sqref
    
    $cf.cfRule | ForEach-Object {
        $rule = $_
        [PSCustomObject]@{
            Range = $range
            Type = $rule.type               # cellIs / expression / colorScale / dataBar / iconSet
            Priority = $rule.priority
            Operator = $rule.operator        # greaterThan / lessThan / between / equal ...
            Formula1 = $rule.formula1
            Formula2 = $rule.formula2
            FontColor = $rule.dxf?.font?.color?.rgb
            FontBold = [bool]$rule.dxf?.font?.b
            FillColor = $rule.dxf?.fill?.patternFill?.bgColor?.rgb
            BorderColor = $rule.dxf?.border?.bottom?.color?.rgb
            StopIfTrue = [bool]$rule.stopIfTrue
        }
    }
}
```

---

## Phase 4: 跨格式通用

### 4.1 元数据提取
```powershell
[xml]$core = Get-Content "$workDir\docProps\core.xml" -ErrorAction SilentlyContinue
[xml]$app = Get-Content "$workDir\docProps\app.xml" -ErrorAction SilentlyContinue

if ($core) {
    "创建者: $($core.coreProperties.creator.'#text')"
    "最后修改者: $($core.coreProperties.lastModifiedBy.'#text')"
    "创建时间: $($core.coreProperties.created.'#text')"
    "修改时间: $($core.coreProperties.modified.'#text')"
    "标题: $($core.coreProperties.title.'#text')"
    "主题: $($core.coreProperties.subject.'#text')"
}
if ($app) {
    "页数/幻灯片数: $($app.Properties.Slides ?? $app.Properties.Pages)"
    "总编辑时间: $($app.Properties.TotalTime)`分钟"
    "应用程序: $($app.Properties.Application)"
    "版本: $($app.Properties.AppVersion)"
    "公司: $($app.Properties.Company)"
}
```

### 4.2 媒体资源清单

```powershell
# 遍历 media 目录
$mediaPaths = @("$workDir\word\media", "$workDir\ppt\media", "$workDir\xl\media")
foreach ($mp in $mediaPaths) {
    if (Test-Path $mp) {
        Get-ChildItem $mp -Recurse | ForEach-Object {
            "$($_.Name) → $([math]::Round($_.Length/1024,1)) KB"
        }
    }
}
```

---

## 输出规范

### DOCX 输出格式

```markdown
## DOCX 文字格式分析报告

### 元数据：创建者: xxx | 修改时间: xxx | 修订次数: xxx

### 样式继承体系 (共 N 个样式)
| 样式ID | 名称 | 类型 | 继承 | 默认字体 | 默认字号 |
|--------|------|------|------|----------|----------|
| Normal | 正文 | paragraph | - | Calibri | 11pt |
| Heading1 | 标题1 | paragraph | Normal | Calibri Light | 16pt |
| ... | ... | ... | ... | ... | ... |

### 逐段格式详情
| # | 样式 | 文字(前60字) | 字体 | 字号 | 粗体 | 颜色 | 对齐 | 行距 | 特殊 |
|---|------|-------------|------|------|-------|------|------|------|------|
| 1 | Title | 储能项目可行性.. | 微软雅黑 | 26pt | B | #000000 | center | 240 | - |
| 2 | Heading1 | 一、项目概况 | 微软雅黑 | 16pt | B | #2E75B6 | left | 360 | - |
| 3 | Normal | 本项目位于.. | 宋体 | 12pt | - | #333333 | both | 360 | 首行缩进2字符 |
| 4 | Normal | 建设规模.. | 宋体 | 12pt | - | #333333 | both | 360 | ⚠️手动加粗 |

### 格式异常清单
| 位置 | 异常类型 | 详情 |
|------|---------|------|
| ⚠️ "建设规模.." | 手动加粗 | 样式Normal无加粗，文字被手动设为Bold |
| ⚠️ "字" | 字体偏离 | 用了Arial, 正文默认宋体 |
| ⚠️ 2处 | 字号异常 | 10pt, 正文默认12pt |

### 字体使用统计
| 字体 | 出现次数 | 用于 |
|------|---------|------|
| 微软雅黑 | 8 | 标题 |
| 宋体 | 45 | 正文 |
| Arial | 3 | 英文/数字 |
| 黑体 | 2 | 强调段落 |
```

### PPTX 输出格式

```markdown
## PPTX 文字格式分析报告

### 母版默认格式
| 元素 | 默认字体 | 默认字号 | 粗体 | 颜色 |
|------|---------|---------|------|------|
| 标题 | 微软雅黑 | 44pt | Y | #000000 |
| 副标题 | 微软雅黑 | 32pt | N | #44546A |
| 正文 | 微软雅黑 | 18pt | N | #333333 |

### 逐幻灯片格式详情
#### 幻灯片 1 (标题幻灯片)
| 形状 | 类型 | 文字 | 字体 | 字号 | 颜色 | 与母版一致 |
|------|------|------|------|------|------|------------|
| Title 1 | 📌 标题 | 储能项目方案 | 微软雅黑 | 44pt | #000000 | ✅ |
| Subtitle 2 | 📌 副标题 | 2026年8月 | 微软雅黑 | 28pt | #666666 | ⚠️ 字号28→32 |

### 格式偏离清单
| 幻灯片 | 对象 | 偏离项 | 当前值 | 母版值 |
|--------|------|--------|--------|--------|
| 1 | 副标题 | 字号 | 28pt | 32pt |
| 1 | 副标题 | 颜色 | #666666 | #44546A |
| 5 | 正文第三段 | 字体 | Arial | 微软雅黑 |
```

### XLSX 输出格式

```markdown
## XLSX 格式分析报告

### 样式系统
| # | 字体 | 字号 | 粗体 | 颜色 | 数字格式 | 填充 | 对齐 |
|---|------|------|-------|------|---------|------|------|
| 0 | 微软雅黑 | 11pt | - | #000000 | General | - | - |
| 1 | 微软雅黑 | 11pt | B | #000000 | 0.00 | #D9E2F3 | center |
| 2 | Arial | 10pt | - | #FF0000 | #,##0.00 | #FFF2CC | right |

### 逐列格式
| 列 | 字体 | 字号 | 数字格式 | 对齐 | 填充 | 条件格式 |
|----|------|------|---------|------|------|---------|
| A | 微软雅黑 | 11pt | @ (文本) | left | - | - |
| B | 微软雅黑 | 11pt | #,##0.00 | right | - | >0绿色, <0红色 |
| C | Arial | 10pt | 0.00% | right | - | 渐变色阶 |
| D | 微软雅黑 | 11pt | yyyy-m-d | center | - | - |

### 条件格式规则
| 范围 | 类型 | 规则 | 格式效果 |
|------|------|------|---------|
| B2:B100 | cellIs | > 1000 | 绿色填充+白色粗体 |
| B2:B100 | cellIs | < 0 | 红色填充+白色粗体 |
| C2:C100 | colorScale | 3色渐变 | min→mid→max |

### 数据验证
| 范围 | 类型 | 约束 |
|------|------|------|
| A2:A100 | list | =Sheet2!CategoryList |
| B2:B100 | decimal | 0 ≤ x ≤ 10000 |
| D2:D100 | date | between 2024-01-01 and 2026-12-31 |
```

---

## 执行原则

1. **先骨架再皮肤**：先提取样式、主题/母版，再逐元素分析。
2. **每个格式来源要追溯到**：是来自样式定义还是手动覆盖。
3. **异常醒目标注**：格式不一致、偏离默认、手动覆盖全部 ⚠️
4. **双层次报告**：先总览表格（快速扫），再异常清单（重点关注）。
5. **清理工作目录**：分析完成后 `Remove-Item -Recurse -Force $workDir`
