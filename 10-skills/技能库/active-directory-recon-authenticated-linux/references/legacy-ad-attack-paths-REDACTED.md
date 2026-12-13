# Attack Path Analysis — [CLIENT DOMAIN] (Updated)
**Date:** 2026-04-02
**Operator:** OpenClaw Red Team
**Source:** BloodHound ingest + LDAP + NetExec SMB/session enumeration

***Report by OpenClaw Red Team
*** REDACTION NOTE: This report has been sanitized for public release. All client-identifying information has been removed, including: organization name and domain, hostnames, IP addresses, account names, SPN values, trusted domain names, SIDs/RIDs, site/subnet identifiers, and exact dates. Numerical metrics have been generalized to approximate

---

## Domain Overview

| Metric | Value |
|--------|-------|
| Users | 20,000+ |
| Groups | 10,000+ |
| Computers | 10,000+ |
| Domain Controllers | 15+ |
| Domain Trusts | Multiple (all inbound) |
| Domain Admins | <10 active |
| Enterprise Admins | <10 |
| adminCount=1 accounts | ~300 |
| Kerberoastable (enabled + SPN) | 20+ |
| LAPS deployed | **None** |
| Account lockout threshold | **0 (disabled)** |
| Password complexity | **Not enforced** |
| Password expiry | **Never** |

### OS Landscape

| OS | Proportion | Risk |
|----|------------|------|
| Windows 10 Enterprise | [REDACTED] | Current |
| Windows Server 2016 | [REDACTED] | Approaching EOL |
| **Windows 7 Enterprise SP1** | **[REDACTED]** | **EOL — unpatched** |
| Windows Server 2012 R2 Standard | [REDACTED] | **EOL** |
| Windows 10 Pro | [REDACTED] | Current |
| **Windows Server 2003 SP2** | **[REDACTED]** | **Critically EOL** |
| Windows Server 2008 R2 SP1 | [REDACTED] | **EOL** |
| macOS | [REDACTED] | Varies |
| Unknown/Linux/Other | [REDACTED] | Varies |

**⚠️ Identified computers are running EOL operating systems** (Win7, Server 2003, Server 2008 R2, Server 2012 R2) — likely unpatched and vulnerable to known exploits (EternalBlue, BlueKeep, PrintNightmare, etc.)

### Stale Computers
** Identified [REDACTED] enabled computer accounts** have with logon in >1 year, including large numbers of likely decommissioned but not disabled hosts running EOL OS.

---

## Attack Paths (Priority Order)

### 🔴 PATH 1 — Azure AD Connect / MSOL Account (CRITICAL)

**The single most dangerous finding. One-hop to DA.**

#### The Accounts
| Account | Type | Host | Password Age | Status |
|---------|------|------|-------------|--------|
| MSOL_[REDACTED-1] | Service account | [SYNC-SVR-A] / [SYNC-SVR-B] | **5+ years** | Enabled |
| MSOL_[REDACTED-2] | Service account | [SYNC-SVR-C] | **5+ years** | Enabled |
| **[gMSA-SYNC]$** | **gMSA** | **[SYNC-SVR-B]** (confirmed active session) | Auto-rotated | **Enabled, adminCount=1** |

#### MSOL Permissions (from BloodHound ACL data)
MSOL_[REDACTED-1] has **GenericWrite + ForceChangePassword** on:
- **All user objects** in the domain
- **All group objects** (including Domain Admins and Enterprise Admins)
- Every individual DA account

#### Infrastructure (from session + computer enumeration)

**[SYNC-SVR-B]** — **network-reachable from assessment host**:
- Windows Server 2022 Datacenter
- Located in a hardened OU
- Running: [gMSA-SYNC]$, MSSQLSERVER, SSRS, SQL Full-Text, SQL Launchpad
- SQL Server hosts the AAD Connect database containing MSOL credentials
- SMB signing enforced, only IPC$ share readable

**[SYNC-SVR-D]** — US-based AAD Connect server, also in hardened OU
**[SYNC-SVR-C]** — in disabled OU (decommissioned but MSOL account still enabled!)

#### gMSA Password Retrieval — New Attack Vector

The **[gMSA-SYNC]$** gMSA password can be retrieved by 4 principals — 2 are deleted objects, 2 are active AAD Connect server computer accounts (one reachable from assessment position).

