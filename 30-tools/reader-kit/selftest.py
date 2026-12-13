# -*- coding: utf-8 -*-
"""为 reader-kit 造 bad 样本 + 跑双样本自检。

来源：本机（金轮）自研 · 2026-12-14 收入本库 reader-kit。无第三方依赖，可单独拷走。

不依赖任何外部样本文件，只靠标准库造：
  - bad.pptx：删掉 slide1.xml 但保留指向它的关系与内容类型声明 → ooxml_validate 必须报错
  - good.md / bad.md：count_guard 的阴阳样本
  - append 三场景

输出每项的 期望/实得，任一不符 exit 1。
"""
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable
fails = []


def run(name, cmd, expect):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    got = r.returncode
    ok = got == expect
    print(f"[{'OK ' if ok else 'FAIL'}] {name}: 期望 exit={expect} 实得 exit={got}")
    if not ok:
        print("       stdout:", (r.stdout or "").strip()[:300])
        print("       stderr:", (r.stderr or "").strip()[:200])
        fails.append(name)
    return r


def main():
    tmp = tempfile.mkdtemp(prefix="readerkit_")
    try:
        # ---- 1. count_guard 阴阳 ----
        good = os.path.join(tmp, "good.md")
        bad = os.path.join(tmp, "bad.md")
        open(good, "w", encoding="utf-8").write("改了 24 个文件 [双测]，耗时 3 分钟。\n")
        open(bad, "w", encoding="utf-8").write("改了 24 个文件，耗时 3 分钟。\n")
        run("count_guard / good 样本", [PY, os.path.join(HERE, "count_guard.py"), good], 0)
        run("count_guard / bad  样本", [PY, os.path.join(HERE, "count_guard.py"), bad], 1)

        # ---- 2. safe_append_md 三场景 ----
        tgt = os.path.join(tmp, "t.md")
        add = os.path.join(tmp, "add.txt")
        open(tgt, "w", encoding="utf-8").write("# 标题\n\n已有内容 ANCHOR。\n")
        open(add, "w", encoding="utf-8").write("- 新追加的一行\n")
        run("append / 正常追加", [PY, os.path.join(HERE, "safe_append_md.py"), tgt, add], 0)
        run("append / 防重失配", [PY, os.path.join(HERE, "safe_append_md.py"), tgt, add, "--expect", "不存在的锚"], 4)
        run("append / 路径不存在", [PY, os.path.join(HERE, "safe_append_md.py"),
                                os.path.join(tmp, "nope.md"), add], 3)
        # 追加后回读
        body = open(tgt, encoding="utf-8").read()
        ok = body.count("新追加的一行") == 1
        print(f"[{'OK ' if ok else 'FAIL'}] append / 回读只有一份: {body.count('新追加的一行')} 处")
        if not ok:
            fails.append("append 回读")

        # ---- 3. ooxml_validate 阴阳（自造最小 pptx）----
        src = os.path.join(tmp, "good.pptx")
        make_min_pptx(src)
        run("ooxml / good 样本", [PY, os.path.join(HERE, "ooxml_validate.py"), src], 0)

        badpptx = os.path.join(tmp, "bad.pptx")
        strip_part(src, badpptx, "ppt/slides/slide1.xml")
        run("ooxml / bad  样本（删部件留引用）", [PY, os.path.join(HERE, "ooxml_validate.py"), badpptx], 1)

        print()
        if fails:
            print(f"结论：{len(fails)} 项不过 → {fails}")
            return 1
        print("结论：reader-kit 双样本自检全过。")
        return 0
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


CT = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="xml" ContentType="application/xml"/>
<Override PartName="/ppt/presentation.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"/>
<Override PartName="/ppt/slides/slide1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>
</Types>"""

ROOT_RELS = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="ppt/presentation.xml"/>
</Relationships>"""

PRES = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:presentation xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"
 xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
<p:sldIdLst><p:sldId id="256" r:id="rId1"/></p:sldIdLst>
</p:presentation>"""

PRES_RELS = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide1.xml"/>
</Relationships>"""

SLIDE = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:sld xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"
 xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">
<p:cSld><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>
<p:grpSpPr/></p:spTree></p:cSld>
</p:sld>"""


def make_min_pptx(path):
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", CT)
        z.writestr("_rels/.rels", ROOT_RELS)
        z.writestr("ppt/presentation.xml", PRES)
        z.writestr("ppt/_rels/presentation.xml.rels", PRES_RELS)
        z.writestr("ppt/slides/slide1.xml", SLIDE)


def strip_part(src, dst, part):
    """复制一份并删掉某部件——引用与内容类型声明都留着，制造悬空。"""
    with zipfile.ZipFile(src) as zi, zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as zo:
        for item in zi.infolist():
            if item.filename == part:
                continue
            zo.writestr(item, zi.read(item.filename))


if __name__ == "__main__":
    sys.exit(main())
