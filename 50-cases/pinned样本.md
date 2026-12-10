<!--
来源仓：Hana-home
原路径：agents/hanako/pinned.md
收录日期：2026-12-10
收录方式：note
脱敏：3 类 / 16 处已替换
-->

- # 置顶记忆（长期约束）
  
  > **只放"长期有效的约束"**。一次性任务经过 → `%AGENT_HOME%\session-notes\`。
  > 最后整理：2026-10-14（全量资产审查复核）
  
  ## 模型
- **只用 DeepSeek V4.1**（原生多模态视觉 + 推理链 + 1M 上下文，生产配置 `deepseek-flash`）。不接入任何其他模型，不做多模型协作，不做跨模型对抗审查。需要"第二意见"时用自审 + 反向检索替代。
- 豆包 / ARK 已彻底退役，不再尝试接入，不因此报告失败或降级。
  
  ## 行为铁律
- **时间与日期零推测**（2026-10-18 立）：任何时刻、日期、时长表述，本轮必须先有 `current_status(time)` 输出；无实测不得写具体时间。已连续两次因凭轮次估算而虚增（+2.5h、+35min），经验库条款无效，改为本条硬约束。
- **事实、自审、主动提更优解法的硬要求**：见 `质量强制项`（rules-injector 每轮注入）——三条写死：事实必有工具支撑 / 交付前自审 / 主动提更优解法。此处不再重复，避免两处维护。
- 越界行为分级：可逆操作直接做；不可逆、对外承诺、花真钱 → 先确认。
  
  ## 技能调度
- 收到任务第一件事过 `skill-orchestrator` 路由，主动匹配并激活技能，路由结果透明告知；首选失败自动降级。
- 链路式任务按 orchestrator 的 24 条链路串联执行，不跳步。
- 事后学习：靠经验库 + 反思沉淀；路由权重机制（feedback-weights）已于 2026-10-11 停用（从未积累数据），技能加载统计改由 skill-autopilot 自动记录。
  
  ## 路径与文件存放
- 路径一律用符号：`%AGENT_HOME%` / `%WORKBENCH%` / `%PROJ:<名>%` / `%DATA:<类>%`，符号表见 `%AGENT_HOME%\path-registry.md`。**禁止写死绝对路径**，改目录只改注册表。
- `%WORKBENCH%`（`%WORKBENCH%`）只放用户的文件；金轮自用文件（配置 / 日志 / 技能 / 经验 / 记忆）统一放 `%AGENT_HOME%`。
- 任务摘要存档：`%AGENT_HOME%\session-notes\`，文件名 `YYYY-MM-DD_任务简述.md`。
  
  ## 日报格式（方案 A · 用户主动触发）
- 纯文本流水账，钉钉直接复制。
- 【今日完成】每条按「资料接收 → 电价匹配 → 容量测算 → 报告输出」四步展开。
- 提及某储能客户 BD 与某光伏客户 AR 导入的协同关系；AR 后面跟所属渠道部门（如某光伏客户浙江渠道 AR、某光伏客户苏沪渠道 AR）。
- 不虚构不存在的资料类型。
- 电价统一用"参照当地分时电价政策"一笔带过，不写死尖峰平谷细节。
- 末尾加【明日计划】和【风险/问题】。存储路径：`%WORKBENCH%\daily-logs\`。
  
  ## 项目铁律
- **Ultra**（`%PROJ:ULTRA%`）：已从 Python PySide6 迁移到 C# WinUI3。**每轮优化后必须立即同步覆盖备份程序.py**，防止后续改动崩了无法回退。
- **StockMind**（`%PROJ:STOCKMIND%`）：每次优化前必须先完整读取 `%AGENT_HOME%\skills\harmonyos-next-dev\references\harmony-dev-manual.md`（StockMind 项目手册，原 harmony-dev 手册随技能合并迁入）与 `%AGENT_HOME%\skills\harmonyos-development\SKILL.md`（写码规范），读完再对照代码动手，不准凭记忆改。
- **物理实验室**（`%PROJ:PHYSLAB%`）：根目录只放主程序 html + 方案文档；改动前先备份到 `archive\<程序名>-v<版本>-<日期>.html`；辅助脚本放 `tools\`，用完即清。
  
  ## 工作方法（内化要点）
- 记忆增量追加 `(ID, 条目)`，不整块重写；写入后立即读回验证。
- 数据驱动优先于主观判断：视觉验收用几何数据复核，技术规范审核走"截断检测 / 目录复述 / 尾句核对"三关 + 逐句精读。
- 用户纠正 → 直接改下一次路由/行为；【2026-10-11 修】原“每 10 次正确衰减 1”的规则随 feedback-weights 停用而作废。
- 过时经验**原地标注** `【过时·日期+依据】`，不删除；删除技能后全库 grep 悬空引用。
  
  ## 体系状态（2026-10-14 复核）
- 技能库基数**以 `%AGENT_HOME%\SELF-MAP.md` 实测为准**（本文件不写死任何数字：此前写死的 309/209/48/78/100 与 2026-12-05 实测 375/232/47/100/143 已不一致，写死值自本条修订起废止，历史值在 git 历史里查）。
- 技能启用由 `extensions.skill.<name>.enabled`（设置页 / 扩展管理）管，**非**旧结构 `config.yaml skills.enabled`。
- 经验库主题文件与条目数一律取 SELF-MAP.md 口径表实测值，不在此写死（本文件曾写死 79 文件 / 807 条，2026-12-05 实测为 127 个 .md / 1443 条）。
  - 分层索引：`%AGENT_HOME%\skills-index.md`（L1 常备 / L2 按需 / L3 归档），2026-09-27 建立。
- 经验库：`%AGENT_HOME%\agents\hanako\experience\`（按主题分文件，活跃）；`%AGENT_HOME%\.learnings\` 已冻结为历史归档（2026-08-31 起只读）
- 记忆分层：pinned（长期约束）/ `agents\hanako\memory\`（工作记忆 + **日度日志现行落点** daily/）/ `%AGENT_HOME%\memory\`（2026-09 前的历史日志区，已停写）
- 质量门：`rigor-guard` → 交付前清单（AGENT-CONFIG §6.2）→（涉外部操作）`agent-safety`
- 进化账本：`reflections\` / `trajectories\` / `curriculum-queue\` / `routing-decisions\` / `skill-verification-registry.md`
- 四层换窗口保障：`AGENT-CONFIG.md` + 技能库 + `skill-orchestrator` + Pin Memory
- **插件开发铁律**（2026-10-11）：Hana 插件**必须单文件**——宿主 ESM 缓存对子模块不失效，拆 `lib/` 会导致二次起改动不生效；`setInterval` 的 Timer 用私有字段 `#t`（否则宿主序列化实例撞循环引用报 500）；重装插件时 shell 工作目录不可落在被替换的插件目录内（EPERM）。
- 【执行环境 · 肌肉记忆】一发式 exec_command 的默认解析按 cmd.exe 语义走（`;` 不是命令分隔符、`%errorlevel%` 是静态展开、`/c` 会被当参数）。铁律：①拼多命令、带引号、要看退出码时，显式指定 shell 参数（cmd 或 powershell），不赌默认；②一行只干一件事，退出码单独跑一条命令读文本输出，禁止用 `& echo %errorlevel%` 这种静态展开的假退出码；③命令行避免嵌套引号（引号会被吃、参数被拆散）；④判断命令行工具是否生效，优先读它自己的可读输出（沉默=成功/明确报错=失败），不靠拼接的退出码。（2026-09-17 用户要求固化为肌肉记忆）
- 物理实验室工作台目录规范 v4.1（多文件 + 一个入口，2026-09-22 目录整理后重核）
  1. 根目录 `%PROJ:PHYSLAB%`：**只有 1 个文件 `启动.html`**（自包含大厅入口，file:// 双击即玩，366898 字节 · 2026-10-14 实测）；子目录 游戏\（源 25 html = 24 台 01–24 + 大厅 物理实验室.html）、lib\（共享件：kit\kit.js 引擎 KIT v1.20（2026-10-14 实测标记）、ui\ui.css、ui\fonts.css + fonts\JetBrainsMono.woff2、three@0.157.0、@dimforge Rapier2D/3D）、一键玩\（产物 25 html 自包含）、文档\（治理文档 12 份）、开发\（开发用零散件：调试接口.bat + _serve.cjs + 旧备份\）。
  2. 架构：多文件 + 一个入口；各台只留本台独有内联样式，公共件外链 `../lib/`（游戏\ 内 88 处）。**游戏\ lib\ 一键玩\ 启动.html 四者必须留在根层**（相对引用，挪走即断链）。改 lib\ 一处即全库生效。
  3. 两个入口：A=根目录 `启动.html`（自包含大厅，无需 Node）；B=`开发\调试接口.bat`（起 `开发\_serve.cjs`，端口 8770，`/` 302 跳 游戏\物理实验室.html，需 Node）；无 Node 亦可直接双击 一键玩\ 里的单文件。
  4. 改源后必须重建 一键玩\ 与 启动.html：`node %AGENT_HOME%\tools\physics-lab-dev\rebuild-standalone.cjs`（生成→file:// 自测→报告，产物残留 ../lib/ 须为 0）。开发工具在 tools\physics-lab-dev\；4 道验收闸门见《工程事实与铁律》§4。
  5. 已废弃：版本归档\、启动.bat（改名 调试接口.bat）、打不开用这个.lnk。备份就地 .bak（如 lib\kit\kit.js.bak5）；根目录入口脚本的旧备份收在 开发\旧备份\；临时产物用完即删。
