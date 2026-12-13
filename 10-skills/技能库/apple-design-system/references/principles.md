# 设计原则（8 条 · WWDC26 重建版）

> 来源：HIG "Design principles"（2026-06-08 重引入）+ WWDC26-250「Principles of great design」全文。
> 用法：动手前选 1-2 条做上位约束；每条子原则都可直接当检查项。

## 1. Make something meaningful（做出有意义的东西）

- **Create value**："The best designs reflect a constant orientation toward what makes a product genuinely useful."——每个阶段问：产品是为什么的？设计服务了它吗？
- **Keep focused**：优先最重要的功能，对齐用户的使用方式；用途清晰的产品更能帮人达成目标。
- **Find new ways to solve the problem**：调研现有方案，避免复刻；定义你的产品凭什么不同。

## 2. Let people do things their own way（让人按自己的方式做事）

- **Stay out of the way**：尽量直接把人带到任务与内容面前；最好的设计不打扰、需要时出现。
- **Give people the freedom to explore**：不被锁进特定流或模式；必须引导时，让跳过/退出容易。
- **Help people recover from mistakes**：把宽容写进设计；从意外中恢复不应耗费时间或成果。

## 3. Act in people's best interest（以用户利益为先）

- **Be fully transparent**：请求权限时给清晰理由；收集数据时说明范围与用途。
- **Keep information safe**：只收功能必需的；预判可能的滥用与伤害。
- （WWDC26 金句："Privacy is a human right. Responsible interfaces wait for the right moment to ask for personal data."）
- **AI 场景三条落地判据**（HIG Generative AI 页）：① 披露 AI 使用（"Never trick someone into thinking they're interacting with content authored by a human"）；② 幻觉预警（明示可能出错 + 约束生成范围）；③ 不可逆任务先确认再代做。完整责任框架 → `technologies.md`。

## 4. Build on what people know（基于已知建构）

- **Use concepts that people know**：借现实世界与软件经验，让界面熟悉直觉。
- **Keep visuals and interactions consistent**：元素定了行为/外观，全站一致；"看起来一样的，行为应一样"。
- **Provide clear feedback**：控件可用性、内容变化、警告与选择，用系统惯例表达。

## 5. Adapt to diverse contexts and needs（适配多元情境）

- **Design for everyone**：无障碍从第一天做起。
- **Preserve a person's context**：内容与控件在稳定的、可预期的位置；自然动画做过渡。
- **Consider a variety of input methods**：语音、触控、键盘……（各通道细则 → `inputs.md`）
- **Approach every platform with intention**：支持的每个平台都同样认真。

## 6. Be clear and direct（清晰直接）

- **Include just what's necessary**："Simplicity isn't minimalism. Aim for a focused, useful experience."——重要的靠近，其余退场。
- **Be concise**：找到最简说法，往往最普适。
- **Establish hierarchy**：形态与功能易于识别；优先可认的控件与一致的结构。

## 7. Care about every detail（细节至上）

- **Quality sets the tone**："Be deliberate with each decision… stunning visuals, smooth animations, precise wording, thoughtful audio."
- **Experiment and iterate**：早原型、试新法、敢丢弃。
- **Maintain your craft**：发布不是终点；让界面持续跟上平台能力。

## 8. Make it human（人性化）

- **Identify the emotion you want to inspire**：健身 app 激励、冥想 app 安抚、游戏令人兴奋——先知道想要什么感觉。
- **Create defining moments**：从按钮到错误信息，每个时刻都可以有性格。
- **Don't mistake delight for decoration**：别让"追求愉悦"挡住产品的核心用途。
- **Consider the whole**："Delight emerges as the sum of the consideration that you put into your product."

---

## WWDC26-250 口语化展开（金句摘录）

