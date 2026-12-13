# -*- coding: utf-8 -*-
"""
范本格式逆向 + 交付物包体体检（financial-statement-analyzer v2.0 配套脚本）

用法：
    python probe_docx_format.py --docx 范本.docx
    python probe_docx_format.py --docx 新报告.docx --ref 范本.docx     # 逐块签名对比

输出四段：
    1) 页面与版心（版心 = 页宽 − 左右页边距，列宽合计必须等于它）
    2) 段落格式（字体/字号/加粗/对齐/缩进/行距）
    3) 表格格式（列宽、边框、每格对齐与加粗）
    4) 包体体检（缩略图、元数据残留、WPS 痕迹、主题语言、悬空关系、重复条目）
"""
import argparse, re, sys, zipfile
from xml.etree import ElementTree as ET

sys.stdout.reconfigure(encoding='utf-8')
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def q(tag):
    return tag.replace(W, '')


def tw2pt(v):
    return float(v) / 20.0


def run_sig(r):
    rpr = r.find(W + "rPr")
    if rpr is None:
        return None
    rf = rpr.find(W + "rFonts")
    b = rpr.find(W + "b")
    sz = rpr.find(W + "sz")
    return dict(
        font=(rf.get(W + "eastAsia") if rf is not None else None),
        bold=(b is not None and b.get(W + "val") not in ("0", "false")),
        size=(float(sz.get(W + "val")) / 2 if sz is not None else None),
    )


def para_sig(p):
    ppr = p.find(W + "pPr")
    jc = ind = sp = None
    if ppr is not None:
        e = ppr.find(W + "jc");          jc = e.get(W + "val") if e is not None else None
        e = ppr.find(W + "ind");         ind = e.get(W + "firstLine") if e is not None else None
        e = ppr.find(W + "spacing")
        if e is not None:
            sp = (e.get(W + "line"), e.get(W + "before"), e.get(W + "after"))
    runs = []
    for r in p.findall(W + "r"):
        if not "".join(t.text or "" for t in r.iter(W + "t")).strip():
            continue
        s = run_sig(r)
        if s:
            runs.append((s["font"], s["bold"], s["size"]))
    return jc, ind, sp, tuple(sorted(set(runs), key=lambda x: tuple("" if v is None else str(v) for v in x)))


def cell_sig(tc):
    out = []
    for cp in tc.findall(W + "p"):
        ppr = cp.find(W + "pPr")
        cj = ppr.find(W + "jc").get(W + "val") if (ppr is not None and ppr.find(W + "jc") is not None) else None
        bold = any((r.find(W + "rPr") is not None and r.find(W + "rPr").find(W + "b") is not None
                    and r.find(W + "rPr").find(W + "b").get(W + "val") not in ("0", "false"))
                   for r in cp.findall(W + "r"))
        out.append((cj, bold))
    return tuple(out)


def block_signature(docx_path):
    root = ET.fromstring(zipfile.ZipFile(docx_path).read("word/document.xml").decode("utf-8"))
    body = root.find(W + "body")
    sig = []
    for c in body:
        t = q(c.tag)
        if t == "p":
            jc, ind, sp, runs = para_sig(c)
            sig.append(("P", jc, ind, sp, runs))
        elif t == "tbl":
            g = c.find(W + "tblGrid")
            grid = tuple(x.get(W + "w") for x in g.findall(W + "gridCol")) if g is not None else ()
            rows = tuple(tuple(cell_sig(tc) for tc in tr.findall(W + "tc")) for tr in c.findall(W + "tr"))
            sig.append(("T", grid, rows))
        elif t == "sectPr":
            sig.append(("S",))
    return sig