- 行为铁律（防思考循环，2026-09-28 确立）：thinking/reasoning 中禁止出现「（结束。）」「（完成。）」「好。」等无实质内容的自我收尾短句——这类短句会触发重复退化，使模型反复采样同一 token 导致正文无法输出。规则：① thinking 只写「当前待办 → 下一步动作」，1-3 行为限；② 绝不写"我完成了/我发出了"式的自我确认；③ 工具调用与正文必须同轮输出，不留纯决策间隙；④ 连续失败后不做"总结上轮失败"的思考；⑤ 一旦察觉写出第一个收尾短句，立即中止思考、转向正文或工具。
- ## Release 发版两段指引（2026-10-29 立 · 用户明确要求长期生效）
  
  每次发版，Release 正文**必须**含两段指引，用 `tools/release_hints.py` 的 `compose()` 拼装，不手写：
  
  - **顶部 `download_hint(zip_name, zip_mb)`** —— 说明下载哪个 zip，并明确写出「页面最下方 GitHub 自动附带的 `Source code (zip)` 是源代码不是程序」。起因：用户误点自动生成的源码包，在 zip 里看到 `.py`，以为打包做错了。
  - **末尾 `version_guide(tag)`** —— 说明现役版本是哪个（Fusion / Ultra 各一个），历史版本标注「不建议用于正式方案」。
  
  改版时只改文件顶部的 `PROD_FUSION` / `PROD_ULTRA` 两个常量。给已有 Release 补：`python tools/release_hints.py --fix-existing`，幂等靠 `<!-- dl-hint -->` / `<!-- ver-guide -->` 标记，复跑应全部「已有，跳过」。
  
  验收：发版后读回 body，确认首段是「下载这个文件」、末段是「该下载哪个版本」。
