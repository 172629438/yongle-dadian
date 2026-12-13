#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""render.py — 把 pptx 渲染成每页 PNG。

链路: soffice --headless --convert-to pdf  ->  PyMuPDF 逐页 rasterize

设计要点:
  * soffice 用独立的 -env:UserInstallation 目录，避免与用户正在开的 LibreOffice 抢锁。
  * 找不到 soffice 时 fail-loud，返回 ok=False，由上层降级（无视觉层）。
  * 默认 150 dpi：足够测边距/对齐，又不至于太慢。
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

SOFFICE_CANDIDATES = [
    r"C:\Program Files\LibreOffice\program\soffice.exe",
    r"C:\Program Files (x86)\LibreOffice\program\soffice.exe",
    r"C:\Program Files (x86)\LibreOffice 7\program\soffice.exe",
    "/usr/bin/soffice",
    "/Applications/LibreOffice.app/Contents/MacOS/soffice",
]


def find_soffice() -> str | None:
    env = os.environ.get("SOFFICE_PATH")
    if env and Path(env).exists():
        return env
    for cand in SOFFICE_CANDIDATES:
        if os.path.isabs(cand):
            if Path(cand).exists():
                return cand
        else:
            found = shutil.which(cand)
            if found:
                return found
    return None


def _profile_dir(rotate: bool = False) -> Path:
    """固定的 soffice 用户配置目录。

    用持久目录而不是临时目录：临时目录 + file URI 在 Windows 上会让
    soffice 报 "Could not find platform independent libraries" 并写入失败。

    ⚠ 但持久目录**自己也会坏**（2026-09-20 实测）：一旦坏掉，之后每次转换都
    稳定返回 rc=1，stderr 就是同一句 platform independent libraries ——
    症状与「临时目录」一模一样，极易误判成环境问题而反复重试同一配置。
    实测换一个全新配置目录立刻恢复（同一份 deck、同一台机器）。
    rotate=True 就是为这种自愈准备的。
    """
    base = os.environ.get("LOCALAPPDATA") or tempfile.gettempdir()
    name = f"soffice_profile_{int(time.time())}" if rotate else "soffice_profile"
    p = Path(base) / "deckApprentice" / name
    p.mkdir(parents=True, exist_ok=True)
    if rotate:
        _prune_profiles(p.parent, keep=p)
    return p


def _prune_profiles(root: Path, keep: Path) -> None:
    """清掉旧的轮换配置目录（只动 soffice_profile_* 的，最多留 3 个）。"""
    try:
        olds = sorted(
            (d for d in root.glob("soffice_profile_*") if d.is_dir() and d != keep),
            key=lambda d: d.stat().st_mtime,
            reverse=True,
        )
        for d in olds[3:]:
            shutil.rmtree(d, ignore_errors=True)
    except Exception:
        pass


def _try_convert(soffice: str, src: Path, workdir: Path, timeout: int, profile: Path | None = None):
    cmd = [
        soffice,
        f"-env:UserInstallation={(profile or _profile_dir()).as_uri()}",
        "--headless",
        "--norestore",
        "--invisible",
        "--nolockcheck",
        "--convert-to",
        "pdf",
        "--outdir",
        str(workdir),
        str(src),
    ]
    try:
        proc = subprocess.run(
            cmd, capture_output=True, timeout=timeout, text=True, errors="replace"
        )
    except subprocess.TimeoutExpired:
        return None
    pdfs = sorted(workdir.glob("*.pdf"))
    if pdfs:
        return pdfs[0]
    if proc.returncode != 0:
        sys.stderr.write(f"[render] soffice rc={proc.returncode}\n{proc.stderr[:1500]}\n")
    return None


