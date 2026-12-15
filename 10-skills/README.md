<!-- 本文件为改写 · 2026-12-14。上一版只有 4 个文件、0 个技能（「发判据不发库存」的旧立场）。
现为 994 个技能的真实入口：先按用途查，再进目录读 SKILL.md，装什么看 DEPENDENCIES.md。 -->

# 10-skills · 994 个技能，怎么找到你要的那个

> **这一层现在的样子**：994 个技能（私有源 523 = hana-home 438 + archive 85；GitHub 官方 awesome-copilot 471），每个技能一个目录，
> 带自己的 `SKILL.md`、`references/`、`assets/`，以及一份 `DEPENDENCIES.md`。
>
> **三个入口，按你的问题选**：
> - 「我要用什么环境才能跑」→ **`依赖与环境.md`**（六级分类 + 三平台安装命令 + 故障对照表）
> - 「有哪些技能、各是干什么的」→ **`技能总表.md`**（994 行，搜关键词）
> - 「我要自己写一个技能」→ **`技能骨架.md`**（七个部件 + 十个可迁移骨架）
>
> **一条底线**：这些技能是**原样搬运**，不是本库重写的。它们带着各自作者的语境、假设和局限。
> 读的时候把它当「一位同事留下的笔记」，不是当「标准答案」。

---

## 一、先看这里：按用途找（人工挑的 60 个）

**994 个里真正高频的不超过 60 个。** 下面按用途分，每个给「什么时候用 / 目录名」。

### 开工与收尾（做什么活都先看这几个）

| 场景 | 技能 | 为什么先看它 |
|---|---|---|
| 任务复杂、要拆解 | `superpowers` | 规格 → 计划 → 逐任务实现 → 双阶段评审的完整链条 |
| 写代码 / 改代码 | `coding-harness` | 0-7 步作业程序，每步带反例 |
| 代码要交付了 | `verification-before-completion` | 「完成」必须有证据，不许空口说通过 |
| 干砸了 / 报错 / 卡住 | `diagnosing-bugs` | 系统化排查，不靠猜 |

### 代码质量

| 场景 | 技能 |
|---|---|
| 审别人的代码 / PR | `code-review-and-quality`、`requesting-code-review` |
| 收到审查意见怎么处理 | `receiving-code-review`（先验证再改，不许表演式同意） |
| 重构不敢动 | `refactor-safely`（小步提交、可独立回滚） |
| 先写测试 | `test-driven-development`、`test-generator` |

### 文档与办公

| 场景 | 技能 |
|---|---|
| 做 Word | `minimax-docx`、`brand-docx` |
| 做 Excel | `minimax-xlsx`、`brand-xlsx` |
| 做 PDF（要好看） | `minimax-pdf` |
| 做 PPT | `ppt-master`、`deck-suite`、`pptx-pro` |
| 读/改任何 Office 文件 | `office-documents`、`office-suite` |

### 设计 / 视觉 / 前端

| 场景 | 技能 |
|---|---|
| 做界面前立观点 | `creative-voice`、`aesthetic-core` |
| 做网站 / 落地页 | `design-taste-frontend`、`frontend-design`、`finesse-ui` |
| 查设计参数（配色/字体/规则） | `ui-ux-pro-max`、`apple-design-system` |
| 交付前终检 | `opus-design-standards`、`web-design-guidelines` |
| 现代 Web 写法（避免过时 API） | `modern-web-guidance` |

### 研究 / 写作

| 场景 | 技能 |
|---|---|
| 深度调研 / 市场分析 | `deep-research-pro`、`research-suite`、`mckinsey-research` |
| 学术研究 / 文献综述 | `academic-deep-research`、`literature-review-v2` |
| 去 AI 腔 / 润色 | `writing-guard`、`humanizer-academic` |
| 代写别人署名的文字 | `voice-transfer`（用他自己的语料，不是通用腔） |
| 写长文 / 博客 | `article-writing`、`technical-blog-writing` |

### 储能 / 能源（本库的业务主场）

| 场景 | 技能 |
|---|---|
| 储能方案全流程 | `ess-solution-suite` |
| 容量测算 / 充放电策略 | `ess-calculator` |
| 工商业储能经济性 | `energy-procurement` |
| 某储能厂商产品参数库（技能名保留原名，便于检索） | `longi-cni-storage`、`longi-visual-system` |
| 技术规范书偏差审核 | `tech-spec-review` |

### 安全 / 逆向（十六个 `hs-` 前缀 + 十个 `ctf-` 前缀）

| 场景 | 技能 |
|---|---|
| 逆向 / 反编译总入口 | `reverse-engineering`、`unified-reverse` |
| 移动端安全 | `hs-android-pentest`、`hs-ios-pentest`、`hs-ssl-pinning-bypass` |
| 域渗透 | `hs-ad-acl-abuse`、`hs-ad-kerberos`、`hs-adcs`、`hs-ntlm-relay` |
| CTF 分类 | `ctf-web`、`ctf-crypto`、`ctf-pwn`、`ctf-reverse`、`ctf-forensics`、`ctf-misc` |

