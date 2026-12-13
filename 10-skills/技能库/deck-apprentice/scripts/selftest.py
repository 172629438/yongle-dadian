#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""selftest.py — deck-apprentice 事实层回归测试。

为什么需要单独立一个测试：2026-09-20 一口气查出 4 个缺陷，
它们的共同特征是**静默**——不抛异常、不缺字段，只是值是错的。
这种 bug 靠"跑通了"是发现不了的，只能靠断言钉死。

覆盖：
  T1 文本不双计数（itertext 陷阱）
  T2 主题色引用能被解析（theme 字典嵌套陷阱）
  T3 渐变填充的文字能读到颜色与配方
  T4 形状渐变配方含方向
  T5 整页压平页能被识别
  T6 旋转角度被读出
  T7 文本体检三类（全角标点 / 中文字体挂拉丁 / 专有名词大小写）

用法：
  python selftest.py            # 用临时目录自造样本
  python selftest.py --keep     # 保留样本 pptx 便于人工核查
退出码 0 = 全部通过。
"""
from __future__ import annotations

import argparse
import io
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from pptx import Presentation  # noqa: E402
from pptx.dml.color import RGBColor  # noqa: E402
from pptx.enum.dml import MSO_THEME_COLOR  # noqa: E402
from pptx.util import Emu, Inches, Pt  # noqa: E402
from lxml import etree  # noqa: E402

import probe_ooxml as P  # noqa: E402

A = P.A
CM = 360000  # EMU per cm


def _add_gradfill_to_run(run, stops, ang=270.0):
    """给一个 run 的 rPr 注入 gradFill（模拟「渐变文字」）。python-pptx 没有这个 API。"""
    rPr = run._r.get_or_add_rPr()
    gs = "".join(
        f'<a:gs pos="{int(pos*1000)}"><a:srgbClr val="{color}"/></a:gs>' for pos, color in stops
    )
    xml = (
        f'<a:gradFill xmlns:a="{A}" flip="none" rotWithShape="1">'
        f"<a:gsLst>{gs}</a:gsLst>"
        f'<a:lin ang="{int(ang*60000)}" scaled="1"/></a:gradFill>'
    )
    rPr.append(etree.fromstring(xml))


def build_sample(path: Path) -> None:
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(18.8972), Inches(10.6299)
    blank = prs.slide_layouts[6]

    # --- p1：文本 + 主题色填充（T1 / T2）
    s1 = prs.slides.add_slide(blank)
    tb = s1.shapes.add_textbox(Inches(1), Inches(1), Inches(4), Inches(1))
    tb.text_frame.text = "PART 2"
    box = s1.shapes.add_shape(1, Inches(1), Inches(3), Inches(2), Inches(1))
    box.fill.solid()
    box.fill.fore_color.theme_color = MSO_THEME_COLOR.ACCENT_1

    # --- p1 另加：跨语言复用痕迹（T7）
    tb7 = s1.shapes.add_textbox(Inches(1), Inches(5), Inches(6), Inches(1))
    r7 = tb7.text_frame.paragraphs[0].add_run()
    r7.text = "OneBank 3.0\uff1aOptimal Choice"  # 全角冒号
    r7._r.get_or_add_rPr().append(
        etree.fromstring(f'<a:ea xmlns:a="{A}" typeface="\u5fae\u8f6f\u96c5\u9ed1"/>')
    )
    tb7b = s1.shapes.add_textbox(Inches(1), Inches(6), Inches(6), Inches(1))
    p7 = tb7b.text_frame.paragraphs[0]
    for t in ("OneOS", "OneOs"):
        p7.add_run().text = t + " "

    # --- p2：渐变文字（T3）
    s2 = prs.slides.add_slide(blank)
    tb2 = s2.shapes.add_textbox(Inches(1), Inches(1), Inches(4), Inches(1))
    r = tb2.text_frame.paragraphs[0].add_run()
    r.text = "01"
    r.font.size = Pt(100)
    _add_gradfill_to_run(r, [(0, "F9F2CF"), (100, "8A643E")], 45.0)

    # --- p3：形状渐变 + 旋转（T4 / T6）
    s3 = prs.slides.add_slide(blank)
    sh = s3.shapes.add_shape(1, Inches(1), Inches(1), Inches(2), Inches(1))
    sh.rotation = 90
    sh.fill.gradient()
    stops = sh.fill.gradient_stops
    stops[0].color.rgb = RGBColor(0x00, 0x20, 0x60)
    stops[0].position = 0.0
    stops[1].color.rgb = RGBColor(0x00, 0x00, 0x71)
    stops[1].position = 0.85

    prs.save(str(path))


def build_raster_sample(path: Path) -> None:
    """整页压平：一张内在比例 = 画布比例的满幅图 + 零文字。"""
    from PIL import Image

    prs = Presentation()
    W, H = Inches(18.8972), Inches(10.6299)
    prs.slide_width, prs.slide_height = W, H
    s = prs.slides.add_slide(prs.slide_layouts[6])
    img = Path(tempfile.mkdtemp()) / "page.png"
    Image.new("RGB", (1600, 900), (200, 60, 30)).save(img)  # 16:9 位图
    s.shapes.add_picture(str(img), 0, 0, width=W, height=H)
    prs.save(str(path))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--keep", action="store_true")
    ns = ap.parse_args()
    tmp = Path(tempfile.mkdtemp(prefix="deck_selftest_"))
    sample, raster = tmp / "sample.pptx", tmp / "raster.pptx"
    results: list[tuple[str, bool, str]] = []

    try:
        build_sample(sample)
        prof = P.probe(sample)
        slides = prof["slides"]

        # T1 文本不双计数
        t1 = slides[0]["shapes"][0].get("text")
        results.append(("T1 文本不双计数", t1 == "PART 2", f"读到 {t1!r}（期望 'PART 2'）"))

        # T2 主题色能解析
        fill0 = slides[0]["shapes"][1].get("fill") or {}
        accent1 = prof["theme"]["color_scheme"].get("accent1")
        results.append((
            "T2 主题色引用可解析",
            bool(fill0.get("value")) and fill0["value"].upper() == (accent1 or "").upper(),
            f"填充读到 {fill0.get('value')!r}（期望 theme accent1={accent1!r}）",
        ))

        # T3 渐变文字可读
        runs = [r for sh in slides[1]["shapes"] for p in (sh.get("paragraphs") or []) for r in p["runs"]]
        g = next((r for r in runs if r.get("color_gradient")), None)
        results.append((
            "T3 渐变文字可读",
            bool(g and g.get("color")),
            f"color={g.get('color') if g else None} recipe={g.get('color_gradient') if g else None}",
        ))

        # T4 形状渐变配方含方向
        grads = prof["aggregate"]["gradients"]
        ok4 = any("ang" in x["recipe"] or "path" in x["recipe"] for x in grads)
        results.append(("T4 渐变配方含方向", ok4, f"配方 {[x['recipe'] for x in grads][:2]}"))

        # T6 旋转
        rot = slides[2]["shapes"][0].get("rot_deg")
        results.append(("T6 旋转角度可读", abs((rot or 0) - 90) < 0.5, f"rot_deg={rot}"))

        # T5 压平页识别
        build_raster_sample(raster)
        rprof = P.probe(raster)
        meta = rprof["meta"]
        ev = None
        import dissect as D  # noqa: E402
        ev = D.raster_page_evidence(rprof["slides"][0], meta)
        results.append((
            "T5 整页压平可识别",
            bool(ev and ev.get("verdict_hint") == "raster"),
            f"evidence={ev.get('verdict_hint') if ev else None} dev={ev.get('aspect_deviation_pct') if ev else None}%",
        ))

        # T7 文本体检：全角标点 / 中文字体挂拉丁 run / 专有名词大小写不一
        qa = D.text_qa_issues(prof)
        ok7a = qa["fullwidth_punct_count"] >= 1
        ok7b = qa["cjk_font_on_latin_count"] >= 1
        ok7c = "oneos" in (qa["name_casing_inconsistent"] or {})
        results.append((
            "T7 文本体检三类均可检出",
            ok7a and ok7b and ok7c,
            f"全角 {qa['fullwidth_punct_count']} / 中文字体挂拉丁 {qa['cjk_font_on_latin_count']} "
            f"/ 大小写不一 {qa['name_casing_inconsistent']}",
        ))
    finally:
        if ns.keep:
            print(f"样本保留在 {tmp}")
        else:
            shutil.rmtree(tmp, ignore_errors=True)

    ok = sum(1 for _, p, _ in results if p)
    for name, pass_, detail in results:
        print(f"  {'PASS' if pass_ else 'FAIL'}  {name}")
        print(f"        {detail}")
    print(f"\n{ok}/{len(results)} 通过")
    return 0 if ok == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