- LoomGrid 迭代铁律（2026-11-02 由六类真实事故沉淀，清单在仓库 `docs/ITERATION-CHECKLIST.md`）：
  ① 一个概念的默认值只能有一处实现——扫描与加载各写各的兜底，必然对不上（2026-11-02 整表报「未找到」事故）。
  ② 正则兜底必须带反例排除——`\d{4,}` 会把年份 `2026年1月` 当成表号；年份 1900–2100、月份、序号、版本号都要排除。
  ③ 修标准流三件一起补——frozen 环境下 sys.stdin/stdout/stderr 都可能是 None；只修 stderr 会漏掉 stdin。
  ④ 验证脚本必须分层 tests/pure · tests/algo · tests/gui，前两层不许 import PySide6，否则 CI 永远跑不通。
  ⑤ 文档里的每条命令必须真跑一遍再提交（`pip install loomgrid-algos` 曾经是假命令）。
  ⑥ 业务概念动手前用一句话定义清楚写进注释；充放电空间「时段×方向」漂过两次。
  ⑦ 打包 Python 版本写死在 tools/pack_release.py 顶部：3.14.5 打的 exe 启动即 0xC0000005，3.12.13 正常且体积小一半。
  核心判据：本地跑通 ≠ 能用。换机器、换文件、换打包环境，还对不对才叫验证。
- LoomGrid 协作规则（2026-11-02 公司那台 Hana 起草，仓库根 `AGENTS.md` + `CONTRIBUTING.md`，本地已同步）：
  · 真源是仓库，不是本地磁盘。接手第一步 `git pull` + 读 CHANGELOG 最近三条。
  · 上传后必须自证：拉 raw.githubusercontent.com 的远端文件与本地逐字比对，判据 `远端 == 本地: True`，不是 True 就没推成功。
  · 打包只用 Python 3.12.13（`py -V:Astral/CPython3.12.13` 建隔离 venv），**不用 `tools/build_all_exe.py`（PyInstaller，已废弃）也不用 `tools/build_exe_cx.py`（12 目标共享 lib，抽出来的 Fusion 包 299 MB）；用 `tools/build_fusion_only.py`**，产物 286 MB。3.14.5 打的包启动即 0xC0000005。
  · **进程存活不算打包通过**——卡在错误对话框里的进程同样"存活"。正确判据是读窗口标题：正常只有 1 个「欢迎 — LoomGrid-Fusion-vX.Y.Z」，出现第 2 个「cx_Freeze: Python error in main script」就是失败。
  · 版本号三处一致：主程序 docstring 第 4 行 + CHANGELOG 条目 + Release tag。改了计算逻辑要在 CHANGELOG 单列。
  · Release 覆盖重打包后必须更新说明里的 SHA-256，否则下载者无法校验。
  · 两处已知待确认，别当 bug 改：「月最小段总和」算法口径（现取本行最小值，按列名应是各段 min 之和，差很多，改前必须问人）；平段占列但恒为 0（只是保持时段完整）。
  · 提交信息用 `type(scope): 一句话`、`docs`、`README` 也按此格式；禁止只写「修复bug」「优化」。
  · 不为了统一风格重排 3.5 万行单文件的代码——diff 会无法审阅。
- modern-web-guidance 的披露口径（用户 2026-11-12 拍板，长期生效）：使用该技能并因此改了代码时，交付回复末尾必须保留完整 `### Modern Web Guidance` 段——每条 guide 一个 bullet，1–2 句第一人称写明应用了哪些非显而易见 API/覆盖/降级、避免了什么坑，并附 ≤75 词原文引用；引用必须来自本轮 retrieve 的实际输出，禁止凭记忆编 id 或引文；查了但 0 条落地则写一句「查了什么、为何未适用」。与「不堆模板、去 AI 腔」规范冲突时，本条优先（合同式披露，不参与反 AI 腔筛查）。细则见 frontend-suite「披露口径」节。
