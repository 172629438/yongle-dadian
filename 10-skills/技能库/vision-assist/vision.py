#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Vision Tool · 自动视觉识别/评估工具
=====================================
调用 DeepSeek 多模态模型分析图片。

【2026-09-11 更新 · 适配 DeepSeek V4.1 Flash】
  - 默认模型改为 `deepseek-flash`（= V4.1 Flash，原生多模态视觉理解）
  - 旧模型 `deepseek-v4-flash-vision-exp` 已于 2026-09-10 下线
  - 修复配置读取路径 bug：原读 providers["deepseek"]，正确键为 providers["deepseek-responses"]

用法：
  python vision.py <图片路径> "问题" [--model xxx] [--max-tokens 3000]
  python vision.py --multi img1.png img2.png "综合问题"
  python vision.py --list                   # 列出可用多模态模型

任何 agent 遇到视觉任务时，自动调用本工具：
  图片识别、界面评估、截图分析、图表解读、OCR 辅助等
"""
import base64
import json
import os
import ssl
import sys
import urllib.request

CONFIG_PATH = r"%HANAKO%\provider-catalog.json"
DEFAULT_MODEL = "deepseek-flash"      # = DeepSeek V4.1 Flash，原生多模态
PROVIDER_KEYS = ("deepseek-responses", "deepseek")


def _load_provider():
    """读取 DeepSeek provider 配置。返回 (api_key, base_url, models_list)"""
    try:
        cfg = json.load(open(CONFIG_PATH, encoding="utf-8"))
        provs = cfg.get("providers", {})
        for key in PROVIDER_KEYS:
            if key in provs:
                p = provs[key]
                models = p.get("models", [])
                ids = [m["id"] if isinstance(m, dict) else str(m) for m in models]
                # 旧结构可能是 {"providers": {"deepseek": {"models": {...}}}}
                if isinstance(models, dict):
                    ids = list(models.keys())
                return p.get("api_key", ""), p.get("base_url", "https://api.deepseek.com"), ids
        # 兜底：找任何 base_url 指向 deepseek 的 provider
        for key, p in provs.items():
            if "deepseek" in str(p.get("base_url", "")).lower():
                models = p.get("models", [])
                ids = [m["id"] if isinstance(m, dict) else str(m) for m in models]
                return p.get("api_key", ""), p.get("base_url", "https://api.deepseek.com"), ids
    except Exception as e:
        print(f"[warn] 读取 provider-catalog 失败: {e}", file=sys.stderr)
    return os.environ.get("DEEPSEEK_API_KEY", ""), "https://api.deepseek.com", []


def load_api_key():
    key, base, _ = _load_provider()
    return key, base


def _opener(ctx):
    return urllib.request.build_opener(urllib.request.HTTPSHandler(context=ctx))


def ask_vision(images, question, model=DEFAULT_MODEL, max_tokens=3000):
    """调用 DeepSeek 多模态模型分析图片"""
    api_key, base_url = load_api_key()
    if not api_key:
        return ("错误：未找到 DeepSeek API key。请检查 "
                f"{CONFIG_PATH} 的 providers['deepseek-responses'].api_key")

    content = []
    for img in images:
        with open(img, "rb") as f:
            b64 = base64.b64encode(f.read()).decode()
        ext = os.path.splitext(img)[1].lstrip(".").lower() or "png"
        mime = {"jpg": "jpeg"}.get(ext, ext)
        content.append({"type": "image_url",
                        "image_url": {"url": f"data:image/{mime};base64,{b64}"}})
    content.append({"type": "text", "text": question})

    body = {
        "model": model,
        "messages": [{"role": "user", "content": content}],
        "max_tokens": max_tokens,
    }
    req = urllib.request.Request(
        f"{base_url.rstrip('/')}/chat/completions",
        data=json.dumps(body).encode(),
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
    )

    # 优先做证书校验；失败再退回不校验（企业代理/自签证书场景）
    resp = None
    try:
        ctx = ssl.create_default_context()
        with _opener(ctx).open(req, timeout=240) as r:
            resp = json.loads(r.read().decode())
    except ssl.SSLError:
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        with _opener(ctx).open(req, timeout=240) as r:
            resp = json.loads(r.read().decode())

    msg = resp["choices"][0]["message"]
    content_out = (msg.get("content") or "").strip()
    reasoning = (msg.get("reasoning_content") or "").strip()
    # reasoning 模型可能把正文放在 reasoning_content；content 为空时回退
    return content_out if content_out else reasoning


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        return

    if args[0] == "--list":
        key, base, ids = _load_provider()
        print(f"provider base_url: {base}")
        print(f"可用模型: {ids}")
        print(f"默认模型: {DEFAULT_MODEL}（DeepSeek V4.1 Flash，原生多模态）")
        return

    max_tokens = 3000
    model = DEFAULT_MODEL
    images = []
    question = ""
    IMG_EXT = (".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp")

    if args[0] == "--multi":
        parts, i = [], 1
        while i < len(args):
            if args[i] == "--max-tokens" and i + 1 < len(args):
                max_tokens = int(args[i + 1]); i += 2
            elif args[i] == "--model" and i + 1 < len(args):
                model = args[i + 1]; i += 2
            else:
                parts.append(args[i]); i += 1
        for p in parts:
            if p.lower().endswith(IMG_EXT) and os.path.exists(p):
                images.append(p)
            else:
                question = p
    else:
        i = 0
        while i < len(args):
            a = args[i]
            if a == "--max-tokens" and i + 1 < len(args):
                max_tokens = int(args[i + 1]); i += 2
            elif a == "--model" and i + 1 < len(args):
                model = args[i + 1]; i += 2
            elif a.lower().endswith(IMG_EXT) and os.path.exists(a):
                images.append(a); i += 1
            elif not a.startswith("--"):
                question = a; i += 1
            else:
                i += 1

    if not images:
        print("错误：未找到有效图片路径")
        return

    print(ask_vision(images, question or "请描述这张图片的内容",
                     model=model, max_tokens=max_tokens))


if __name__ == "__main__":
    main()