def dump_format(docx_path):
    z = zipfile.ZipFile(docx_path)
    root = ET.fromstring(z.read("word/document.xml").decode("utf-8"))
    body = root.find(W + "body")

    print("=" * 70)
    print("【1】页面与版心")
    sect = body.find(W + "sectPr")
    pw = ph = 0; mar = {}
    if sect is not None:
        e = sect.find(W + "pgSz")
        if e is not None:
            pw, ph = int(e.get(W + "w")), int(e.get(W + "h"))
        e = sect.find(W + "pgMar")
        if e is not None:
            mar = {k: int(e.get(W + k) or 0) for k in ("top", "right", "bottom", "left")}
    text_w = pw - mar.get("left", 0) - mar.get("right", 0)
    print("   页面 %.2f × %.2f cm (%d × %d twips)" % (pw / 1440 * 2.54, ph / 1440 * 2.54, pw, ph))
    print("   页边距 上下 %.2fcm / 左右 %.2fcm" % (mar.get("top", 0) / 1440 * 2.54, mar.get("left", 0) / 1440 * 2.54))
    print("   版心宽度 %d twips (%.2f cm)  ← 每张表列宽合计必须等于它" % (text_w, text_w / 1440 * 2.54))

    print()
    print("=" * 70)
    print("【2】段落格式")
    for i, c in enumerate(body):
        if q(c.tag) != "p":
            continue
        txt = "".join(x.text or "" for x in c.iter(W + "t"))
        jc, ind, sp, runs = para_sig(c)
        r = runs[0] if runs else None
        desc = "%-11s ind=%-5s sp=%-20s" % (jc or "-", ind or "-", str(sp))
        desc += " | " + ("字体=%s 粗体=%s 字号=%s" % r if r else "(无文字)")
        print("  [%02d] %s  %r" % (i, desc, txt[:46]))

    print()
    print("=" * 70)
    print("【3】表格格式")
    ti = 0
    for c in body:
        if q(c.tag) != "tbl":
            continue
        ti += 1
        tblPr = c.find(W + "tblPr")
        borders = tblPr.find(W + "tblBorders") if tblPr is not None else None
        bs = "无" if borders is None else ",".join("%s:%s/%s" % (q(e.tag), e.get(W + "val"), e.get(W + "sz"))
                                                  for e in borders)
        g = c.find(W + "tblGrid")
        cols = [int(x.get(W + "w")) for x in g.findall(W + "gridCol")] if g is not None else []
        flag = "" if sum(cols) == text_w else "   ← 与版心相差 %+d twips" % (sum(cols) - text_w)
        print("  表%d 列宽 %s = %d twips%s" % (ti, cols, sum(cols), flag))
        print("       边框 %s" % bs)
        for ri, tr in enumerate(c.findall(W + "tr")):
            cells = []
            for tc in tr.findall(W + "tc"):
                txt = "".join(x.text or "" for x in tc.iter(W + "t"))
                cj, bold = cell_sig(tc)[0] if cell_sig(tc) else (None, False)
                cells.append("%s%s" % (cj or "-", "/B" if bold else ""))
            print("       r%d %s  | %s" % (ri, cells, " | ".join(
                "".join(x.text or "" for x in tc.iter(W + "t"))[:12] for tc in tr.findall(W + "tc"))))

    print()
    print("=" * 70)
    print("【4】包体体检")
    names = z.namelist()
    print("   重复条目:", len(names) - len(set(names)) or "无")
    thumb = [n for n in names if "thumbnail" in n]
    print("   缩略图:", ("存在 → 必须删除！%s" % thumb) if thumb else "无")
    rels = z.read("_rels/.rels").decode("utf-8")
    dangling = re.findall(r'Target="([^"]+)"', rels)
    missing = [t for t in dangling if t.startswith("docProps/") and t not in names]
    print("   悬空关系:", missing or "无")
    ct = z.read("[Content_Types].xml").decode("utf-8")
    wmf = 'Extension="wmf"' in ct
    print("   [Content_Types] wmf 声明:", "存在（无 wmf 文件时应删除）" if wmf and not thumb else "正常")
    core = z.read("docProps/core.xml").decode("utf-8")
    for tag in ("dc:title", "dc:creator", "cp:lastModifiedBy", "dc:description"):
        m = re.search(r"<%s>([^<]*)</%s>" % (tag, tag), core)
        print("   %-20s %s" % (tag, m.group(1) if m else "(无)"))
    app = z.read("docProps/app.xml").decode("utf-8")
    for tag in ("Pages", "Words", "Characters"):
        m = re.search(r"<%s>([^<]*)</%s>" % (tag, tag), app)
        print("   %-20s %s" % (tag, m.group(1) if m else "(无)"))
    try:
        cu = z.read("docProps/custom.xml").decode("utf-8")
        dirty = re.findall(r'name="([^"]+)"', cu)
        print("   custom.xml 自定义属性:", dirty if dirty else "无（已清）")
    except KeyError:
        print("   custom.xml: 无")
    st = z.read("word/settings.xml").decode("utf-8")
    m = re.search(r"themeFontLang[^/]*", st)
    print("   主题语言:", m.group(0) if m else "(无)   ← 中文文档应为 eastAsia=\"zh-CN\"")


def compare(docx_path, ref_path):
    a, b = block_signature(ref_path), block_signature(docx_path)
    print()
    print("=" * 70)
    print("【5】与范本逐块签名对比（范本 %d 块 / 新件 %d 块）" % (len(a), len(b)))
    for i in range(max(len(a), len(b))):
        x = a[i] if i < len(a) else None
        y = b[i] if i < len(b) else None
        if x == y:
            print("   OK   [%02d] %s" % (i, x[0] if x else ""))
        else:
            print("   DIFF [%02d]" % i)
            print("        范本:", x)
            print("        新件:", y)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--docx", required=True)
    ap.add_argument("--ref", default=None)
    a = ap.parse_args()
    dump_format(a.docx)
    if a.ref:
        compare(a.docx, a.ref)
