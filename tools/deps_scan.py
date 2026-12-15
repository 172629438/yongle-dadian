# -*- coding: utf-8 -*-
"""依赖画像分析器 —— 扫每个技能目录，判断它需要什么环境。

来源：本文件为原创 · 2026-12-14。

五类证据，任一类命中即记：
  1. requirements.txt / pyproject.toml 里的包名
  2. package.json 的 dependencies / devDependencies
  3. 技能目录内 .py 文件的第三方 import（不在标准库的）
  4. SKILL.md 文本里的 `pip install X` / `npm install X` / `pnpm add X`
  5. SKILL.md 文本里的命令行工具名（按词表匹配）与环境变量名（大写+KEY/TOKEN/SECRET）

输出 deps.json：
  {技能名: {level, python:[], node:[], system:[], credentials:[], hardware:[], evidence:[]}}

level 取最高档：credentials > hardware > system > node > python > zero
（取最高是因为装不上就完全用不了；凭据缺失比包缺失更常见）

用法：
  python tools/deps_scan.py                # 扫全部，写 deps.json
  python tools/deps_scan.py --stat         # 只出统计
  python tools/deps_scan.py --skill cad    # 只扫一个
"""
import argparse
import ast
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_LIB = os.path.join(ROOT, "10-skills", "技能库")
OUT = os.path.join(SKILL_LIB, "_deps.json")
# 2026-12-15：读库复核的人工修正表（deps_scan 判 zero、但正文明确要环境的技能）。
# 形如 {技能名: {level, python?, node?, system?, credentials?, hardware?, evidence}}；
# 扫描后按此表覆盖 level 与对应类目（_note 等以下划线开头的键不计）。
OVERRIDES = os.path.join(SKILL_LIB, "_deps_overrides.json")
SKIP_DIRS = {".git", "__pycache__", "node_modules", ".venv", "_variants"}

# 命令行工具词表：命中即认为依赖该工具
CLI_TOOLS = {
    # 媒体 / 文档
    "ffmpeg": "media", "ffprobe": "media", "pandoc": "doc", "tesseract": "ocr",
    "soffice": "office", "libreoffice": "office", "magick": "image", "convert": "image",
    "pdftotext": "pdf", "pdftoppm": "pdf", "wkhtmltopdf": "pdf", "xelatex": "tex",
    "inkscape": "vector", "ghostscript": "pdf", "gs": "pdf",
    # 开发 / 运行时
    "git": "vcs", "node": "node", "npm": "node", "pnpm": "node", "npx": "node",
    "python": "python", "pip": "python", "uv": "python", "conda": "python",
    "docker": "container", "kubectl": "container", "podman": "container",
    "gh": "github", "curl": "http", "wget": "http", "jq": "json",
    # 浏览器自动化
    "playwright": "browser", "chromium": "browser", "google-chrome": "browser",
    "puppeteer": "browser", "selenium": "browser",
    # 逆向 / 安全
    "frida": "reverse", "jadx": "reverse", "apktool": "reverse", "ida": "reverse",
    "ghidra": "reverse", "radare2": "reverse", "rizin": "reverse", "dnspy": "reverse",
    "adb": "android", "hdc": "harmony", "deveco": "harmony",
    "nmap": "netsec", "masscan": "netsec", "sqlmap": "netsec", "burp": "netsec",
    "mitmproxy": "netsec", "proxychains": "netsec", "responder": "netsec",
    "hashcat": "netsec", "john": "netsec", "hydra": "netsec",
    "netexec": "netsec", "crackmapexec": "netsec", "certipy": "netsec",
    "rubeus": "netsec", "mimikatz": "netsec", "impacket": "netsec",
    "bloodhound": "netsec", "volatility": "forensics", "vol3": "forensics",
    "wireshark": "netsec", "tshark": "netsec", "tcpdump": "netsec",
    # 媒体下载 / 转写
    "yt-dlp": "download", "youtube-dl": "download", "whisper": "asr", "rclone": "sync",
    # 3D / CAD
    "blender": "3d", "openscad": "3d", "kicad": "pcb", "freecad": "3d",
    "orca": "3dprint", "prusa": "3dprint",
    # 压缩
    "7z": "archive", "unzip": "archive", "tar": "archive",
    # 无线/IoT 安全（zigbee 那类技能靠这些命令，不装跑不了）
    "zbstumbler": "iot", "zbdump": "iot", "zbreplay": "iot",
    "hackrf": "iot", "ubertooth": "iot", "gnuradio": "iot",
}

