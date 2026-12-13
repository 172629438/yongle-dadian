---
name: offensive-vuln-classes
description: "漏洞类型教学课程：栈/堆溢出、UAF、整数溢出、格式化字符串、类型混淆、竞态，配真实 CVE 案例。用于学习或讲授漏洞类型、研究特定 CVE 模式、构建漏洞开发知识。"
---

# SKILL: Week 1: Vulnerability Classes with Real-World Examples

## Metadata
- **Skill Name**: vulnerability-classes
- **Folder**: offensive-vuln-classes
- **Source**: https://github.com/SnailSploit/offensive-checklist/blob/main/1-vulnerability-classes.md

## Description
Exploit development curriculum covering core vulnerability classes with real-world CVE case studies: stack/heap buffer overflows, use-after-free, integer overflows, format strings, type confusion, and race conditions. Use when learning or teaching vuln classes, researching specific CVE patterns, or building exploit dev knowledge.

## Trigger Phrases
Use this skill when the conversation involves any of:
`vulnerability classes, buffer overflow, use-after-free, UAF, heap overflow, stack overflow, type confusion, integer overflow, format string, memory corruption, CVE case study, exploit development, Day 1-7`

## Instructions for Claude

When this skill is active:
1. Load and apply the full methodology below as your operational checklist
2. Follow steps in order unless the user specifies otherwise
3. For each technique, consider applicability to the current target/context
4. Track which checklist items have been completed
5. Suggest next steps based on findings

---

## Full Methodology

# Week 1: Vulnerability Classes with Real-World Examples

## Course Overview

_created by AnotherOne from @Pwn3rzs Telegram channel_.

This document is Week 1 of a multi‑week exploit development course, focusing on core vulnerability classes and real‑world exploitation context.

Next Week we'll focus on using fuzzing to identify new vulnerabilites and in week 3 we'll focus on using patch diffing to find n-days

## 分册导航（正文已拆到 references，按需读取）

本技能正文原为整篇课程，体量过大无法一次载入。这里只保留作业入口；
执行时按下面的索引读取对应分册，一次读一册，不必全读。

| 分册 | 文件 |
|---|---|
| Day 1 Memory Corruption Fundamentals | `references/01-memory-corruption-fundamentals.md` |
| Day 2 Logic Vulnerabilities and Race Conditions | `references/02-logic-vulnerabilities-and-race-condition.md` |
| Day 3 Type Confusion, Integer, Parser Vulnerabilities | `references/03-type-confusion-integer-parser-vulnerabil.md` |
| Day 4 Format String and Injection Vulnerabilities | `references/04-format-string-and-injection-vulnerabilit.md` |
| Day 5 Drivers, Filesystems, and Boot Vulnerabilities | `references/05-drivers-filesystems-and-boot-vulnerabili.md` |
| Day 6 Impact Assessment and Vulnerability Classification | `references/06-impact-assessment-and-vulnerability-clas.md` |
| Day 7 Capstone Project — Recent Vulnerability Triage and PoC Validation | `references/07-capstone-project-recent-vulnerability-tr.md` |

读取方式：`read` 对应 references 文件。若只需某一小节，先用 grep 在该分册内定位标题再读区间。
