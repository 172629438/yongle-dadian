---
name: bilibili-learner
description: '分析 B 站教育/学术视频：API 取视频 + Whisper 转文字 → 提知识点卡片 → 生成 Word 笔记 → 建复习题库。也支持 YouTube/抖音/小红书/Vimeo：yt-dlp 取字幕音频、cookies 兜底、Whisper 转写后出结构化摘要。'
---

# Bilibili Learner — B站视频学习助手

当 用户 给出一条 B站视频链接/BV号并说"分析这个视频""做笔记""提取知识点"或类似的内容时使用。

## 前置条件

- Python 3 + requests（B站 API 调用）
- faster-whisper（语音转文字，tiny 模型即可）
- PyAV（视频音频处理）
- python-docx（生成 Word 文档）
- yt-dlp（非 B站平台字幕/音频提取 + cookies 反爬兜底）
- 配套脚本位于本仓库 `scripts/` 目录

## 工作流程

### Step 1: 获取视频信息

通过 B站公开 API 获取视频基本信息：

```python
import requests
h = {'User-Agent':'Mozilla/5.0','Referer':'https://www.bilibili.com/'}
r = requests.get(f'https://api.bilibili.com/x/web-interface/view?bvid={BV号}', headers=h, timeout=10)
data = r.json()['data']
# 获取视频标题、UP主、分集列表（cid）
```

### Step 2: 下载视频（含音频）

通过 B站播放 API 获取视频直链，下载最低画质（360p，文件最小约30MB）：

运行脚本：`python scripts/bili_download_audio.py {BV号} {集数}`

该脚本会：
1. 用 `x/web-interface/view` 获取 cid
2. 用 `x/player/playurl` 获取视频下载地址（无需登录）
3. 下载视频到 `bili_temp/` 目录

### Step 3: 语音转文字

运行脚本：`python scripts/bili_transcribe.py {视频路径}`

使用 faster-whisper tiny 模型（CPU + int8 量化）进行中文语音识别。

输出两个文件到 `bili_temp/`：
- `{名称}_转写.txt` — 纯文本
- `{名称}_转写_时间戳.txt` — 带时间戳版本

### Step 4: AI 分析 — 知识点提取

读取转写文本后，进行结构化分析。注意转写文本中可能有个别同音错字（如"咖啡品定"→"康复评定"），需要根据上下文纠正。

输出包含：
1. **视频概览**：一句话总结 + 核心主题
2. **知识点卡片**（5-8个）
   - 每个知识点包含：
     - 📌 **标题**（10-15字）
     - 🎯 **核心概念**（20-30字）
     - 📖 **详细说明**（200-400字，用自己的话重新组织）
     - 🔑 **关键要点**（3-5个）
3. **知识框架图**：文字层级结构
4. **实践价值**：对升学考试与临床实践的双重意义
5. **学习建议**：3-5条，结合用户的学习背景和目标专业

### Step 5: 生成 Word 学习笔记

使用 python-docx 生成 Word 文档：

- **封面页**：标题 + 来源（UP主、BV号）+ 日期
- **目录**
- **核心知识点卡片**（每张卡片：标题/核心概念/详细说明/关键要点）
- **知识框架**
- **实践价值与学习建议**
- 保存到 `bili_notes/`
- 文件名格式：`{视频标题}_学习笔记.docx`

### Step 6: 生成复习题库

生成 JSON 格式的复习题，包含12道左右题目，题型混合（选择/填空/简答），标注难度等级。

保存到 `bili_notes/{视频标题}_复习题.json`

JSON 题库结构示例：

```json
{
  "title": "视频标题",
  "source": "B站 UP主 视频笔记",
  "date": "YYYY-MM-DD",
  "questions": [
    {
      "id": 1,
      "type": "choice | fill | short",
      "difficulty": "easy | medium | hard",
      "question": "题目",
      "options": ["A. ...", "B. ..."],
      "answer": "答案",
      "key_points": ["评分要点"],
      "explanation": "解析"
    }
  ]
}
```

### 分支：非 B 站视频（YouTube / 抖音 / 小红书 / Vimeo 等）

