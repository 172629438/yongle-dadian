# .githooks · 提交闸门

> **本库原创。** 不来自任何来源仓。

这个目录放 git hook，通过 `core.hooksPath` 生效，**跟着仓库一起走**——
不是本机 `.git/hooks` 里那种换台机器就没的本地配置。

## 为什么要有它

`90-meta/AUTONOMY.md` 第三节写「任何一次提交之前，必须跑完并且全绿」。
但写着的要求，拦不住想省事的人。**hook 是这句话的技术实现**：四件套不全绿，`git commit` 直接失败。

## 启用（新环境第一次）

```bash
git config core.hooksPath .githooks
chmod +x .githooks/pre-commit .githooks/commit-msg   # Linux/macOS 必须；没有可执行位 hook 不跑
```

写进本仓库的 `.git/config`，不影响其他仓库。仓库里两个 hook 已 `chmod +x`（index 里是 `100755`）——如果换台机器 checkout 后丢了可执行位，`chmod +x .githooks/*` 补一下。

## 现有 hook

| hook | 作用 |
|---|---|
| `pre-commit` | 跑 `python tools/run_all.py`，任一失败即拦下提交 |

## 绕过

```bash
git commit --no-verify -m "..."
```

只允许两种情况：

1. **非脱敏类**的紧急提交 —— 且必须在提交信息里写「绕过原因：...」
2. **脱敏类问题是红线，没有绕过**（AUTONOMY.md 红区）

绕过后下一次提交必须补跑，否则视为违规。