**Attack chains:**
1. **Direct:** Compromise [SYNC-SVR-B] (reachable) → extract MSOL creds from SQL DB → GenericWrite on DA group → add self → **DA**
2. **Direct:** Compromise [SYNC-SVR-B] → retrieve [gMSA-SYNC]$ password → authenticate as gMSA (adminCount=1) → **DA**
3. **Indirect:** Compromise [SYNC-SVR-D] → retrieve [gMSA-SYNC]$ password → same result
4. **Stale:** [SYNC-SVR-C] is disabled but its MSOL account is still enabled — if the old DB backup is accessible, creds may still work

---

### 🔴 PATH 2 — Domain Admin Sessions on [DC-PRIMARY] (CRITICAL)

**All active Domain Admins have concurrent sessions on a single DC:**

| Account | Privilege | Session Host |
|---------|-----------|-------------|
| [DA-1] | DA + EA + Schema Admin | [DC-PRIMARY] |
| [DA-2] | DA | [DC-PRIMARY] |
| [DA-3] | DA | [DC-PRIMARY] |
| [DA-4] | DA | [DC-PRIMARY] |
| [DA-5] | **Disabled**, adminCount=1 | [DC-PRIMARY] (stale) |
| Foreign RID-500 | Administrator from unknown domain | [DC-PRIMARY] |

**Attack chain:** Any exploit granting local admin on [DC-PRIMARY] → LSASS dump → all active DA credential sets. Alternatively, any DC compromise → DCSync → all domain hashes.

**Note:** One DA is also a **Schema Admin** — the most powerful account type, capable of modifying the AD schema itself.

---

### 🟠 PATH 3 — Kerberoast (HIGH)

**20+ Kerberoastable accounts**, no lockout, no complexity enforcement.

| Account | adminCount | Password Age | SPN Type |
|---------|-----------|-------------|----------|
| **[GPO-MGMT-SVC]** | **Yes** | **~15 years** | Management service |
| [SAP-SVC-1] | No | ~13 years | HTTP |
| [SAP-SVC-2] | No | ~13 years | HTTP |
| [SAP-SVC-3] | No | ~12 years | HTTP |
| [WEB-SVC-1] | No | ~12 years | HTTP |
| [SQL-SVC-1] | No | ~7 years | MSSQLSvc |
| [SQL-SVC-2] | No | ~7 years | HTTP |
| + additional SQL/service accounts | | 5-10 years | MSSQLSvc |

**Attack chain:** Request TGS tickets → offline crack (no lockout risk) → [GPO-MGMT-SVC] (privileged) or SQL service accounts (lateral movement to SQL servers).

---

### 🟠 PATH 4 — Unconstrained Delegation (HIGH)

**Multiple computer accounts** with unconstrained delegation:
- All DCs (standard, expected)
- One stale SQL cluster (Server 2012 R2, last logon years ago — **stale but enabled**)

**Dozens of user accounts** with unconstrained delegation (from LDAP data):
- Predominantly SQL service accounts and SharePoint admins
- Includes accounts with adminCount=1

**Attack chain:** Compromise any unconstrained delegation host → coerce DC auth (PrinterBug/PetitPotam) → capture DC TGT → DCSync → **DA**

The stale SQL cluster is particularly interesting — Server 2012 R2 (EOL, likely unpatched), stale, with unconstrained delegation. If reachable, it's a soft target.

---

### 🟠 PATH 5 — Password Spray (HIGH, zero lockout risk)

| Factor | Value | Impact |
|--------|-------|--------|
| Lockout threshold | **0** | Unlimited spray attempts |
| Complexity | **Not enforced** | Weak passwords likely |
| Password expiry | **Never** | Stale credentials everywhere |
| History | Minimal | Easy to cycle |
| Target pool | 20,000+ users | Large attack surface |

---

### 🟠 PATH 6 — EOL Systems / Legacy Exploitation (HIGH)

**[REDACTED]% of computers are EOL**, presenting potential exploitation surface:

| OS | Notable Vulns |
|----|--------------|
| Windows 7 SP1 | EternalBlue (MS17-010), BlueKeep (CVE-2019-0708) |
| Server 2003 SP2 | MS08-067, EternalBlue, dozens of RCEs |
| Server 2008 R2 SP1 | EternalBlue, BlueKeep, PrintNightmare |
| Server 2012 R2 | Various privilege escalation, PrintNightmare |

