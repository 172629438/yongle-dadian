# -*- coding: utf-8 -*-
"""dissect_pdf.py — PDF 版拆解（deck-apprentice 方法论的 PDF 适配）。

为什么需要：deck-apprentice/dissect.py 读 OOXML（只吃 pptx），而 pitch deck 素材是 PDF。
PDF 没有 XML 层 → L1 材质层天生缺失，只能做：
  * 渲染每页 PNG（fitz）
  * 提取逐页文本
  * 逐页/整体用色统计（渲染图）
  * 视觉量化（结构覆盖率 = 非背景像素占比的近似）

用法：python dissect_pdf.py <x.pdf> --out <dir> [--dpi 130]
产出：pages/slideNN.png · reading.md · profile.json
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path


def render_and_analyze(pdf: str, out: Path, dpi: int = 130) -> dict:
    import fitz
    from PIL import Image

    out.mkdir(parents=True, exist_ok=True)
    (out / "pages").mkdir(exist_ok=True)
    doc = fitz.open(pdf)
    slides = []
    palette_all = Counter()

    for i, page in enumerate(doc, 1):
        png = out / "pages" / f"slide{i:02d}.png"
        pix = page.get_pixmap(dpi=dpi)
        pix.save(str(png))

        text = page.get_text("text")
        words = len(text.split())

        # 用色（缩到小图统计，去白/黑主导以看主色）
        im = Image.open(png).convert("RGB").resize((160, 90))
        cnt = Counter(im.getdata())
        top = cnt.most_common(8)
        for c, n in top:
            palette_all[c] += n
        # 结构覆盖率近似：与最常见色（背景）差异明显的像素占比
        bg = top[0][0]
        diff = sum(n for c, n in cnt.items() if abs(c[0]-bg[0])+abs(c[1]-bg[1])+abs(c[2]-bg[2]) > 60)
        coverage = round(diff / (160 * 90), 3)

        slides.append({
            "page": i,
            "word_count": words,
            "max_font": round(max([s["size"] for b in page.get_text("dict")["blocks"] if b["type"] == 0
                                   for l in b["lines"] for s in l["spans"]] or [0]), 1),
            "coverage": coverage,
            "top_colors": [f"#{c[0]:02X}{c[1]:02X}{c[2]:02X}×{n}" for c, n in top[:4]],
            "text": " ".join(text.split())[:400],
        })
    doc.close()

    palette = [f"#{c[0]:02X}{c[1]:02X}{c[2]:02X}" for c, _ in palette_all.most_common(16)]
    return {"pages": slides, "palette": palette, "page_count": len(slides)}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf")
    ap.add_argument("--out", required=True)
    ap.add_argument("--dpi", type=int, default=130)
    ns = ap.parse_args()
    out = Path(ns.out)
    r = render_and_analyze(ns.pdf, out, ns.dpi)

    (out / "profile.json").write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")

    L = [f"# PDF 拆解 · {Path(ns.pdf).name}", "",
         f"- 页数：{r['page_count']}", f"- 整体色板（渲染统计 top16）：{' '.join(r['palette'])}", "",
         "> ⚠️ PDF 无 XML 层，L1 材质层缺失；本报告基于渲染图 + 文本。", "",
         "## 逐页", ""]
    for s in r["pages"]:
        L.append(f"**[{s['page']:02d}]** 字{s['word_count']} 最大{s['max_font']}pt 覆盖{s['coverage']:.0%} 色 {' '.join(s['top_colors'])}")
        L.append(f"  {s['text'][:220]}")
    (out / "reading.md").write_text("\n".join(L), encoding="utf-8")
    print(f"拆解完成：{r['page_count']} 页 → {out}")
    print(f"输出：pages/*.png · reading.md · profile.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