def pptx_to_pdf(pptx_path: Path, workdir: Path, timeout: int = 300) -> Path | None:
    soffice = find_soffice()
    if not soffice:
        return None
    workdir.mkdir(parents=True, exist_ok=True)

    pdf = _try_convert(soffice, pptx_path, workdir, timeout)
    if pdf:
        return pdf

    # 兜底：源文件可能被其他进程（如 python-pptx）持有句柄，
    # 或中文/长路径让 soffice 的 URI 解析出岔。复制成 ASCII 短名再试一次。
    safe = workdir / "src_deck_input.pptx"
    try:
        shutil.copy2(pptx_path, safe)
    except OSError:
        return None
    for stale in workdir.glob("*.pdf"):
        try:
            stale.unlink()
        except OSError:
            pass
    pdf = _try_convert(soffice, safe, workdir, timeout)
    if pdf:
        sys.stderr.write("[render] recovered via ASCII-copy fallback\n")
        return pdf

    # 兜底二：持久配置目录损坏。此时 soffice 稳定 rc=1 且 stderr 是
    # "Could not find platform independent libraries <prefix>" —— 换个全新配置目录即可。
    for stale in workdir.glob("*.pdf"):
        try:
            stale.unlink()
        except OSError:
            pass
    pdf = _try_convert(soffice, safe, workdir, timeout, profile=_profile_dir(rotate=True))
    if pdf:
        sys.stderr.write("[render] recovered via fresh soffice profile\n")
    return pdf


def pdf_to_pngs(pdf_path: Path, out_dir: Path, dpi: int = 150) -> list[Path]:
    import fitz  # PyMuPDF

    out_dir.mkdir(parents=True, exist_ok=True)
    pages: list[Path] = []
    doc = fitz.open(pdf_path)
    try:
        for i, page in enumerate(doc, 1):
            pix = page.get_pixmap(dpi=dpi)
            p = out_dir / f"slide{i:02d}.png"
            pix.save(str(p))
            pages.append(p)
    finally:
        doc.close()
    return pages


def render(pptx_path: str | Path, out_dir: str | Path, dpi: int = 150, attempts: int = 3) -> dict:
    """渲染成 PNG。

    **引擎优先级（2026-09-26 归一）**：WPS COM（本机唯一可靠）→ soffice（跨平台回退）。
    soffice 对大文件会**间歇性**写失败（Windows 实时扫描锁文件是常见诱因，
    同一份文件这次失败下次就成功）。所以失败不是终点，退避重试才是。
    """
    pptx_path = Path(pptx_path).resolve()
    out_dir = Path(out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    if not pptx_path.exists():
        return {"ok": False, "reason": f"not found: {pptx_path}", "pages": []}

    # ① WPS COM 优先（单一真源 tools/pptx_render.py；本机无 soffice 时的唯一通道）
    try:
        _tools = Path(__file__).resolve().parents[3] / "tools"
        if str(_tools) not in sys.path:
            sys.path.insert(0, str(_tools))
        from pptx_render import render_pages as _wps_pages, available as _wps_ok
        if _wps_ok():
            px = max(800, int(dpi * 13.33))
            pages = _wps_pages(pptx_path, out_dir, width=px, height=int(px * 0.5625), prefix="slide")
            return {"ok": True, "engine": "wps-com", "dpi": dpi,
                    "pages": pages, "count": len(pages)}
    except Exception as _e:  # noqa: BLE001
        sys.stderr.write(f"[render] WPS 通道不可用，回退 soffice: {_e}\n")

    if not find_soffice():
        return {
            "ok": False,
            "reason": "soffice not found; visual layer degraded (install LibreOffice or set SOFFICE_PATH)",
            "pages": [],
        }

    last = ""
    for i in range(max(1, attempts)):
        with tempfile.TemporaryDirectory(prefix="deckapp_render_") as td:
            work = Path(td)
            pdf = pptx_to_pdf(pptx_path, work)
            if pdf is not None:
                pages = pdf_to_pngs(pdf, out_dir, dpi=dpi)
                return {
                    "ok": True,
                    "dpi": dpi,
                    "pages": [str(p) for p in pages],
                    "count": len(pages),
                    "attempts": i + 1,
                }
            last = "soffice failed to produce pdf"
        if i < attempts - 1:
            time.sleep(1.5 * (i + 1))

    return {"ok": False, "reason": last or "soffice failed", "pages": [], "attempts": attempts}


def main() -> int:
    ap = argparse.ArgumentParser(description="Render pptx pages to PNG")
    ap.add_argument("pptx")
    ap.add_argument("--out", required=True, help="output dir for slideNN.png")
    ap.add_argument("--dpi", type=int, default=150)
    ns = ap.parse_args()
    res = render(ns.pptx, ns.out, dpi=ns.dpi)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
