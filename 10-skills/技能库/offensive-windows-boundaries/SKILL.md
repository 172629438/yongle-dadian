---
name: offensive-windows-boundaries
description: "Windows 安全边界分类与攻击面枚举：内核/用户边界、沙箱边界（LPAC/AppContainer）、COM/RPC 边界、虚拟化边界、信任级跃迁。用于规划提权路径与沙箱逃逸。仅授权测试。"
---

# SKILL: Week 7: Defeating Windows Security Boundaries

## Metadata
- **Skill Name**: windows-boundaries
- **Folder**: offensive-windows-boundaries
- **Source**: https://github.com/SnailSploit/offensive-checklist/blob/main/7-windows-boundaries.md

## Description
Windows security boundary taxonomy and attack surface enumeration: kernel/user boundary, sandbox boundaries (LPAC, AppContainer), COM/RPC boundaries, hypervisor boundary, trust level transitions. Use when planning privilege escalation paths, sandbox escapes, or understanding Windows security architecture.

## Trigger Phrases
Use this skill when the conversation involves any of:
`Windows boundaries, security boundary, kernel user boundary, sandbox escape, AppContainer, LPAC, COM boundary, RPC boundary, hypervisor, Hyper-V, privilege escalation, trust level`

## Instructions for Claude

When this skill is active:
1. Load and apply the full methodology below as your operational checklist
2. Follow steps in order unless the user specifies otherwise
3. For each technique, consider applicability to the current target/context
4. Track which checklist items have been completed
5. Suggest next steps based on findings

---

## Full Methodology

# Week 7: Defeating Windows Security Boundaries

## Overview

_created by AnotherOne from @Pwn3rzs Telegram channel_.

Week 6 taught you how mitigations work defensively.
You'll learn to bypass the OS security _policies and features_ that prevent your code from running, your processes from accessing protected resources, and your actions from being logged.
This is distinct from Week 8, which teaches you how to bypass _exploit mitigations_ (DEP, ASLR, CFG) once your code is already running.

> **Week 7 vs Week 8 - The Key Distinction**:
>
> - **Week 7** answers: _"Can my code execute at all?"_ - bypass AMSI, WDAC, ASR, AppContainers, integrity levels, PPL, ETW telemetry
> - **Week 8** answers: _"Can my exploit succeed?"_ - bypass DEP, ASLR, stack cookies, CFG/XFG, heap safe-unlinking

**This Week's Focus**:

- Offensive reconnaissance and mitigation fingerprinting
- AMSI bypass and script-based attack techniques
- Protected Process Light (PPL) exploitation
- Sandbox, integrity level, and AppContainer bypass
- WDAC and Attack Surface Reduction (ASR) bypass
- ETW manipulation and telemetry blinding
- Kernel driver interaction fundamentals (preparation for Week 11)

**Prerequisites**:

- Completed Week 6: Understanding Modern Windows Mitigations
- Week 5: Basic exploitation techniques (stack overflow, ROP, heap)
- Familiarity with WinDbg, x64dbg, and IDA/Ghidra
- C/C++, Python, and assembly knowledge

### Week 7 Deliverables

By the end of this week, you should have completed:

- [ ] **Recon Tool**: Built a mitigation fingerprinting tool
- [ ] **AMSI Bypass**: Implemented working AMSI bypass techniques
- [ ] **PPL Research**: Documented PPL bypass vectors
- [ ] **Sandbox Escape**: Bypassed AppContainer or integrity level restrictions
- [ ] **WDAC/ASR Bypass**: Demonstrated at least one WDAC and one ASR bypass
- [ ] **ETW Blinding**: Implemented ETW provider patching to suppress telemetry
- [ ] **Driver IOCTL Lab**: Loaded a test driver, sent an IOCTL, set a kernel breakpoint (Week 11 prep)

## 分册导航（正文已拆到 references，按需读取）

本技能正文原为整篇课程，体量过大无法一次载入。这里只保留作业入口；
执行时按下面的索引读取对应分册，一次读一册，不必全读。

| 分册 | 文件 |
|---|---|
| Day 1 Offensive Reconnaissance & Mitigation Fingerprinting | `references/01-offensive-reconnaissance-mitigation-fing.md` |
| Day 2 AMSI Bypass and Script-Based Attack Techniques | `references/02-amsi-bypass-and-script-based-attack-tech.md` |
| Day 3 PPL Bypass and Protected Process Exploitation | `references/03-ppl-bypass-and-protected-process-exploit.md` |
| Day 4 Sandbox, Integrity Level, and AppContainer | `references/04-sandbox-integrity-level-and-appcontainer.md` |
| Day 5 WDAC and Attack Surface Reduction (ASR) Bypass | `references/05-wdac-and-attack-surface-reduction-asr-by.md` |
| Day 6 ETW Manipulation and Telemetry Blinding | `references/06-etw-manipulation-and-telemetry-blinding.md` |
| Day 7 Full Chain Capstone - Breaking All Windows Security Boundaries | `references/07-full-chain-capstone-breaking-all-windows.md` |
| Week 7 Summary | `references/07-summary.md` |

读取方式：`read` 对应 references 文件。若只需某一小节，先用 grep 在该分册内定位标题再读区间。