- "For us at Apple, **design is making something with intention**."
- "Every feature you add to your product asks something of the person using it. It asks for **their time, their attention, and their trust.**"
- Agency：犯错时"offer forgiveness"——易撤销；破坏性操作前 double-check；"use interruptions carefully, and only when someone is about to make a big mistake."
- Familiarity："The trick to metaphors, is making sure they aren't too literal or abstract."（垃圾桶=删除的强隐喻，不要挪用）
- Simplicity："When we say simple, we don't mean minimal."；"In a simple interface, every element earns its place."；"You'll know you've arrived at simplicity when you have exactly enough."
- Craft："Craft is the attention to detail that tells people you really care."；"Craft comes from iteration"；"Great design has longevity."
- Delight："The way to make a design delightful isn't by adding confetti."

## 哲学宪法（三个人 · 精华条目）

**Dieter Rams（根系 · 十原则）**
- Useful 含信任："A spring that settles without lying about mass is usefulness."
- Honest："do not costume latency as delight."（不为延迟化装成愉悦）
- Thorough to the last detail：细节是**政策**不是抛光——同一标准必须落到每个层（选择性细致读作不一致）。
- As little design as possible：检验法——"再删一件会破坏理解或信任吗？会则停。"

**Steve Jobs（魂）**
- "Design is not just what it looks like and feels like. **Design is how it works.**"（NYT Magazine, 2003-11-30）

**Jony Ive（言）**
- "Simplicity is not the absence of clutter… Simplicity is somehow essentially describing the purpose and place of an object and product."
- "…you just keep on going and going until you get to the point where you go, 'Yeah, well, of course.' Where there's **no rational alternative**."（简单的终点是没有合理替代）
- "What we make testifies who we are. People can sense care and can sense carelessness."
- "Making the solution seem so completely inevitable and obvious, so uncontrived and natural — it's so hard!"
- 责任条款："Even if you're innocent in your intention, if you're involved in something that has poor consequences, you need to own it."

---

## 附录 · 官方检查清单（WWDC 转录提炼 · 2026-10-16）

> 完整原文见 `projects/distill-opus55-apple-20261016/reports/raw/05-wwdc-*-transcript.md`（15 场、含时间戳）。

- **Quality = Care 双镜头问句**（WWDC18-801）：评审任何界面时用两个镜头各问一遍——"质量"镜头与"care"镜头；答不出 = 工艺缺位。
- **Wayfinding 五问 + 逐屏检查法**（WWDC17-802）：我在哪 / 去哪 / 找到什么 / 附近有什么 / 怎么出去；配"让新人使用并解释"的测试法。
- **Feedback 四问 + 防错优先 + 推断意图**（WWDC17-802）：反馈清单四问；原则是"能防错就别报错""能推断意图就别问"。
- **导航层级三原则**（WWDC22-10001）：tab = 平级层级（不代表动作）；被导航到的区段保持可见（持久性）；push vs modal 三场景判据。
- **多模态反馈三原则**（WWDC19-810）：causality（因果清晰）/ harmony（声光触**同帧**对齐）/ utility（克制——"It is often a good idea not to add sound in haptics."）。
- **通知设计三件套**（WWDC18-806）："attention is precious"（注意力尊重）；**传递路线双轨**——被动内容直投通知中心（quiet、不打断），即时/紧急才请求锁屏；主题级细粒度控制（长期主义：刷量换来的是一键全关）。
- **声音设计法**（WWDC17-803'17）：设计三问（essence / emotion / aesthetics）+ 听场景三问；**声音塑形触觉**（sharp 声音 → 感知触感更 sharp）——与 810 同帧互补。
- **包容性设计四阶段**（WWDC21-10304）：ideate → design/develop → test → release & beyond（构思 → 设计开发 → 测试 → 发布与之后）；测试纪律：多元团队 + 辅助技术入测试计划。
- **包容性五实践**（WWDC21-10275）：Tell diverse stories / Avoid stereotypes / Adopt accessibility / Localize for culture / Use color mindfully——与四阶段互补（"做什么" × "何时做"）。
- **空间设计四支柱**（WWDC23-10072，visionOS 任务用）：depth / scale / natural inputs / familiar。
