# -*- coding: utf-8 -*-
"""montage.py — 把 pages/slideNN.png 拼成 N×M 大图，降低逐页看图的规模。

用法:
    python montage.py "<pages_dir>" --out "<dir>" [--cols 2 --rows 2 --cell 1120]
产出:
    <dir>/montageNN.png（每格左上角标页号）
"""
from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageDraw

# 反查字体（尽量用等宽，避免中文缺失；找不到就用默认）
FONT_CANDIDATES = [
    r"C:\Windows\Fonts\consola.ttf",
    r"C:\Windows\Fonts\arial.ttf",
]


def _font(size: int):
    from PIL import ImageFont

    for f in FONT_CANDIDATES:
        try:
            return ImageFont.truetype(f, size)
        except Exception:  # noqa: BLE001
            continue
    return ImageFont.load_default()


def build(pages_dir: str, out_dir: str, cols: int = 2, rows: int = 2, cell: int = 1120) -> list[str]:
    pages = sorted(Path(pages_dir).glob("slide*.png"))
    if not pages:
        raise SystemExit(f"no slide*.png in {pages_dir}")
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)

    per = cols * rows
    groups = [pages[i:i + per] for i in range(0, len(pages), per)]
    made: list[str] = []
    for gi, g in enumerate(groups, 1):
        im0 = Image.open(g[0])
        ar = im0.height / im0.width
        cw, ch = cell, int(cell * ar)
        canvas = Image.new("RGB", (cw * cols, ch * rows), (24, 24, 24))
        d = ImageDraw.Draw(canvas)
        font = _font(28)
        for k, p in enumerate(g):
            im = Image.open(p).convert("RGB").resize((cw, ch))
            r, c = divmod(k, cols)
            x, y = c * cw, r * ch
            canvas.paste(im, (x, y))
            d.rectangle([x, y, x + 108, y + 40], fill=(0, 0, 0))
            d.text((x + 8, y + 6), p.stem.replace("slide", "p"), fill=(255, 210, 90), font=font)
        fp = out / f"montage{gi:02d}.png"
        canvas.save(fp)
        made.append(str(fp))
    return made


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("pages_dir")
    ap.add_argument("--out", required=True)
    ap.add_argument("--cols", type=int, default=2)
    ap.add_argument("--rows", type=int, default=2)
    ap.add_argument("--cell", type=int, default=1120)
    ns = ap.parse_args()
    made = build(ns.pages_dir, ns.out, ns.cols, ns.rows, ns.cell)
    print("\n".join(made))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