# 常见 Python 包词表：SKILL.md 里不一定写 pip install，但会直接说用哪个库。
# 只收「名字不会跟普通英文单词撞」的，避免误报。
PY_PACKAGES = {
    "build123d": "CAD 建模", "cadquery": "CAD", "pythonocc": "CAD",
    "pandas": "数据处理", "numpy": "数值", "scipy": "科学计算", "sympy": "符号计算",
    "matplotlib": "绘图", "seaborn": "统计图", "plotly": "交互图",
    "python-pptx": "PPTX", "python-docx": "DOCX",
    "openpyxl": "Excel", "xlsxwriter": "Excel 写", "xlrd": "Excel 读",
    "pillow": "图像", "PIL": "图像", "opencv-python": "视觉",
    "requests": "HTTP", "httpx": "HTTP", "aiohttp": "异步 HTTP", "urllib3": "HTTP",
    "beautifulsoup4": "HTML 解析", "bs4": "HTML 解析", "lxml": "XML/HTML",
    "selenium": "浏览器自动化", "playwright": "浏览器自动化",
    "scrapy": "爬虫", "trafilatura": "正文抽取",
    "pydantic": "数据校验", "marshmallow": "序列化",
    "click": "CLI", "typer": "CLI", "rich": "终端渲染",
    "pyyaml": "YAML", "toml": "TOML", "python-dotenv": "dotenv",
    "jinja2": "模板", "markdown": "Markdown 转换",
    "reportlab": "PDF 生成", "weasyprint": "HTML 转 PDF", "pypdf": "PDF 处理", "PyPDF2": "PDF",
    "pymupdf": "PDF", "fitz": "PyMuPDF",
    "openai-whisper": "语音转写", "faster-whisper": "语音转写",
    "torch": "深度学习", "transformers": "模型", "diffusers": "图像生成",
    "easyocr": "OCR", "paddleocr": "OCR", "pytesseract": "OCR",
    "moviepy": "视频编辑", "imageio": "媒体 IO",
    "trimesh": "网格", "pyvista": "3D 可视化", "vtk": "3D 可视化",
    "paramiko": "SSH", "cryptography": "加密", "pycryptodome": "加密",
    "networkx": "图论", "ortools": "优化求解", "pulp": "线性规划", "cvxpy": "凸优化",
    "pyinstaller": "打包", "nuitka": "打包",
}

# 这些包名本身就是普通英文词（markdown 格式、requests 请求、click 点击），
# 只有出现「import X / pip install X / from X」语境时才算依赖。
AMBIGUOUS_PKGS = {"markdown", "requests", "click", "rich", "toml", "fitz",
                  "PIL", "yaml", "docx", "pptx", "imageio", "pandas", "numpy", "scipy",
                  "transformers", "diffusers", "pulp"}

HARDWARE_HINTS = [r"CUDA", r"nvidia-smi", r"需要.{0,6}GPU", r"GPU.{0,6}(必需|必须|要求)", r"显存.{0,4}\d+\s*GB", r"VRAM"]

# 几乎每台开发机都有的，不算技能专属依赖；它们在《依赖与环境》里统一说明
BASELINE_TOOLS = {"git", "python", "python3", "node", "npm", "npx", "pnpm", "yarn",
                  "pip", "pip3", "curl", "wget", "jq", "tar", "unzip", "7z", "gs"}

