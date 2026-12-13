# -*- coding: utf-8 -*-
"""preview.py — 把原生 pptx 渲染成 PNG 供目视验收（soffice -> pdf -> png）。
用法: python preview.py 目标.pptx [outdir]
缺少 soffice / 渲染库时给出提示，不阻塞主流程。
"""
import sys, os, subprocess, glob, shutil

SOFFICE_PATHS = [
    r"C:\Program Files\LibreOffice\program\soffice.exe",
    r"C:\Program Files (x86)\LibreOffice\program\soffice.exe",
    "/usr/bin/soffice", "/usr/local/bin/soffice",
]

def find_soffice():
    for p in SOFFICE_PATHS:
        if os.path.exists(p): return p
    w = shutil.which("soffice") or shutil.which("libreoffice")
    return w

def to_pdf(pptx, tmp):
    so = find_soffice()
    if not so: return None, "未安装 LibreOffice(soffice)，无法渲染"
    subprocess.run([so, "--headless", "--convert-to", "pdf", "--outdir", tmp, pptx],
                   check=True, capture_output=True, timeout=180)
    pdf = glob.glob(os.path.join(tmp, "*.pdf"))
    return (pdf[0] if pdf else None), None

def to_png(pdf, outdir):
    try:
        import fitz  # PyMuPDF
        doc = fitz.open(pdf); paths=[]
        for i,page in enumerate(doc):
            pix = page.get_pixmap(dpi=120)
            p = os.path.join(outdir, f"pg{i+1}.png"); pix.save(p); paths.append(p)
        return paths, None
    except ImportError:
        pass
    # 备用 pdftoppm
    w = shutil.which("pdftoppm")
    if w:
        subprocess.run([w,"-png","-r","120", pdf, os.path.join(outdir,"pg")],
                       check=True, capture_output=True)
        return sorted(glob.glob(os.path.join(outdir,"pg*.png"))), None
    return None, "无 PyMuPDF/pdftoppm，仅能转 PDF"

def render_with_wps(pptx, outdir, width=1600, height=900):
    """WPS COM 渲染（本机无 LibreOffice 时的唯一可靠通道，2026-09-26 增）。
    返回生成的 PNG 列表；WPS/win32com 不可用时返回 None。
    铁律：Visible=True 后再 Open；源文件先复制到纯英文路径；逐页 Slide.Export。
    """
    if os.name != "nt":
        return None
    try:
        import win32com.client
    except Exception:  # noqa: BLE001
        return None
    tmp = os.path.join(outdir, "_src_render.pptx")
    try:
        shutil.copy2(pptx, tmp)
        app = win32com.client.Dispatch("KWPP.Application")
        try:
            try:
                app.Visible = True
            except Exception:  # noqa: BLE001
                pass
            pres = app.Presentations.Open(tmp, True, False, False)
            n = int(pres.Slides.Count)
            paths = []
            for i in range(1, n + 1):
                p = os.path.join(outdir, f"pg{i}.png")
                pres.Slides.Item(i).Export(p, "PNG", width, height)
                paths.append(p)
            pres.Close()
            return paths
        finally:
            try:
                app.Quit()
            except Exception:  # noqa: BLE001
                pass
    except Exception:  # noqa: BLE001
        return None
    finally:
        try:
            os.remove(tmp)
        except OSError:
            pass


def main(pptx, outdir="."):
    os.makedirs(outdir, exist_ok=True)
    # 1) 优先 WPS COM（Windows 本机唯一可靠；soffice 未装时也不阻塞）
    wps_paths = render_with_wps(pptx, outdir)
    if wps_paths:
        print("[preview] WPS 渲染", len(wps_paths), "张 ->", outdir)
        for p in wps_paths:
            print("   ", p)
        return 0
    # 2) 回退 soffice
    with __import__("tempfile").TemporaryDirectory() as tmp:
        pdf, err = to_pdf(pptx, tmp)
        if err: print("[preview] 跳过：", err); return 1
        if not pdf: print("[preview] 转换失败"); return 1
        paths, if_err = to_png(pdf, outdir)
        if if_err: print("[preview] PDF 已生成，PNG 失败：", if_err); return 1
        print("[preview] 已生成", len(paths), "张预览 ->", outdir)
        for p in paths: print("   ", p)
        return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2] if len(sys.argv)>2 else "."))
