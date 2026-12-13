---
name: offensive-fuzzing-course
description: "漏洞开发课程第 2 周：模糊测试方法论——目标选择、语料生成、AFL++/libFuzzer 覆盖率引导、结构化 fuzzing、崩溃分诊与去重。用于搭建 fuzz 战役与选 harness 策略。"
---

# SKILL: Week 2: Finding Vulnerabilities Through Fuzzing

## Metadata
- **Skill Name**: fuzzing-course
- **Folder**: offensive-fuzzing-course
- **Source**: https://github.com/SnailSploit/offensive-checklist/blob/main/2-fuzzing.md

## Description
Week 2 of the exploit development curriculum. Covers fuzzing methodology: target selection, corpus generation, coverage-guided fuzzing with AFL++/libFuzzer, structured fuzzing, and triage/deduplication. Use when setting up fuzz campaigns, selecting harness strategies, or triaging fuzzer output.

## Trigger Phrases
Use this skill when the conversation involves any of:
`fuzzing curriculum, AFL++, libFuzzer, coverage-guided fuzzing, corpus generation, harness, fuzz target, mutation, triage, crash dedup, week 2, exploit dev course`

## Instructions for Claude

When this skill is active:
1. Load and apply the full methodology below as your operational checklist
2. Follow steps in order unless the user specifies otherwise
3. For each technique, consider applicability to the current target/context
4. Track which checklist items have been completed
5. Suggest next steps based on findings

---

## Full Methodology

# Week 2: Finding Vulnerabilities Through Fuzzing

## Overview

_created by AnotherOne from @Pwn3rzs Telegram channel_.

This document is Week 2 of a multi‑week exploit development course, focusing on discovering vulnerabilities through fuzzing techniques and analyzing the crashes to determine exploitability.

Last week we studied vulnerability classes through real-world examples. This week we'll learn to find these vulnerabilities ourselves using fuzzing - the automated technique that has discovered thousands of critical security bugs in production software.

Fuzzing can feel a bit front‑loaded: you may spend time wiring harnesses and running campaigns without immediately finding exciting new bugs, especially on hardened or well‑tested targets. That’s normal, and it's one reason the next week on patch diffing often feels more directly "practical" — many companies already run large fuzzing setups and need people who can understand and exploit the bugs those systems uncover. Still, working through this week is important: it teaches you how fuzzers actually discover real vulnerabilities, so when you later triage crashes or study patches, you'll have a solid intuition for how those bugs were found and how to reproduce them.

### Prerequisites

Before starting this week, ensure you have:

- A Linux virtual machine (Ubuntu 24.04 recommended) with at least 8GB RAM and 8 cpu cores
- Basic understanding of C/C++ programming
- Familiarity with command-line tools and debugging (GDB basics)
- Understanding of memory corruption vulnerabilities (from Week 1)

## 分册导航（正文已拆到 references，按需读取）

本技能正文原为整篇课程，体量过大无法一次载入。这里只保留作业入口；
执行时按下面的索引读取对应分册，一次读一册，不必全读。

| 分册 | 文件 |
|---|---|
| Day 1 Introduction to Fuzzing | `references/01-introduction-to-fuzzing.md` |
| Day 2 Continue Fuzzing with `AFL++` | `references/02-continue-fuzzing-with-afl.md` |
| Day 3 Introduction to Google FuzzTest | `references/03-introduction-to-google-fuzztest.md` |
| Day 4 Introduction to `Honggfuzz` | `references/04-introduction-to-honggfuzz.md` |
| Day 5 Introduction to `Syzkaller` | `references/05-introduction-to-syzkaller.md` |
| Day 6 Crash Analysis and Exploitability Assessment | `references/06-crash-analysis-and-exploitability-assess.md` |
| Day 7 Fuzzing Harness Development and Real-World Campaigns | `references/07-fuzzing-harness-development-and-real-wor.md` |
| Week 2 Capstone Project: The Fuzzing Campaign | `references/02-capstone-project-the-fuzzing-campaign.md` |

读取方式：`read` 对应 references 文件。若只需某一小节，先用 grep 在该分册内定位标题再读区间。
