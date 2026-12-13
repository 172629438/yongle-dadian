#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""dissect.py — 总控：一份 pptx → 完整拆解包（事实层），供模型解读。

四层：
  L1 material  材质  OOXML 硬参数：色/字/号/线/圆角/透明度/几何
  L2 visual    视觉  渲染图量化：留白/重心/结构块/栅格/渲染色板
  L3 rhetoric  修辞  逐页"这页在干什么"的判定与证据
  L4 charter   宪法  跨页归纳出的规则集（色板角色/字号阶梯/栅格/组件）

铁律：本脚本只产出**可复现的事实**。所有"为什么这么设计"的判断
留给模型写进 read 文档——事实与解读严格分离，避免把偶然当规律。

用法:
  python dissect.py <deck.pptx> --out <dir> [--no-render] [--dpi 150]
产出:
  <dir>/profile.json   机器可读全量
  <dir>/reading.md     人类/模型可读素材
  <dir>/pages/*.png    渲染页
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import probe_ooxml  # noqa: E402
import probe_vision  # noqa: E402
import render as render_mod  # noqa: E402
import slim as slim_mod  # noqa: E402

SLIM_TRIGGER_BYTES = 20_000_000


# ------------------------------------------------------------ 颜色角色
def hex_to_hsl(h: str):
    import colorsys

    h = h.lstrip("#")
    if len(h) != 6:
        return (0.0, 0.0, 0.0)
    r, g, b = (int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4))
    hh, ll, ss = colorsys.rgb_to_hls(r, g, b)
    return (hh * 360.0, ss, ll)


def classify_color(hexv: str, share: float) -> str:
    _, s, l = hex_to_hsl(hexv)
    if l >= 0.92 or l <= 0.06:
        return "neutral"
    if s < 0.12:
        return "neutral"
    if s >= 0.45 and share < 0.08:
        return "accent"
    return "primary" if share >= 0.08 else "secondary"


# ------------------------------------------------------------ L3 修辞
def raster_page_evidence(slide: dict, meta: dict) -> dict | None:
    """判断这页是不是「整页压平」——只回证据，不下结论。

    为什么需要这么一条：把排好版的整页导出成一张图再贴回幻灯片的做法，
    在 OOXML 里与「整页摄影页」**完全同形**（一张铺满画布的图 + 零文字 + 零形状）。
    旧版把它们一律判成 `full-image statement`，等于告诉模型「这 14 页是视觉陈述页」——
    而真相是「这 14 页里有大量文字，只是全被烧进图里了」。基于错误事实写的宪法必然是错的。

    判据（保守，宁可漏报不可误报）：
      ① 全页只有 1–2 个形状，且恰有一张图；② 形状里没有任何文字；
      ③ 图铺满画布 ≥97%；④ 内嵌位图的**内在宽高比**与画布比例偏差 ≤0.2%。
    ④ 是核心：页面导出天然等于画布比例（实测 1600×900 / 3840×2160 / 3998×2250），
    真实照片几乎不会正好落在 16:9.0000。仍属**推断**——实锤要看图里有没有排版文字。
    """
    shapes = slide.get("shapes", [])
    pics = [s for s in shapes if s.get("is_picture")]
    if len(shapes) > 2 or len(pics) != 1:
        return None
    if any((s.get("text") or "").strip() for s in shapes):
        return None
    pos = pics[0].get("pos_in") or {}
    W = (meta.get("slide_size_in") or {}).get("w")
    H = (meta.get("slide_size_in") or {}).get("h")
    if not pos.get("w") or not W or not H:
        return None
    cover = min(pos["w"] / W, pos["h"] / H)
    if cover < 0.97:
        return None
    img = pics[0].get("image") or {}
    ar = img.get("aspect")
    if not ar:
        return None
    canvas_ar = W / H
    dev = abs(ar - canvas_ar) / canvas_ar
    return {
        "coverage_of_canvas": round(cover, 3),
        "image_px": img.get("px"),
        "image_aspect": ar,
        "canvas_aspect": round(canvas_ar, 4),
        "aspect_deviation_pct": round(dev * 100, 3),
        "image_bytes": img.get("bytes"),
        "verdict_hint": "raster" if dev <= 0.002 else "photo",
    }


def page_type_of(slide: dict, vis: dict | None, meta: dict | None = None) -> dict:
    shapes = slide.get("shapes", [])
    texts = [s.get("text", "") for s in shapes if s.get("text")]
    body = " ".join(texts)
    n_chars = len(body.strip())
    pics = [s for s in shapes if s.get("is_picture")]
    charts = [s for s in shapes if s.get("chart")]
    tables = [s for s in shapes if s.get("table")]
    sizes = [r.get("size_pt") for s in shapes for p in (s.get("paragraphs") or []) for r in p.get("runs", []) if r.get("size_pt")]
    max_size = max(sizes) if sizes else 0
    full_bleed = bool(vis and vis.get("full_bleed"))
    big_pic = any(
        (p.get("pos_in") or {}).get("w", 0) > 0.6 * 18.9 for p in pics
    )

    evidence = {
        "shape_count": len(shapes),
        "text_chars": n_chars,
        "max_font_pt": max_size,
        "pictures": len(pics),
        "charts": len(charts),
        "tables": len(tables),
    }
    if vis:
        evidence["structure_coverage"] = vis.get("structure_coverage")
        evidence["block_count"] = vis.get("block_count")
        evidence["full_bleed"] = full_bleed

    def cls(name: str, why: str):
        return {"type": name, "why": why, "evidence": evidence}

    if full_bleed and n_chars <= 120 and max_size >= 28:
        return cls("cover（满版视觉 + 超大标题）", "全幅图形底 + 超大字号 + 文字极少")
    raster = raster_page_evidence(slide, meta) if meta else None
    if raster and raster["verdict_hint"] == "raster":
        evidence["raster_page"] = raster
        return cls(
            "raster-page（整页压平·推断）",
            "铺满画布的单张图 + 零文字 + 图内在比例≈画布比例"
            f"（偏差 {raster['aspect_deviation_pct']}%）——像整页导出图而非摄影页；"
            "OOXML 层在这里学不到任何设计，看图判定（图内有排版文字 = 实锤）",
        )
    if big_pic and n_chars <= 80:
        if raster:
            evidence["raster_page"] = raster
        return cls("full-image statement", "整页图片 + 极短文本")
    if charts or tables:
        return cls("data（数据页）", "含原生图表或表格对象")
    if vis and (vis.get("grid") or {}).get("equal_width_blocks", 0) >= 3:
        return cls(
            "card-grid（卡片栅格页）",
            "检测到 ≥3 个等宽结构块，说明用栅格承载并列信息——优先级高于「文字多」",
        )
    if max_size >= 36 and n_chars <= 220:
        return cls("section（章节过渡页）", "大字号 + 少量文字，起分隔作用")
    if n_chars >= 400 and len(shapes) >= 8:
        return cls("dense-content（密集正文页）", "文字量大且元素多")
    if n_chars <= 60 and len(shapes) <= 4:
        return cls("divider（节奏页）", "元素极少，起节奏作用")
    return cls("content（常规内容页）", "未命中任何特殊形态")


def build_rhetoric(mat: dict, vision: dict | None) -> dict:
    vpages = {}
    if vision:
        for p in vision["pages"]:
            vpages[p["page"]] = p
    meta = mat.get("meta") or {}
    out = []
    for s in mat["slides"]:
        vis = None
        if vision:
            key = f"slide{s['index']:02d}.png"
            vis = vpages.get(key)
        out.append(
            {
                "index": s["index"],
                "layout_used": s.get("layout"),
                "verdict": page_type_of(s, vis, meta),
            }
        )
    return {"layer": "rhetoric/page-types", "pages": out}


# ------------------------------------------------------------ L4 宪法
def _flat(text: str, limit: int = 44) -> str:
    """把多行文本压成一行预览并截断。**只做空白归一，不改写内容。**

    旧版这里用正则抺掉「相邻重复片段」——那是在给 probe 的双计数 bug 打补丁。
    bug 已修（见 probe_ooxml.run_text）；抹除反而会把**真正重复**的文本删掉，
    而那正是要报告的信号（重叠文本框 / 域缓存复制）。
    """
    return re.sub(r"\s+", " ", (text or "").replace("\n", " / ")).strip()[:limit]


def text_repeat_pairs(text: str) -> int:
    """文本里还剩几处相邻整段重复（≥４ 字）。

    修掉双计数后正常 deck 应为 0。非 0 = 源文件里真有重叠文本框 / 域缓存复制，
    属于对方 deck 的缺陷，值得单独报告，不要再悄悄抹掉。
    """
    s = re.sub(r"\s+", "", text or "")
    return len(re.findall(r"(.{4,40}?)\1", s))


# 「跨语言复用留下的痕迹」——三类都不改内容、只错观感，肉眼一篇篇翻很难发现，
# 但客户一眼能看出来。全部能从已抽出的 run 属性判断，不需要额外解码。
# 全角标点集合 —— **故意不含弯引号 “ ” ‘ ’**。
# 弯引号是英文排版的正常用法（实测：误报一次 23 处，样本一看全是正常的 smart quotes）；
# 真正的事故是全角冒号/逗号/分号/括号/顿号这些 CJK 标点混进拉丁句子。
FULLWIDTH_PUNCT = "：；，。！？、（）【】《》～"
CJK_FONT_HINTS = (
    "雅黑", "兰亭", "宋体", "黑体", "等线", "思源", "楷体",
    "simsun", "simhei", "microsoft yahei", "arial unicode ms", "noto sans s chinese",
)


def _count_caps(t: str) -> int:
    return sum(1 for c in t if c.isupper())


def text_qa_issues(mat: dict) -> dict:
    """对外交付文本体检。

    为什么需要：把中文版翻译成英文版时，三类痕迹会跟着跑过来，而它们**都不会报错**：
      ① 英文句子里带着全角冒号「：」（实测一份隆基英文 deck 连续三页标题都有）
      ② 纯拉丁文本的 run 上仍挂着中文字体（微软雅黑 / 方正兰亭）
      ③ 同一专有名词在一册里有两种大小写（实测 OneOS / OneOs 并存）
    ①② 是排版事故，③ 是品牌事故，而且 ③ 在中文输入环境下极难靠眼逼发现。
    """
    full_width: list = []
    cjk_on_latin: list = []
    casing: dict = defaultdict(set)
    for s in mat["slides"]:
        for sh in s["shapes"]:
            for p in sh.get("paragraphs") or []:
                runs = p.get("runs") or []
                ptext = (p.get("text") or "".join(r.get("text") or "" for r in runs)).strip()
                # 标点必须看**段落**而不是单个 run：制作者常把全角冒号单独放一个 run
                # （实测 p38：run1="LONGiBank 3.0" / run2="：" / run3="Ultimate Safety…"），
                # 只看 run 会因为「这个 run 里没有拉丁字母」而漏报。
                if re.search(r"[A-Za-z]{2,}", ptext) and any(c in ptext for c in FULLWIDTH_PUNCT):
                    full_width.append({"page": s["index"], "text": ptext[:60]})
                for r in runs:
                    t = (r.get("text") or "").strip()
                    if not t:
                        continue
                    has_latin = bool(re.search(r"[A-Za-z]{2,}", t))
                    if has_latin and not re.search(r"[\u4e00-\u9fff]", t):
                        ea = (r.get("font_ea") or "").lower()
                        if any(h in ea for h in CJK_FONT_HINTS):
                            cjk_on_latin.append(
                                {"page": s["index"], "font_ea": r.get("font_ea"), "text": t[:40]}
                            )
                    for tok in re.findall(r"[A-Za-z]{2,}[A-Z][A-Za-z0-9]*", t):
                        if len(tok) >= 4:
                            casing[tok.lower()].add(tok)

    # 只报「两个变体都是驼峰/多大写」的组：否则 Part / PART 这种有意的大小写区分会被误报
    # （页脚写 Part、章节页写 PART 是这套 deck 有意的分层）。
    inconsistent = {
        k: sorted(v)
        for k, v in casing.items()
        if len(v) > 1 and len([x for x in v if _count_caps(x) >= 2]) > 1
    }
    return {
        "fullwidth_punct_count": len(full_width),
        "fullwidth_punct_samples": full_width[:12],
        "cjk_font_on_latin_count": len(cjk_on_latin),
        "cjk_font_on_latin_samples": cjk_on_latin[:8],
        "name_casing_inconsistent": inconsistent,
        "note": (
            "对外交付前手查三类：① 全角标点混进英文（真事故，客户一眼看出）"
            "② 纯拉丁 run 上挂着中文字体（**信号而非缺陷**：拉丁字的渲染走 latin 字体，"
            "ea 设成中文字体对英文外观零影响——它的意义是「这份文件是从中文母版翻过来的」，"
            "计数高说明跨语言复用未清理，不要当成排版错误去批量改）"
            "③ 同一专有名词两种大小写（品牌事故，中文输入环境下极难肉眼发现）。"
        ),
    }


def build_charter(mat: dict, vision: dict | None, rhetoric: dict) -> dict:
    agg = mat["aggregate"]
    meta = mat["meta"]

    # 色板角色（以材质层实际使用 + 视觉层渲染色互为印证）
    palette = []
    seen = set()
    for item in agg["palette_by_usage"]:
        c = item["color"]
        if c in seen:
            continue
        seen.add(c)
        total = sum(x["n"] for x in agg["palette_by_usage"]) or 1
        share = item["n"] / total
        palette.append(
            {
                "color": c,
                "uses": item["n"],
                "share": round(share, 4),
                "role_guess": classify_color(c, share),
            }
        )
        if len(palette) >= 16:
            break
    rendered = {}
    if vision:
        rc = Counter()
        for p in vision["pages"]:
            for e in p.get("palette_structure", []):
                rc[e["color"]] += e["share"]
        rendered = [
            {"color": c, "share": round(v / max(1, len(vision["pages"])), 4)}
            for c, v in rc.most_common(8)
        ]

    # 字号：不强行聚类。PPT 字号是连续的，链式并档会把 8~34pt 全糊成一档
    # （相邻比值永远小于阈值）。改为给「高频字号排行 + 相邻比值」，
    # 让 1.5x / 1.618x 这类真实比例自己浮出来。
    ranked = sorted(
        ((float(k), v) for k, v in agg["font_size_counts"].items()),
        key=lambda t: -t[1],
    )[:12]
    common = sorted({s for s, _ in ranked})
    ladder = [
        {"pt": s, "uses": agg["font_size_counts"].get(str(s), 0)} for s in common
    ]
    ratios = [
        {
            "from_pt": common[i],
            "to_pt": common[i + 1],
            "ratio": round(common[i + 1] / common[i], 3),
        }
        for i in range(len(common) - 1)
    ]
    ratio_notes = []
    for target, label in ((1.5, "1.5x"), (1.618, "≈黄金比"), (1.333, "4:3"), (1.25, "5:4")):
        hits = [r for r in ratios if abs(r["ratio"] - target) <= 0.035]
        if hits:
            ratio_notes.append(f"{label}: " + ", ".join(f"{h['from_pt']}→{h['to_pt']}" for h in hits))

    # 跨页复用组件：同名/同尺寸形状在多页出现 → 模板化组件
    # 同时记下**相对位**（左/上 ÷ 画布）：组件「长什么样」可以重复，
    # 「放在哪」才是母版血统的指纹 —— logo 固定在右上角 87.6% 处，比它的尺寸更能认亲。
    W = (meta.get("slide_size_in") or {}).get("w") or 1
    H = (meta.get("slide_size_in") or {}).get("h") or 1
    sig = defaultdict(list)
    preview: dict = {}
    anchors: dict = {}
    for s in mat["slides"]:
        for sh in s["shapes"]:
            pos = sh.get("pos_in") or {}
            if not pos.get("w"):
                continue
            base = re.sub(r"\d+$", "", sh.get("name", "")).strip()
            key = (base, round(pos["w"], 2), round(pos["h"], 2))
            sig[key].append(s["index"])
            if key not in preview and sh.get("text"):
                preview[key] = _flat(sh["text"])
            if key not in anchors and pos.get("x") is not None:
                anchors[key] = {
                    "x_pct": round(pos["x"] / W, 4),
                    "y_pct": round((pos.get("y") or 0) / H, 4),
                }
    reused = [
        {
            "name": k[0],
            "w_in": k[1],
            "h_in": k[2],
            "on_slides": sorted(set(v)),
            "sample_text": preview.get(k),
            **(anchors.get(k) or {}),
        }
        for k, v in sig.items()
        if len(set(v)) >= 2 and k[0]
    ]
    reused.sort(key=lambda d: -len(d["on_slides"]))

    margins = None
    grid = None
    if vision:
        cons = vision.get("cross_page_consistency", {})
        margins = {
            "left_pct": cons.get("left_margin_pct_mean"),
            "right_pct": cons.get("right_margin_pct_mean"),
            "top_pct": cons.get("top_margin_pct_mean"),
            "left_consistent": cons.get("left_margin_consistent"),
            "right_consistent": cons.get("right_margin_consistent"),
            "note": "百分比是相对画布；标准差 ≤1.2% 才认为建立了统一边距规则",
        }
        cols = [p["grid"]["candidate_columns_body"] for p in vision["pages"] if p.get("grid")]
        if cols:
            grid = {
                "column_candidates_per_page": cols,
                "column_distribution": {str(k): v for k, v in Counter(cols).items()},
                "note": "列数取自正文区（切掉页眉页脚带），避免横跨元素把分栏抹平；"
                        "看分布而不是众数，因为每页承载的信息结构本就不同",
            }

    types = Counter(p["verdict"]["type"] for p in rhetoric["pages"])

    # 整页压平页：单独成一项报告。它决定了「这套 deck 有多少比例是 OOXML 学不到的」。
    raster_pages = [
        p["index"]
        for p in rhetoric["pages"]
        if p["verdict"]["evidence"].get("raster_page", {}).get("verdict_hint") == "raster"
    ]
    runs: list[list[int]] = []
    for idx in raster_pages:
        if runs and idx == runs[-1][1] + 1:
            runs[-1][1] = idx
        else:
            runs.append([idx, idx])

    # 文本重复：修掉双计数后应该全为 0。非 0 = 源文件真有两层叠着的文本框。
    # 只查**单个形状内部**的重复：跳形状拼接会把两个独立标签碰成假阳性。
    repeat_pages = [
        p["index"]
        for p, s in zip(rhetoric["pages"], mat["slides"])
        if any(text_repeat_pairs(sh.get("text")) for sh in s["shapes"])
    ]

    return {
        "layer": "charter/derived-rules",
        "canvas": {
            "w_in": meta["slide_size_in"]["w"],
            "h_in": meta["slide_size_in"]["h"],
            "aspect": meta["aspect"],
            "preset": "16:9" if abs(meta["aspect"] - 16 / 9) < 0.02 else "custom",
        },
        "palette_by_material": palette,
        "palette_by_render": rendered,
        "palette_note": "material=形状/文字里填的色值；render=渲染后实际看到的色占比。两者不一致时以 render 更接近观感。",
        "gradients": agg.get("gradients") or [],
        "gradient_note": "渐变配方 = 停靠点(色@位置*透明) 顺序 + 方向。比色集合稳得多：色集合会被内容结构污染，配方逐字相同几乎只可能同源。",
        "type_scale": ladder,
        "type_scale_ratios": ratios,
        "type_scale_ratio_notes": ratio_notes,
        "fonts": agg["fonts"],
        "margins": margins,
        "grid": grid,
        "reused_components": reused[:20],
        "page_type_mix": dict(types),
        "raster_pages": {
            "pages": raster_pages,
            "consecutive_runs": runs,
            "note": "整页压平页（推断）：铺满画布的单图 + 零文字 + 图内在比例≈画布比例。"
                    "这类页的设计信息全在像素里，OOXML 层拆不到东西；连续成块通常意味着「整段别处的 deck 贴进来」。",
        },
        "text_repeat_pages": repeat_pages,
        "text_repeat_note": "源文件里仍有相邻整段重复的页（≥４ 字）。修掉 probe 双计数后正常应为空；非空是对方 deck 的真缺陷（重叠文本框/域缓存）。",
        "text_qa": text_qa_issues(mat),
        "discipline_signals": {
            "distinct_colors_used": agg["color_count"],
            "distinct_font_sizes": len(agg["font_size_ladder_pt"]),
            "distinct_fonts": len(agg["fonts"]),
            "alignment_histogram": agg["alignments"],
            "editable_page_ratio": round(
                1 - len(raster_pages) / max(1, meta["slide_count"]), 3
            ),
        },
    }


# ------------------------------------------------------------ 阅读稿
def write_reading(profile: dict, path: Path) -> None:
    mat = profile["material"]
    meta = mat["meta"]
    ch = profile["charter"]
    vis = profile.get("visual")
    L = []
    A = L.append

    A(f"# 拆解报告 · {meta['file_name']}")
    A("")
    A(f"- 画布：{meta['slide_size_in']['w']} × {meta['slide_size_in']['h']} in（{ch['canvas']['preset']}，比例 {meta['aspect']}）")
    _lays = {s.get("layout_id") or s.get("layout") for s in mat['slides']}
    _mas = {s.get("master_id") for s in mat['slides'] if s.get("master_id")}
    _verdict = ("　⚠️ 用了 %d 个母版 —— 这份 deck 是多套模板拼接，改模板要改多处" % len(_mas)
                if len(_mas) > 1 else "")
    A(f"- 页数：{meta['slide_count']}　　版式：{meta['slide_count']} 页用了 {len(_lays)} 种 layout"
      + (f"、{len(_mas)} 个母版" if _mas else "") + _verdict)
    A("- 版式明细（页:版式部件名）：" + "　".join(
        "%d:%s" % (s.get('index'), s.get("layout_id") or s.get("layout")) for s in mat['slides']))
    _rp = ch.get("raster_pages") or {}
    if _rp.get("pages"):
        _runs = "、".join("%d-%d" % (a, b) if a != b else str(a) for a, b in _rp["consecutive_runs"])
        A(f"- 可编辑页比例：**{ch['discipline_signals'].get('editable_page_ratio')}**"
          f"｜整页压平页 {len(_rp['pages'])} 页：{_rp['pages']}（连续块 {_runs}）")
        A("  ⚠️ 压平页的设计信息全在像素里，OOXML 层拆不到东西；连续成块通常意味着「整段别处的 deck 贴进来」。")
    if ch.get("text_repeat_pages"):
        A(f"- ⚠️ 源文件内仍有重叠文本的页：{ch['text_repeat_pages']}（不是拆解工具的问题，是 deck 自身的缺陷）")
    A(f"- 来源：`{meta['source']}`")
    A("")
    A("> 本文件只写**机器测到的事实**。为什么这样设计、好在哪——由模型基于这些事实来写。"
      "事实与解读分开，是为了不把偶然当成规律。")
    A("")

    A("## 一、色彩体系")
    A("")
    A("**主题色板（theme1.xml，作者声明的）**")
    A("")
    A("| 槽位 | 色值 |")
    A("|---|---|")
    for k, v in (mat["theme"]["color_scheme"] or {}).items():
        A(f"| {k} | {v} |")
    A("")
    A("**实际用色（按出现次数，这才是真品牌色）**")
    A("")
    A("| 色值 | 次数 | 占比 | 角色推测 |")
    A("|---|---|---|---|")
    for p in ch["palette_by_material"][:12]:
        A(f"| `{p['color']}` | {p['uses']} | {p['share']*100:.1f}% | {p['role_guess']} |")
    A("")
    if ch["palette_by_render"]:
        A("**渲染后实际观感占比**")
        A("")
        for e in ch["palette_by_render"]:
            A(f"- `{e['color']}` — {e['share']*100:.1f}%")
        A("")
    A(f"用色总数：**{ch['discipline_signals']['distinct_colors_used']}** 个。"
      f"（越克制越像体系；>40 个通常意味着没有色彩纪律）")
    A("")
    if ch.get("gradients"):
        A("**渐变配方（体系身份的最强指纹）**")
        A("")
        A("| 出现次数 | 配方（色@位置*透明度 / 方向） |")
        A("|---|---|")
        for g in ch["gradients"]:
            A(f"| {g['n']} | `{g['recipe']}` |")
        A("")
        A(f"- 口径：{ch.get('gradient_note')}")
        A("")

    A("## 二、字体与字号阶梯")
    A("")
    A("**字体配对**")
    A("")
    for f in ch["fonts"]:
        A(f"- `{f['name']}` — 使用 {f['n']} 次")
    A("")
    A("**字号阶梯**（高频字号排行 + 相邻比值）")
    A("")
    A("| 字号 | 使用次数 |")
    A("|---|---|")
    for lv in ch["type_scale"]:
        A(f"| {lv['pt']}pt | {lv['uses']} |")
    A("")
    if ch.get("type_scale_ratios"):
        A("**相邻常用字号比值**（用来认级差体系）")
        A("")
        for r in ch["type_scale_ratios"]:
            A(f"- {r['from_pt']} → {r['to_pt']}：**{r['ratio']}x**")
        A("")
    for n in ch.get("type_scale_ratio_notes") or []:
        A(f"- 命中经典比例 → {n}")
    if ch.get("type_scale_ratio_notes"):
        A("")
    A(f"字号种类数：**{ch['discipline_signals']['distinct_font_sizes']}**")
    A("")

    A("## 三、版面与栅格")
    A("")
    if ch.get("margins"):
        m = ch["margins"]
        A(f"- 左边距：{m['left_pct']}%（跨页一致：{m['left_consistent']}）")
        A(f"- 右边距：{m['right_pct']}%（跨页一致：{m['right_consistent']}）")
        A(f"- 上边距：{m['top_pct']}%")
        A(f"- 判据：{m['note']}")
        A("")
    if ch.get("grid"):
        g = ch["grid"]
        A(f"- 正文区列数候选（逐页）：{g['column_candidates_per_page']}")
        A(f"- 列数分布：{g['column_distribution']}")
        A(f"- 口径：{g['note']}")
        A("")
    A("**对齐习惯**")
    A("")
    for k, v in (ch["discipline_signals"]["alignment_histogram"] or {}).items():
        A(f"- {k}: {v}")
    A("")

    A("## 四、跨页复用组件（模板化痕迹）")
    A("")
    A("| 组件 | 尺寸(in) | 相对位(左%,上%) | 出现在 | 文本样例 |")
    A("|---|---|---|---|---|")
    for c in ch["reused_components"][:12]:
        slides = ", ".join(str(x) for x in c["on_slides"])
        sample = (c.get("sample_text") or "").replace("|", "/")
        anch = "—"
        if c.get("x_pct") is not None:
            anch = f"{c['x_pct']*100:.1f}%, {c['y_pct']*100:.1f}%"
        A(f"| `{c['name']}` | {c['w_in']} × {c['h_in']} | {anch} | 第 {slides} 页 | {sample} |")
    A("")
    A("相对位是母版血统的指纹：组件「长什么样」可以巧合重复，『放在哪』（如 logo 固定于 87.6%, 3.6%）不会。")

    A("## 五、逐页形态")
    A("")
    A("| 页 | 版式 | 形态判定 | 机器依据 |")
    A("|---|---|---|---|")
    for p in profile["rhetoric"]["pages"]:
        v = p["verdict"]
        ev = v["evidence"]
        bits = [f"元素{ev['shape_count']}", f"字{ev['text_chars']}", f"最大{ev['max_font_pt']}pt"]
        if ev.get("pictures"):
            bits.append(f"图{ev['pictures']}")
        if ev.get("charts"):
            bits.append(f"图表{ev['charts']}")
        if ev.get("structure_coverage") is not None:
            bits.append(f"结构覆盖{ev['structure_coverage']*100:.1f}%")
        A(f"| {p['index']} | {p['layout_used']} | {v['type']} | {v['why']}；{', '.join(bits)} |")
    A("")
    A(f"形态分布：{ch['page_type_mix']}")
    A("")

    # 逐页文本：reading.md 是「给模型读的素材」，但不能只有数字。
    # 以前模型必须另开 1.7MB 的 profile.json 才能看到每一页写了什么，这步漏了，
    # 意图卡就只能靠看缩略图猜。这里把文本提上来，并标出压平页（它没文本是应该的）。
    A("## 五之二、逐页文本（已修双计数；每页截断，全文看 profile.json）")
    A("")
    raster_set = set((ch.get("raster_pages") or {}).get("pages") or [])
    for s in mat["slides"]:
        txt = " / ".join(
            re.sub(r"\s+", " ", (sh.get("text") or "").replace("\n", " / ")).strip()
            for sh in s["shapes"]
            if (sh.get("text") or "").strip()
        )
        if s["index"] in raster_set:
            A(f"**[{s['index']:02d}]** —（整页压平，文本在图里，需看图）")
        elif not txt:
            A(f"**[{s['index']:02d}]** —（无文本）")
        else:
            A(f"**[{s['index']:02d}]** {txt[:600]}{'…' if len(txt) > 600 else ''}")
        A("")

    qa = ch.get("text_qa") or {}
    if qa and (qa.get("fullwidth_punct_count") or qa.get("cjk_font_on_latin_count") or qa.get("name_casing_inconsistent")):
        A("## 五之三、文本体检（对外交付前手查）")
        A("")
        if qa.get("fullwidth_punct_count"):
            A(f"- **全角标点混进英文**：{qa['fullwidth_punct_count']} 处")
            for x in qa["fullwidth_punct_samples"][:6]:
                A(f"    - p{x['page']}：`{x['text']}`")
        if qa.get("cjk_font_on_latin_count"):
            A(f"- **中文字体挂在纯拉丁文本上**：{qa['cjk_font_on_latin_count']} 个 run（跨语言复用未清理）")
            for x in qa["cjk_font_on_latin_samples"][:4]:
                A(f"    - p{x['page']}：{x['font_ea']} ← `{x['text']}`")
        if qa.get("name_casing_inconsistent"):
            A("- **同一专有名词两种大小写**：")
            for k, v in list(qa["name_casing_inconsistent"].items())[:8]:
                A(f"    - {' / '.join('`'+x+'`' for x in v)}")
        A("")
        A(f"- 口径：{qa.get('note')}")
        A("")

    if vis and vis.get("pages"):
        A("## 六、视觉量化（渲染图实测）")
        A("")
        A("| 页 | 结构覆盖率 | 满版 | 视觉重心偏移 | 结构块数 |")
        A("|---|---|---|---|---|")
        for p in vis["pages"]:
            c = p.get("visual_centroid") or {}
            A(
                f"| {p['page']} | {p['structure_coverage']*100:.1f}% | "
                f"{'是' if p.get('full_bleed') else '否'} | "
                f"dx {c.get('dx_from_center_pct')}% / dy {c.get('dy_from_center_pct')}% | "
                f"{p.get('block_count')} |"
            )
        A("")
        A("**跨页一致性**")
        A("")
        for k, v in vis["cross_page_consistency"].items():
            A(f"- {k}: {v}")
        A("")
        A("`structure_coverage` = 有结构（边缘）的像素占比。低且稳 = 克制且有纪律；高 = 拥挤。")
        A("")

    A("## 七、留给解读的问题（机器答不了，需要模型来判）")
    A("")
    A("1. 这套色板的**分工**是什么——谁是底、谁是主、谁是点睛？为什么这么分？")
    A("2. 字号阶梯的**级差**是否成比例？哪一级承担了叙事上的什么角色？")
    A("3. 栅格为什么是这几列？和内容的**信息结构**是什么关系？")
    A("4. 逐页的**节奏**：疏密怎么交替？哪里故意留白、哪里故意压满？")
    A("5. 哪些是**真规则**（多页复现），哪些可能是**一次性巧合**？")
    A("")

    path.write_text("\n".join(L), encoding="utf-8")


# ------------------------------------------------------------ 主流程
def dissect(pptx: str | Path, out_dir: str | Path, do_render: bool = True, dpi: int = 150) -> dict:
    pptx = Path(pptx).resolve()
    out = Path(out_dir).resolve()
    out.mkdir(parents=True, exist_ok=True)

    # 先渲染：soffice 读源文件时不能让其它进程占着句柄。
    # 代价是视觉层的 inch 换算要等 OOXML 解析完再回填，所以视觉层后算。
    render_result = None
    if do_render:
        render_result = render_mod.render(pptx, out / "pages", dpi=dpi)

        # 大文件渲染失败 → 内嵌巨图把 soffice 压墺了。自动瘦身后重试。
        # 瘦身只改图片像素密度，不动几何/颜色/文本，所以四层拆解均不受影响。
        if not render_result.get("ok") and pptx.stat().st_size > SLIM_TRIGGER_BYTES:
            try:
                slim_dst = out / "_slim" / pptx.name
                sr = slim_mod.slim(pptx, slim_dst, threshold_mb=1.5, max_px=2000)
                retry = render_mod.render(slim_dst, out / "pages", dpi=dpi)
                if retry.get("ok"):
                    retry["slimmed"] = {
                        "from_mb": sr["src_mb"],
                        "to_mb": sr["dst_mb"],
                        "images_shrunk": sr["shrunk"],
                    }
                    render_result = retry
                else:
                    render_result = retry
            except Exception as exc:  # 瘦身失败不应连累主体拆解
                render_result["slim_error"] = str(exc)
        if render_result.get("ok") is False:
            (out / "_slim").exists() and __import__("shutil").rmtree(out / "_slim", ignore_errors=True)

    mat = probe_ooxml.probe(pptx)
    profile: dict = {
        "version": 1,
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "material": mat,
    }

    vision = None
    if render_result is not None:
        profile["render"] = render_result
        if render_result.get("ok"):
            vision = probe_vision.probe(render_result["pages"], mat["meta"]["slide_size_in"])
            profile["visual"] = vision
        else:
            profile["visual"] = {"skipped": True, "reason": render_result.get("reason")}

    profile["rhetoric"] = build_rhetoric(mat, vision)
    profile["charter"] = build_charter(mat, vision, profile["rhetoric"])

    (out / "profile.json").write_text(
        json.dumps(profile, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    write_reading(profile, out / "reading.md")
    return profile


def main() -> int:
    ap = argparse.ArgumentParser(description="Dissect a pptx into facts + reading material")
    ap.add_argument("pptx")
    ap.add_argument("--out", required=True)
    ap.add_argument("--no-render", action="store_true", help="skip rendering (no visual layer)")
    ap.add_argument("--dpi", type=int, default=150)
    ns = ap.parse_args()
    p = dissect(ns.pptx, ns.out, do_render=not ns.no_render, dpi=ns.dpi)
    ch = p["charter"]
    print(f"dissected: {p['material']['meta']['file_name']}")
    print(f"  slides       : {p['material']['meta']['slide_count']}")
    print(f"  canvas       : {ch['canvas']['w_in']} x {ch['canvas']['h_in']} in")
    print(f"  colors used  : {ch['discipline_signals']['distinct_colors_used']}")
    print(f"  font sizes   : {ch['discipline_signals']['distinct_font_sizes']}")
    print(f"  fonts        : {[f['name'] for f in ch['fonts']]}")
    print(f"  visual layer : {'on' if p.get('visual') and not p['visual'].get('skipped') else 'off'}")
    print(f"  out          : {Path(ns.out).resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
