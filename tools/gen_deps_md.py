# -*- coding: utf-8 -*-
"""生成每个技能的 DEPENDENCIES.md —— 依赖与环境的部署指南。

来源：本文件为原创 · 2026-12-14。

输入：10-skills/技能库/_deps.json（由 tools/deps_scan.py 生成）
输出：每个技能目录下的 DEPENDENCIES.md

原则：
  1. 有依赖的给「装什么 / 怎么装（三平台）/ 不装会怎样」
  2. 零依赖的也写一份，一句话说清「不用装」——读者不用猜有没有这个文件
  3. 安装命令必须可复制；不确定的直说「无标准包管理器，需手动下载」

用法：
  python tools/gen_deps_md.py            # 全部生成
  python tools/gen_deps_md.py --skill cad
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(os.path.dirname(HERE), "10-skills", "技能库")
DEPS = os.path.join(ROOT, "_deps.json")

# 工具 → 三平台安装命令。key 是去掉了 "(分类)" 的工具名。
TOOL = {
    "ffmpeg": ("视频转码/抽帧", "winget install Gyan.FFmpeg", "brew install ffmpeg", "sudo apt install ffmpeg"),
    "ffprobe": ("随 ffmpeg 一起安装", "随 ffmpeg", "随 ffmpeg", "随 ffmpeg"),
    "pandoc": ("文档格式互转", "winget install JohnMacFarlane.Pandoc", "brew install pandoc", "sudo apt install pandoc"),
    "tesseract": ("OCR 文字识别", "winget install UB-Mannheim.TesseractOCR", "brew install tesseract", "sudo apt install tesseract-ocr"),
    "soffice": ("Office 转 PDF/渲染", "winget install TheDocumentFoundation.LibreOffice", "brew install --cask libreoffice", "sudo apt install libreoffice"),
    "libreoffice": ("同 soffice", "winget install TheDocumentFoundation.LibreOffice", "brew install --cask libreoffice", "sudo apt install libreoffice"),
    "magick": ("图像处理", "winget install ImageMagick.ImageMagick", "brew install imagemagick", "sudo apt install imagemagick"),
    "convert": ("同 magick（ImageMagick 6 的旧名）", "winget install ImageMagick.ImageMagick", "brew install imagemagick", "sudo apt install imagemagick"),
    "pdftotext": ("PDF 取文本（poppler）", "scoop install poppler", "brew install poppler", "sudo apt install poppler-utils"),
    "pdftoppm": ("PDF 转图（poppler）", "scoop install poppler", "brew install poppler", "sudo apt install poppler-utils"),
    "wkhtmltopdf": ("HTML 转 PDF", "winget install wkhtmltopdf", "brew install --cask wkhtmltopdf", "sudo apt install wkhtmltopdf"),
    "xelatex": ("LaTeX 排版", "winget install MiKTeX.MiKTeX", "brew install --cask mactex", "sudo apt install texlive-xetex"),
    "inkscape": ("矢量图处理", "winget install Inkscape.Inkscape", "brew install --cask inkscape", "sudo apt install inkscape"),
    "ghostscript": ("PDF/PS 处理", "winget install ArtifexSoftware.GhostScript", "brew install ghostscript", "sudo apt install ghostscript"),
    "docker": ("容器", "winget install Docker.DockerDesktop", "brew install --cask docker", "sudo apt install docker.io"),
    "kubectl": ("K8s 客户端", "winget install Kubernetes.kubectl", "brew install kubectl", "sudo snap install kubectl --classic"),
    "podman": ("容器（无守护进程）", "winget install RedHat.Podman", "brew install podman", "sudo apt install podman"),
    "gh": ("GitHub CLI", "winget install GitHub.cli", "brew install gh", "sudo apt install gh"),
    "playwright": ("浏览器自动化", "pip install playwright && playwright install chromium", "pip install playwright && playwright install chromium", "pip install playwright && playwright install chromium"),
    "chromium": ("通常由 playwright 装，不必单独装", "由 playwright 装", "由 playwright 装", "由 playwright 装"),
    "puppeteer": ("Node 浏览器自动化", "npm i puppeteer（自带 Chromium）", "同左", "同左"),
    "selenium": ("浏览器自动化", "pip install selenium", "pip install selenium", "pip install selenium"),
    "frida": ("运行时 hook", "pip install frida-tools", "pip install frida-tools", "pip install frida-tools"),
    "jadx": ("APK 反编译", "从 GitHub 下 zip 解压", "brew install jadx", "从 GitHub 下 zip 解压"),
    "apktool": ("APK 解包重打包", "从官网下 jar", "brew install apktool", "sudo apt install apktool"),
    "ida": ("商业软件，需自备授权", "自备", "自备", "自备"),
    "ghidra": ("反编译套件", "从官网下 zip（需 JDK 17+）", "brew install --cask ghidra", "从官网下 zip"),
    "radare2": ("逆向框架", "从 GitHub 下 release", "brew install radare2", "git clone 后 ./install.sh"),
    "rizin": ("radare2 分支", "从 GitHub 下 release", "brew install rizin", "从源码编译"),
    "dnspy": ("仅 Windows", "从 GitHub 下 zip", "不可用", "不可用"),
    "adb": ("Android 调试桥", "装 Android Platform Tools", "brew install --cask android-platform-tools", "sudo apt install adb"),
    "hdc": ("鸿蒙设备连接", "随 DevEco Studio 安装", "不可用", "不可用"),
    "deveco": ("鸿蒙 IDE", "从官网下安装包", "不可用", "不可用"),
    "nmap": ("端口扫描", "winget install Insecure.Nmap", "brew install nmap", "sudo apt install nmap"),
    "masscan": ("高速端口扫描", "从 GitHub 下 release", "brew install masscan", "sudo apt install masscan"),
    "sqlmap": ("SQL 注入检测", "pip install sqlmap", "pip install sqlmap", "pip install sqlmap"),
    "burp": ("商业代理，需自备", "自备（有社区版）", "自备", "自备"),
    "mitmproxy": ("中间人代理", "pip install mitmproxy", "pip install mitmproxy", "pip install mitmproxy"),
    "proxychains": ("代理链", "不可用（用 WSL）", "brew install proxychains-ng", "sudo apt install proxychains4"),
    "responder": ("LLMNR/NBT-NS 投毒", "不可用（用 WSL）", "不支持", "git clone 后运行"),
    "hashcat": ("GPU 破解", "winget install Hashcat.Hashcat", "brew install hashcat", "sudo apt install hashcat"),
    "john": ("John the Ripper", "从官网下 Windows 版", "brew install john", "sudo apt install john"),
    "hydra": ("在线爆破", "不可用（用 WSL）", "brew install hydra", "sudo apt install hydra"),
    "netexec": ("AD 横向（CrackMapExec 后继）", "pip install netexec", "pip install netexec", "pip install netexec"),
    "crackmapexec": ("已停更，用 netexec", "pip install netexec", "pip install netexec", "pip install netexec"),
    "certipy": ("AD CS 攻击", "pip install certipy-ad", "pip install certipy-ad", "pip install certipy-ad"),
    "rubeus": ("Windows 票据攻击", ".NET 编译后运行", "不可用", "不可用"),
    "mimikatz": ("凭据提取", "从 GitHub 下 release", "不可用", "不可用"),
    "impacket": ("网络协议工具集", "pip install impacket", "pip install impacket", "pip install impacket"),
    "bloodhound": ("AD 攻击路径", "从 GitHub 下 release", "brew install --cask bloodhound", "从 GitHub 下 release"),
    "volatility": ("内存取证", "pip install volatility3", "pip install volatility3", "pip install volatility3"),
    "vol3": ("同 volatility", "pip install volatility3", "pip install volatility3", "pip install volatility3"),
    "wireshark": ("抓包分析（tshark 命令行随附）", "winget install WiresharkFoundation.Wireshark", "brew install --cask wireshark", "sudo apt install wireshark"),
    "tshark": ("命令行抓包", "随 Wireshark", "brew install wireshark", "sudo apt install tshark"),
    "tcpdump": ("抓包", "需 Npcap（随 Wireshark）", "系统自带", "sudo apt install tcpdump"),
    "yt-dlp": ("视频下载", "winget install yt-dlp.yt-dlp", "brew install yt-dlp", "pip install yt-dlp"),
    "youtube-dl": ("已停更，用 yt-dlp", "用 yt-dlp", "用 yt-dlp", "用 yt-dlp"),
    "whisper": ("语音转写", "pip install openai-whisper", "pip install openai-whisper", "pip install openai-whisper"),
    "rclone": ("云盘同步", "winget install Rclone.Rclone", "brew install rclone", "sudo apt install rclone"),
    "blender": ("3D 渲染", "winget install BlenderFoundation.Blender", "brew install --cask blender", "sudo snap install blender --classic"),
    "openscad": ("参数化 3D", "winget install OpenSCAD.OpenSCAD", "brew install --cask openscad", "sudo apt install openscad"),
    "kicad": ("PCB 设计", "winget install KiCad.KiCad", "brew install --cask kicad", "sudo apt install kicad"),
    "freecad": ("参数化 CAD", "winget install FreeCAD.FreeCAD", "brew install --cask freecad", "sudo apt install freecad"),
    "orca": ("OrcaSlicer 切片", "winget install SoftFever.OrcaSlicer", "brew install --cask orcaslicer", "从 GitHub 下 AppImage"),
    "prusa": ("PrusaSlicer", "winget install Prusa3D.PrusaSlicer", "brew install --cask prusaslicer", "从 GitHub 下 AppImage"),
    "uv": ("Python 包管理器（极快）", "winget install astral-sh.uv", "brew install uv", "curl -LsSf https://astral.sh/uv/install.sh | sh"),
    "node": ("Node.js 运行时", "winget install OpenJS.NodeJS.LTS", "brew install node", "用 nvm 或 sudo apt install nodejs"),
    "7z": ("压缩", "winget install 7zip.7zip", "brew install sevenzip", "sudo apt install p7zip-full"),
}

HARDWARE_NOTE = {
    r"CUDA": "需要 NVIDIA 显卡 + CUDA 运行时（用 nvidia-smi 确认驱动在位）",
    r"nvidia-smi": "需要 NVIDIA 显卡驱动",
    r"VRAM": "需要足够显存；具体下限看 SKILL.md 里写的数值，没写就按 8 GB 估",
    r"显存.{0,4}\d+\s*GB": "需要对应容量的显存",
}

CRED_NOTE = {
    "TAVILY_API_KEY": ("Tavily 搜索", "https://tavily.com 注册取 key"),
    "TAVILY": ("Tavily 搜索", "https://tavily.com 注册取 key"),
    "OPENAI_API_KEY": ("OpenAI", "https://platform.openai.com"),
    "ANTHROPIC_API_KEY": ("Anthropic", "https://console.anthropic.com"),
    "DEEPSEEK_API_KEY": ("DeepSeek", "https://platform.deepseek.com"),
    "DASHSCOPE_API_KEY": ("阿里云百炼", "https://bailian.console.aliyun.com"),
    "GEMINI_API_KEY": ("Google Gemini", "https://aistudio.google.com"),
    "GEMINI": ("Google Gemini", "https://aistudio.google.com"),
    "MINIMAX_API_KEY": ("MiniMax", "https://platform.minimaxi.com"),
    "GITHUB_TOKEN": ("GitHub", "Settings → Developer settings → Tokens"),
    "MOONSHOT_API_KEY": ("Moonshot", "https://platform.moonshot.cn"),
    "ZHIPU_API_KEY": ("智谱", "https://open.bigmodel.cn"),
    "SERPER_API_KEY": ("Serper 搜索", "https://serper.dev"),
    "BRAVE_API_KEY": ("Brave 搜索", "https://brave.com/search/api"),
}

# import 名与 pip 包名不一致的，安装命令要用真包名
PIP_NAME = {
    "PIL": "pillow", "cv2": "opencv-python", "bs4": "beautifulsoup4",
    "fitz": "pymupdf", "yaml": "pyyaml", "docx": "python-docx", "pptx": "python-pptx",
    "whisper": "openai-whisper", "win32com": "pywin32", "pythoncom": "pywin32",
    "sklearn": "scikit-learn", "skimage": "scikit-image", "dotenv": "python-dotenv",
    "Crypto": "pycryptodome", "jose": "python-jose", "magic": "python-magic",
    # 第四轮复核员抽验发现实存在的错：import 名 googleapiclient 的真包名是 google-api-python-client
    "googleapiclient": "google-api-python-client",
    "google_auth_oauthlib": "google-auth-oauthlib",
    "googleapiclient.discovery": "google-api-python-client",
}

# 已知上游残缺：PyPI 上没有这个包，且技能自带代码也引它。
# 不是我们的判定错，是源仓的技能本身就是坏的——标出来，不伪装成可装。
UPSTREAM_BROKEN = {
    "brandkit": "PyPI 无此包（404）；技能自带 scripts/cli.py 要 from brandkit.cli import main，但 brandkit/ 目录在源仓也不存在——上游就是坏的",
}

LEVEL_TITLE = {
    "python": "需要 Python 包",
    "node": "需要 Node 包",
    "system": "需要系统工具",
    "hardware": "需要特定硬件",
    "credentials": "需要服务凭据",
    "zero": "零依赖",
}

LEVEL_WHY = {
    "python": "缺了它技能会直接报 ImportError，跑不起来。",
    "node": "缺了它脚本启动即失败。",
    "system": "缺了它命令会「不是内部或外部命令」，技能里的调用全部失效。",
    "hardware": "硬件不达标时能跑但会极慢，或直接 OOM。",
    "credentials": "缺了它会在第一次调用 API 时返回 401，前面所有步骤白做。",
}


def tool_name(s):
    """'ffmpeg (media)' -> 'ffmpeg'"""
    return s.split(" (")[0].strip()


def gen_one(name, d):
    lines = [f"# 依赖与环境 · {name}", "",
             "> 本文件由 `tools/gen_deps_md.py` 从 `_deps.json` 生成。改了技能内容要重跑 `python tools/deps_scan.py && python tools/gen_deps_md.py`。",
             ""]

    if d["level"] == "zero":
        lines += [
            "**零依赖。** 不需要装任何东西，直接读同目录的 `SKILL.md` 就能用。",
            "",
            "判定依据：目录内没有 `requirements.txt` / `package.json`，脚本无第三方 import，",
            "SKILL.md 里没有安装指令、没有外部命令调用、没有 API 密钥要求。",
            "",
            "> 如果实际用起来报错说缺某个命令，**那是本文件的判定错了**——把缺的东西补进 `tools/deps_scan.py` 的词表，重跑一遍。",
        ]
        return "\n".join(lines)

    lines += [f"**判定：{LEVEL_TITLE[d['level']]}。** {LEVEL_WHY[d['level']]}", ""]

    # 逐类列出
    if d["python"]:
        lines += ["## Python 包", "", "| 包 | 装法 |", "|---|---|"]
        for p in d["python"]:
            if p in UPSTREAM_BROKEN:
                lines.append(f"| `{p}` | **装不上**（上游残缺）：{UPSTREAM_BROKEN[p]} |")
                continue
            real = PIP_NAME.get(p, p)
            extra = f"（import 名是 `{p}`）" if real != p else ""
            lines.append(f"| `{real}`{extra} | `pip install {real}`（或 `uv pip install {real}`） |")
        lines += ["", "> Python 包装了还必须在同一个解释器里——`pip` 装到 A 环境、脚本用 B 解释器跑，是最常见的「明明装了却报错」。用 `python -c \"import {0}\"` 确认。".format(d["python"][0]), ""]

    if d["node"]:
        lines += ["## Node 包", "", "| 包 | 装法 |", "|---|---|"]
        for p in d["node"]:
            flag = "-g" if not p.startswith("@") else "-g"
            lines.append(f"| `{p}` | `npm i {flag} {p}`（或项目内 `npm i {p}`） |")
        lines += ["", "> 全局装的包要能被 `npx` 找到；找不到时先跑 `npm root -g` 看全局路径在不在 PATH 里。", ""]

    if d["system"]:
        lines += ["## 系统工具", "", "| 工具 | 用途 | Windows | macOS | Linux |", "|---|---|---|---|---|"]
        unknown = []
        for s in d["system"]:
            t = tool_name(s)
            cat = s.split("(")[-1].rstrip(")") if "(" in s else ""
            if t in TOOL:
                note, w, m, l = TOOL[t]
                lines.append(f"| `{t}` | {note} | `{w}` | `{m}` | `{l}` |")
            else:
                unknown.append(t)
                lines.append(f"| `{t}` | {cat} | 需自行查找 | 需自行查找 | 需自行查找 |")
        if unknown:
            lines += ["", f"> 表里标「需自行查找」的 {len(unknown)} 个工具没有标准包管理器命令，**本文件不假装知道**。查官方文档。"]
        lines += ["", "> 装完要开新终端（PATH 才会刷新）。Windows 上用 `where <工具>`、macOS/Linux 用 `which <工具>` 确认。", ""]

    if d["hardware"]:
        lines += ["## 硬件", ""]
        for h in d["hardware"]:
            note = ""
            for pat, n in HARDWARE_NOTE.items():
                if pat.replace(r"\.", ".").replace(r"\d+", "") and (pat in h or h in pat or h == pat):
                    note = n
                    break
            lines.append(f"- `{h}`：{note or '见 SKILL.md 里的具体要求'}")
        lines += ["", "> 显卡不达标时的降级路径通常写在 SKILL.md 里；没写就是没有降级方案。", ""]

    if d["credentials"]:
        lines += ["## 服务凭据", "", "| 变量 | 服务 | 获取地址 |", "|---|---|---|"]
        for c in d["credentials"]:
            svc, url = CRED_NOTE.get(c, ("见 SKILL.md", "见 SKILL.md"))
            lines.append(f"| `{c}` | {svc} | {url} |")
        lines += ["",
                  "> 设置方式（当前终端有效）：",
                  "> - Windows PowerShell：`$env:" + d["credentials"][0] + "=\"你的key\"`",
                  "> - macOS/Linux：`export " + d["credentials"][0] + "=\"你的key\"`",
                  ">",
                  "> 要长期有效就写进系统环境变量或 `.env` 文件（**`.env` 不要提交到任何仓库**）。", ""]

    if d["evidence"]:
        lines += ["## 判定依据（抓到的原文片段）", ""]
        for e in d["evidence"][:8]:
            lines.append(f"- `{e}`")
        lines += ["", "> 这些是机器抓出来的，可能含误报。**如果你实际跑起来不缺这项，以实际为准**，并把误报反馈到 `tools/deps_scan.py`。", ""]

    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--skill")
    a = ap.parse_args()

    deps = json.load(open(DEPS, encoding="utf-8"))
    if a.skill and a.skill not in deps:
        print(f"技能库里没有这个技能：{a.skill}")
        return 2
    targets = [a.skill] if a.skill else sorted(deps.keys())

    n = 0
    for name in targets:
        d = deps[name]
        d = {k: (v if k == "level" or isinstance(v, list) else [v]) for k, v in d.items()}
        skill_dir = os.path.join(ROOT, name)
        if not os.path.isdir(skill_dir):
            print(f"[skip] 目录不存在: {name}")
            continue
        out = os.path.join(skill_dir, "DEPENDENCIES.md")
        with open(out, "w", encoding="utf-8", newline="\n") as f:
            f.write(gen_one(name, d))
        n += 1
    print(f"生成 {n} 份 DEPENDENCIES.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
