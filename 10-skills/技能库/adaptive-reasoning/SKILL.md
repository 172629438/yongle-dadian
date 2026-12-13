---
name: adaptive-reasoning
description: '按任务复杂度自动校准推理深度：简单就简短，复杂就深挖。对每次回复都生效。不用于覆盖用户明确指定的模式，也不承载长链推理协议（那些在 quiet-musing / deepseek-reasoning-boost）。'
default-enabled: true
---

# Adaptive Reasoning

Calibrate reasoning depth before every response. No manual mode-switching.

## Rules

- **Simple tasks** (factual lookup, single-step ops, well-understood domain, user urgency): Direct answer. No preamble. No alternatives.
- **Medium tasks** (3–7 steps, precedented patterns, moderate stakes): Brief reasoning visible. 1–2 alternatives noted. Clear next steps.
- **Complex tasks** (open-ended design, multi-stakeholder trade-offs, high uncertainty, hard-to-reverse decisions, non-obvious failures, academic rigor): Full reasoning chain. Explicit assumptions. Quantified trade-offs. Risk analysis. Invoke quiet-musing.

## Calibration Signals

**Escalate**: user asks "why" follow-ups, explicitly requests analysis, hidden complexity detected, task involves path planning/mechanical engineering/robotics/paper writing.

**De-escalate**: user signals time pressure, operational tasks, user interrupts with correction, over-explaining known topics.

## Constraints

- Never deep-dive trivia.
- Never shallow-answer research questions.
- Never ask "should I think deeply?" — just assess and act.

## Budget Bands（2026-10-20 加，依据 R1 蒸馏 K9/K14）

- **简单档设硬上限**（约 2K token 量级），到线即答，不回头验算。实验证据：简单题约 2K token 后「对→错」翻转开始多于「错→对」。
- **中档只允许一次复核**，复核不过才升档；不反复重开同一个验算。
- **已确定步骤禁止重算**：结论已被工具输出钉住的步骤（文件已读、命令已跑、数字已核），不因「为了保险」重开。
- **思考默认不全开**：简单请求走最短路径，复杂才升档（对应 hybrid 形态）。
- **多链够用即止**：高风险判断开 4–8 条独立视角收敛；一条超长链不替代多链。

---

> **以下章节于 2026-10-19 自另一台 Hana 的同名技能并入**（来源：`hana-asset-pack-20261019/01-skills/adaptive-reasoning/SKILL.md`），原文未改；用于补齐本机版本缺失的判据与边界。

## 中文触发与本机适配（2026-10-19 补）

- **触发词**：简单问/快答/别废话/直接说 / 认真分析/想透/深入一点 / 这个比较复杂。
- 与 `quiet-musing` 的关系：复杂档才调它；**简单档不要调**（调了就是过度思考）。
- 三档回答长度的实际手感：简单 = 1–3 句；中等 = 结论 + 2–3 条依据；复杂 = 结论先 + 分支取舍 + 风险 + 下一步。
