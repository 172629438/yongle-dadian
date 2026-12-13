#!/usr/bin/env python3
r"""pptx_font_check.py —— PPTX 字体依赖检查器

来源：本机（金轮）自研 · 2026-12-14 收入本库 reader-kit。无第三方依赖，可单独拷走。

背景（2026-09-27 实测）：原稿主题字体为 Nunito Sans，目标机未安装时
PowerPoint 会静默回落到 Marlett，西文小写字母被渲染成几何符号，整句不可读。
**它不报错、不警告，你打开文件看到的就是一堆符号。**

交付 / 外发前跑本检查，确认字体已嵌入或目标机已装。

用法：
    python pptx_font_check.py <in.pptx>
退出码：0 = 无风险；1 = 存在未嵌入的缺失字体。

## 判据的两层

  第一层（跨平台）：文件里用了哪些字体、哪些已嵌入 → 只看 zip 内部，任何系统都能跑
  第二层（仅 Windows）：本机装了哪些字体 → 靠 GDI 枚举 + 注册表
  非 Windows 上第二层自动跳过，判定降级为「有未嵌入字体就提示风险」

## 怎么验证它自己是对的

  A 该过：字体全部嵌入的 pptx → exit 0
  B 该报：主题用了一个本机没装、又没嵌入的字体 → exit 1
     造法：随便拿个 pptx，把 ppt/theme/theme1.xml 里的 latin typeface
     改成 "NoSuchFontXYZ"，重新打包 → 期望 exit 1

## 已知边界

- 「本机装了」和「目标机装了」是两件事。本工具查的是**你这台机器**。
  发给别人时，本机齐备也可能在对方机器上回落——所以真正的解法是**嵌入字体**。
- 只查 typeface 声明，不查字形覆盖（字体装了但缺某个字符，它查不出来）。
- macOS / Linux 上不枚举系统字体，缺失判定靠「未嵌入」这一条。
"""
import re
import sys
import zipfile
from collections import Counter

WINDOWS = sys.platform.startswith("win")


def installed_font_names():
    """枚举本机已装字体族名（GDI 枚举 + 注册表补充，含中英文名）。非 Windows 返回空集。"""
    names = set()
    if not WINDOWS:
        return names
    # 1) GDI 枚举（最准，含中英文 family/face 名）
    try:
        import ctypes
        from ctypes import wintypes
        gdi32, user32 = ctypes.windll.gdi32, ctypes.windll.user32

        class LOGFONTW(ctypes.Structure):
            _fields_ = [
                ("lfHeight", wintypes.LONG), ("lfWidth", wintypes.LONG),
                ("lfEscapement", wintypes.LONG), ("lfOrientation", wintypes.LONG),
                ("lfWeight", wintypes.LONG), ("lfItalic", ctypes.c_byte),
                ("lfUnderline", ctypes.c_byte), ("lfStrikeOut", ctypes.c_byte),
                ("lfCharSet", ctypes.c_byte), ("lfOutPrecision", ctypes.c_byte),
                ("lfClipPrecision", ctypes.c_byte), ("lfQuality", ctypes.c_byte),
                ("lfPitchAndFamily", ctypes.c_byte), ("lfFaceName", ctypes.c_wchar * 32),
            ]

        class ENUMLOGFONTEXW(ctypes.Structure):
            _fields_ = [
                ("elfLogFont", LOGFONTW),
                ("elfFullName", ctypes.c_wchar * 64),
                ("elfStyle", ctypes.c_wchar * 32),
                ("elfScript", ctypes.c_wchar * 32),
            ]

        hdc = user32.GetDC(None)
        lf = LOGFONTW()
        lf.lfCharSet = 1  # DEFAULT_CHARSET
        PROC = ctypes.WINFUNCTYPE(ctypes.c_int, ctypes.POINTER(ENUMLOGFONTEXW),
                                  ctypes.POINTER(ctypes.c_void_p), wintypes.DWORD, wintypes.LPARAM)

        def _cb(lpelfe, lpntme, fonttype, lparam):
            names.add(lpelfe.contents.elfLogFont.lfFaceName.lower())
            names.add(lpelfe.contents.elfFullName.lower())
            return 1

        gdi32.EnumFontFamiliesExW.argtypes = [wintypes.HDC, ctypes.POINTER(LOGFONTW),
                                              PROC, wintypes.LPARAM, wintypes.DWORD]
        gdi32.EnumFontFamiliesExW(hdc, ctypes.byref(lf), PROC(_cb), 0, 0)
        user32.ReleaseDC(None, hdc)
    except Exception:
        pass
    # 2) 注册表（按 & 拆别名，补充）
    try:
        import winreg
        for root in (winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER):
            try:
                k = winreg.OpenKey(root, r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Fonts")
                i = 0
                while True:
                    try:
                        n, v, _ = winreg.EnumValue(k, i)
                        for part in re.split(r"&|,", re.split(r"\(", n)[0]):
                            p = part.strip().lower()
                            if p:
                                names.add(p)
                        i += 1
                    except OSError:
                        break
            except Exception:
                pass
    except Exception:
        pass
    return names


def main() -> int:
    if len(sys.argv) < 2:
        print("用法: python pptx_font_check.py <in.pptx>")
        return 2
    p = sys.argv[1]
    z = zipfile.ZipFile(p)

    used = Counter()
    theme_fonts = {}
    for name in z.namelist():
        if not name.endswith(".xml"):
            continue
        s = z.read(name).decode("utf-8", "replace")
        if re.match(r"ppt/theme/theme\d+\.xml$", name):
            # 只取主题的 latin typeface；跳过 <a:font script=...> 的多语言 fallback 声明
            for tag, label in (("majorFont", "主题-标题"), ("minorFont", "主题-正文")):
                m = re.search(rf'<a:{tag}>.*?<a:latin typeface="([^"]*)"', s, re.S)
                if m:
                    theme_fonts[label] = m.group(1)
            continue
        for t in re.findall(r'typeface="([^"]+)"', s):
            if t and not t.startswith("+"):
                used[t] += 1

    embedded = [n for n in z.namelist() if n.startswith("ppt/fonts/")]

    print(f"文件: {p}")
    print("\n== 主题字体（决定全局默认）==")
    for k, v in theme_fonts.items():
        print(f"  {k}: {v or '(未指定)'}")
    print("\n== 显式 typeface 用量 TOP ==")
    for t, c in used.most_common(15):
        print(f"  {c:>5}  {t}")

    installed = installed_font_names()
    check = set(v for v in theme_fonts.values() if v) | {t for t in used if t}
    missing = sorted(t for t in check
                     if t.split("+")[0].strip()
                     and t.strip().lower() not in installed
                     and t.strip().split(" ")[0].lower() not in installed)

    print("\n== 嵌入字体 ==")
    print(f"  {len(embedded)} 个" + (f": {embedded[:5]}" if embedded else "（未嵌入）"))

    print("\n== 判定 ==")
    if not WINDOWS:
        print("  （非 Windows：跳过本机字体枚举，只按嵌入状态判定）")
    if missing:
        print("  ⚠ 以下字体本机未装，（若非 Windows，则为本机无字体信息的所有声明字体）：")
        for m in missing:
            print(f"     - {m}")
        if not embedded:
            print("  → 风险：换机 / 外发打开时可能回落成符号字体，文字变乱码。")
            return 1
        print("  → 已嵌入字体，风险较低。")
        return 0
    print("  本机字体齐备。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
