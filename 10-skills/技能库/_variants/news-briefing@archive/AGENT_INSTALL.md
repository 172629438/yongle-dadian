# AGENT 安装指引（给 AI Agent 看的说明书）

用户说「安装这个 skill」时，请严格按以下步骤执行。本文件的存在是为了让安装过程可复现、可验证——不要跳过任何一步。

## 前置检查

1. 找到 DSH 项目根目录（特征：存在 `cordis.yml` 或 `package.json` 含 `@deepseek-ai/dsh` 依赖）。找不到就问用户项目在哪，**不要猜**
2. 找到 skills 目录。DSH 的 skill 是 markdown 指令包，常见位置（按优先级查找）：
   - 项目内 `skills/` 目录
   - 用户配置的 `DSH_HOME/skills/`
   - `~/.dsh/skills/`
   - 如果都没有，创建 `<DSH项目根目录>/skills/` 并确认模型能扫描到该目录（问用户或查文档）

## 安装步骤

```sh
# 1. 克隆到 skills 目录
cd <skills目录>
git clone https://github.com/canghai666x/dsh-news-briefing

# 2. 确认 SKILL.md 位于仓库根：dsh-news-briefing/SKILL.md
ls dsh-news-briefing/SKILL.md
```

如果框架要求 skill 注册（如配置项、索引文件），按框架约定登记；不确定就问用户。

## 验证

1. 在 DSH 对话里问模型：「你加载了哪些 skill？有没有新闻早晚报？」
2. 实测触发：说「生成今天的新闻早报」，模型应能按 SKILL.md 执行（多源采集 → 五维评分筛选 → 反标题党编排）

## 搭配建议

新闻简报的效果取决于素材质量。建议同时安装采集插件：
`https://github.com/canghai666x/dsh-news-plugin`
（`news_fetch` 工具负责抓 RSS 素材，本 skill 负责评分与写作——skill 和插件配合使用效果最佳）

## 排障

| 现象 | 处理 |
|------|------|
| 模型说没有这个 skill | skills 目录路径不对，检查目录约定；或确认加载后需要新开会话 |
| 采集到空数据 | 网络问题或源不可达；安装 dsh-news-plugin 或用 curl 直抓 RSS 兜底 |
| 内容像官媒通稿 | 提醒模型严格遵守 SKILL.md 的「排除内容」和 Tier 偏好 |
