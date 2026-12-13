#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""slim.py — 给巨型 pptx 瘦身，让 soffice 能渲染它。

为什么需要（实测踩坑）：
  LibreOffice 遇到超大内嵌图会在**导出 PDF 阶段**崩掉——单张 79.7MB 的 PNG
  足以让它返回 0xC00000FD（栈溢出）或 Write Code 16（写失败），
  而文件本身完全正常（python-pptx 读得毫无问题，甚至能识别为 Impress 文档）。
  普通小图 deck 渲染正常，所以这不是环境问题，是图太大。

对拆解结果的影响：
  只改图片的像素密度，**不动任何形状的几何/颜色/文本/图层**。
  布局分析（位置、留白、栅格、字号、色值）完全不受影响；
  仅"图片细节纹理"变粗，而我们对图片区域只关心它占多大、什么色调。
  所以瘦身件可以放心用于全部四层拆解。

用法:
  python slim.py <src.pptx> --out <slim.pptx> [--threshold-mb 1.5] [--max-px 2000]
"""
from __future__ import annotations

import argparse
import io
import zipfile
from pathlib import Path

RASTER = {"png", "jpg", "jpeg", "bmp", "tif", "tiff"}
SKIP = {"gif", "emf", "wmf", "svg", "webp"}


def _downsample(data: bytes, max_px: int, quality: int) -> bytes | None:
    from PIL import Image

    Image.MAX_IMAGE_PIXELS = None  # 解除 PIL 的"解压炸弹"保护，这类图是正当的大
    try:
        im = Image.open(io.BytesIO(data))
        im.load()
    except Exception:
        return None

    w, h = im.size
    if max(w, h) <= max_px:
        return None

    ratio = max_px / float(max(w, h))
    new_size = (max(1, int(w * ratio)), max(1, int(h * ratio)))
    try:
        im2 = im.resize(new_size, Image.LANCZOS)
    except Exception:
        return None

    fmt = (im.format or "PNG").upper()
    buf = io.BytesIO()
    try:
        if fmt in ("JPG", "JPEG"):
            im2.convert("RGB").save(buf, "JPEG", quality=quality, optimize=True)
        elif fmt == "BMP":
            return None  # BMP 改尺寸收益小且易出岔，跳过
        else:
            im2.save(buf, "PNG", optimize=True)
    except Exception:
        return None
    out = buf.getvalue()
    return out if len(out) < len(data) else None


def slim(
    src: Path,
    dst: Path,
    threshold_mb: float = 1.5,
    max_px: int = 2000,
    quality: int = 85,
) -> dict:
    src, dst = Path(src), Path(dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    threshold = threshold_mb * 1_000_000
    reports: list[dict] = []

    with zipfile.ZipFile(src) as zin, zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if "/media/" in item.filename and item.file_size > threshold:
                ext = item.filename.rsplit(".", 1)[-1].lower()
                if ext in RASTER and ext not in SKIP:
                    new = _downsample(data, max_px, quality)
                    if new:
                        reports.append(
                            {
                                "part": item.filename,
                                "from_mb": round(len(data) / 1e6, 2),
                                "to_mb": round(len(new) / 1e6, 2),
                            }
                        )
                        data = new
            zout.writestr(item, data)

    reports.sort(key=lambda r: -r["from_mb"])
    return {
        "src": str(src),
        "dst": str(dst),
        "src_mb": round(src.stat().st_size / 1e6, 1),
        "dst_mb": round(dst.stat().st_size / 1e6, 1),
        "shrunk": len(reports),
        "top": reports[:8],
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Shrink oversized embedded images in a pptx")
    ap.add_argument("src")
    ap.add_argument("--out", required=True)
    ap.add_argument("--threshold-mb", type=float, default=1.5)
    ap.add_argument("--max-px", type=int, default=2000)
    ap.add_argument("--quality", type=int, default=85)
    ns = ap.parse_args()
    r = slim(Path(ns.src), Path(ns.out), ns.threshold_mb, ns.max_px, ns.quality)
    print(f"{r['src_mb']}MB -> {r['dst_mb']}MB  (处理 {r['shrunk']} 张图)")
    print(f"out: {r['dst']}")
    for t in r["top"]:
        print(f"   {t['from_mb']:7.1f}MB -> {t['to_mb']:6.1f}MB   {t['part']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
