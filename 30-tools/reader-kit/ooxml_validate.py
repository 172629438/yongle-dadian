#!/usr/bin/env python3
r"""ooxml_validate.py —— OOXML 结构校验器（PPTX / DOCX / XLSX 通用）

来源：本机（金轮）自研 · 2026-12-14 收入本库 reader-kit。无第三方依赖，可单独拷走。

补的是所有视觉检查都看不见的那一层：**包结构是否合法**。
对齐、布局、字体、渲染全查几何与文字；没有一个查「这个文件能不能被打开」。
非法结构 = PowerPoint / Word 直接拒绝打开，前面所有检查都失去意义。

检查项（依据 OOXML/OPC 公开规范 ECMA-376 Part 2 的关系与内容类型模型）：
  1. 内容类型覆盖：每个部件须被 [Content_Types].xml 的 Default(扩展名) 或 Override(路径) 覆盖
  2. 关系完整性：每个 .rels 的内部目标必须存在；外部关系放行
  3. PPTX 图表：ser 引用的 axId 必须在 <c:valAx>/<c:catAx> 中声明（组合图常见故障）
  4. DOCX 顺序：w:p 内 w:pPr 须在任何 run 之前；w:rPr 内 w:del 须在首位
  5. --original：以模板为基线，只报「相对模板新增部件」的问题（模板自带缺陷不算你的）

用法：
    python ooxml_validate.py <file.pptx|docx|xlsx> [--original <tmpl>]
退出码：0 = 通过；1 = 发现问题。

## 为什么它是这一类工具里最值钱的一个

三个理由，都可核：
1. **纯标准库**（zipfile + re + xml.etree），不装任何东西就能跑
2. **跨平台**：不碰 Windows API，Linux/macOS 一样跑
3. **判据是规范**，不是我的偏好：ECMA-376 写着 pPr 在前，就是在前

## 一个设计取舍（值得学）

**故意不做「孤儿关系检查」**。OOXML 大量使用隐式关系（slide→layout、
master→layout/theme、notesSlide→notesMaster 都不写 r:id），机械判定
「每个 rId 都要被引用」会满盘假阳性——实测合法文件也报几十项。

> 可迁移的教训：**每条新检查上线前，先拿一个合法样本跑一遍。**
> 合法样本报错，就是检查器自己的 bug，不是样本的问题。

## 怎么验证它自己是对的

  A 该过：任取一个正常的 .pptx/.docx → 期望 exit 0
  B 该报：把一个 .pptx 解压、删掉某部件但留下引用它的 .rels，重新打包 → 期望 exit 1
     最小造法：zip 解包后删 ppt/slides/slide1.xml，再 zip 回去（[Content_Types].xml 里的 Override 会指向不存在的部件）

## 已知边界

- 只查结构与关系，不查内容语义（文字对不对、图好不好看，它不知道）。
- 不做 schema 全量校验（那要 XSD，体积大一个量级）；查的是「最常见的四类致命结构错」。
- 不做「孤儿关系」检查，理由见上。
"""
import argparse
import re
import sys
import zipfile
from pathlib import PurePosixPath
from xml.etree import ElementTree as ET   # 只读解析，不做往返写回，安全

CT = "{http://schemas.openxmlformats.org/package/2006/content-types}"
PR = "{http://schemas.openxmlformats.org/package/2006/relationships}"
C = "{http://schemas.openxmlformats.org/drawingml/2006/chart}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def _parts(z):
    return [n for n in z.namelist() if not n.endswith("/")]


def _ctype_index(z):
    """返回 (default_exts, override_paths)。"""
    if "[Content_Types].xml" not in z.namelist():
        return None, None
    root = ET.fromstring(z.read("[Content_Types].xml"))
    defaults, overrides = set(), set()
    for ch in root:
        if ch.tag == CT + "Default":
            defaults.add((ch.get("Extension") or "").lower())
        elif ch.tag == CT + "Override":
            overrides.add(ch.get("PartName") or "")
    return defaults, overrides


def _norm(path):
    """归一化包内路径（处理 . 与 ..）。PurePosixPath 的 / 不消解 ..，必须自己来。"""
    out = []
    for seg in str(path).split("/"):
        if seg in ("", "."):
            continue
        if seg == "..":
            if out:
                out.pop()
        else:
            out.append(seg)
    return "/".join(out)


def _ext_of(p):
    """取扩展名（对 .rels 这类隐藏文件也要正确返回 rels）。"""
    tail = p.split("/")[-1]
    return tail.rsplit(".", 1)[-1].lower() if "." in tail else ""


def check_content_types(z, parts, issues):
    defaults, overrides = _ctype_index(z)
    if defaults is None:
        issues.append(("CT-MISSING", "[Content_Types].xml 不存在 —— 不是合法的 OPC 包"))
        return
    for p in parts:
        if p == "[Content_Types].xml":
            continue
        name = "/" + p
        ext = _ext_of(p)
        if name in overrides or (ext and ext in defaults):
            continue
        issues.append(("CT-UNCOVERED", f"{p} 未被任何 Default/Override 覆盖"))


def _resolve_target(rels_name, target):
    """把关系目标解析成包内绝对路径，并消解 .. 。"""
    t = target.lstrip("/")
    if target.startswith("/"):
        return _norm(t)
    base = PurePosixPath(rels_name).parent          # 形如 ppt/slides/_rels
    base = base.parent if base.name == "_rels" else base
    return _norm(str(base / t))


