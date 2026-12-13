# 行为模式（Patterns · 25 条场景剧本）

> 来源：HIG Patterns 域全部 25 页（2026-10-16 采集；原文 `reports/raw/04-hig-patterns-*.md`）。
> 用法：设计涉及具体场景（搜索/加载/引导/支付/播放/通知…）时，查对应条目再动手。

## 流程类

### 引导 Onboarding
- 教人用互动（"Teach through interactivity"）：能动手就别只看；提供安全的试错环境。
- **上下文提示集合 > 单一长流程**（TipKit；一次一个动作聚焦学习）；必要前置流程要 "brief, enjoyable"。
- 可选教程：可跳过、不重复弹、后续可找回；**先让人体验再要评分/购买**；非必要设置推迟（给好默认值）。

### 加载 Loading
- "**Show something as soon as possible.**"——空白等待会被当成故障；先占位后替换。
- 后台加载不挡操作；长加载给内容看（提示/技巧，估时准确）。
- determinate（知时长）vs indeterminate（不知时长）按实际选。

### 启动 Launching
- "**Launch instantly.**"（等待至多几秒）；启动屏与首屏**几乎一致**（防闪烁）、**不放文字**（不本地化）、**不做品牌**（"not a branding opportunity"）。
- **恢复上次状态**（滚动位置、窗口状态精确恢复）。

### 模态 Modality
- 只在明确收益（聚焦/决策）时用；"**keep modal tasks simple, short, and streamlined**"。
- 避免"app 中的 app"；**一次只一个模态**（绝不两个 alert 同屏）；必须显眼的关闭方式；关闭会丢数据先确认；标题说明任务。

### 全屏 Going Full Screen
- 不编程调整窗口尺寸；全屏中核心功能可及；离开自动暂停。
- "**Let people choose when to exit full-screen mode.**"

### 多任务 Multitasking
- 切换离开时**暂停需要注意力的活动**（游戏/媒体自动暂停，回来续上）；后台完成用户发起的任务。
- 通知克制；平滑响应音频中断。

## 交互类

### 搜索 Searching
- 搜索重要就给主位置；"**make your app's content searchable through a single location**"；**清晰显示当前范围**。
- 建议（recent + predictive）；**隐私考虑**（历史可能被他人看到、提供清除）；Spotlight 可索引。

### 撤销与重做 Undo and Redo
- **可预测**（菜单标签写清动作："Undo Typing"/"Redo Bold"）；**展示结果**（撤销影响屏幕外内容时滚动到恢复处）。
- 多次撤销不设必要限制；标准方式优先（⌘Z / ⇧⌘Z / 三指滑动 / 摇动）；**别重定义标准手势**。

### 反馈 Feedback
- **多通道**（颜色+文字+声音+触觉——静音/走神/VoiceOver 场景都能收到）。
- 警告边界：**意外且不可逆**才警告；预期内结果不警告（"the Finder doesn't warn every time they throw away a file"）；一般动作成功无需提示（"they only need to know when it doesn't"）。
- Alerts 只给关键且可操作信息（"match the importance of the information to the level of interruption"）。

### 数据输入 Entering Data
- "**Get information from the system whenever possible.**"；"**When possible, offer choices instead of requiring text entry.**"
- 清晰说明所需（placeholder + 说明 label + 合理预填）；**密码永不预填**；动态验证；必填齐备前不得前进。

### 拖放 Drag and Drop
- 尽量全站支持；**必须提供替代方式**（菜单命令 / 无障碍拖放 API）。
- move vs copy 判定：**同容器 = move，跨容器 = copy**；支持撤销；多保真版本（高保真在前）。

## 系统类

### 设置 Settings
- "**默认设置即最佳体验**"（为最多人服务）；**最小化设置数量**；不问可自动获取的信息；**尊重系统级设置、不重复实现**。
- 任务相关选项**就地提供**（"disconnects it from its context"）；设置窗口恢复上次面板。

### 账户管理 Managing Accounts
- "**Delay sign-in for as long as possible.**"（先用再登）；标具体认证方式（"Sign In with Face ID" 而非泛泛 "Sign In"）；passkey 优先。
- **账户删除**：应用内可发起；应用内外体验一致；说明完成时间并通知；说明订阅计费影响。

### 通知管理 Managing Notifications
- "**Build trust by accurately representing the urgency of each notification.**"
- Time Sensitive **仅当下相关**（"happening now or within an hour"）；**永不用于营销**；营销须明确许可。

### 文件管理 File Management
- **自动保存**（"avoid making people take an explicit action to save"）；扩展名默认隐藏可查看；Quick Look 预览。

### 评分与评论 Ratings and Reviews
- **只在展示参与后请求**（"Avoid asking on first launch or during onboarding"——过早请求更易得差评）。
- 不打断任务；**不耐烦扰**（间隔 ≥1-2 周 + 新参与证据）；系统弹窗限制 **3 次 / 365 天**。

### 打印 Printing
- 可发现（File 菜单 / action sheet）；用系统打印视图；选项依赖清晰（双面 → 透明胶片变灰）；可预览。

## 媒体类

### 音频 Playing Audio
- 尊重静音模式；耳机连接自动路由、断开立即暂停；"**Adjust levels automatically — don't adjust the overall volume**"。
- 中断处理：resumable（电话）→ 恢复；nonresumable → 不恢复；重复音效**随机化音高/音量**；编码 **64 kbps HE-AAC**。

### 视频 Playing Video
- 系统播放器优先；**原始宽高比**（勿内边距）；黑屏过渡 + 立即播放 + **自动恢复**（不询问"是否继续"）。
- logo/覆盖：小、不抢戏、SDR 半透明（防烧屏）；**交互覆盖延迟 ≥0.5s**；缩略图轨道 **160px 宽**；短片 **≤30s**；海报图别像控件。

### 触觉 Playing Haptics
- 标准类型按语义用（勿挪用）；**一致因果**（同一触觉 = 同一意义）；与视听协调。
- 避免过度（"the best haptic experience is one people may not be conscious of, but miss when it's turned off"）；**可关闭**。
- 九种标准类型：Notification / Up / Down / Success / Failure / Retry / Start / Stop / Click。

### 直播 Live-Viewing Apps
- 直播内容突出首屏；"**Let people tap once — or not at all — to start playback**"；在播显示进度；换台即时视觉反馈。

### 训练 Workouts
- 训练会话持续显示有用数据 + 控制（lap/interval 标记）；不相关内容排除；活跃训练 distinct 视觉。

## 其他

### 图表 Charting Data
- "**Use a chart when you want to highlight important information about a dataset**"；抵制塞满数据；**每张图必须无障碍**（描述性标题不能替代无障碍标签）。
- 同一数据的多视图用**同一图表类型与颜色、标注、布局**。

### 协作与分享 Collaboration
- Share 按钮放便利位置；权限摘要短句（"Only invited people can edit"）；协作开始后**突出 Collaboration 按钮**。

### 帮助 Offering Help
- 上下文相关、需要时出现；tooltip **60-75 字符**上限、sentence case、可给状态相关变体。
