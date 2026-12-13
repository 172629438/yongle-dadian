---
name: vision-assist
description: "视觉脚本工具（批量 / 独立调用 / 非主循环）：用同目录 vision.py 做脚本化看图与批量分析。看图入口与方法归 ds-vision（读图协议）；本技能只承载脚本调用与用法。触发：脚本化视觉调用、批量看图、独立输出视觉结论、vision.py。"
license: MIT
metadata:
  version: "1.0.0"
  category: multimodal
  author: hanako
triggers:
  - 脚本化视觉调用
  - 批量看图
  - vision.py
  - 独立视觉输出
  - vision script
default-enabled: true
---

# vision-assist · 视觉脚本工具

> **路由定位（2026-10-22）**：看图入口是 `ds-vision`（含读图协议 L1–L5 与工具决策树）；本技能是它下面的**脚本载体**，只在“批量 / 独立调用 / 非主循环”时用。**不要把本技能当视觉入口。**

> **2026-09-20 自审**：此前 `default-enabled: false` 与 config.yaml 的 `skills.enabled`
> 不一致，导致本技能被声明启用却从未注入 system prompt（实测）。现已对齐为常驻。
> 若你希望它回到按需层（省每轮 token），把这一行改回 `default-enabled: false` 即可，
> 它在 `skills-index.md` 的按需层里可查。

## 定位

给任何 agent 提供**独立可调用的视觉能力**：遇到视觉任务时调用本工具的 `vision.py`，
无需手动写 API 脚本。

> **2026-09-11 重要变化（DeepSeek V4.1 Flash 上线）**
> - 主会话模型 `deepseek-flash` 现在是 **V4.1 Flash，原生多模态视觉理解**——agent 本身已可直接看图。
> - 旧专用视觉模型 `deepseek-v4-flash-vision-exp` **已于 2026-09-10 下线**（官方兼容路由到 V4.1 Flash）。
> - 本工具现在的定位：需要**独立脚本化调用**（批量、截断体积、单独输出、非主循环场景）或需要**指定模型**时使用；单纯看图不必再绕它。

## 核心工具

`vision.py` 与本 SKILL.md 同目录。命令行调用：

```bash
# 单图 + 问题
python vision.py <图片路径> "问题"

# 多图综合评估
python vision.py --multi img1.png img2.png "比较这两张图的设计"

# 自定义模型 / token 上限
python vision.py img.png "问题" --model deepseek-flash --max-tokens 3000

# 列出可用模型
python vision.py --list
```

## 模型要点

- **默认模型**：`deepseek-flash`（= DeepSeek V4.1 Flash，原生多模态，2026-09-10 上线）
- **接口**：OpenAI 兼容（`https://api.deepseek.com/chat/completions`），image_url 传 data:base64
- **API key**：自动从 `%HANAKO%\provider-catalog.json` 的 `providers["deepseek-responses"]` 读取
  （旧版曾误读 `providers["deepseek"]`，该键已不存在——于 2026-09-11 修复）
- **reasoning 模型**：`max_tokens` 建议 ≥3000（默认已设），太小可能导致 content 为空、只输出 reasoning_content（脚本已做回退）
- **证书校验**：优先做 SSL 校验，遇到自签/企业代理证书才退回不校验
- **超时**：单次调用最多 240 秒（多图可能更久）

## 使用规范

1. **触发（脚本层）**：已经确定要用脚本（批量 / 独立输出 / 非主循环）时才调用 `vision.py`；“要不要看图、怎么读”由入口 `ds-vision` 决定，本技能不抢入口。
2. **提问**：给出明确、聚焦的问题（如"评估这张界面的配色和布局""识别图中设备"），不要泛泛
3. **多图**：需要对比时用 `--multi`，注意多图会显著增加 token 和耗时
4. **结果**：工具输出即为模型回答（content 优先，空则回退 reasoning_content）
5. **失败处理**：调用失败时检查 API key、图片路径、max_tokens，重试一次

## 场景示例

| 场景 | 调用 |
|------|------|
| 评估平台界面设计 | `vision.py screen.png "评估这张界面的视觉和用户体验"` |
| 识别截图内容 | `vision.py shot.png "截图里是什么页面？有哪些模块？"` |
| 对比两张图 | `vision.py --multi a.png b.png "两图风格对比"` |
| 解读图表 | `vision.py chart.png "这张图展示什么数据趋势？"` |
| 看图找问题 | `vision.py ui.png "指出这个界面的3个设计问题"` |

## 依赖

- Python 3.8+
- 标准库（base64/json/ssl/urllib）——零第三方依赖
- DeepSeek API key（provider-catalog.json `providers["deepseek-responses"]` 已配置）

## 变更记录

- **2026-09-11 v1.1**：适配 V4.1 Flash；默认模型 `deepseek-v4-flash-vision-exp` → `deepseek-flash`；
  修复 provider 配置读取路径 bug（`deepseek` → `deepseek-responses`，该 bug 导致工具长期无法取到 API key）；
  SSL 改为优先校验；实测验通（CAPTCHA 识别）