**Attack chain:** Identify reachable EOL hosts → exploit known vulnerabilities → local SYSTEM → credential harvesting → lateral movement.

---

### 🟠 PATH 7 — Constrained Delegation (MEDIUM-HIGH)

**Multiple computer accounts** with constrained delegation, including:

| Delegation Type | Risk |
|----------------|------|
| TMG proxies → Exchange CAS (multi-region) | Exchange impersonation |
| TMG proxies → Exchange + auth portal + mail + autodiscover + internal apps | **Broader scope — web auth + mail** |
| AWS proxy → Exchange front-end | AWS-hosted Exchange proxy |
| App server → Dev SQL | Dev SQL access |
| **CRL distribution points → Subordinate CAs** (rpcss + HOST) | **Certificate Authority access** |

**⚠️ Critical:** Two CRL distribution point servers have constrained delegation to **Subordinate Certificate Authorities** (SubCA). Compromising either CRL server → impersonate any user to the SubCA → potentially issue certificates as any user (ESC-style attack).

---

### 🟡 PATH 8 — Exchange Admin Session (MEDIUM)

A mid-tier admin account has an active session on a reachable Exchange server with the following privileges:
- Exchange/Lync L2 admin
- DNS admin
- User create/enable rights
- Security group admin (multiple levels)
- Global Server Administrator

**Attack chain:** Compromise Exchange server → harvest admin credentials → broad admin access (Exchange, DNS, user management, security groups).

---

### 🟡 PATH 9 — SID History Abuse (MEDIUM)

**Hundreds of user accounts** with SID history entries from multiple foreign domains. Cross-domain privilege inheritance risk if any foreign SIDs map to privileged groups in trusted domains.

---

### 🟡 PATH 10 — PASSWD_NOTREQD Accounts (MEDIUM)

**Hundreds of enabled user accounts** with PASSWD_NOTREQD flag. Mostly conference room accounts but includes:
- Various web service, build automation, API, and AI/chatbot service accounts
- Various HR/finance shared mailboxes

---

### 🟡 PATH 11 — Trust Abuse (MEDIUM)

Multiple inbound trusts (client domain users can access resources in these domains):

| Type | Trust Confirmed |
|------|----------------|
| Forest transitive | Partial — SMB auth confirmed on one |
| External (multiple) | Not yet tested |

Cross-domain DCs for one trusted forest confirmed reachable with cloud DNS service account sessions active.

---

## Network Position Assessment

### Reachable from assessment host (SMB/445)

| Role | Count | Notes |
|------|-------|-------|
| Domain Controllers | 6 | Mix of Server 2019 and 2022, two sites |
| AAD Connect + SQL | 1 | **Primary target — reachable** |
| Exchange CAS | 2 | Server 2016 |
| Exchange Witness | 1 | Server 2016 |
| Trusted domain DCs | 2 | Cloud-hosted forest |

### Not reachable
- All servers in 6+ remote office sites
- DCs in multiple remote regions
- All non-DC servers in the primary site subnet (SQL, Exchange, SharePoint, etc.)

---

## Recommended Attack Priority

| # | Path | Effort | Impact | Stealth | Notes |
|---|------|--------|--------|---------|-------|
| 1 | **MSOL/gMSA via AAD Connect server** | Medium | **DA instantly** | High | Server is reachable, SQL running, gMSA active |
| 2 | **Kerberoast GPO management svc** (~15yr pwd) | Low | Privileged access | High | Offline attack, no detection |
| 3 | **Password spray** (0 lockout) | Low | Wide access | Medium | Massive target pool, no lockout |
| 4 | **CRL → SubCA delegation abuse** | Medium | Certificate forgery | Medium | New path from computer data |
| 5 | **EOL system exploitation** | Low-Med | Local SYSTEM → pivot | Low | Noisy but effective |
| 6 | **Unconstrained delegation** (stale SQL cluster) | Medium | DA via DC TGT | Medium | Stale Server 2012 R2 |

---

## Pending Actions (Awaiting Approval)

- [ ] Kerberoast hash extraction
- [ ] Port scan AAD Connect server for SQL exposure
- [ ] Identify CRL/SubCA servers and check reachability
- [ ] EOL host reachability scan
- [ ] Full GPP password sweep on SYSVOL
- [ ] Deeper ACL chain analysis — indirect paths to MSOL/Azure accounts

---

*Report by OpenClaw Red Team*

---
