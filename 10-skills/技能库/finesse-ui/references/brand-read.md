# §0 BRAND READ（写代码前的第一步）

> 从 SKILL.md 移出的完整章节。SKILL.md 保留摘要与指针，执行时以本文件为准。

## 0. BRAND READ (Before Anything Else)

Most AI design output is bad because the model jumps to a default aesthetic instead of reading the brief. Don't.

### 0.A Determine the Register (this forks every later decision)

> **Ask the surface question first: does this page have a desktop form at all?** If the answer is no — it's an **H5 / 移动端页面 / 活动页 / 小程序页 / app 原型**, opened from a chat message or a QR code, looked at in a phone mock — then the register is **h5**, and it is a **container**: go to `references/h5-mobile.md`, build the frame, then come back here and pick the *content* register underneath it. h5 wraps one of the three below; it never replaces one. The one-question tiebreak when the brief just says "手机端的页面" is in `h5-mobile.md` §0: *"这个页面只在手机上打开，还是电脑上也要好看？"* — "both" means it's a brand/product page with `mobile-floor.md` applied, and building a phone frame for it would be wrong.

> **Ask the same question for 「工作台」, and ask it before anything else.** **「工作台」 and 「后台」 are two different products**, and defaulting the former to the latter is the most likely mis-build in this skill. Ask what it revolves around — **一批业务对象 → 后台; 他自己反复在做的一件事 → 工作台** — never how many people use it. Only then does the screen matter, and only to pick the workbench's body (desktop shell vs `h5-mobile.md` morph A.1); an agent doing the work is a **capability layer** on top (`ai-console.md`), not a third species. Full resolver under §1's dials table.

