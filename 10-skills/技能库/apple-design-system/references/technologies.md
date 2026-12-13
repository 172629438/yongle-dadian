# 技术域（Technologies · 29 项系统集成规则）

> 来源：HIG Technologies 域全部 29 页（2026-10-16 采集；原文 `reports/raw/04-hig-tech-*.md`）。
> 用法：设计涉及系统集成（支付/健康/家居/AI/媒体/身份…）时查对应条目。★★★ = 最高价值页。

## ★★★ 生成式 AI 与机器学习

### Generative AI（责任框架，官方完整版）
- "**Design your experience responsibly.**"——原型容易、全场景健壮难；生成式输入微小变化 → 大不同结果。
- **保持用户控制**：可驳回不想要内容、可 revert/retry；明确标识 AI 的使用位置。
- **明确价值**："Offer generative features when and where they provide clear and specific value"；**非 AI 替代路径**（永远留一条不用 AI 的路）。
- **披露 AI**："**Never trick someone into thinking they're interacting with or viewing content authored by a human**"；遵守地区法规。
- **幻觉管理**：明示可能出错；约束生成范围；避免生成可能误导的事实内容。
- **不可逆 / 敏感任务**：先确认再代做；**精修/回退**就近（Edit/Undo/Retry/Adjust）+ 修正生效有信号。
- **模型选择与隐私**：端侧（隐私/快速/离线）vs 服务端（算力/大上下文）权衡；服务端处理尽量本地、最小化共享、明示保留政策。
- **被阻挡时教练式引导**（"Unable to use that description." + 建议示例）；**对抗性场景全测**（模糊/敏感/越界输入）。
- **延迟设计**（生成慢：加载体验或后台生成；"Finding substitutions for ingredients" 优于 "Processing…"）；**多版本结果**（给选择感）。
- **版权**：避免复刻；策展输入；指示避开特定风格。
- 包容：让用户提供信息而非推断（性别/关系）；跨人群测试。

### Machine Learning
- **显式反馈克制**（"Request explicit feedback only when necessary"——隐式优先）；永远自愿；**选项描述简单直接**（避开 "dislike" 模糊词，写清后果）。
- **收到反馈立即行动并持久化**（"hide it from their view and ensure it doesn't appear elsewhere"——建立反馈信任）。
- **隐式反馈别减少探索机会**（"may worsen it in the long term"）；多信号融合防误读意图。

## ★★★ 商务体验（支付四页）

### Apple Pay
- 支付单报**交易结果**（失败给可修复错误）；只呈现必需信息（礼品卡勿问收货地址）；行项目简短、解释费用与折扣。
- "**Pay [Business_Name]**" 与银行账单一致（中介标两家：Pay [End_Merchant (via Your_Business)]）；授权后可能有额外费用时明示（Amount Pending）；错误消息具体（"Zip code doesn't match city"）。
- **按钮强制规范**：只用 Apple API 生成（勿自制）；不小于其他支付按钮、不滚动可见；标识最小空间 **1/10 高度**、不改动（无阴影/描边/旋转）。

### Wallet
- Pass 更新：只发**需知变更**（登机口变 = 要；客服电话变 = 不要）；"**Never use a change message for marketing**"。
- 正面不堆砌（日期/余额在 header 折叠可见）；**背景与文字对比足够**；设备中立语言（"Slide to view" 在 Watch 无意义）。
- 图像只放视觉内容（**文字用语义字段**、barcode 用 Pass Designer/API）；logo **300×300 PNG/JPEG 不透明底**；**通知去重**（装了关联 app 不重复通知）。
- **订单追踪**：交易自动加订单；履约状态实时更新（Placed / Processing / Ready / Picked Up / Delivered / Issue / Canceled）；**状态描述直接彻底**（Issue/Canceled 说清为什么 + 怎么办）。

### Sign in with Apple
- "**Ask people to sign in only in exchange for value.**"；**延迟登录**；完成后立即欢迎（别拖）。
- **不问密码**；**尊重 private relay**（勿索要真实邮箱）；显示当前登录方式（"Using Sign in with Apple"）。
- 按钮：不小于其他、不滚动可见；**标题 = 按钮高 43%（按钮 = 字号 233%）**；SVG/PDF 矢量优先；附加数据（法定必需 vs 可选）说清。

### Tap to Pay on iPhone
- **作为结账选项常驻**（无论是否启用）；**不让商户等**（每次回前台预热配置）；**金额先定**（tip 等在打开前完成）。
- 尽快处理交易（动画剪短）；授权期进度指示；结果清晰（数字收据 QR/短信）；支付不能完成给替代路径。

## ★★★ 系统生态

