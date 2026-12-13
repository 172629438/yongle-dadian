<!--
来源仓：DSH-home
原路径：SYNC-POLICY.md
收录日期：2026-12-10
收录方式：full
脱敏：无命中
-->

# SYNC-POLICY · 入库与脱敏

> 资产仓只收**可迁移、可复算、可按本库公开标准示人的**东西。脚本 `40-tools/sync-assets.py` 按本页执行。
> （2026-12-13 措辞调整：原文写「可公开（私有仓范围内）」——那个限定已经不需要了，按本库现行标准就是可公开标准。）

## 一、收什么

| 类别 | 源 | 目标 | 单文件上限 |
|---|---|---|---|
| 人格与规则 | `~/.dsh/AGENTS.md`、`prompt-inject.md`、`persona-*.md`、`reply-format-contract.md`、`sync-persona.ps1`、`.agent-presets/` | `15-persona/` | 2 MB |
| 知识 | `~/.dsh/knowledge/` 文本 | `25-knowledge-live/` | 5 MB |
| 技能 | `~/.dsh/skills/` | `35-skills/` | 5 MB；图片 0.5 MB |
| 工具 | `~/.dsh/tools/` 脚本 | `40-tools/live/` | 2 MB |
| 插件 | `~/.dsh/plugins/` | `45-plugins/` | 5 MB；图片 0.3 MB |
| 配方 | `~/.dsh/recipes/` | `55-recipes/` | 5 MB；图片 0.3 MB |
| 红队 | `~/.dsh/redteam/` | `60-redteam/` | 2 MB |
| 设计 | `~/.dsh/design-systems/` | `70-design/systems/` | 5 MB |

文本扩展名：md / txt / json / jsonl / py / js / cjs / mjs / ts / ps1 / sh / yaml / yml / toml / csv / html / css / svg / xml / sql / go / rs / java / c / h / cpp。无扩展名的 `LICENSE`、`NOTICE`、`README`、`Makefile` 等按文本收。

## 二、不收什么

- 二进制：exe / dll / so / jar / apk / dex / zip / gz / pdf / 模型权重。
- 依赖与运行时：`node_modules`、`venv`、`site-packages`、`runtimes`、`third_party`、`dist`、`build`、`runs/`。
- 运行态：`profiles`、`installation`、`sessions`、`cache`、`backups`、`attachments`、`archives`、`chromadb`、`models`。
- 凭据：`.credentials.yaml`、`auth.json`、`cookies.json`、私钥、`.env`。
- 大媒体：>0.5 MB 的图片、音频、视频。

## 三、脱敏

入库前对全部文本做一次扫描与替换，命中即改写为占位符：

| 类型 | 处理 |
|---|---|
| `sk-` 开头的供应商密钥 | `sk-[REDACTED]` |
| JWT | `[REDACTED-JWT]` |
| 32–64 位十六进制 token | `[REDACTED]` |
| 长 base64（私钥/主密钥行） | `[REDACTED]` |
| 邮箱 | `[REDACTED-EMAIL]` |
| UTF-8 BOM / UTF-16 | 统一转 UTF-8 无 BOM |

凭据密集的审计文件（如 `HANA-ASSET-MAP.md`、`token.json`）整篇改写，并在开头标注「入库版已脱敏，原件仅存本机」。

## 四、复算命令

```powershell
python ~/.dsh/tools/audit/sync_assets.py --dry-run
python ~/.dsh/tools/audit/sync_assets.py
python DSH-home/40-tools/gen-indexes.py
python ~/.dsh/tools/audit/asset_audit.py --root DSH-home --facts facts.json
```

## 五、判定

- 审计 0 error / 0 warning 才算入库完成；规则见 `AUDIT-SCOPE.md`。
- 清单、索引、哈希三者不一致时，以磁盘为准，重跑生成器。
- 脱敏后文件与原件不同步属预期；原件永远留在本机。