### 鸿蒙 / 移动

| 场景 | 技能 |
|---|---|
| 鸿蒙开发 | `harmonyos-development`、`harmony-next`、`harmonyos-next-dev` |
| 鸿蒙架构与排错 | `harmonyos-practices` |

### 3D / CAD / 渲染

| 场景 | 技能 |
|---|---|
| 参数化建模 | `cad`、`dxf`、`step-parts` |
| 可制造性检查 | `dfm`、`dfam-check`、`fea` |
| 渲染出图 | `render` |
| 3D 打印切片 | `print3d` |

### 视频 / 媒体

| 场景 | 技能 |
|---|---|
| HTML 动画转视频 | `agent-video-production`、`hyperframes` |
| AI 生成视频提示词 | `seedance` |
| B 站视频学习 | `bilibili-learner` |

### Agent 自身（让 agent 变强的那些）

| 场景 | 技能 |
|---|---|
| 记住东西 | `agent-memory`、`memory-systems` |
| 上下文管理 | `context-engineering`、`context-compression` |
| 优化提示词 | `prompt-optimizer` |
| 造新技能 | `hanako-skill-forge`、`find-skills` |
| 自我改进 | `self-training`、`self-improvement-loops` |

---

## 二、读一个技能的正确顺序

```
1. SKILL.md 开头 20 行     ← 触发条件 + NOT-for（什么情况下不该用它）
2. DEPENDENCIES.md         ← 要装什么；零依赖的会直接说「不用装」
3. SKILL.md 正文           ← 步骤 + 判据
4. references/（如果有）    ← 深度材料，按需读
```

**第 1 步和第 2 步不能跳。** 跳过第 1 步会用错技能（很多技能的 NOT-for 写得很明确）；
跳过第 2 步会在跑到一半时撞上「命令不存在」。

---

## 三、目录里的文件都是什么

| 路径 | 是什么 |
|---|---|
| `技能库/<名字>/SKILL.md` | 技能正文。frontmatter 里有 `name` / `description`（触发条件） |
| `技能库/<名字>/DEPENDENCIES.md` | **本库生成**：这个技能要什么环境、怎么装、不装会怎样 |
| `技能库/<名字>/references/` `assets/` `scripts/` | 技能自带的参考资料、素材、脚本（原样） |
| `技能库/_manifest.json` | **本库生成**：994 个技能的来源仓、文件数、SKILL.md 哈希、同名变体 |
| `技能库/_deps.json` | **本库生成**：依赖判定的机器可读结果（含每条的证据） |
| `技能库/_variants/<名字>@<来源>/` | 同名的**不同版本**（79 个技能有多版本，主份在 `技能库/<名字>/`） |
| `依赖与环境.md` | 全局部署指南 |
| `技能总表.md` | 994 行全表 |

**重建这三个生成物的命令**：
```bash
python tools/bulk_skills.py --dry     # 只看会搬哪些，不写盘
python tools/deps_scan.py             # 重扫依赖（技能内容改了要跑）
python tools/gen_deps_md.py           # 重写每个技能的 DEPENDENCIES.md
python tools/skills_index.py          # 重写技能总表
```

---

## 四、这一层现在的问题（不掩盖）

1. **有重复。** 994 个名字里有 79 个存在多版本（同名不同内容），主份与变体都在。
   拆开看：四仓内部重名 76 个（同名同哈希的 57 组已去重，这里剩下的是内容真的不同的），再加 awesome-copilot 的 3 个。
   哪种版本更好没判断——**保留两份是因为它们可能各自适用于不同场景**，不是因为都该读。
2. **有过时。** 技能是某一时刻的快照。里面的模型名、API 地址、软件版本都可能已经变了。
   **判断标准**：SKILL.md 里如果提到具体年份或版本号，先验证再照做。
3. **有噪音。** 994 个里有一部分是单点工具（如 `sendcutsend` 是某个定制加工平台的用法），
   通用性不高。它们留着是因为「用得上时省一次搜索」，不是因为常用。
4. **依赖判定是机器初筛**，会误报漏报。详见 `依赖与环境.md` 第九节。
5. **技能来源混杂**：其中相当一部分来自第三方公开仓库（MIT / Apache 等），
   原样收录时保留了 frontmatter 里的 license 与 repository 字段。**要商用或再分发，先看那个字段。**

---

## 五、怎么往里加一个新技能

```bash
# 1. 目录名 = 技能名，放进去
# 2. 必须有 SKILL.md，frontmatter 至少写 name 和 description
# 3. 重跑三个生成器
python tools/deps_scan.py && python tools/gen_deps_md.py && python tools/skills_index.py
```

**SKILL.md 怎么写**：看 `技能骨架.md`（七个部件：frontmatter / 触发 / 前置检查 / 步骤 / 判据 / NOT-for / 失败处置）。

**这一层的判据**：一个新人拿到你的技能，能不能在 5 分钟内判断「这活该不该用它、要装什么、第一步做什么」。
三条答不出任何一条，技能就还没写完。