### Siri
- 定制回复：**清晰描述性**（"Which soup?" 优于 "Which one?"）；**尽量简洁**（避免重复听时烦躁）；**可语音可视觉双通道**（响应独立成立——AirPods 场景朗读不依赖屏幕）；**包容**（避免特定代词："Who should I send it to?"）。
- **回复中省略 app 名**（系统已归因）；错误具体化（"out of chicken noodle soup" 优于 "can't complete order"）；**以名字称呼 Siri**（别用代词）；保留短语（"Call 911" / "Hey Siri"）。

### HealthKit
- **只在需要时请求健康数据权限**（记录体重时请求，不是启动时）；标准权限屏 + 描述性消息；**健康数据共享只通过系统设置管理**。
- **Activity rings 严格规范**：只用于 Move/Exercise/Stand、只表示单人、**外观永不改变**（无滤镜/改色/改透明度）、不做装饰与品牌；边距 = 外缘 ≥ 环间距。
- Apple Health 图标：只用 Apple 提供版本；**最小留白 1/10 高度**；不当按钮、不改外观。

### HomeKit
- **认知层级**（房间/区域——Siri 语音控制依赖）；**不重复设置**（尊重 Home app 设置）；**不要账户**（HomeKit 优先；云服务可选且延后）。
- 服务命名**避免含位置信息**（"kitchen light" 的 kitchen 会导致语音混乱——建议分配到房间代替）；数据库以 HomeKit 为准。
- 摄像头：**不遮画面**（可补充信息但不覆盖）；双向音频才显示麦克风按钮。

## ★★ 媒体与共享

### SharePlay
- 共享活动：角色独立于座位；让人主动发起模板转换；转换平滑（淡出淡入 + 视觉线索）；**座位 ≥1 米间隔**（5 个空间 Persona 上限）。
- 沉浸变化需 **opt-in**（中途别拉人）；个性化舒适设置（音量/字幕独立）；易离开/重加入。

### AirPlay
- **最高分辨率**（HLS 全分辨率梯度——720p 内容投 4K 会渣）；只串流预期内容；播放中 app 保持功能；**AirPlay 图标右下角**；术语永远作名词。

### Always On
- **隐藏敏感信息**（余额/健康/通知内容必须隐去）；次要内容 dim（突出重要）；**布局稳定**（进出不跳动）；低频微更新；动效优雅过渡到静止。

## ★ 其他（速查表）

| 域 | 关键规则 |
|---|---|
| App Clips | 任务完整可完成（不强迫装全 app）；**不用 web view**；**不强制建账号**；支付用 Apple Pay；不做纯营销 |
| Apple In-App Purchase | 先体验后购买；**显示总价**；系统确认单不改不复制；**取消必须容易**（深层隐藏 = 让人觉得被阻挠） |
| Augmented Reality | 只对有能力的设备提供；全屏让位现实 + 虚拟；写实物体求"以假乱真" |
| CarPlay | 重要内容放**上半屏**；交互与非交互颜色必须区分；**真车多光照测试**；错误在 CarPlay 上报（别让司机拿手机） |
| Game Center | 成就四状态（locked/in-progress/hidden/completed）；挑战 **1-5 分钟、可单人完成**；party codes 8 字符 |
| ID Verifier | "**Ask only for the data you need**"（只要年龄阈值，别要具体生日）；在需要的精确时刻请求 |
| iCloud | 不问"哪些文档留 iCloud"（自动管理）；**尊重存储空间**（存用户创作的，别存可再生的）；删除文档要警告 |
| iMessage Apps | 单一主体验；compact 视图放最常用；贴纸多背景可读 + VoiceOver 替代描述 |
| Live Photos | 调整应用于全帧；分享前预览全内容；与静照可区分（微动提示） |
| Mac Catalyst | Mac idiom 审计；字号用 text styles（别固定）；重要 tab 在 View 菜单可达；自上而下流程 |
| Maps | **聚合重叠点**；Apple logo 保持可见；**不重复信息**；**地点可见性保持**（偏移距离要指回选中点） |
| NFC | 用 "scan"/"hold near" 而非 "tap"/"touch"；避开 NFC/tag 技术词 |
| Photo Editing | **取消编辑要确认**（耗时操作）；不自建顶部工具栏 |
| ResearchKit | **尽早判定资格**；同意书分节易消化；档案页可退出研究 |
| ShazamKit | **尽快停止录音**（隐私）；存识别歌曲到 iCloud 需 opt-in |
| VoiceOver | 所有关键元素替代标签；**可见内容/布局变化时通知**（"their mental map is no longer accurate"）；纯装饰图排除 |
