<!--
来源仓：Hana-company
原路径：10-rules/GitHub 代码获取规则.md
收录日期：2026-12-10
收录方式：full
脱敏：1 类 / 1 处已替换
-->

# GitHub 代码获取规则

- **写操作**（push / PR / fork / issue / release）一律走 `gh` 认证——凭据只从 gh 凭据存储取用。**本机 gh 当前不存在（2026-10-16 实测）**：写操作需先安装 gh（位于 `%AGENT_HOME%\tools\gh\` 或加入 PATH）并登录；只读采集用匿名 `git clone`（实测可用，不受影响）。
- **读操作**（看仓库、搜代码、读 README/issue）：优先 `web_fetch` 直接读；需要整仓素材时用匿名 `git clone --depth 1`；需要登录或交互才用浏览器。**读不要求走 gh。**
- 涉及"改代码 / 参考开源项目"且指向具体仓库（URL / owner/repo / 仓库名）时，**先激活 `github-repo-workflow` 技能**再动手（形态判定、浅克隆、fork+PR、本地改动保护等细节都在该技能里）。
