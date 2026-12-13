---
name: dependency-audit
description: '依赖面安全审计：已知漏洞（pnpm/npm audit）、license 合规、投毒与来源核查、锁文件漂移检测的命令与判据。任务涉及依赖清单审计、漏洞公告复核、license 排查、可疑包（typosquat/毒包）复查或锁文件漂移检查时用；只评审新增依赖的 PR 走 supply-chain-review。'
whenToUse: '用户要求审计项目依赖的已知漏洞、检查 license 合规、复核可疑包/投毒线索、排查锁文件漂移或冻结安装失败时使用；单次安装报错排障不触发（先走常规排错），新增依赖的 PR 快速评审走 supply-chain-review。'
metadata:
  pack: dsh-skill-pack-security
  version: '1.0.0'
default-enabled: false
---

# 依赖审计（dependency-audit）

> 本件为 `dsh-skill-pack-security` 漏搬成员的补建版（2026-10-16），接口与同包各件对齐。

目标：把项目依赖面的四类风险查清，每条发现都能用一条命令复核：**已知漏洞 / license 合规 / 投毒与来源 / 锁文件漂移**。
定位：本技能是技能包安全族中的"依赖面"专项，被 `agent-safety` 按需调用；新增依赖的 PR 快速评审走 `supply-chain-review`（本技能承接其转办：投毒清单复查、冻结安装失败处理）。

## 1. 工具就绪

```sh
pnpm --version
npm --version
```

判据：退出码 0 = 可用。两者都无 → 走第 6 节有界降级。

## 2. 已知漏洞（默认路径）

```sh
pnpm audit --json > .audit.json
```

- 退出码：0 = 无已知漏洞；非 0 = 有发现（级别见 JSON `advisory.severity`）。
- **逐条复核**（agent-safety 引用的命令）：
  - `pnpm why <包名>` —— 确认为何被引入（直接/传递依赖、引入方）。
  - 在 `.audit.json` 中按 `advisory id` 检索 —— 定位受影响版本范围与修复版本。
- 判据：`critical/high` 且被生产代码可达 → 立即升级或换包；无修复版本 → 记录 + 缓解方案（锁定影响范围/替代包）。
- 样例输出行：`1 vulnerabilities found — 1 high | Package: lodash | Patched in: >=4.17.21`
- 产物清理：`.audit.json` 不入库（扫描后删除或入 `.gitignore`）。

## 3. License 合规

```sh
pnpm licenses list --json
```

- 清单：全部依赖的 license 字段（含传递依赖）。
- 判据速记：MIT / Apache-2.0 / BSD 类 → 通过；**GPL / AGPL 类 → 按分发场景标记（对外分发高风险）**；UNLICENSED / 缺失字段 → 记录并要求澄清。
- 输出：违规/待澄清清单（包名 + 版本 + license + 引入方 + 复核命令）。

## 4. 投毒与来源核查（承接 supply-chain-review 转办）

- **复查清单**：supply-chain-review 判"名称相似 + 可疑"后转来的包，逐项过：
  - `npm view <包> repository.url` —— 缺失 / 可疑 fork / 与官方仓库不符 → 高风险记录；（对应其"转 dependency-audit 第 4 项"）
  - 维护者与发布时间线（新账号 + 突发发布）；包体规模异常（`dist.fileCount > 1000`）；安装脚本外联（细则见 `../supply-chain-review/references/install-script-checks.md`）。
- **毒包证据链**：命中包 → 解包检查 + 与官方版本差分 → 输出"阻断"或"要求修改"，附复核命令。
- 判据：任何"执行任意代码 + 外联与用途无关域名"组合 → **阻断级**。

## 5. 锁文件漂移与冻结安装（承接 supply-chain-review 转办）

- 漂移检测：`git diff <base>...HEAD -- <锁文件> | grep -cE '^\+'` 行数 vs 声明依赖变更数——**声明 1 个依赖却 +500 行 → 人工核对 diff 内容**。
- 冻结安装：`pnpm install --frozen-lockfile`——失败 = 锁文件与 package.json 不一致（漂移实锤）；（对应其"转 dependency-audit 第 5 节"）
  - 处理：受控副本中重装并 diff 锁文件；确认差异均为声明变更后随 PR 提交修正锁文件；**不得**用非冻结安装直接放行（会静默改写依赖树）。
- CI 门禁建议：安装步骤统一加 `--frozen-lockfile`。

## 6. 无工具/受限环境降级（有界执行）

- 无 pnpm/npm 时：读锁文件（`pnpm-lock.yaml` / `package-lock.json`）抽取"直接依赖 + 版本"，对照公开漏洞库（`web_search "<包名> <版本> vulnerability"`）；只覆盖已声明依赖，报告注明局限。
- 有界原则：抽查包数设上限；按"高危面优先"（自带二进制 / 有安装脚本 / 高权限场景的包优先）。

## 7. 报告与修复排序

- 条目格式（每条可复核）：`包名 | 版本 | 类别（漏洞/license/投毒/漂移）| 判据 | 复核命令 | 建议动作`
- 修复优先级（固定顺序）：**投毒（阻断）→ critical 漏洞 → high 漏洞 → license 合规 → 锁文件漂移清理**。
- 与 agent-safety 的汇总接口：按"资产清单的依赖面"节提交发现。