# 强信号：说明这个工具是「要装的东西」而不是「顺便提到」
STRONG_CTX = re.compile(
    r"(install|安装|前置|先装|需要|必需|必须先|prerequisite|requires?|dependenc|dependency|"
    r"apt-get|brew|winget|choco|scoop|下载并)", re.I)

# 环境变量 / 凭据关键词
CRED_PATTERNS = [
    re.compile(r"\b([A-Z][A-Z0-9_]{3,}(?:_API_KEY|_TOKEN|_SECRET|_KEY|_ACCESS_KEY))\b"),
    re.compile(r"\b(OPENAI|ANTHROPIC|DEEPSEEK|TAVILY|SERPER|BRAVE|DASHSCOPE|ARK|GEMINI|MOONSHOT|ZHIPU)[_A-Z0-9]*\b"),
]

INSTALL_PIP = re.compile(r"\bpip(?:3)?\s+install\s+([^\n`）)]+)")
INSTALL_NPM = re.compile(r"\b(?:npm|pnpm|yarn)\s+(?:i|install|add)\s+(?:-g\s+)?([^\n`）)]+)")
BACKTICK_CMD = re.compile(r"`([a-z][a-z0-9_.\-]{1,24})(?:\s+[^`]{0,120})?`")

try:
    STD = set(sys.stdlib_module_names)   # Python 3.10+
except AttributeError:                 # 3.8/3.9 没有它
    STD = set(sys.builtin_module_names)


def py_third_party(skill_dir):
    """扫技能目录内（不含嵌套技能）的 .py，返回第三方 import 集合。"""
    # 本技能自带的所有模块/目录名（含 scripts/ 子目录）——它们不是「第三方依赖」。
    # 不只 .py：有些技能带的是包目录（如 seo-audit/lib/），import lib 也不是第三方。
    local_mods = set()
    for root2, dirs2, files2 in os.walk(skill_dir):
        dirs2[:] = [d for d in dirs2 if d not in SKIP_DIRS]
        for d in dirs2:
            local_mods.add(d)
        for f in files2:
            if f.endswith(".py"):
                local_mods.add(f[:-3])
    mods = set()
    for dirpath, dirnames, filenames in os.walk(skill_dir):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        # 遇到嵌套技能就跳
        if dirpath != skill_dir and "SKILL.md" in filenames:
            dirnames[:] = []
            continue
        for fn in filenames:
            if not fn.endswith(".py"):
                continue
            p = os.path.join(dirpath, fn)
            try:
                src = open(p, encoding="utf-8", errors="replace").read()
                tree = ast.parse(src)
            except Exception:
                continue
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for a in node.names:
                        m = a.name.split(".")[0]
                        if m not in STD and m not in local_mods:
                            mods.add(m)
                elif isinstance(node, ast.ImportFrom):
                    if node.level == 0 and node.module:
                        m = node.module.split(".")[0]
                        if m not in STD and m not in local_mods:
                            mods.add(m)
    return mods


def read_requirements(skill_dir):
    pkgs = []
    for name in ("requirements.txt", "pyproject.toml"):
        p = os.path.join(skill_dir, name)
        if not os.path.exists(p):
            continue
        try:
            text = open(p, encoding="utf-8", errors="replace").read()
        except Exception:
            continue
        if name == "requirements.txt":
            for line in text.splitlines():
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                pkg = re.split(r"[=<>!~\[]", line)[0].strip()
                if pkg:
                    pkgs.append(pkg)
        else:
            for m in re.finditer(r'["\']([A-Za-z0-9_.\-]+)\s*[><=~\[]?[^"\']*["\']', text):
                pkgs.append(m.group(1))
    return pkgs


def read_package_json(skill_dir):
    p = os.path.join(skill_dir, "package.json")
    if not os.path.exists(p):
        return []
    try:
        data = json.load(open(p, encoding="utf-8", errors="replace"))
    except Exception:
        return []
    out = []
    for key in ("dependencies", "devDependencies", "peerDependencies"):
        out.extend(list((data.get(key) or {}).keys()))
    return out


