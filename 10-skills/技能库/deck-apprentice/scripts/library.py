#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""library.py — 第 5 层「沉淀」：把拆解结果存成可生长、可检索的设计知识库。

单份拆解只是"看见了"。跨多份累积、并且新 deck 进来先跟旧的比，
才叫"学会了"——能说出「这跟上次那套是同一路数」或「这是新体系」。

用法:
  python library.py ingest <profile.json> [--name 名称] [--tag 标签 ...]
  python library.py list
  python library.py show <slug>
  python library.py compare <profile.json>
  python library.py forget <slug>

库位置: <技能目录>/design_lib/
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
from datetime import datetime
from pathlib import Path

LIB_ROOT = Path(__file__).resolve().parent.parent / "design_lib"
DECKS = LIB_ROOT / "decks"
INDEX = LIB_ROOT / "index.json"


# ---------------------------------------------------------------- 工具
def slugify(name: str) -> str:
    s = re.sub(r"[^\w\u4e00-\u9fff]+", "-", name).strip("-").lower()
    return (s or "deck")[:60]


def load_index() -> dict:
    if INDEX.exists():
        try:
            return json.loads(INDEX.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            pass
    return {"version": 1, "decks": []}


def save_index(idx: dict) -> None:
    LIB_ROOT.mkdir(parents=True, exist_ok=True)
    INDEX.write_text(json.dumps(idx, ensure_ascii=False, indent=2), encoding="utf-8")


def signature_of(profile: dict) -> dict:
    """抽取用于相似度比较的指纹。"""
    ch = profile.get("charter", {})
    vis = profile.get("visual") or {}
    mat = profile.get("material", {})
    canvas = ch.get("canvas") or {}
    return {
        "canvas_aspect": round(canvas.get("aspect") or 0, 4),
        # 画布尺寸（in）单独存：两份 deck 是不是「同一母版按比例缩放」靠它算，
        # 光看 aspect 看不出来（两份都是 16:9，但一份 13.333in、一份 18.898in）。
        "canvas_in": [canvas.get("w_in"), canvas.get("h_in")],
        "slides": mat.get("meta", {}).get("slide_count"),
        "palette": [p["color"].upper() for p in (ch.get("palette_by_material") or [])[:12]],
        "fonts": [f["name"] for f in (ch.get("fonts") or [])],
        "sizes": sorted({lv["pt"] for lv in (ch.get("type_scale") or [])}),
        "columns": (ch.get("grid") or {}).get("column_candidates_per_page") or [],
        "coverage_mean": (vis.get("cross_page_consistency") or {}).get("structure_coverage_mean"),
        "left_margin_pct": (ch.get("margins") or {}).get("left_pct"),
        # ---- 以下两项**不进** similarity() 的加权公式（那会改变既有评分行为，
        # 需单独提案）；它们只供 identity_check() 做硬指标核验。
        # 体系身份不在「高频色集合」里——那会被内容结构污染——而在配方与相对位里。
        "gradients": [g["recipe"] for g in (ch.get("gradients") or [])][:10],
        "anchors": [
            {"name": _base_name(c["name"]), "w": c["w_in"], "h": c["h_in"],
             "x": c.get("x_pct"), "y": c.get("y_pct")}
            for c in (ch.get("reused_components") or [])[:12]
            if c.get("x_pct") is not None
        ],
    }


def _base_name(name: str) -> str:
    """把形状名归一：去掉尾部序号（和 dissect.build_charter 同一口径）。"""
    return re.sub(r"\d+$", "", (name or "").strip())


def jaccard(a, b) -> float:
    sa, sb = set(a or []), set(b or [])
    if not sa and not sb:
        return 1.0
    return len(sa & sb) / max(1, len(sa | sb))


def similarity(s1: dict, s2: dict) -> tuple[float, list[str]]:
    """加权相似度 + 差异说明。

    权重原则：**能定义一套设计体系的东西（字体/色板/字号）占大头**，
    通用属性（画布比例、版面密度、页边距）只占小头。
    否则两份毫不相干的 deck 会因为「都是 16:9」白拿高分。
    """
    notes: list[str] = []
    score = 0.0

    f = jaccard(s1["fonts"], s2["fonts"])
    score += 0.34 * f
    if f >= 0.5:
        notes.append(f"字体高度重合（{f:.2f}）— 同一套字体系统")
    elif f > 0:
        notes.append(f"字体部分重合（{f:.2f}）")

    p = jaccard(s1["palette"], s2["palette"])
    score += 0.32 * p
    if p >= 0.4:
        notes.append(f"色板重合度 {p:.2f} — 同一色彩体系")
    elif p > 0:
        notes.append(f"色板重合度 {p:.2f}")

    sa, sb = set(s1["sizes"]), set(s2["sizes"])
    sz = len(sa & sb) / max(1, len(sa | sb))
    score += 0.19 * sz
    if sz >= 0.4:
        notes.append(f"字号阶梯重合度 {sz:.2f}")

    ca = s1["canvas_aspect"] or 0
    cb = s2["canvas_aspect"] or 0
    if ca and cb:
        asp = max(0.0, 1.0 - abs(ca - cb) / max(ca, cb))
        score += 0.05 * asp
        if asp < 0.95:
            notes.append(f"画布比例不同（{ca} vs {cb}）")

    cov_a, cov_b = s1["coverage_mean"], s2["coverage_mean"]
    if cov_a is not None and cov_b is not None:
        dense = max(0.0, 1.0 - abs(cov_a - cov_b) / max(cov_a, cov_b, 1e-6))
        score += 0.05 * dense
        if abs(cov_a - cov_b) > 0.03:
            notes.append(f"版面密度差异明显（{cov_a} vs {cov_b}）")

    lm_a, lm_b = s1["left_margin_pct"], s2["left_margin_pct"]
    if lm_a is not None and lm_b is not None:
        mar = max(0.0, 1.0 - abs(lm_a - lm_b) / 3.0)
        score += 0.05 * mar
        if abs(lm_a - lm_b) > 1.2:
            notes.append(f"左边距规则不同（{lm_a}% vs {lm_b}%）")

    return round(score, 4), notes


# 自动生成的通用形状名：两个毫不相干的 deck 都可能有「矩形/Rectangle 在同一个相对位」，
# 靠它们认亲会假阳性（实测：「非隆基-B-深海热泉」凭一个 Rectangle 被误判成
# 「与次可加性同母版缩放」）。占位符、图片、文本框这些才是版式系统的部件。
GENERIC_SHAPE_NAMES = {
    "矩形", "rectangle", "椭圆", "oval", "圆", "circle", "等腰三角形",
    "isosceles triangle", "直接连接符", "straight connector", "straight arrow connector",
    "弧形", "arc", "任意多边形: 形状", "freeform", "autoshape", "动作按钮: 空白",
    "action button: blank", "线条", "line", "图形",
}


def _rel(a: dict, s: dict):
    """把组件的宽/高换成**相对画布**值 —— 跨画布缩放比对必须用相对值。"""
    cw = (s.get("canvas_in") or [None, None])[0]
    chh = (s.get("canvas_in") or [None, None])[1]
    if not (a.get("w") and a.get("h") and cw and chh):
        return None
    return a["w"] / cw, a["h"] / chh


def identity_check(s1: dict, s2: dict) -> dict:
    """同源鉴定：三项**硬指标**核验，不参与 similarity() 的加权评分。

    为什么另起一套：similarity() 拿的是「字体 + 高频色 top12 + 字号」的 Jaccard，
    而实测证明高频色集合会被内容结构污染（标题多的 deck 金色占榜、背景多的白色占榜），
    也不能容忍缩放（同一母版 ÷1.5 后，所有绝对尺寸都变了）。
    体系身份实际存在两处：**渐变配方逐字相同**与**组件相对位一致**
    （相对位是缩放不变的 —— logo 永远在 87.6%, 3.6%，无论画布多大）。

    证据权重（实测校准过，不是拍的）：
      * 强 —— 渐变配方重合 / 组件相对位一致
      * 弱 —— 画布成比例。**任何两份 16:9 都能过这一项**（实测本库 5 份全部通过，
        含一份完全不同源的印度风格 deck），所以它只能做辅助，单独命中不算数。
    """
    checks: list[dict] = []

    # ① 画布成比例（弱）
    ca, cb = s1.get("canvas_in") or [None, None], s2.get("canvas_in") or [None, None]
    scale = None
    if all(ca) and all(cb):
        sw, sh = ca[0] / cb[0], ca[1] / cb[1]
        dev = abs(sw - sh) / max(sw, sh)
        ok = dev <= 0.01
        if ok:
            scale = round(sw, 4)
        checks.append({
            "name": "画布成比例",
            "strength": "weak",
            "pass": ok,
            "detail": f"{ca[0]}×{ca[1]}in ÷ {cb[0]}×{cb[1]}in → 宽比 {sw:.4f} / 高比 {sh:.4f}"
                      + ("（完全相同）" if abs(sw - 1) < 0.005 else f"（缩放 {sw:.4f}×）")
                      + "　⚠️ 弱证据：任意两份同比例画布都会通过",
            "scale": scale,
        })

    # ② 渐变配方重合（强）
    ga, gb = s1.get("gradients") or [], s2.get("gradients") or []
    if ga and gb:
        shared = set(ga) & set(gb)
        j = len(shared) / max(1, len(set(ga) | set(gb)))
        checks.append({
            "name": "渐变配方重合",
            "strength": "strong",
            "pass": bool(shared),
            "detail": f"Jaccard {j:.2f}｜共同配方 {len(shared)} 条"
                      + (f"：{sorted(shared)[0][:70]}" if shared else ""),
            "jaccard": round(j, 3),
            "shared": sorted(shared)[:3],
        })
    else:
        checks.append({
            "name": "渐变配方重合",
            "strength": "strong",
            "pass": None,
            "detail": "一方没有 gradient 数据（旧 profile 或该 deck 确实没用渐变）——此项无法判定",
        })

    # ③ 组件相对位（强，且缩放不变）
    aa, ab = s1.get("anchors") or [], s2.get("anchors") or []
    if aa and ab:
        hits, ratios = [], []
        for a in aa:
            if a.get("x") is None:
                continue
            ra = _rel(a, s1)
            if ra is None or (ra[0] >= 0.97 and ra[1] >= 0.97):
                continue  # 满幅底图/底矩形：任何 deck 都有，当不成血统证据
            best = None
            for b in ab:
                if b.get("x") is None:
                    continue
                rb = _rel(b, s2)
                if rb is None or (rb[0] >= 0.97 and rb[1] >= 0.97):
                    continue
                # 尺寸【相对画布】对得上才算同一个部件。
                # 不按形状名匹配：名字随工具/语言变——同一颗 logo 在 PowerPoint 里叫「图片」、
                # 在 python-pptx 手里叫 "Picture"，同名匹配会直接漏掉 A 那份自己设计的胶片
                # （实测：它的标题框相对位与品牌 deck 完全一致 3.13%/3.71%，却因名字不同被跳过）。
                if abs(ra[0] - rb[0]) > 0.004 or abs(ra[1] - rb[1]) > 0.004:
                    continue
                d = abs(a["x"] - b["x"]) + abs((a["y"] or 0) - (b["y"] or 0))
                if best is None or d < best[0]:
                    best = (d, a, b)
            if best and best[0] <= 0.02:
                na, nb = best[1]["name"], best[2]["name"]
                label = na if na == nb else f"{na}≈{nb}"
                hits.append(f"{label}(Δ{best[0]*100:.1f}%)")
                if best[1].get("w") and best[2].get("w"):
                    ratios.append(round(best[1]["w"] / best[2]["w"], 4))
        # 缩放一致性：命中组件的尺寸比是否都等于画布缩放比 → 「同一母版按比例缩放」的铁证
        scaled_ok = None
        if len(hits) >= 2 and ratios and scale:
            scaled_ok = all(abs(r - scale) / scale <= 0.02 for r in ratios)
        checks.append({
            "name": "组件相对位",
            "strength": "strong",
            "pass": bool(hits),
            "detail": f"按【相对尺寸】匹配到相对位一致(±2%)的组件 {len(hits)} 个"
                      + (f"：{', '.join(hits[:3])}" if hits else "")
                      + (f"；且尺寸比 {ratios[:3]} ≈ 画布比 {scale} → 不是同风格，是同母版缩放"
                         if scaled_ok else ""),
            "matched": hits[:4],
            "size_ratios": ratios[:4],
            "scaled_from_same_master": scaled_ok,
        })
    else:
        checks.append({
            "name": "组件相对位",
            "strength": "strong",
            "pass": None,
            "detail": "一方没有 anchors 数据（旧 profile）——此项无法判定",
        })

    decided = [c for c in checks if c["pass"] is not None]
    strong_hit = sum(1 for c in decided if c["strength"] == "strong" and c["pass"])
    strong_seen = sum(1 for c in decided if c["strength"] == "strong")
    weak_hit = any(c["strength"] == "weak" and c["pass"] for c in decided)

    if strong_seen == 0:
        verdict = "无法判定（强证据两边都缺，只有画布比例这种弱信息）"
    elif strong_hit >= 2:
        verdict = "同源（两项强证据全中）"
    elif strong_hit == 1:
        verdict = "疑似同源（一项强证据命中，建议人工看图确认）"
    elif weak_hit:
        verdict = "无法判定（仅画布同比例，信息量不足以判同源）"
    else:
        verdict = "不同源"
    return {
        "verdict": verdict,
        "checks": checks,
        "passed": strong_hit,
        "decided": strong_seen,
        "scaled_from_same_master": any(c.get("scaled_from_same_master") for c in checks),
    }


# ---------------------------------------------------------------- 动作
def ingest(profile_path: Path, name: str | None, tags: list[str]) -> dict:
    profile = json.loads(Path(profile_path).read_text(encoding="utf-8"))
    mat_name = profile.get("material", {}).get("meta", {}).get("file_name", "deck")
    display = name or mat_name
    slug = slugify(display)

    dest = DECKS / slug
    dest.mkdir(parents=True, exist_ok=True)
    shutil.copy2(profile_path, dest / "profile.json")
    src_reading = Path(profile_path).with_name("reading.md")
    if src_reading.exists():
        shutil.copy2(src_reading, dest / "reading.md")

    idx = load_index()
    idx["decks"] = [d for d in idx["decks"] if d["slug"] != slug]
    entry = {
        "slug": slug,
        "name": display,
        "source": profile.get("material", {}).get("meta", {}).get("source"),
        "learned_at": datetime.now().isoformat(timespec="seconds"),
        "tags": tags,
        "signature": signature_of(profile),
    }
    idx["decks"].append(entry)
    save_index(idx)

    # 入库时立刻跟已有的比一遍——这是"学习"发生的地方
    others = [d for d in idx["decks"] if d["slug"] != slug]
    ranked = []
    for o in others:
        sc, notes = similarity(entry["signature"], o["signature"])
        ranked.append({"against": o["name"], "score": sc, "notes": notes})
    ranked.sort(key=lambda r: -r["score"])
    ident = [
        {"against": o["name"], **identity_check(entry["signature"], o["signature"])}
        for o in others
    ]
    ident.sort(key=lambda r: -r["passed"])
    return {"slug": slug, "stored": str(dest), "compared": ranked[:3], "identity": ident[:3]}


def _sig_from_arg(arg: str) -> tuple[dict | None, str]:
    """参数可以是 slug，也可以是 profile.json 路径。"""
    p = Path(arg)
    if p.exists() and p.suffix.lower() == ".json":
        try:
            prof = json.loads(p.read_text(encoding="utf-8"))
            return signature_of(prof), p.parent.name
        except json.JSONDecodeError:
            return None, arg
    hit = next((d for d in load_index()["decks"] if d["slug"] == slugify(arg) or d["slug"] == arg), None)
    return (hit["signature"], hit["name"]) if hit else (None, arg)


def cmd_identity(target: str, against: str | None) -> int:
    sig, name = _sig_from_arg(target)
    if sig is None:
        print(f"找不到 {target}（给 slug 或 profile.json 路径）。")
        return 1
    idx = load_index()
    cands = [d for d in idx["decks"] if d["slug"] != slugify(name)]
    if against:
        cands = [d for d in cands if d["slug"] == slugify(against) or d["slug"] == against]
        if not cands:
            print(f"库里没有 {against}。")
            return 1
    print(f"同源鉴定：{name}\n（硬指标核验，与 similarity() 的加权评分分开；相似度低≠不同源）\n")
    for d in cands:
        res = identity_check(sig, d["signature"])
        sc, _ = similarity(sig, d["signature"])
        print(f"  【{d['name']}】加权相似度 {sc:.3f} → 鉴定：{res['verdict']}（强证据 {res['passed']}/{res['decided']}）")
        for c in res["checks"]:
            mark = {True: "✅", False: "❌", None: "⚪"}[c["pass"]]
            strength = "强" if c.get("strength") == "strong" else "弱"
            print(f"      {mark} [{strength}] {c['name']}：{c['detail']}")
        print()
    return 0


def cmd_reindex() -> int:
    """用库里各份 profile.json 重算指纹。

    什么时候需要：指纹结构升级（如新增 gradients/anchors 字段）或旧档案被补档之后
    —— 否则 index.json 里存的是旧指纹，identity/compare 拿它比会得到「数据不足」。
    """
    idx = load_index()
    changed = 0
    for d in idx["decks"]:
        pf = DECKS / d["slug"] / "profile.json"
        if not pf.exists():
            print(f"  ⚠️ {d['slug']}：profile.json 不见了，跳过")
            continue
        try:
            prof = json.loads(pf.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            print(f"  ⚠️ {d['slug']}：profile.json 不是合法 JSON，跳过")
            continue
        sig = signature_of(prof)
        if sig != d.get("signature"):
            d["signature"] = sig
            changed += 1
    save_index(idx)
    print(f"已重算 {len(idx['decks'])} 份指纹，其中 {changed} 份有变化。")
    return 0


def cmd_list() -> int:
    idx = load_index()
    if not idx["decks"]:
        print("design_lib 还是空的。先 dissect 一份 deck，再 library.py ingest。")
        return 0
    print(f"已学 {len(idx['decks'])} 套：\n")
    for d in idx["decks"]:
        s = d["signature"]
        print(f"  {d['slug']}")
        print(f"    名称   : {d['name']}")
        print(f"    学到   : {d['learned_at']}   页数: {s.get('slides')}")
        print(f"    字体   : {', '.join(s.get('fonts') or [])[:70]}")
        print(f"    色板   : {' '.join((s.get('palette') or [])[:6])}")
        print(f"    左边距 : {s.get('left_margin_pct')}%   密度: {s.get('coverage_mean')}")
        if d.get("tags"):
            print(f"    标签   : {', '.join(d['tags'])}")
        print()
    return 0


def cmd_show(slug: str) -> int:
    idx = load_index()
    hit = next((d for d in idx["decks"] if d["slug"] == slug), None)
    if not hit:
        print(f"没有 {slug}。用 list 看已学清单。")
        return 1
    p = DECKS / slug / "reading.md"
    print(p.read_text(encoding="utf-8") if p.exists() else json.dumps(hit, ensure_ascii=False, indent=2))
    return 0


def cmd_compare(profile_path: Path) -> int:
    profile = json.loads(Path(profile_path).read_text(encoding="utf-8"))
    sig = signature_of(profile)
    idx = load_index()
    if not idx["decks"]:
        print("库里还没有可比的对象。")
        return 0
    ranked = []
    for d in idx["decks"]:
        sc, notes = similarity(sig, d["signature"])
        ranked.append((sc, d["name"], notes))
    ranked.sort(key=lambda t: -t[0])
    print(f"这份 deck 与库里 {len(ranked)} 套的相似度：\n")
    for sc, nm, notes in ranked[:5]:
        print(f"  {sc:.3f}  {nm}")
        for n in notes:
            print(f"         - {n}")
    best = ranked[0]
    print()
    if best[0] >= 0.6:
        print(f"→ 加权判定：与「{best[1]}」同属一套设计体系，可直接沿用其规则。")
    elif best[0] >= 0.35:
        print(f"→ 加权判定：与「{best[1]}」部分同源，复用共通部分，差异项另立规则。")
    else:
        print("→ 加权判定：与库中任何一套都不像，这是一套新体系，建议单独建规则。")

    # 上面这个分数会把同源判低（高频色集合受内容结构污染，且不容忍画布缩放）。
    # 必须同时给硬指标鉴定，否则调用方会拿着“0.326 = 新体系”去做错决定。
    print("\n（以上仅为加权分数。同源与否请看硬指标鉴定：）")
    for d in idx["decks"]:
        res = identity_check(sig, d["signature"])
        if res["verdict"].startswith("同源") or "疑似同源" in res["verdict"] or d["name"] == best[1]:
            print(f"  {res['verdict']}（强证据 {res['passed']}/{res['decided']}）  vs {d['name']}")
            for c in res["checks"]:
                if c["pass"]:
                    print(f"      ✅ {c['name']}：{c['detail']}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="design_lib manager")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p1 = sub.add_parser("ingest")
    p1.add_argument("profile")
    p1.add_argument("--name")
    p1.add_argument("--tag", action="append", default=[])
    p2 = sub.add_parser("list")
    p3 = sub.add_parser("show")
    p3.add_argument("slug")
    p4 = sub.add_parser("compare")
    p4.add_argument("profile")
    p6 = sub.add_parser("identity", help="同源鉴定（硬指标：画布比例/渐变配方/组件相对位）")
    p6.add_argument("target", help="slug 或 profile.json")
    p6.add_argument("--against", help="只跟指定 slug 比")
    p5 = sub.add_parser("forget")
    p5.add_argument("slug")
    p7 = sub.add_parser("reindex", help="用库内 profile.json 重算全部指纹")
    ns = ap.parse_args()

    if ns.cmd == "ingest":
        res = ingest(Path(ns.profile), ns.name, ns.tag)
        print(f"已入库: {res['slug']}  ->  {res['stored']}")
        if res["compared"]:
            print("\n与已有体系的加权相似度：")
            for c in res["compared"]:
                print(f"  {c['score']:.3f}  {c['against']}")
                for n in c["notes"]:
                    print(f"         - {n}")
        if res.get("identity"):
            print("\n同源鉴定（硬指标，比相似度更可信）：")
            for c in res["identity"]:
                print(f"  {c['verdict']}（{c['passed']}/{c['decided']}）  vs {c['against']}")
                for chk in c["checks"]:
                    mark = {True: "✅", False: "❌", None: "⚪"}[chk["pass"]]
                    print(f"         {mark} {chk['name']}：{chk['detail']}")
        # 2026-09-26：入库后自动重算全库指纹，兜现 SKILL.md 的“必须 reindex”
        try:
            cmd_reindex()
            print("（已自动 reindex 全库指纹）")
        except Exception as e:  # noqa: BLE001
            print(f"（自动 reindex 失败，请手动跑 library.py reindex：{e}）")
        return 0
    if ns.cmd == "list":
        return cmd_list()
    if ns.cmd == "show":
        return cmd_show(ns.slug)
    if ns.cmd == "compare":
        return cmd_compare(Path(ns.profile))
    if ns.cmd == "identity":
        return cmd_identity(ns.target, ns.against)
    if ns.cmd == "reindex":
        return cmd_reindex()
    if ns.cmd == "forget":
        idx = load_index()
        idx["decks"] = [d for d in idx["decks"] if d["slug"] != ns.slug]
        save_index(idx)
        shutil.rmtree(DECKS / ns.slug, ignore_errors=True)
        print(f"已移除 {ns.slug}")
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