不是所有视频都在 B 站。当 用户 丢来的是其他平台链接，或要求"总结这个视频"而非做学习笔记时，走这条轻量分支，不生成 Word 笔记与题库。

1. **优先取平台字幕**（最快，不下音频）：用 yt-dlp 直接抓现成字幕
   ```
   yt-dlp --write-auto-sub --write-sub --sub-lang zh,en --skip-download <url>
   ```
2. **无字幕则下音频转写**：先下音频，再交给 Whisper
   ```
   yt-dlp -x --audio-format mp3 --cookies cookies.txt <url>
   whisper <audio-file> --model turbo --language zh
   ```
3. **输出轻量结构化摘要**（区别于 Step 4 的知识点卡片）：
   - **标题与来源**
   - **核心内容概览**（2-3 句）
   - **关键要点**（编号，每条带简短说明）
   - **值得注意的细节/金句**（如有）

**Whisper 模型档位选择**：`tiny` 最快（本技能 B站流程默认，~85% 精度）；`base` 快但精度一般；`turbo` 精度最高但慢。约 7 分钟视频：base ~3min，turbo ~10-15min。按精度需求与视频时长取舍。

**cookies 与反爬回退**：B站、YouTube、抖音、TikTok、小红书、Vimeo 等现在普遍需要 cookies 才能通过反爬。yt-dlp 会：
1. 优先用 `--cookies cookies.txt` 显式传入的 Netscape 格式 cookies 文件；
2. 没有显式文件时自动探测 Chrome / Edge / Firefox（`--cookies-from-browser chrome` 等）。

注意：新版 Chrome/Edge 的加密 cookie 常导致 `--cookies-from-browser` 提取失败（DPAPI 报错）。遇到反爬失败时，优先用浏览器扩展（如 "Get cookies.txt LOCALLY"）登录目标平台后导出 `cookies.txt`，再显式传参。

### 后续抽查

当 用户 说"考考我""复习一下""抽查"之类的话时，从已保存的复习题库中随机抽题。抽题格式模仿主流考研真题题库的风格（名词解释/填空/简答/论述）。

## 触发词

- "分析这个视频" + B站链接/BV号
- "帮我总结这个B站视频"
- "这个视频做笔记"
- "提取这个视频的知识点"
- "生成学习笔记" + B站链接/BV号
- "帮我学这个视频"
- 任何 B站链接 + 学习相关的请求

### 非 B 站视频补充触发

- "总结这个视频" / "看看这个视频讲了什么" / "帮我整理一下这个视频" + 任意平台链接
- 丢一条 YouTube / 抖音 / 小红书 / Vimeo 等链接，要求总结视频内容

## 目录结构

```
bilibili-learner/
├── SKILL.md                      # 本技能说明（工作流 + 触发词）
├── scripts/
│   ├── bili_download_audio.py    # B站API拿视频直链并下载（360p）
│   └── bili_transcribe.py        # faster-whisper 语音转文字
└── README.md
```

## 注意事项

1. B站视频下载使用最低画质（360p）以节省空间和时间（约30MB/集）
2. faster-whisper tiny 模型速度较快（5分钟视频约1-2分钟转写），准确率约85%
3. 转写文本中可能存在同音错字，分析时需结合上下文理解
4. 知识点分析要注意结合用户的学习背景与目标专业进行深度挖掘
5. 默认输出 Word 文档（.docx）
6. 合集视频默认一次处理一集，可在 Step 1 中指定集数
7. 非 B站视频走 yt-dlp 分支：有平台字幕时直接取字幕（最快），无字幕再下音频转写
8. 反爬平台（B站/YouTube/抖音/小红书等）失败时优先准备 Netscape 格式 cookies.txt；新版 Chrome/Edge 加密 cookie 常导致 `--cookies-from-browser` 报 DPAPI 错误，用浏览器扩展"Get cookies.txt LOCALLY"导出更稳
9. Whisper 档位：tiny 最快（本技能默认，~85% 精度）；base 快但精度一般；turbo 精度最高（约 7 分钟视频 base ~3min、turbo ~10-15min）