def load_overrides():
    """读 _deps_overrides.json（2026-12-15 读库复核修正）。没有就返回 {}。"""
    if not os.path.exists(OVERRIDES):
        return {}
    try:
        with open(OVERRIDES, encoding="utf-8") as f:
            raw = json.load(f)
        return {k: v for k, v in raw.items() if not k.startswith("_")}
    except Exception as e:
        print(f"override 读不了（忽略）: {e}", file=sys.stderr)
        return {}


def apply_override(name, r, overrides):
    """把复核修正叠加到扫描结果上：level 与五类目按表覆盖，evidence 换成复核依据。"""
    ov = overrides.get(name)
    if not ov:
        return r
    for k in ("level", "python", "node", "system", "credentials", "hardware"):
        if k in ov:
            r[k] = ov[k]
    if ov.get("evidence"):
        r["evidence"] = [ov["evidence"]]
    return r


def scan_skill(skill_dir):
    """返回依赖画像。"""
    deps = {"python": set(), "node": set(), "system": set(),
            "credentials": set(), "hardware": set(), "evidence": []}

    # 1) Python 包
    for pkg in read_requirements(skill_dir):
        deps["python"].add(pkg)
        deps["evidence"].append(f"requirements/pyproject: {pkg}")
    # 2) Node 包
    for pkg in read_package_json(skill_dir):
        deps["node"].add(pkg)
        deps["evidence"].append(f"package.json: {pkg}")
    # 3) .py 第三方 import
    for mod in sorted(py_third_party(skill_dir)):
        deps["python"].add(mod)
        deps["evidence"].append(f"import: {mod}")

    # 4) SKILL.md 文本
    skill_md = os.path.join(skill_dir, "SKILL.md")
    text = ""
    if os.path.exists(skill_md):
        try:
            text = open(skill_md, encoding="utf-8", errors="replace").read()[:40000]
        except Exception:
            text = ""

    for m in INSTALL_PIP.finditer(text):
        for token in re.split(r"[\s,]+", m.group(1)):
            token = token.strip("`'\"")
            if not token or token.startswith("-"):
                continue
            # 排除 -r requirements.txt 这类指向文件而非包名的参数
            if token.endswith((".txt", ".toml", ".cfg")) or token in ("requirements", "."):
                continue
            if re.match(r"^[A-Za-z0-9_.\-]+$", token):
                deps["python"].add(token)
                deps["evidence"].append(f"SKILL.md pip install: {token}")
                break   # 只取第一个，其余多半是版本或选项
    for m in INSTALL_NPM.finditer(text):
        for token in re.split(r"[\s,]+", m.group(1)):
            token = token.strip("`'\"")
            if token and not token.startswith("-") and re.match(r"^[A-Za-z0-9_./@\-]+$", token):
                deps["node"].add(token)
                deps["evidence"].append(f"SKILL.md npm install: {token}")
                break

    low = text.lower()
    # 把多行文本切成「上下文窗口」：一个工具只有出现在强语境附近才算依赖
    has_ctx = bool(STRONG_CTX.search(text))
    for tool, cat in CLI_TOOLS.items():
        if tool in BASELINE_TOOLS:
            continue
        # 词边界匹配（大小写敏感，避免 gs 命中 CSS 里的 .gs）
        hits = [m.start() for m in re.finditer(r"(?<![\w\-])" + re.escape(tool) + r"(?![\w\-])", text)]
        if not hits:
            continue
        # 强信号一：行首命令（前面只有空白）——代码块里的命令行靠这条抓，
        # 否则 
        #     zbstumbler -i 0
        # 这种写法会被当成「只是提到」，实测漏判了 offensive-zigbee-thread-matter。
        if re.search(r"(?m)^[ \t]*" + re.escape(tool) + r"\b", text):
            deps["system"].add(f"{tool} ({cat})")
            deps["evidence"].append(f"SKILL.md 行首命令: {tool}")
            continue
        # 强信号二：前后 200 字内有安装/必需语境，或出现在反引号里
        strong = False
        for pos in hits[:5]:
            window = text[max(0, pos - 200):pos + 200]
            if STRONG_CTX.search(window):
                strong = True
                break
            # 在反引号命令里作为首词
            if re.search(r"`\s*" + re.escape(tool) + r"\b", text[max(0, pos - 2):pos + 40]):
                strong = True
                break
        if not strong:
            continue
        deps["system"].add(f"{tool} ({cat})")
        deps["evidence"].append(f"SKILL.md 安装语境/命令: {tool}")

    for pat in CRED_PATTERNS:
        for m in pat.finditer(text):
            tok = m.group(1)
            # 单字或纯词（如 TOKEN、SESSION_KEY）无前缀不收录，太容易误报
            if tok in ("TOKEN", "SESSION_KEY", "ACCESS_KEY", "API_KEY", "KEY", "SECRET"):
                continue
            deps["credentials"].add(tok)

    for h in HARDWARE_HINTS:
        if re.search(h, text, re.I):
            deps["hardware"].add(h)

    # 常见 Python 包名直接出现在文本里（没有 pip install 字样也算）
    for pkg, use in PY_PACKAGES.items():
        if pkg in AMBIGUOUS_PKGS:
            # 只认 import / from / pip install 语境
            pat = (r"(?:import\s+" + re.escape(pkg) + r"(?![\w\-])|"
                   r"from\s+" + re.escape(pkg) + r"\s+import|"
                   r"pip(?:3)?\s+install\s+[^\n`]*" + re.escape(pkg) + r"(?![\w\-]))")
            if re.search(pat, text):
                deps["python"].add(pkg)
                deps["evidence"].append(f"SKILL.md import/安装: {pkg}（{use}）")
            continue
        if re.search(r"(?<![\w\-])" + re.escape(pkg) + r"(?![\w\-])", text):
            deps["python"].add(pkg)
            deps["evidence"].append(f"SKILL.md 提及库: {pkg}（{use}）")

    # 定级
    if deps["credentials"]:
        level = "credentials"
    elif deps["hardware"]:
        level = "hardware"
    elif deps["system"]:
        level = "system"
    elif deps["node"]:
        level = "node"
    elif deps["python"]:
        level = "python"
    else:
        level = "zero"

    return {
        "level": level,
        "python": sorted(deps["python"]),
        "node": sorted(deps["node"]),
        "system": sorted(deps["system"]),
        "credentials": sorted(deps["credentials"]),
        "hardware": sorted(deps["hardware"]),
        "evidence": deps["evidence"][:12],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stat", action="store_true")
    ap.add_argument("--skill")
    a = ap.parse_args()

    if a.skill:
        d = os.path.join(SKILL_LIB, a.skill)
        if not os.path.isdir(d):
            print(f"没有这个技能目录：{a.skill}")
            return 2
        r = apply_override(a.skill, scan_skill(d), load_overrides())
        print(json.dumps(r, ensure_ascii=False, indent=1, default=list))
        return 0

    names = [d for d in sorted(os.listdir(SKILL_LIB))
             if os.path.isdir(os.path.join(SKILL_LIB, d)) and d not in {"_variants"}]
    overrides = load_overrides()
    result = {}
    for i, name in enumerate(names, 1):
        result[name] = apply_override(name, scan_skill(os.path.join(SKILL_LIB, name)), overrides)
        if i % 100 == 0:
            print(f"  ... {i}/{len(names)}", file=sys.stderr)

    if not a.stat:
        with open(OUT, "w", encoding="utf-8", newline="\n") as f:
            json.dump(result, f, ensure_ascii=False, indent=1, default=list)

    from collections import Counter
    c = Counter(v["level"] for v in result.values())
    print(f"技能 {len(result)} 个")
    for k in ("zero", "python", "node", "system", "hardware", "credentials"):
        print(f"  {k:<12} {c.get(k, 0)}")
    if not a.stat:
        print(f"已写 {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
