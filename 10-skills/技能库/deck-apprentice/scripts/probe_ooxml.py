#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""probe_ooxml.py — 第 1 层「材质」：把 pptx 的 OOXML 硬参数全部挖出来。

看的是「作者用了什么材料」：颜色、字体、字号阶梯、线宽、圆角、阴影、间距、对齐。
不看「为什么」——那是第 4 层（修辞）和模型解读的活。

输出 profile 片段:
  meta / theme / slide_size / masters / layouts / slides[].shapes[] / aggregate

自带 themeColor 解析（含 lumMod/lumOff/tint/shade 近似），
因为主题色引用不落成具体色值是「看不出设计」的头号原因。
"""
from __future__ import annotations

import argparse
import colorsys
import json
from collections import Counter
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.util import Emu

A = "http://schemas.openxmlformats.org/drawingml/2006/main"
P = "http://schemas.openxmlformats.org/presentationml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
NS = {"a": A, "p": P}
EMU_IN = 914400.0
EMU_PT = 12700.0

# 只读图片文件头判尺寸，不解码整张图 —— 250MB 的 deck 里单张图可能 80MB，
# 全量 load 会把拆解拖垮，而我们只要宽高。
IMG_HEADER_BYTES = 131072


def _img_dims_from_header(data: bytes):
    """PNG / JPEG / GIF 的文件头 → (w, h)。失败返回 None。"""
    try:
        if data[:8] == b"\x89PNG\r\n\x1a\n":
            return int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big")
        if data[:6] in (b"GIF87a", b"GIF89a"):
            return int.from_bytes(data[6:8], "little"), int.from_bytes(data[8:10], "little")
        if data[:2] == b"\xff\xd8":
            i, n = 2, len(data)
            while i + 9 < n:
                if data[i] != 0xFF:
                    i += 1
                    continue
                marker = data[i + 1]
                if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
                    i += 2
                    continue
                seg = int.from_bytes(data[i + 2 : i + 4], "big")
                if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
                    h = int.from_bytes(data[i + 5 : i + 7], "big")
                    w = int.from_bytes(data[i + 7 : i + 9], "big")
                    return w, h
                i += 2 + seg
    except Exception:
        pass
    return None


def image_index(pptx_path) -> dict:
    """media 部件名 → {px, aspect, bytes, ext}。"""
    import zipfile

    out: dict = {}
    try:
        with zipfile.ZipFile(pptx_path) as z:
            for item in z.infolist():
                if "/media/" not in item.filename:
                    continue
                ext = item.filename.rsplit(".", 1)[-1].lower() if "." in item.filename else ""
                rec: dict = {"bytes": item.file_size, "ext": ext}
                if ext in ("png", "jpg", "jpeg", "gif", "bmp"):
                    try:
                        with z.open(item) as fh:
                            dims = _img_dims_from_header(fh.read(IMG_HEADER_BYTES))
                        if dims:
                            rec["px"] = [dims[0], dims[1]]
                            rec["aspect"] = round(dims[0] / dims[1], 4)
                            rec["long_edge"] = max(dims)
                    except Exception:
                        pass
                out[item.filename] = rec
    except Exception:
        pass
    return out


# ---------------------------------------------------------------- helpers
def qn(tag: str) -> str:
    return f"{{{A}}}{tag}"


def xp(el, path: str) -> list:
    """自适应 XPath。

    python-pptx 的 BaseOxmlElement.xpath() 自带 a/p/r nsmap 且不接受 namespaces 参数；
    而裸 lxml 元素必须显式传 namespaces。还有元素根本没有 xpath（如 str）的情况。
    这个封装把三种情形收敛成一个调用。
    """
    if el is None:
        return []
    try:
        return el.xpath(path)
    except TypeError:
        pass
    except Exception:
        pass
    try:
        return el.xpath(path, namespaces=NS)
    except Exception:
        return []


def emu_to_in(v) -> float | None:
    try:
        return round(int(v) / EMU_IN, 4)
    except (TypeError, ValueError):
        return None


def emu_to_pt(v) -> float | None:
    try:
        return round(int(v) / EMU_PT, 2)
    except (TypeError, ValueError):
        return None


def _clamp(x: float) -> float:
    return max(0.0, min(1.0, x))


def _hex_to_rgb(h: str):
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) != 6:
        return None
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))


def _rgb_to_hex(rgb) -> str:
    return "#%02X%02X%02X" % tuple(int(_clamp(c / 255.0) * 255) for c in rgb)


def apply_mods(base_hex: str | None, color_el) -> str | None:
    """把 lumMod / lumOff / tint / shade / alpha 近似应用到基色上。"""
    if not base_hex:
        return None
    rgb = _hex_to_rgb(base_hex)
    if rgb is None:
        return base_hex
    r, g, b = [c / 255.0 for c in rgb]
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    changed = False
    for child in color_el:
        tag = etree.QName(child).localname
        try:
            val = int(child.get("val", "0")) / 100000.0
        except ValueError:
            continue
        if tag == "lumMod":
            l *= val
            changed = True
        elif tag == "lumOff":
            l += val
            changed = True
        elif tag == "tint":
            l = l * (1 - val) + val
            changed = True
        elif tag == "shade":
            l = l * val
            changed = True
    if not changed:
        return "#" + base_hex.lstrip("#").upper()
    l = _clamp(l)
    r, g, b = colorsys.hls_to_rgb(h, l, s)
    return _rgb_to_hex((r * 255, g * 255, b * 255))


# bg1/tx1/bg2/tx2 是「演示文稿级」槽位名，不直接出现在 theme1.xml 的 clrScheme 里，
# 但它们在真实 deck 的渐变里极常见（本份 deck 光 bg1 就有 122 处）。不映射就全是 null。
SCHEME_ALIAS = {"bg1": "lt1", "tx1": "dk1", "bg2": "lt2", "tx2": "dk2"}

PRST_COLORS = {
    "white": "FFFFFF",
    "black": "000000",
    "red": "FF0000",
    "green": "008000",
    "blue": "0000FF",
    "yellow": "FFFF00",
    "cyan": "00FFFF",
    "magenta": "FF00FF",
    "gray": "808080",
    "grey": "808080",
    "dkGray": "A9A9A9",
    "ltGray": "D3D3D3",
    "orange": "FFA500",
    "purple": "800080",
    "brown": "A52A2A",
}


def parse_color_el(el, theme: dict) -> str | None:
    """把一个 a:*Clr 元素解析成 #RRGGBB（含主题引用）。

    ⚠ `theme` 有两种形状：`build_theme()` 返回的嵌套字典 `{color_scheme, font_scheme}`，
    和直接平铺的 `{accent1: \u2026}`。旧版只当平铺用，而所有调用方传的都是嵌套的那种 ——
    于是 `theme.get("accent5")` 永远返回 None，**整块 themeColor 解析静默失效**：
    主题色引用一律为 null（看上去像「作者没填色」，实际是工具没读到）。
    这里两种形状都接住。
    """
    if el is None:
        return None
    tag = etree.QName(el).localname
    if tag == "srgbClr":
        return apply_mods("#" + el.get("val", "000000"), el)
    if tag == "schemeClr":
        sub = theme.get("color_scheme")
        scheme = sub if isinstance(sub, dict) else theme
        name = el.get("val", "")
        return apply_mods(scheme.get(SCHEME_ALIAS.get(name, name)), el)
    if tag == "sysClr":
        return "#" + (el.get("lastClr") or "000000").upper()
    if tag == "prstClr":
        # 归一成 #RRGGBB：不归一的话色板上会同时出现 'white' 和 '#FFFFFF' 两条，
        # 跨 deck 比对/去重都拿不准。
        name = el.get("val") or ""
        return "#" + PRST_COLORS.get(name, name.upper().ljust(6, "0")[:6])
    if tag == "scrgbClr":
        # scRGB 百分比
        try:
            vals = [int(el.get(f"{c}")) / 100000.0 for c in ("r", "g", "b")]
            return _rgb_to_hex((v * 255 for v in vals))
        except (TypeError, ValueError):
            return None
    return None


def first_color(container, path: str, theme: dict) -> str | None:
    """path 形如 './/a:solidFill/*[1]'"""
    if container is None:
        return None
    for hit in xp(container, path):
        c = parse_color_el(hit, theme)
        if c:
            return c
    return None


def parse_gradient(grad, theme: dict) -> dict:
    """解析 `a:gradFill` → {"value": stops, "angle_deg": \u2026, "path": \u2026}。

    形状填充和**文字填充**用的是同一个 `a:gradFill` 元素，所以两边共用这一个解析器——
    拆开写就会漏掉渐变文字（实测：LONGi ONE 那份里 100pt 的 "01/02/03" 序号就是渐变字，
    旧版只读 solidFill，于是它们的颜色在事实层完全不可见）。
    """
    stops = []
    for gs in grad.findall(f".//{qn('gs')}"):
        c = None
        a = None
        for child in gs:
            c = parse_color_el(child, theme)
            if c:
                al = child.find(qn("alpha"))
                if al is not None:
                    try:
                        a = round(int(al.get("val", "100000")) / 100000.0, 3)
                    except ValueError:
                        pass
                break
        try:
            pos = int(gs.get("pos", "0")) / 1000.0
        except ValueError:
            pos = None
        stops.append({"pos_pct": pos, "color": c, "alpha": a})
    out: dict = {"value": stops}
    lin = grad.find(qn("lin"))
    if lin is not None and lin.get("ang"):
        try:
            out["angle_deg"] = round(int(lin.get("ang")) / 60000.0, 1)
        except ValueError:
            pass
    if grad.find(qn("path")) is not None:
        out["path"] = True
    return out


def parse_fill(sp_pr, theme: dict) -> dict:
    """解析 spPr 的填充：solid / gradient / none / picture / theme"""
    out: dict = {"type": "none", "value": None}
    if sp_pr is None:
        return out
    solid = sp_pr.find(qn("solidFill"))
    if solid is not None and len(solid):
        out["type"] = "solid"
        out["value"] = parse_color_el(solid[0], theme)
        alpha = solid[0].find(qn("alpha"))
        if alpha is not None:
            try:
                out["alpha"] = round(int(alpha.get("val", "100000")) / 100000.0, 3)
            except ValueError:
                pass
        return out
    grad = sp_pr.find(qn("gradFill"))
    if grad is not None:
        out["type"] = "gradient"
        out.update(parse_gradient(grad, theme))
        return out
    if sp_pr.find(qn("noFill")) is not None:
        out["type"] = "none"
        return out
    if sp_pr.find(qn("blipFill")) is not None:
        out["type"] = "picture"
        return out
    if sp_pr.find(qn("pattFill")) is not None:
        patt = sp_pr.find(qn("pattFill"))
        out["type"] = "pattern"
        out["value"] = patt.get("prst")
        return out
    out["type"] = "inherit"
    return out


def parse_line(sp_pr, theme: dict) -> dict | None:
    if sp_pr is None:
        return None
    ln = sp_pr.find(qn("ln"))
    if ln is None:
        return None
    if ln.find(qn("noFill")) is not None:
        return {"width_pt": 0.0, "color": None, "dash": None}
    color = None
    fill = ln.find(qn("solidFill"))
    if fill is not None and len(fill):
        color = parse_color_el(fill[0], theme)
    w = ln.get("w")
    dash_el = ln.find(qn("prstDash"))
    return {
        "width_pt": round(int(w) / EMU_PT, 2) if w else None,
        "color": color,
        "dash": dash_el.get("val") if dash_el is not None else None,
    }


def parse_effects(sp_pr) -> dict:
    """阴影 / 发光 / 透明度等效果的存在与要点"""
    out = {"shadow": False, "glow": False, "soft_edge": False, "alpha": None}
    if sp_pr is None:
        return out
    eff = sp_pr.find(qn("effectLst"))
    if eff is None:
        return out
    if eff.find(qn("outerShdw")) is not None:
        shdw = eff.find(qn("outerShdw"))
        out["shadow"] = True
        out["shadow_blur_pt"] = emu_to_pt(shdw.get("blurRad")) if shdw.get("blurRad") else None
        out["shadow_dist_pt"] = emu_to_pt(shdw.get("dist")) if shdw.get("dist") else None
    if eff.find(qn("glow")) is not None:
        out["glow"] = True
    if eff.find(qn("softEdge")) is not None:
        out["soft_edge"] = True
    return out


def parse_geometry(sp_pr) -> dict:
    """预设几何 + 圆角等调整值"""
    out = {"prst": None, "radius_pt": None}
    if sp_pr is None:
        return out
    geom = sp_pr.find(qn("prstGeom"))
    if geom is None:
        cust = sp_pr.find(qn("custGeom"))
        out["prst"] = "custom" if cust is not None else None
        return out
    out["prst"] = geom.get("prst")
    gd = geom.find(qn("avLst"))
    if gd is not None and out["prst"] in ("roundRect", "round1Rect", "round2SameRect"):
        for g in gd.findall(qn("gd")):
            try:
                out["radius_adj"] = int(g.get("fmla", "val 0").split()[-1]) / 100000.0
            except (ValueError, IndexError):
                pass
    return out


def run_text(r) -> str:
    """只取本 run 自己的 `a:t` 文本。

    ⚠ 绝对不要用 `r.itertext()`。python-pptx 给 `a:r` 注册了自定义元素类并挂了
    Python 层的 `.text` 属性（代理它的 `a:t` 子节点）；lxml 对这类元素做 itertext 时
    走的是 Python 属性访问 → **同一个 `a:t` 被数两遍**，整份 deck 的文本都变成双份。
    连锁后果：L3 的「字数」翻倍 → 密集正文页判定系统性偏移。
    （2026-09-20 定位：读到的文本里处处出现相邻整段重复，而 python-pptx 读同一段是单份。）
    """
    t = r.find(qn("t"))
    return (t.text or "") if t is not None else ""


def parse_run(r, theme: dict) -> dict:
    rPr = r.find(qn("rPr"))
    out = {"text": run_text(r)}
    if rPr is None:
        return out
    for key, attr in (
        ("size_pt", "sz"),
        ("bold", "b"),
        ("italic", "i"),
        ("underline", "u"),
        ("spacing_pt", "spc"),
        ("caps", "cap"),
    ):
        v = rPr.get(attr)
        if v is None:
            continue
        if key == "size_pt":
            out[key] = round(int(v) / 100.0, 2)
        elif key == "spacing_pt":
            out[key] = round(int(v) / 100.0, 2)
        elif key in ("bold", "italic"):
            out[key] = v in ("1", "true")
        else:
            out[key] = v
    out["color"] = first_color(rPr, ".//a:solidFill/*[1]", theme)
    if out["color"] is None:
        # 渐变文字：color 取第一个有色的停靠点（让色板统计能看见它，而不是整个丢失），
        # 并把完整配方单独存一份——配方才是设计意图，单一色值只是个近似。
        g = rPr.find(qn("gradFill"))
        if g is not None:
            grad = parse_gradient(g, theme)
            first = next((s["color"] for s in grad.get("value") or [] if s.get("color")), None)
            if first:
                out["color"] = first
            out["color_gradient"] = gradient_recipe(grad)
    latin = rPr.find(qn("latin"))
    ea = rPr.find(qn("ea"))
    if latin is not None and latin.get("typeface"):
        out["font_latin"] = latin.get("typeface")
    if ea is not None and ea.get("typeface"):
        out["font_ea"] = ea.get("typeface")
    return out


def parse_paragraphs(txBody, theme: dict) -> list[dict]:
    paras = []
    if txBody is None:
        return paras
    for p in txBody.findall(qn("p")):
        pPr = p.find(qn("pPr"))
        # 按子元素顺序走：run(a:r) / 域(a:fld，页码这类) / 软换行(a:br)。
        # 旧写法只 findall('r')，会漏掉域文本，也把 a:br 吞掉导致一行文本被粘成一片。
        runs: list = []
        pieces: list[str] = []
        for child in p:
            tag = etree.QName(child).localname
            if tag in ("r", "fld"):
                item = parse_run(child, theme)
                if tag == "fld":
                    item["field"] = True
                    item["field_type"] = child.get("type")
                runs.append(item)
                pieces.append(item.get("text", ""))
            elif tag == "br":
                pieces.append("\n")
        para: dict = {"runs": runs, "text": "".join(pieces)}
        if pPr is not None:
            if pPr.get("algn"):
                para["align"] = pPr.get("algn")
            if pPr.get("lvl"):
                para["level"] = int(pPr.get("lvl"))
            lnSpc = pPr.find(qn("lnSpc"))
            if lnSpc is not None and len(lnSpc):
                child = lnSpc[0]
                tag = etree.QName(child).localname
                try:
                    v = int(child.get("val", "0"))
                    para["line_spacing"] = (
                        round(v / 100000.0, 3) if tag == "spcPct" else round(v / 100.0, 2)
                    )
                except ValueError:
                    pass
            for tag, key in (("spcBef", "space_before_pt"), ("spcAft", "space_after_pt")):
                sp = pPr.find(qn(tag))
                if sp is not None and len(sp):
                    try:
                        para[key] = round(int(sp[0].get("val", "0")) / 100.0, 2)
                    except ValueError:
                        pass
            buf = pPr.find(qn("buChar"))
            if buf is not None:
                para["bullet"] = buf.get("char")
            elif pPr.find(qn("buNone")) is not None:
                para["bullet"] = None
            elif pPr.find(qn("buAutoNum")) is not None:
                para["bullet"] = "auto-number"
        paras.append(para)
    return paras


# ---------------------------------------------------------------- shapes
_NS_G = {
    'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
    'p': 'http://schemas.openxmlformats.org/presentationml/2006/main',
}


def _grp_tx(grp, parent=None):
    """组合子坐标系(chOff/chExt)→父坐标系(off/ext)的仿射变换（2026-09-27 修正）。"""
    try:
        xf = grp._element.find('p:grpSpPr/a:xfrm', _NS_G)
        if xf is None:
            return parent
        off, ext = xf.find('a:off', _NS_G), xf.find('a:ext', _NS_G)
        if off is None or ext is None:
            return parent
        ox, oy = int(off.get('x')), int(off.get('y'))
        cx, cy = int(ext.get('cx')), int(ext.get('cy'))
        chO, chE = xf.find('a:chOff', _NS_G), xf.find('a:chExt', _NS_G)
        if chO is not None and chE is not None:
            chx, chy = int(chO.get('x')), int(chO.get('y'))
            chcx, chcy = int(chE.get('cx')), int(chE.get('cy'))
        else:
            chx = chy = 0
            chcx, chcy = cx, cy
        sx = cx / chcx if chcx else 1.0
        sy = cy / chcy if chcy else 1.0
    except Exception:
        return parent

    def _tx(x, y):
        ax = ox + (x - chx) * sx
        ay = oy + (y - chy) * sy
        return parent(ax, ay) if parent else (ax, ay)
    return _tx


def walk_shapes(shapes, theme: dict, out: list, depth: int = 0,
                images: dict | None = None, tx=None) -> None:
    for sh in shapes:
        try:
            el = sh._element
        except AttributeError:
            continue
        tag = etree.QName(el).localname
        if tag == "grpSp":
            out.append({"kind": "group", "depth": depth, "name": sh.name})
            walk_shapes(sh.shapes, theme, out, depth + 1, images, _grp_tx(sh, tx))
            continue

        item: dict = {"kind": tag, "depth": depth}
        try:
            item["name"] = sh.name
        except Exception:
            pass

        # 几何（组合内元素需变换到绝对坐标；2026-09-27 修正）
        try:
            _x, _y = sh.left, sh.top
            if tx and _x is not None and _y is not None:
                _x, _y = tx(int(_x), int(_y))
            item["pos_in"] = {
                "x": emu_to_in(_x),
                "y": emu_to_in(_y),
                "w": emu_to_in(sh.width),
                "h": emu_to_in(sh.height),
            }
            item["pos_pt"] = {
                "x": emu_to_pt(_x),
                "y": emu_to_pt(_y),
                "w": emu_to_pt(sh.width),
                "h": emu_to_pt(sh.height),
            }
        except Exception:
            pass

        # 旋转：设计参数，不是装饰细节——同一个 prstGeom 转 90° 就是另一个东西
        # （等腰三角形不转是「向上」，转 90° 就是流程里的「向右箭头」）。
        # 不读它，「0.63×0.32cm 的等腰三角形」这句话是有歧义的。
        try:
            xfrm = xp(el, "./p:spPr/a:xfrm") or xp(el, "./p:grpSpPr/a:xfrm")
            if xfrm and xfrm[0].get("rot"):
                item["rot_deg"] = round(int(xfrm[0].get("rot")) / 60000.0, 1)
            if xfrm and (xfrm[0].get("flipH") == "1" or xfrm[0].get("flipV") == "1"):
                item["flip"] = {"h": xfrm[0].get("flipH") == "1", "v": xfrm[0].get("flipV") == "1"}
        except Exception:
            pass

        # 占位符
        ph_hits = xp(el, ".//p:nvPr/p:ph")
        ph = ph_hits[0] if ph_hits else None
        if ph is not None:
            item["placeholder"] = {
                "type": ph.get("type") or "body",
                "idx": ph.get("idx"),
            }

        sp_pr_hits = xp(el, "./p:spPr")
        spPr = sp_pr_hits[0] if sp_pr_hits else None
        if spPr is not None:
            item["fill"] = parse_fill(spPr, theme)
            ln = parse_line(spPr, theme)
            if ln:
                item["line"] = ln
            geom = parse_geometry(spPr)
            if geom.get("prst"):
                item["geom"] = geom
            eff = parse_effects(spPr)
            if any(v for k, v in eff.items() if k != "alpha"):
                item["effects"] = eff

        # 文本
        tx_hits = xp(el, "./p:txBody")
        txBody = tx_hits[0] if tx_hits else None
        if txBody is not None:
            paras = parse_paragraphs(txBody, theme)
            if paras:
                item["paragraphs"] = paras
                item["text"] = "\n".join(
                    p.get("text") or "".join(r.get("text", "") for r in p["runs"])
                    for p in paras
                ).strip()

        # 表格要点
        if tag == "graphicFrame":
            tbls = xp(el, ".//a:tbl")
            tbl = tbls[0] if tbls else None
            if tbl is not None:
                rows = xp(tbl, ".//a:tr")
                item["table"] = {
                    "rows": len(rows),
                    "cols": max((len(xp(r, "./a:tc")) for r in rows), default=0),
                }
            if xp(el, ".//a:chart"):
                item["chart"] = True

        # 图片
        if tag == "pic":
            item["is_picture"] = True
            _attach_image_meta(sh, item, images)

        out.append(item)


def _attach_image_meta(sh, item: dict, images: dict | None) -> None:
    """把内嵌位图的像素尺寸挂到形状上。

    为什么需要：**整页压平页**（把排好版的整页导出成一张图再贴回来）与普通**整页摄影页**
    在 OOXML 里长得一模一样——都是「一张铺满画布的图片、零文字、零其它形状」。
    唯一的机器可测差别是内嵌位图的内在宽高比：压平页是页面导出，比例天然等于画布比例
    （实测 1600×900 / 3840×2160 / 3998×2250，与 16:9 偏差 ≤0.06%）；
    真实照片几乎不可能正好落在 16:9.0000 上。据此可以保守地报警，而不是替模型下结论。
    """
    if not images:
        return
    try:
        blip = sh._element.find(f".//{qn('blip')}")
        rid = blip.get(f"{{{R}}}embed") if blip is not None else None
        rel = sh.part.rels[rid] if rid else None
        if rel is None:
            return
        ref = str(getattr(rel, "target_ref", None) or getattr(rel, "target_partname", ""))
        key = ref.lstrip("/")
        if not key.startswith("ppt/"):
            key = "ppt/" + key
        rec = images.get(key)
        if rec is None:
            base = key.rsplit("/", 1)[-1]
            rec = next((v for k, v in images.items() if k.endswith("/" + base)), None)
        if rec:
            item["image"] = {k: rec[k] for k in ("px", "aspect", "long_edge", "bytes", "ext") if k in rec}
    except Exception:
        pass


def build_theme(prs) -> dict:
    """从第一张 slide master 的主题里取 clrScheme + fontScheme。"""
    theme: dict = {"color_scheme": {}, "font_scheme": {}}
    try:
        master = prs.slide_masters[0]
        part = master.part
        theme_part = None
        for rel in part.rels.values():
            if "theme" in rel.reltype:
                theme_part = rel.target_part
                break
        if theme_part is None:
            return theme
        root = etree.fromstring(theme_part.blob)
        schemes = xp(root, ".//a:clrScheme")
        scheme = schemes[0] if schemes else None
        if scheme is not None:
            for child in scheme:
                name = etree.QName(child).localname
                color = None
                for c in child:
                    color = parse_color_el(c, {})
                    if color:
                        break
                if name and color:
                    theme["color_scheme"][name] = color
        font_hits = xp(root, ".//a:fontScheme")
        fonts = font_hits[0] if font_hits else None
        if fonts is not None:
            for kind in ("majorFont", "minorFont"):
                node = fonts.find(qn(kind))
                if node is None:
                    continue
                entry = {}
                for sub in ("latin", "ea", "cs"):
                    n = node.find(qn(sub))
                    if n is not None and n.get("typeface"):
                        entry[sub] = n.get("typeface")
                theme["font_scheme"][kind.replace("Font", "")] = entry
    except Exception as exc:  # 主题缺失不该让整次拆解失败
        theme["error"] = str(exc)
    return theme


def build_aggregate(slides: list[dict], theme: dict) -> dict:
    colors, sizes, fonts, widths, aligns, radii = (
        Counter(),
        Counter(),
        Counter(),
        Counter(),
        Counter(),
        Counter(),
    )
    grad_recipes = Counter()
    for s in slides:
        for sh in s["shapes"]:
            f = sh.get("fill") or {}
            if f.get("type") == "solid" and f.get("value"):
                colors[f["value"]] += 1
            elif f.get("type") == "gradient" and isinstance(f.get("value"), list):
                for st in f["value"]:
                    # 全透明的停靠点不计入色板：它不可见，计进去只会把白色/黑色抬高，
                    # 把「实际用色」扭曲成一个看不出设计倾向的集合。配方里仍然保留。
                    if st.get("color") and st.get("alpha") != 0:
                        colors[st["color"]] += 1
                # 「渐变配方」= 停靠点(色+位置+透明) + 方向。这是设计体系身份的最强指纹：
                # 色板是高频色集合，会被内容结构污染；配方逐字相同则几乎只可能同源。
                grad_recipes[gradient_recipe(f)] += 1
            ln = sh.get("line") or {}
            if ln.get("color"):
                colors[ln["color"]] += 1
                if ln.get("width_pt"):
                    widths[ln["width_pt"]] += 1
            g = sh.get("geom") or {}
            if g.get("radius_adj") is not None:
                radii[round(g["radius_adj"], 3)] += 1
            for p in sh.get("paragraphs", []) or []:
                if p.get("align"):
                    aligns[p["align"]] += 1
                for r in p.get("runs", []):
                    if r.get("size_pt"):
                        sizes[r["size_pt"]] += 1
                    if r.get("color"):
                        colors[r["color"]] += 1
                    if r.get("color_gradient"):
                        grad_recipes["text:" + r["color_gradient"]] += 1
                    for k in ("font_latin", "font_ea"):
                        if r.get(k):
                            fonts[r[k]] += 1
    return {
        "theme_color_scheme": theme.get("color_scheme", {}),
        "palette_by_usage": [
            {"color": c, "n": n} for c, n in colors.most_common(30)
        ],
        "font_size_ladder_pt": sorted(sizes.keys()),
        "font_size_counts": {str(k): v for k, v in sorted(sizes.items())},
        "fonts": [{"name": f, "n": n} for f, n in fonts.most_common(20)],
        "gradients": [{"recipe": k, "n": n} for k, n in grad_recipes.most_common(12)],
        "line_widths_pt": {str(k): v for k, v in sorted(widths.items())},
        "alignments": dict(aligns),
        "corner_radius_adj": {str(k): v for k, v in sorted(radii.items())},
        "color_count": len(colors),
    }


def gradient_recipe(fill: dict) -> str:
    """把一次 gradFill 压成一个可比较的字符串配方。

    形如 `#0D0D0D@0*1.0|#070707@48*1.0|-@100*1.0/ang90`。
    停靠点的**顺序、位置、透明度**和方向都进指纹——只比色集合会漏掉方向差异。
    """
    parts = []
    for st in fill.get("value") or []:
        parts.append(
            "%s@%s*%s" % (st.get("color") or "-", st.get("pos_pct"), st.get("alpha"))
        )
    tail = "path" if fill.get("path") else (
        f"ang{fill['angle_deg']}" if fill.get("angle_deg") is not None else "lin"
    )
    return "|".join(parts) + "/" + tail


def probe(pptx_path: str | Path) -> dict:
    pptx_path = Path(pptx_path).resolve()
    prs = Presentation(str(pptx_path))
    theme = build_theme(prs)
    images = image_index(pptx_path)

    meta = {
        "source": str(pptx_path),
        "file_name": pptx_path.name,
        "slide_count": len(prs.slides),
        "slide_size_emu": {"cx": prs.slide_width, "cy": prs.slide_height},
        "slide_size_in": {
            "w": emu_to_in(prs.slide_width),
            "h": emu_to_in(prs.slide_height),
        },
        "slide_size_pt": {
            "w": emu_to_pt(prs.slide_width),
            "h": emu_to_pt(prs.slide_height),
        },
        "aspect": round(prs.slide_width / prs.slide_height, 4),
    }

    masters = []
    for i, m in enumerate(prs.slide_masters):
        layouts = []
        for L in m.slide_layouts:
            phs = []
            for ph in L.placeholders:
                phs.append(
                    {
                        "idx": ph.placeholder_format.idx,
                        "type": str(ph.placeholder_format.type),
                        "name": ph.name,
                        "pos_in": {
                            "x": emu_to_in(ph.left),
                            "y": emu_to_in(ph.top),
                            "w": emu_to_in(ph.width),
                            "h": emu_to_in(ph.height),
                        },
                    }
                )
            _lref = getattr(getattr(L, "part", None), "partname", None)
            layouts.append({"index": str(_lref).rsplit("/", 1)[-1] if _lref is not None else None, "name": L.name, "placeholders": phs})
        masters.append({"index": i, "name": getattr(m, "name", None), "layouts": layouts})

    slides = []
    for i, s in enumerate(prs.slides, 1):
        shapes: list = []
        walk_shapes(s.shapes, theme, shapes, 0, images)
        layout_name = None
        layout_id = None
        master_id = None
        try:
            layout_name = s.slide_layout.name
        except Exception:
            pass
        # 版式身份必须用「部件名」而不是「名称」：拼接 deck 里多套模板常给版式起同名
        # （都叫 "02" / "空白"），按名称去重会把 7 个版式数成 4 个 —— 正好在最需要它报警的
        # 场合失效。母版身份同理：母版数才是「这份 deck 是不是拼接件」的判据。
        try:
            _p = getattr(s.slide_layout, "part", None)
            layout_id = str(_p.partname).rsplit("/", 1)[-1] if _p is not None else None
        except Exception:
            pass
        try:
            _mp = getattr(getattr(s.slide_layout, "slide_master", None), "part", None)
            master_id = str(_mp.partname).rsplit("/", 1)[-1] if _mp is not None else None
        except Exception:
            pass
        bg = None
        try:
            bg_hits = xp(s._element, ".//p:bg")
            bg_el = bg_hits[0] if bg_hits else None
            if bg_el is not None:
                bg = first_color(bg_el, ".//a:solidFill/*[1]", theme)
                if bg is None and xp(bg_el, ".//a:gradFill"):
                    bg = "gradient"
        except Exception:
            pass
        slides.append(
            {
                "index": i,
                "layout": layout_name,
                "layout_id": layout_id,
                "master_id": master_id,
                "background": bg,
                "shape_count": len(shapes),
                "shapes": shapes,
            }
        )

    return {
        "layer": "material/ooxml",
        "meta": meta,
        "theme": theme,
        "masters": masters,
        "slides": slides,
        "aggregate": build_aggregate(slides, theme),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Layer-1 OOXML material probe")
    ap.add_argument("pptx")
    ap.add_argument("--out", help="write JSON here (default: stdout)")
    ap.add_argument("--compact", action="store_true", help="drop per-shape detail")
    ns = ap.parse_args()
    data = probe(ns.pptx)
    if ns.compact:
        for s in data["slides"]:
            s.pop("shapes", None)
    text = json.dumps(data, ensure_ascii=False, indent=2)
    if ns.out:
        Path(ns.out).write_text(text, encoding="utf-8")
        print(f"wrote {ns.out}  ({len(text)} chars, {data['meta']['slide_count']} slides)")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