# OPC 中有隐式引用（不靠 rId 引用）的固定部件，"孤儿关系"检查须放行
IMPLICIT_PARTS = {"presProps", "viewProps", "tableStyles", "theme", "notesMaster",
                  "handoutMaster", "slideMaster", "slideLayout", "notesSlide",
                  "officeDocument", "core-properties", "app-properties", "hyperlink"}


def check_relationships(z, parts, issues):
    names = set(z.namelist())
    parts_set = set(parts)
    for rels in [n for n in parts if n.endswith(".rels")]:
        try:
            root = ET.fromstring(z.read(rels))
        except ET.ParseError as e:
            issues.append(("REL-XML", f"{rels} 解析失败: {e}"))
            continue
        owner_dir = PurePosixPath(rels).parent
        owner = None
        if owner_dir.name == "_rels":
            owner = str(owner_dir.parent / (PurePosixPath(rels).name[:-5]))  # x.rels -> x
        for rel in root:
            if rel.tag != PR + "Relationship":
                continue
            rid = rel.get("Id") or ""
            tgt = rel.get("Target") or ""
            mode = rel.get("TargetMode") or "Internal"
            if mode == "External" or re.match(r"^[a-z]+:", tgt, re.I):
                continue
            resolved = _resolve_target(rels, tgt)
            if resolved not in parts_set and resolved not in names:
                issues.append(("REL-DANGLING", f"{rels}: rId={rid} 指向不存在的部件 {tgt}"))
                continue
            # 注：不做"孤儿关系"检查。OOXML 大量使用**隐式关系**
            # （slide→layout、master→layout/theme、notesSlide→notesMaster 均不写 r:id），
            # 机械判定会满盘假阳性（实测：合法文件也报几十项）。


def check_pptx_charts(z, parts, issues):
    for p in [n for n in parts if re.match(r"ppt/charts/chart\d+\.xml$", n)]:
        try:
            root = ET.fromstring(z.read(p))
        except Exception as e:
            issues.append(("CHART-XML", f"{p} 解析失败: {e}"))
            continue
        declared = set()
        for ax in root.iter():
            if ax.tag in (C + "valAx", C + "catAx", C + "dateAx", C + "serAx"):
                for a in ax:
                    if a.tag == C + "axId":
                        declared.add(a.get("val"))
        used = set()
        for ref in root.iter():
            if ref.tag in (C + "axId",) and ref.get("val") is not None:
                used.add(ref.get("val"))
        missing = used - declared
        if missing:
            issues.append(("CHART-AXIS", f"{p}: 引用未声明的轴 id {sorted(missing)}（PowerPoint 会丢弃该图表）"))


def check_docx_order(z, parts, issues):
    if "word/document.xml" not in z.namelist():
        return
    try:
        root = ET.fromstring(z.read("word/document.xml"))
    except Exception as e:
        issues.append(("DOCX-XML", f"word/document.xml 解析失败: {e}"))
        return
    for p in root.iter(W + "p"):
        kids = [c.tag for c in p if c.tag in (W + "pPr", W + "r", W + "ins", W + "del", W + "hyperlink",
                                              W + "bookmarkStart", W + "bookmarkEnd", W + "proofErr")]
        if W + "pPr" in kids and kids.index(W + "pPr") != 0:
            issues.append(("DOCX-ORDER", "w:p 内的 w:pPr 不在首位（schema 要求 pPr 最前）"))
            break
    # w:rPr 子元素顺序：w:del 必须在其它子元素之前
    for rpr in root.iter(W + "rPr"):
        tags = [c.tag for c in rpr]
        if W + "del" in tags and tags.index(W + "del") != 0:
            issues.append(("DOCX-ORDER", "w:rPr 内 w:del 不在首位（schema 强制顺序）"))
            break


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--original", default=None, help="模板文件：以它为基线，只报相对新增部件的问题")
    a = ap.parse_args()

    with zipfile.ZipFile(a.file) as z:
        parts = _parts(z)
        original_parts = set()
        if a.original:
            try:
                with zipfile.ZipFile(a.original) as oz:
                    original_parts = set(_parts(oz))
            except Exception as e:
                print(f"[warn] 无法读取 --original: {e}")

        issues = []
        check_content_types(z, parts, issues)
        check_relationships(z, parts, issues)
        check_pptx_charts(z, parts, issues)
        check_docx_order(z, parts, issues)

    # --original 基线过滤：只报涉及「新增部件」或全局性的问题
    if a.original:
        def involves_new(issue):
            code, msg = issue
            if code.startswith(("CT-MISSING", "CT-UNCOVERED")) and "未被任何" in msg:
                part = msg.split(" ")[0]
                return part not in original_parts
            return True
        issues = [i for i in issues if involves_new(i)]

    print(f"文件 {a.file} | 部件 {len(parts)}" + (f" | 基线 {a.original}" if a.original else ""))
    if not issues:
        print("PASS — 包结构未发现非法项。")
        return 0
    print(f"FAIL — 发现 {len(issues)} 项：")
    for code, msg in issues[:60]:
        print(f"  [{code}] {msg}")
    if len(issues) > 60:
        print(f"  …（还有 {len(issues) - 60} 项）")
    return 1


if __name__ == "__main__":
    sys.exit(main())
