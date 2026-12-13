#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""probe_vision.py — 第 3 层「视觉」：从渲染图量化版面事实。

为什么不能只靠 OOXML：形状坐标告诉你元素"在哪"，但告诉不了你
"这一页看上去呼吸够不够、重心偏在哪、栅格是不是真的对齐"。
这些只有在渲染图上才存在。

信号选择（踩过的坑，写死）：
  × 用「与背景色差」做内容掩码 —— 在渐变底/摄影底上必然失效，
    背景自身的色差就足以让整页判为"内容"。
  ✓ 用「边缘密度」做结构掩码 —— 卡片细边框、分隔线、图文边缘都会
    产生强梯度，而平滑渐变背景不产生。对暗色设计和亮色设计一视同仁。
  × 用「先行后列投影切块」 —— 二维网格切不开（同一行的多张卡片会被
    并成一块，因为列投影不中断）。
  ✓ 用「连通域分析 + 外接框包含合并」 —— 卡片边框自成一个连通环，
    卡片内的文字小块按 bbox 包含关系并入该卡片，还原出真实元素层级。

产出的核心是「版面骨架」：结构化元素块 + 栅格带 + 留白 + 重心。
"""
from __future__ import annotations

import argparse
import json
from collections import deque
from pathlib import Path
from typing import Any

import numpy as np

EDGE_BAND = 5
BG_QUANT = 16
WORK_W = 640


# ------------------------------------------------------------------ 基础工具
def load_rgb(path: Path, target_w: int = WORK_W):
    from PIL import Image

    im = Image.open(path).convert("RGB")
    w, h = im.size
    if w > target_w:
        nh = max(1, int(round(h * target_w / w)))
        im = im.resize((target_w, nh), Image.LANCZOS)
    return np.asarray(im, dtype=np.float32), im.size


def box_mean(a: np.ndarray, k: int) -> np.ndarray:
    """积分图加速的 k×k 均值滤波（k 取奇数）。"""
    if k <= 1:
        return a.astype(np.float32)
    p = k // 2
    ap = np.pad(a.astype(np.float32), ((p, p), (p, p)), mode="reflect")
    ii = ap.cumsum(0).cumsum(1)
    ii = np.pad(ii, ((1, 0), (1, 0)))
    H, W = a.shape
    s = ii[k : k + H, k : k + W] - ii[:H, k : k + W] - ii[k : k + H, :W] + ii[:H, :W]
    return s / float(k * k)


def norm01(x: np.ndarray, hi_pct: float = 99.0) -> np.ndarray:
    hi = float(np.percentile(x, hi_pct))
    if hi <= 1e-9:
        return np.zeros_like(x, dtype=np.float32)
    return np.clip(x / hi, 0.0, 1.0).astype(np.float32)


def otsu(x: np.ndarray, bins: int = 64) -> float:
    """在一维分布上找类间方差最大的切点（自动阈值，不靠拍脑袋）。"""
    hist, edges = np.histogram(x.ravel(), bins=bins, range=(0.0, 1.0))
    hist = hist.astype(np.float64)
    tot = hist.sum()
    if tot <= 0:
        return 0.5
    p = hist / tot
    centers = (edges[:-1] + edges[1:]) / 2.0
    omega = np.cumsum(p)
    mu = np.cumsum(p * centers)
    mu_t = mu[-1]
    denom = omega * (1.0 - omega)
    denom[denom <= 1e-12] = 1e-12
    sigma_b = (mu_t * omega - mu) ** 2 / denom
    return float(centers[int(np.argmax(sigma_b))])


def estimate_bg(arr: np.ndarray) -> np.ndarray:
    h, w, _ = arr.shape
    b = min(EDGE_BAND, max(1, h // 12), max(1, w // 12))
    edges = np.concatenate(
        [
            arr[:b].reshape(-1, 3),
            arr[-b:].reshape(-1, 3),
            arr[:, :b].reshape(-1, 3),
            arr[:, -b:].reshape(-1, 3),
        ]
    )
    q = (edges // BG_QUANT).astype(np.int32)
    keys = q[:, 0] * 1000 + q[:, 1] * 31 + q[:, 2]
    vals, counts = np.unique(keys, return_counts=True)
    sel = edges[keys == vals[int(np.argmax(counts))]]
    return sel.mean(axis=0)


# ------------------------------------------------------------------ 结构掩码
def edge_density(arr: np.ndarray) -> np.ndarray:
    gray = arr.mean(axis=2)
    gx = np.zeros_like(gray)
    gy = np.zeros_like(gray)
    gx[:, :-1] = np.abs(np.diff(gray, axis=1))
    gy[:-1, :] = np.abs(np.diff(gray, axis=0))
    mag = np.sqrt(gx * gx + gy * gy)
    return norm01(box_mean(mag, 5))


def structure_mask(arr: np.ndarray) -> tuple[np.ndarray, dict]:
    dens = edge_density(arr)
    thr = max(otsu(dens), 0.06)
    raw = dens > thr
    # 形态学清理：先密化再取实心，去掉孤立噪点、补上细线内部
    cleaned = box_mean(raw.astype(np.float32), 3) > 0.30
    return cleaned, {"threshold": round(thr, 4), "raw_ratio": round(float(raw.mean()), 4)}


# ------------------------------------------------------------------ 连通域
def connected_blocks(mask: np.ndarray, min_area: int = 40) -> list[dict]:
    """4-邻接连通域标记（纯 numpy + BFS，无 scipy 依赖）。"""
    h, w = mask.shape
    seen = np.zeros((h, w), dtype=bool)
    ys_all, xs_all = np.nonzero(mask)
    blocks: list[dict] = []
    for y0, x0 in zip(ys_all.tolist(), xs_all.tolist()):
        if seen[y0, x0]:
            continue
        q = deque([(y0, x0)])
        seen[y0, x0] = True
        minx = maxx = x0
        miny = maxy = y0
        area = 0
        while q:
            cy, cx = q.popleft()
            area += 1
            if cx < minx:
                minx = cx
            elif cx > maxx:
                maxx = cx
            if cy < miny:
                miny = cy
            elif cy > maxy:
                maxy = cy
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                ny, nx = cy + dy, cx + dx
                if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not seen[ny, nx]:
                    seen[ny, nx] = True
                    q.append((ny, nx))
        if area >= min_area:
            blocks.append(
                {
                    "x": minx,
                    "y": miny,
                    "w": maxx - minx + 1,
                    "h": maxy - miny + 1,
                    "px_area": area,
                }
            )
    return blocks


def _contains(outer: dict, inner: dict, pad: int = 2) -> bool:
    return (
        inner["x"] >= outer["x"] - pad
        and inner["y"] >= outer["y"] - pad
        and inner["x"] + inner["w"] <= outer["x"] + outer["w"] + pad
        and inner["y"] + inner["h"] <= outer["y"] + outer["h"] + pad
    )


def nest_blocks(blocks: list[dict]) -> list[dict]:
    """按外接框包含关系归并：卡片内的文字小块并入卡片，还原元素层级。"""
    ordered = sorted(blocks, key=lambda b: -(b["w"] * b["h"]))
    roots: list[dict] = []
    for b in ordered:
        placed = False
        for r in roots:
            if _contains(r, b):
                r.setdefault("children", []).append(b)
                r["px_area_incl_children"] = r.get("px_area_incl_children", r["px_area"]) + b["px_area"]
                placed = True
                break
        if not placed:
            b = dict(b)
            b["children"] = []
            roots.append(b)
    for r in roots:
        r["child_count"] = len(r["children"])
        if r["child_count"] == 0:
            r.pop("children", None)
    return roots


def bands(profile: np.ndarray, rel: float = 0.03, min_run: int = 3) -> list[tuple[int, int]]:
    m = float(profile.max()) if profile.size else 0.0
    if m <= 0:
        return []
    on = profile > max(1.0, m * rel)
    segs: list[tuple[int, int]] = []
    start = None
    for i, v in enumerate(on):
        if v and start is None:
            start = i
        elif not v and start is not None:
            if i - start >= min_run:
                segs.append((start, i))
            start = None
    if start is not None and len(on) - start >= min_run:
        segs.append((start, len(on)))
    return segs


def central_bands(struct: np.ndarray, top_cut: float = 0.17, bottom_cut: float = 0.14) -> list:
    """只在「正文区」做列投影。

    页眉/页脚通常横跨整幅宽度，会把整页列投影连成一片，导致分栏数恒为 1。
    切掉头尾两条带之后，栅格间隙才露出来。
    """
    h = struct.shape[0]
    y0, y1 = int(h * top_cut), int(h * (1.0 - bottom_cut))
    if y1 - y0 < 8:
        return bands(struct.sum(axis=0))
    return bands(struct[y0:y1, :].sum(axis=0))


def cluster_1d(vals: list[float], tol: float) -> list[dict]:
    if not vals:
        return []
    vals = sorted(vals)
    groups: list[list[float]] = [[vals[0]]]
    for v in vals[1:]:
        if v - groups[-1][-1] <= tol:
            groups[-1].append(v)
        else:
            groups.append([v])
    out = [
        {"pos": round(sum(g) / len(g), 1), "hits": len(g)}
        for g in groups
        if len(g) >= 2
    ]
    out.sort(key=lambda d: -d["hits"])
    return out


def palette_of(arr: np.ndarray, mask: np.ndarray | None = None, top: int = 8) -> list[dict]:
    px = arr[mask] if mask is not None else arr.reshape(-1, 3)
    if px.size == 0:
        return []
    q = ((px // 24) * 24).astype(np.int32)
    keys = q[:, 0] * 65536 + q[:, 1] * 256 + q[:, 2]
    vals, counts = np.unique(keys, return_counts=True)
    order = np.argsort(-counts)[:top]
    total = int(counts.sum())
    out = []
    for i in order:
        k = int(vals[int(i)])
        r, g, b = (k >> 16) & 255, (k >> 8) & 255, k & 255
        out.append({"color": "#%02X%02X%02X" % (r, g, b), "share": round(float(counts[int(i)]) / total, 4)})
    return out


# ------------------------------------------------------------------ 单页分析
def analyze_page(png: Path, slide_size_in: dict | None = None) -> dict:
    arr, (W, H) = load_rgb(png)
    h, w, _ = arr.shape
    bg = estimate_bg(arr)
    struct, thr_info = structure_mask(arr)
    ink = struct | (np.abs(arr - bg).sum(axis=2) > 45)
    coverage = float(struct.mean())

    sx = (slide_size_in or {}).get("w", 1.0) / w if slide_size_in else None
    sy = (slide_size_in or {}).get("h", 1.0) / h if slide_size_in else None

    out: dict[str, Any] = {
        "page": png.name,
        "canvas_px": {"w": w, "h": h},
        "edge_background_estimate": "#%02X%02X%02X" % tuple(int(c) for c in bg),
        "structure_coverage": round(coverage, 4),
        "edge_threshold": thr_info,
        "palette_full": palette_of(arr, None, 6),
        "palette_structure": palette_of(arr, struct, 6),
    }

    blocks = connected_blocks(struct, min_area=max(40, int(w * h * 0.0004)))
    roots = nest_blocks(blocks)
    bb = None
    if not struct.any():
        bb = None
    else:
        ys0, xs0 = np.nonzero(struct)
        bb = (int(xs0.min()), int(ys0.min()), int(xs0.max()) + 1, int(ys0.max()) + 1)
    full_bleed = bool(
        bb
        and (bb[2] - bb[0]) >= 0.97 * w
        and (bb[3] - bb[1]) >= 0.85 * h
    )
    out["full_bleed"] = full_bleed
    out["full_bleed_reason"] = (
        "structure spans the whole canvas (photographic/gradient artwork bleeds to all edges)"
        if full_bleed
        else None
    )

    top_blocks = sorted(roots, key=lambda b: -(b.get("px_area_incl_children") or b["px_area"]))[:14]
    out["block_count"] = len(roots)
    out["blocks"] = [
        {
            "x": b["x"],
            "y": b["y"],
            "w": b["w"],
            "h": b["h"],
            "child_count": b.get("child_count", 0),
            "share": round(float(b.get("px_area_incl_children") or b["px_area"]) / max(1, int(struct.sum())), 4),
        }
        for b in top_blocks
    ]

    if not full_bleed:
        ys, xs = np.nonzero(struct)
        if ys.size:
            x0, x1 = int(xs.min()), int(xs.max()) + 1
            y0, y1 = int(ys.min()), int(ys.max()) + 1
            out["structure_bbox"] = {"x": x0, "y": y0, "w": x1 - x0, "h": y1 - y0}
            out["margins_pct"] = {
                "left": round(x0 / w * 100, 2),
                "right": round((w - x1) / w * 100, 2),
                "top": round(y0 / h * 100, 2),
                "bottom": round((h - y1) / h * 100, 2),
            }
            if sx and sy:
                out["margins_in"] = {
                    "left": round(x0 * sx, 3),
                    "right": round((w - x1) * sx, 3),
                    "top": round(y0 * sy, 3),
                    "bottom": round((h - y1) * sy, 3),
                }
                out["ink_extent_in"] = {
                    "w": round((x1 - x0) * sx, 3),
                    "h": round((y1 - y0) * sy, 3),
                }
        if roots:
            tol = max(2.0, w * 0.015)
            out["left_baselines_px"] = cluster_1d([float(b["x"]) for b in roots], tol)[:6]
            out["top_baselines_px"] = cluster_1d([float(b["y"]) for b in roots], tol)[:6]
            ws = [b["w"] for b in roots if b["w"] > w * 0.08]
            if len(ws) >= 3:
                med = float(np.median(ws))
                out["grid"] = {
                    "candidate_columns_body": len(central_bands(struct)),
                    "candidate_rows_full": len(bands(struct.sum(axis=1))),
                    "block_widths": sorted(int(x) for x in ws),
                    "median_block_width": int(med),
                    "equal_width_blocks": sum(1 for x in ws if abs(x - med) <= tol),
                }
    else:
        out["margins_note"] = "full-bleed artwork (photographic/gradient); margins not meaningful"

    cy, cx = np.nonzero(ink)
    if cy.size:
        out["visual_centroid"] = {
            "x_pct": round(float(cx.mean()) / w * 100, 2),
            "y_pct": round(float(cy.mean()) / h * 100, 2),
            "dx_from_center_pct": round((float(cx.mean()) - w / 2) / w * 100, 2),
            "dy_from_center_pct": round((float(cy.mean()) - h / 2) / h * 100, 2),
        }
    return out


def probe(pngs, slide_size_in: dict | None = None) -> dict:
    pages = [analyze_page(Path(p), slide_size_in) for p in pngs]
    cons: dict[str, Any] = {}
    for key, label in (("left", "left"), ("right", "right"), ("top", "top")):
        vals = [p["margins_pct"][key] for p in pages if "margins_pct" in p]
        if len(vals) >= 2:
            cons[f"{label}_margin_pct_mean"] = round(float(np.mean(vals)), 2)
            cons[f"{label}_margin_pct_stdev"] = round(float(np.std(vals)), 2)
            cons[f"{label}_margin_consistent"] = bool(np.std(vals) <= 1.2)
    cov = [p["structure_coverage"] for p in pages]
    if cov:
        cons["structure_coverage_mean"] = round(float(np.mean(cov)), 4)
    cons["full_bleed_pages"] = [p["page"] for p in pages if p.get("full_bleed")]
    return {"layer": "visual/rendered", "pages": pages, "cross_page_consistency": cons}


def main() -> int:
    ap = argparse.ArgumentParser(description="Layer-3 visual probe on rendered PNGs")
    ap.add_argument("--pages", nargs="+", required=True)
    ap.add_argument("--out")
    ap.add_argument("--slide-w-in", type=float)
    ap.add_argument("--slide-h-in", type=float)
    ns = ap.parse_args()
    size = None
    if ns.slide_w_in and ns.slide_h_in:
        size = {"w": ns.slide_w_in, "h": ns.slide_h_in}
    data = probe(ns.pages, size)
    text = json.dumps(data, ensure_ascii=False, indent=2)
    if ns.out:
        Path(ns.out).write_text(text, encoding="utf-8")
        print(f"wrote {ns.out} ({len(data['pages'])} pages)")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
