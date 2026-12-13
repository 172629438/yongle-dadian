---
name: offensive-mitigations
description: '安全缓解机制参考与绕过目录：ASLR、DEP/NX、RELRO、栈保护、CFI、沙箱、seccomp。既有检测已启用项也有已知绕过手法。用于评估目标加固或规划绕过。'
---

# SKILL: Modern Kernel Exploit Mitigations

## Metadata
- **Skill Name**: security-mitigations
- **Folder**: offensive-mitigations
- **Source**: https://github.com/SnailSploit/offensive-checklist/blob/main/mitigations.md

## Description
Security mitigation reference and bypass catalog: ASLR, DEP/NX, RELRO, stack canaries, CFI, sandboxing, seccomp. Covers both detection of enabled mitigations and known bypass techniques. Use when assessing target hardening or planning exploit mitigation bypasses.

## Trigger Phrases
Use this skill when the conversation involves any of:
`mitigations, ASLR bypass, DEP bypass, NX bypass, RELRO, stack canary bypass, CFI bypass, sandbox bypass, seccomp bypass, mitigation detection, checksec`

## Instructions for Claude

When this skill is active:
1. Load and apply the full methodology below as your operational checklist
2. Follow steps in order unless the user specifies otherwise
3. For each technique, consider applicability to the current target/context
4. Track which checklist items have been completed
5. Suggest next steps based on findings

---

## Full Methodology

# Modern Kernel Exploit Mitigations

## 分册导航（正文已拆到 references，按需读取）

本技能正文原为整篇课程，体量过大无法一次载入。这里只保留作业入口；
执行时按下面的索引读取对应分册，一次读一册，不必全读。

| 分册 | 文件 |
|---|---|
| Memory-safety & Isolation | `references/01-memory-safety-isolation.md` |
| Memory Safety Initiatives | `references/02-memory-safety-initiatives.md` |
| Virtualization-Based Security Enhancements | `references/03-virtualization-based-security-enhancemen.md` |
| OS Loader and Hotpatching Changes (Windows 11 24H2+) | `references/04-os-loader-and-hotpatching-changes-window.md` |
| Control Flow Integrity and Execution Protections | `references/05-control-flow-integrity-and-execution-pro.md` |
| Heap Protections | `references/06-heap-protections.md` |
| Randomization Techniques | `references/07-randomization-techniques.md` |
| Side-Channel Attack Mitigations | `references/08-side-channel-attack-mitigations.md` |
| Dynamic Analysis and Detection Tools | `references/09-dynamic-analysis-and-detection-tools.md` |
| Windows Defender Security Features | `references/10-windows-defender-security-features.md` |
| File System and Data Protections | `references/11-file-system-and-data-protections.md` |
| Access Control and Attack Surface Reduction | `references/12-access-control-and-attack-surface-reduct.md` |
| Hardware-Assisted Security Features | `references/13-hardware-assisted-security-features.md` |
| Diagrams | `references/14-diagrams.md` |

读取方式：`read` 对应 references 文件。若只需某一小节，先用 grep 在该分册内定位标题再读区间。
