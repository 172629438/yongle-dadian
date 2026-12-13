---
name: offensive-edr-evasion
description: "EDR 规避清单：用户态/内核态 hook 脱钩、直接系统调用、PPID 伪造、进程注入变体、AMSI 绕过、ETW 打补丁、内存加密、行为规避。用于红队交战中的 EDR 绕过。仅授权测试。"
---

# SKILL: Endpoint Detection and Response

## Metadata
- **Skill Name**: edr-evasion
- **Folder**: offensive-edr-evasion
- **Source**: https://github.com/SnailSploit/offensive-checklist/blob/main/edr.md

## Description
EDR evasion offensive checklist: hook unhooking (user/kernel), direct syscalls, PPID spoofing, process injection variants, AMSI bypass, ETW patching, memory encryption, and behavior-based evasion. Use when planning EDR bypass during red team engagements or researching AV/EDR evasion techniques.

## Trigger Phrases
Use this skill when the conversation involves any of:
`EDR evasion, EDR bypass, hook unhooking, direct syscalls, PPID spoofing, process injection, AMSI bypass, ETW patch, memory encryption, AV evasion, behavioral evasion, red team evasion`

## Instructions for Claude

When this skill is active:
1. Load and apply the full methodology below as your operational checklist
2. Follow steps in order unless the user specifies otherwise
3. For each technique, consider applicability to the current target/context
4. Track which checklist items have been completed
5. Suggest next steps based on findings

---

## Full Methodology

# Endpoint Detection and Response

## 分册导航（正文已拆到 references，按需读取）

本技能正文原为整篇课程，体量过大无法一次载入。这里只保留作业入口；
执行时按下面的索引读取对应分册，一次读一册，不必全读。

| 分册 | 文件 |
|---|---|
| Fundamentals | `references/01-fundamentals.md` |
| EDR Visibility | `references/02-edr-visibility.md` |
| Detection Methods | `references/03-detection-methods.md` |
| OpSec Quickstart (lab) | `references/04-opsec-quickstart-lab.md` |
| Attacking EDR Infrastructure Directly | `references/05-attacking-edr-infrastructure-directly.md` |
| Evasion Techniques | `references/06-evasion-techniques.md` |
| Practical Implementation | `references/07-practical-implementation.md` |
| Diagrams | `references/08-diagrams.md` |

读取方式：`read` 对应 references 文件。若只需某一小节，先用 grep 在该分册内定位标题再读区间。