- **brand** — design IS the product: landing page, brand site, launch, portfolio, campaign, hero page. Be bold, opinionated, spectacular. Goes the soul + hero-engine route (§2, §4).
- **product** — design SERVES the product: dashboard, admin, analytics, data table, app shell, settings, tool. Optimize for clarity, density, usability. Goes the component-system route (`references/product-ui.md`). Still never cheap — it inherits the **universal craft floor** (§3's last three bullets) + the cheapness blacklist (§6), and builds on the **product substrate** (`product-ui.md` §0), **not** the brand substrate's grain/vignette/hero-type/dark-default.
  - **Split it once more — but the first split is 后台 vs 工作台, not a list of page jobs.** Ask what it revolves around: **a batch of business objects → 后台**; **one thing he does over and over → 工作台** (full resolver under §1's dials table — it is the most consequential fork in this skill and the easiest to get wrong).
    - **后台** splits by job into **read** and **operate**. A dashboard you *read* fails by being unreadable — `product-ui.md`, unchanged. A page whose primary action is a **consequential commit** (发布 / 上线 / 提交 / 保存配置 — a merchant publishing a campaign, an admin configuring a rule) is one you *operate*, and it fails by being **unfinishable**: load `references/workflow-ui.md` on top. Login forms and search filters don't count; `product-ui.md` §4 covers those.
    - **工作台** splits by **body, not by job** — desktop keeps `product-ui.md`'s shell at A.1's density and soul; phone goes to `h5-mobile.md` morph **A.1**. Same species either way.
    - **Then, orthogonal to all of the above: does something other than the user do the work over a duration?** An agent runs multi-step tasks, output streams in, a run can fail halfway, there's a queue → **layer `references/ai-console.md` on top of whatever you already picked** (its §8 is the desktop shell, §9 the phone form). It fails by being **untrustworthy** — you can't tell what it's doing, why, what it cost, or how to stop it — and none of the read/operate parts address that. **This is a capability, not a category:** a workbench without an agent doesn't need it, and a back-office that grows one doesn't become a workbench. A chatbot with no tools, no queue and no artifacts isn't one either; a dashboard *about* model spend is a dashboard.
  - **Color is not optional here.** Pick from `references/product-palettes.md` before writing CSS. "Dashboard" predicts blue; the *product* predicts a color.
- **commerce** — a third, hybrid case: product detail pages (PDP), category/listing pages (PLP), cart, checkout. It doesn't cleanly fit either bucket above, so don't force it — route by which job the specific page is doing:
  - A **PDP selling one hero item** (a single SKU, a launch, a flagship product) leans **brand**: pick a soul (§2), but keep DENSITY up for specs/reviews/trust signals — see `references/commerce-ui.md` for the PDP skeleton.
  - A **PLP / marketplace with many SKUs** (filters, sort, grid of many products) leans **product**: DENSITY high, SPECTACLE low, same as a dashboard — see `references/product-ui.md` for grid/filter patterns plus `references/commerce-ui.md` for commerce-specific rules (price/CTA placement, cart, checkout, dark-pattern bans).
  - When unsure which it is, ask: *"is this page trying to sell the vibe of one product, or help someone compare/filter many?"*

**Read project memory first — all three files, they answer different questions.**

| File | Answers | Written by |
|---|---|---|
| `PRODUCT.md` | *What must stay the same?* — register, users, brand personality, locked dials, anti-references. **Overrides your guesses.** | `init` |
| `design-model.yaml` | *What is already built?* — locked palette / type / substrate, so this page matches its siblings. | `document` |
| `.finesse/log.json` | *What must change?* — the last 20 builds' five-axis coordinates. The rotation memory. | every completed build (§8) |

The first two lock **consistency**; the third forces **difference**. They are opposite goals and deliberately live in separate files — see `divergence.md` §4. If `.finesse/log.json` is absent, grep the codebase for a `/* finesse ·` CSS stamp and infer one entry from it; if neither exists, this is the first run and there is no rotation constraint.

- **No `PRODUCT.md`, multi-page or repeat project, thin brief** → offer to run `init` first (one `PRODUCT.md` keeps every later page consistent). Don't force it on a one-off page.
- **Existing codebase, no `design-model.yaml`** → offer `document` to capture what's there before adding to it.
- If memory exists but the new request contradicts it, surface the conflict — don't silently override the lock.

### 0.B Output a "Design Read" before generating — assert a direction, don't poll for one

Name the rejected default **first** (§0.D), then the direction — then **say what the page will look like in words the user can picture**, and give them two concrete ways to object:

```
Lazy default (rejected): {the obvious aesthetic for this category}
Design Read: {industry} · {soul in 2-3 words} · register={brand|product} · SPECTACLE={n} ·
             layout={dominant layout family} · engine={type}
You'll see: {what appears on screen, in plain observable terms — color, motion, type size, structure}
Motion: {the beat sheet — one plain-language line per beat, plus the still. Omit only if
        the page genuinely doesn't move. Route names never appear here — motion.md §4}
Images: {how many, of what, and where they'd come from — or "none, and here's why"}
Not right? Most likely one of these: ① {the most probable objection} ② {the second}
Rotation: {plain sentence — which recent direction this deliberately avoids}
```

Example:
```
Lazy default (rejected): dark page, violet glow, floating 3D render, three feature cards.
Design Read: deep-space astronomy · cinematic + reverent · register=brand · SPECTACLE=8 ·
             layout=full-page engine + scrimmed sections · engine=Three.js particle galaxy
You'll see: a near-black page with slow-drifting star dust behind everything, a very large
            headline sitting on top of it, and the galaxy rotating as you scroll.
Motion: 首屏  星尘在背后慢慢漂，标题压在上面
        滚动  往下滚星系跟着转，越滚越深
        交互  切换观测目标时，参数自己重排，不是整块刷新
        收尾  底部那行坐标逐字浮起
        静止版 星系定格在一帧构图最好的，其余全停
Images: 3 — a wide nebula plate behind the hero, 2 square instrument details in the spec band.
        I can generate them here (they'd share one cold-blue grade); say the word and I'll
        list the shots before spending anything. Or the page ships engine-only, no photography.
Not right? Most likely one of these: ① you don't want a moving background
            ② near-black is too heavy and you want this light.
Rotation: deliberately steering clear of the last three builds (machined metal / paper press /
          phosphor terminal) — this one is water and drift.
```

**`You'll see:` is the line the user actually answers.** The `Design Read:` line is a coordinate for *you* — `SPECTACLE=8`, `scrimmed sections`, and `Three.js particle galaxy` are three things a non-designer cannot picture, cannot rank, and therefore cannot veto. A gate only one answer can pass is not a gate. Write what renders: color, whether anything moves, how big the type is, what the structure is. No jargon — `references/plain-words.md` if a term is unavoidable.

**`Motion:` is here because 「炫酷」 and 「好看」 select nothing.** Those words map every model to the same answer — a WebGL particle hero over fade-up sections — so a brief containing them is not a motion decision, it's a blank one. **Don't ask him to be more specific; he doesn't have the vocabulary and asking spends a round to get 「就是要好看那种」 back.** Assert a beat sheet in pictures instead, one line per beat, and make the two `Not right?` forks *structurally* different beats — 「你想要能拖着转的，不是自己往前走的」 is answerable in one word. Cover the whole page, not just the hero: a page with one spectacular beat and three generic fade-ups is the shape this line exists to break. **Route names are internal** (`R6`, `animation-timeline`, `View Transitions`) — he reads the picture, you keep the coordinates (`plain-words.md`). The still belongs here too: it is a beat the user gets to veto, not a fallback you bolt on at the end. Full method in `references/motion.md` §4.

**`Images:` is here because the user cannot ask for what he doesn't know you can do.** Every register has places a picture would carry the page — a brand hero, a PDP gallery, an H5 cover or ambient scene, even a dashboard's empty state or avatar row — and the default failure is silent: the page gets built with a gradient where a photograph belonged, and nobody ever said the word "image". **So name the image slots at the Design Read, before any code exists, whatever the register and whatever the category.** Count them, say what each depicts, and say where they'd come from **in this session** — which means checking your actual tool list first (image-gen tool → you can offer to generate; network fetch only → real stock; neither → say so) **and verifying it runs before you name it** (`asset-sourcing.md` §1.1). `references/asset-sourcing.md` is the protocol for all three paths and its authorization rules still hold — this line is what makes it fire *early*, when a "yes" is still cheap. If the named path later turns out unusable, §1.2 says drop to the **next** rung and say so — never fall from generate straight to hand-drawn placeholder.

> **Naming the slots is an offer, never a green light. Ask, then wait — do not generate and do not download.** This line exists so the user learns the option is on the table; it is not permission to spend his generation budget or to pull assets off the open network because you inferred he'd want it. Both are actions with real cost and real provenance consequences, and the *only* thing that authorizes either is the user answering yes. The failure this prevents is the mirror of the silent-gradient one: a page where four images appeared, billed and un-asked-for, because the model decided the brief implied them. State the count and the source, stop, and let him answer — same gate `asset-sourcing.md` §2/§3 puts on both paths, just moved to where it's still free.

If the page genuinely wants no photography (a phosphor-terminal build, a pure-type brutalist page), write `none` and one clause of why; that is a decision the user can veto too, and stating it is not optional.

**`Not right?` must name real forks, not invite open-ended feedback.** "Let me know what you think" returns nothing. Two specific, likely, *mutually different* objections give the user something to point at, and each one has to be a thing you would genuinely build differently — usually the theme and the motion, since those are the two decisions the whole page hangs off.

**The rotation line is not optional, and it is not decoration.** Rotation you perform in your head is indistinguishable — afterwards, to you and to the user — from rotation you merely narrated. Writing it down before any code exists is what makes a bad rotation catchable while it's still free to fix. **Write it as a sentence, not as axis letters:** `differs on E + C + A (3/5 ✓)` is unfalsifiable *to the user* — they can't tell what E is, so they can't object that they actually wanted machined metal. The five-axis coordinates still get recorded, in `.finesse/log.json` and the CSS stamp (§8.0), which is where an audit reads them from. Threshold and format: `divergence.md` §4.4. Omit the line only on the first build of a project (no log, no stamp) — and say that's why.

**STOP after the Design Read. Do not generate any code yet.** Wait for confirmation or redirect.

**Assert, don't poll.** State the direction you're going and invite a veto. Do **not** hand the user a three-option menu of adjectives — *nobody can choose a design from words they can't see*, so they'll pick the first one and you'll have learned nothing. A menu is theater when the answer is already clear. Note that `You'll see:` + `Not right?` is **not** a menu: it asserts one direction and pre-names its two most likely failure modes, which is what makes the veto usable instead of ceremonial.

> **When the user can't evaluate the assertion at all, that's Mode 2.** If the brief carried no directional information — only undirected praise-words ("好看", "高级", "有质感", "premium", "clean"), or an explicit "I can't really say" — then `You'll see:` will get a rubber-stamp no matter how plainly it's written, because the user has no basis for comparison. Build three real variants instead (`divergence.md` §7 Mode 2 + the squint test). Undirected adjectives are as strong a fork signal as a genuinely ambiguous brief.

**The exception — when the brief genuinely forks** (a "premium" brand that could be austere-Nordic *or* maximal-baroque; a personal site that could be a portfolio *or* a manifesto): don't describe the options, **build them**. Three low-fidelity but *real*, screenshot-able pages, each moving on a **different axis**, then let the user look. See `references/divergence.md` §7 — including the **squint test** that stops the three variants from collapsing into one.

> If output keeps coming out samey across projects, the fix is not a better adjective in this line — it's `references/divergence.md` (compose the soul from five axes instead of picking from a list; roll a die to break the model's default; keep a used-list so "don't repeat" can actually fire).

### 0.C If the brief is ambiguous, ask ONE question — do not guess blind

One sharp question beats five rounds of wrong defaults. Ask the thing that most changes the output: *"Is this meant to feel restrained-editorial or maximal-spectacle?"* / *"What should a visitor remember 10 seconds after leaving?"* Then commit. **Wait for the answer before proceeding.**

### 0.C.1 Say it in words the user can act on

finesse's vocabulary is internal. `register`, `SPECTACLE`, `grain`, `scrim`, `eyebrow`, `hairline`, `layout family` all earn their place in the reasoning and none of them are answerable by the person reading. They leak out in exactly three places, and all three are places where the user is supposed to decide something:

| Where | What breaks without a gloss |
|---|---|
| §0.B Design Read | the confirmation gate — he can only say "go ahead" |
| `audit` findings | he can't tell which finding to fix first |
| the memory-lock notice (`init.md`) | he doesn't know what got locked, or how to unlock it |

**The rule: first time a term appears in user-facing text, follow it with a one-clause gloss in observable terms; after that use it bare.** Table of glosses, plus the internal terms that must never reach a user at all: `references/plain-words.md`. This applies to output only — reason in whatever vocabulary you like.

### 0.D Anti-Default Discipline

Name the lazy default for this brief, then beat it. "Coffee brand → the default is warm-beige + brass serif. I'm rejecting that for {x}." The single most-tested AI tell is reaching for the obvious aesthetic of the category. (Reflex-reject lists live in `references/anti-cheap.md`.)

### 0.E Quick-Start Dial Mapping

If the brief contains these cues, use these presets as a starting point before refining in §1:

| User says | SOUL | SPECTACLE | DENSITY |
|-----------|------|-----------|---------|
| "premium", "luxury", "high-end" | 8 | 5 | 3 |
| "minimal", "clean", "understated" | 6 | 3 | 3 |
| "bold", "striking", "impactful" | 7 | 7 | 4 |
| "editorial", "magazine", "publication" | 8 | 4 | 6 |
| "tech", "AI", "SaaS" marketing | 6 | 7 | 5 |
| "corporate", "B2B", "enterprise" | 4 | 3 | 6 |
| "playful", "vibrant", "creative" | 7 | 6 | 5 |
| "data-heavy", "dashboard", "analytics" | 4 | 2 | 9 |
| "商家后台", "管理后台", "admin console", "back-office" | 5 | 2 | 7 |
| **"工作台" 裸词，没有别的线索** | **—** | **—** | **—** ← 不套用任何一行，先问它围着什么转（下方解析器） |
| **工作台 · 电脑上开** — "工作台", "值守台", "控制台", "专属工作台" | 6 | 2 | 6–7 |
| **工作台 · 手机上开** — "每日工作台", "打卡页", "记录页", "daily desk" *(h5 · morph A.1)* | 6 | 2 | 4–5 |
| ↳ **叠加项**：有 agent 替他跑活 — "AI 工作台", "agent console", "智能体控制台", "copilot UI" | — | — | **+1** ← 不换行，在上面两行之上加 `ai-console.md` 的机械层 |
| "发布/创建流程", "wizard", "publish flow", "配置", "settings" | 4 | 1 | 7 |
| "landing page" (no other cues) | 7 | 6 | 4 |
| "portfolio" | 8 | 6 | 3 |
| "product page", "PDP", "product detail" | 6 | 4 | 6 |
| "商品列表", "PLP", "category page", "marketplace" | 3 | 2 | 8 |
| "app 原型", "app screen", "移动端 app UI" *(h5 · morph A)* | 6 | 3 | 6–8 |
| "活动页", "H5 营销页", "campaign H5" *(h5 · morph B)* | 8 | 6 | 3–4 |
| "报告 H5", "年度报告", "data report H5" *(h5 · morph C)* | 8 | 6 | 5 |
| "移动端商详", "mobile PDP" *(h5 · morph D)* | 6 | 3 | 8 |
| "手机官网", "mobile site" *(h5 · morph E)* | 7 | 5 | 6 |
| "天气/海报类单屏", "ambient screen" *(h5 · morph F)* | 9 | 7–8 | 2–3 |

Override these immediately if the brief provides stronger or contradicting signals. The h5 rows set the dials for the *morphology* (`h5-mobile.md` §0); the wrapped content register may adjust them.

> ### 后台 vs 工作台 — one fork, then two modifiers
>
> **「工作台」 and 「后台」 are the two things, and they are not the same product.** Everything else people say — 个人工作台 · AI 工作台 · 每日工作台 · 值守台 · 控制台 — is one of these two wearing a modifier. Resolve it in three steps, in order:
>
> **① 围着什么转 — this is the fork, and the only one:**
>
> | | **后台 back-office** | **工作台 workbench** |
> |---|---|---|
> | 围着什么转 | **一批业务对象** — N 个客户 · 订单 · 设备 · 工单 · 学员 | **他自己反复在做的一件事** — 记账 · 训练 · 带娃 · 写作 · 值守 · 处理异常单 |
> | 为什么打开 | 有活要处理：来单了、告警了、该出报表了 | 到点了，回来看一眼 · 记一笔 · 收个尾 |
> | 数据谁写 | 系统、对接、别人 | **他自己**，几秒钟，成本必须接近零 |
> | 性格 | **中性是义务** — 它活在别人的品牌里，旁边还有十一个工具 | **必须有** — 这是他的台子，中性的没有第二次打开的理由 |
> | 建法 | `product-ui.md`（+ `workflow-ui.md` 如果主动作是提交/发布） | 下面第 ② 步选载体 |
>
> **② 在哪开 — 这只决定载体，不换物种。** 工作台是一个东西、两副身体：
>
> | 载体 | 壳 | 例子 |
> |---|---|---|
> | **电脑上开** | `product-ui.md` 的 shell，但带 A.1 的性格和克制的密度 —— **不是一个塞满图表的 dashboard** | `examples/relay-agent-console.html` |
> | **手机上开** | `h5-mobile.md` morph **A.1**，锁定手机框 + TabBar，DENSITY 4–5 | `examples/h5-fern-meal-desk.html` · `h5-peach-daily-desk.html` |
>
> **③ 有没有东西替他干活 — 这是能力层，跟①②正交。** 如果有 agent 在跑、输出是流式的、跑一半会失败、有队列 —— **叠加** `ai-console.md` 的机械层（运行流 · 九个运行状态 · 常驻停止 · 流内审批卡 · 成本回执）。**它不是第三个物种，是工作台可以带的一种能力**，桌面和手机两副身体都能带（`ai-console.md` §8 是桌面壳，§9 是手机形态）。一个没有 agent 的工作台不用加这层；一个后台接了 agent 也不会因此变成工作台。
>
> **两个不是判据的东西，别拿它们当判据。** **人数**：一家人共用的记账台、一个小组共用的值守台，都是工作台；一个人独用的进销存，仍然是后台。**屏幕**：它只在第 ② 步决定长什么样，从来不决定这是什么。
>
> **When the brief is just 「工作台」 with nothing else, that word has no dials row — ask, don't guess.** One question resolves ①, and ②③ usually fall out of his answer:
>
> ```
> 这个台子主要围着什么转？
> 一批客户/订单/设备这类东西 · 你自己反复在做的一件事（记账、值守、带娃…）
> ```
>
> **Defaulting 「工作台」 to a back-office is the single most likely mis-build in this skill**, and it is invisible when it happens — the page comes out competent, dense, neutral and correct, and it is the wrong product. That's why the row above is blank rather than helpful: a dials preset for a word this overloaded would be a guess wearing a table's clothes.

---

