---
name: active-directory-recon-authenticated-linux
description: "Windows AD 域认证侦察（由 Linux 发起）：ldapsearch/Impacket/NetExec/bloodhound-python、提权路径、委派、Kerberoasting、横向移动。触发：AD侦察、域渗透、Kerberoasting、横向移动、打域控。 Reconnaissance methodology for Windows Active Directory when domain-joined with a valid user account, run entirely from Linux. Use when planning or performing authenticated AD recon from Linux (ldapsearch, Impacket, NetExec, bloodhound-python), privilege escalation paths, delegation, Kerberoasting, or lateral movement."
---

# AD Recon — Authenticated (Linux)

Reconnaissance against a Windows AD domain when domain-joined (or with valid domain credentials), run **entirely from Linux**. Goal: full AD enumeration, ACLs, delegation, high-value targets, and lateral movement using Linux-native tools only.

## Scope

Use this skill for authorized AD reconnaissance only. Confirm target scope before running scans.

## Engagement paths

Set `RECON_ROOT` and write durable outputs under `recon/active-directory/recon-authenticated-linux/` — hashes, BloodHound bundles, and host lists should not land in the anonymous working directory.

## When to Use

Apply this skill when the user:
- Is domain-joined or has valid domain credentials and wants to run recon from a **Linux** host
- Asks for authenticated AD recon using Linux tools (ldapsearch, Impacket, NetExec, bloodhound-python)
- Needs LDAP (authenticated), Kerberoast, delegation, trusts, sessions, or BloodHound ingestion from Linux
- Mentions AD recon from Linux, Kali, or Linux-based pentest tooling with domain creds

## Workflow

Copy this checklist and track progress. Update after every step.

```text
AD Recon (Authenticated Linux) Progress
- [ ] Confirm scope and target(s)
- [ ] Phase 1: Context, LDAP enumeration, and BloodHound (steps 1--3)
  - [ ] Log all commands and outputs
  - [ ] Update report with domain basics and object enumeration
- [ ] Phase 2: Attack paths -- delegation, trusts, SMB, privileged accounts (steps 4--7)
  - [ ] Log all commands and outputs
  - [ ] Update report with attack surface and lateral movement paths
- [ ] Phase 3: OU/GPO, ACLs, and consolidation (steps 8--10)
  - [ ] Log all commands and outputs
  - [ ] Consolidate final report with full command audit log
```

## Command Audit Log

Maintain a running command audit log throughout the assessment. Every command executed against a target MUST be recorded before moving to the next step. Use this format:

```text
Command Audit Log
================

[<TIMESTAMP>] Step <N> | Target: <IP/HOST>
  Command : <exact command executed>
  Result  : <one-line outcome summary>
  Evidence: <key output fragment or "no output">
```

Rules:
- Log the command BEFORE interpreting results.
- Include the full command as executed (with variable values resolved, credentials redacted as `$AD_USER`/`$AD_PASSWORD`).
- Capture the decisive output line (e.g., `sAMAccountName: svc_sql` or `Kerberoastable user found`).
- If a command fails or times out, log the error verbatim.
- The complete command audit log MUST be included in the final report.

## Progressive Reporting

After completing each phase, produce an interim report update to the user. Do not wait until the end to surface findings.

After Phase 1 (steps 1--3): Report domain basics, DC list, base DN, object counts, and BloodHound ingest status.
After Phase 2 (steps 4--7): Report Kerberoastable SPNs, delegation targets, trusts, SMB shares, sessions, local admin, and privileged accounts.
After Phase 3 (steps 8--10): Final consolidated report with full attack path summary.

Each interim report must include:
1. Phase completed and targets assessed.
2. Findings so far (cumulative).
3. Command audit log entries for the phase just completed.
4. Recommended next steps.

## Prerequisites

- Domain name and base DN (e.g. `corp.local` → `DC=corp,DC=local`)
- At least one domain controller IP or hostname
- **Credentials:** user and password are provided in environment variables on the host: **`AD_USER`** (username) and **`AD_PASSWORD`** (password). Use these when running LDAP, NetExec, Impacket, and other authenticated commands.
- Linux packages: `ldap-utils` (ldapsearch), Impacket, NetExec, `smbclient`, `rpcclient` (samba-common); optional: bloodhound-python

## Methodology

Set a recon output directory once per session:

```bash
: "${RECON_ROOT:?Set RECON_ROOT to your engagement/workspace root}"
RECON="$RECON_ROOT/recon/recon-authenticated-linux"
mkdir -p "$RECON" "$RECON_ROOT/"{inprogress,logs,recon,reports,scope,todo,wordlists}
```

### 1. Context and domain basics

- Resolve DCs: `dig _kerberos._tcp.dc._msdcs.<domain> SRV +short`
- Test LDAP bind using credential env vars: `ldapsearch -x -H ldap://<DC_IP> -D "$AD_USER" -w "$AD_PASSWORD" -b "<BASE_DN>" -s base` (username in `AD_USER`, password in `AD_PASSWORD`)
- Base DN from domain: `corp.local` → `DC=corp,DC=local`

### 2. Users, groups, and computers (LDAP)

- Users: `(objectClass=user)` — sAMAccountName, memberOf, description, adminCount, userAccountControl
- Groups: `(objectClass=group)` — sAMAccountName, member; high-value: Domain Admins, Enterprise Admins
- Computers: `(objectClass=computer)` — dNSHostName, operatingSystem, lastLogonTimestamp
- Use authenticated bind consistently: `-D "$AD_USER" -w "$AD_PASSWORD"` (or `-D "<DOMAIN>\\$AD_USER"` when required)

### 3. BloodHound from Linux

- Ingest with bloodhound-python: `bloodhound-python -d <domain> -u "$AD_USER" -p "$AD_PASSWORD" -dc <DC_IP> -c All -o "$RECON/bloodhound_output"`
- Analyze in BloodHound: shortest path to DA, ACL edges, DCSync, delegation

#### Phase 1 -- Log and Report

1. Append every command from steps 1--3 to the command audit log.
2. Present the Phase 1 interim report to the user:
   - Domain basics (domain name, base DN, DC list).
   - Auth method validated.
   - Object counts (users, groups, computers).
   - BloodHound ingest status.
   - Command audit log entries for Phase 1.

### 4. Delegation and SPNs

- Kerberoast: `GetUserSPNs.py "$DOMAIN/$AD_USER:$AD_PASSWORD" -dc-ip <DC_IP> -request -outputfile "$RECON/spn-hashes.txt"`
- Unconstrained delegation: LDAP filter `(userAccountControl:1.2.840.113556.1.4.803:=524288)` (users)
- Constrained: `(msDS-AllowedToDelegateTo=*)` (users); RBCD: same attribute on computers

### 5. Domain trusts

- LDAP: `ldapsearch` under `CN=System,<BASE_DN>` for `(objectClass=trustedDomain)` — name, trustDirection, trustType
- NetExec with creds for trusted domains where supported

### 6. SMB shares, sessions, local admins

- Shares: `smbclient -L //<host> -U "$AD_USER%$AD_PASSWORD"` or `netexec smb hosts.txt -u "$AD_USER" -p "$AD_PASSWORD" -d <domain> --shares`
- Sessions: `netexec smb hosts.txt ... --sessions`
- Local admins: `netexec smb hosts.txt ... --local-admins`
- RPC (authenticated): `rpcclient -U "<domain>\\$AD_USER%$AD_PASSWORD" <DC_IP>` then `enumdomusers`, `enumdomgroups`, `getdompwinfo`

### 7. Sensitive and privileged accounts

- adminCount=1: LDAP `(&(objectClass=user)(adminCount=1))`
- AS-REP roastable: `GetNPUsers.py "$DOMAIN/$AD_USER:$AD_PASSWORD" -dc-ip <DC_IP> -request` (or `-no-pass` with a users list where appropriate)
- DCSync: BloodHound “Has DCSync” / ACL analysis

### 8. OU and GPO (light)

- OUs: LDAP `(objectClass=organizationalUnit)`; GPO objects under `CN=Policies,CN=System,<BASE_DN>`. Full GPO content best from Windows/GPMC.

### 9. ACLs

- Prefer BloodHound (bloodhound-python or SharpHound data) for ACL paths (GenericAll, WriteDacl, AddMember, ForceChangePassword). LDAP nTSecurityDescriptor possible but complex.

### 10. Consolidate

- Single user list (sAMAccountName), high-value group membership, delegation/Kerberoast targets, trusts, sessions/local admin for lateral movement.

#### Phase 3 -- Log and Report

1. Append every command from steps 8--10 to the command audit log.
2. Present the final consolidated report (see Output format).

## Quick commands

Credentials are read from **`AD_USER`** and **`AD_PASSWORD`** (set on the host). Use them as below (optionally set `BIND_USER`/`BIND_PASS` from these for LDAP):

```bash
: "${RECON_ROOT:?Set RECON_ROOT}"
RECON="$RECON_ROOT/recon/recon-authenticated-linux"
mkdir -p "$RECON"
DOMAIN=corp.local
DC_IP=10.10.10.5
BASE_DN=DC=corp,DC=local
# Use env vars for credentials (AD_USER, AD_PASSWORD)
BIND_USER="$AD_USER"
BIND_PASS="$AD_PASSWORD"

# DNS — DCs
dig _kerberos._tcp.dc._msdcs.$DOMAIN SRV +short

# LDAP — test bind
ldapsearch -x -H ldap://$DC_IP -D "$BIND_USER" -w "$BIND_PASS" -b "$BASE_DN" -s base

# LDAP — users and groups
ldapsearch -x -H ldap://$DC_IP -D "$BIND_USER" -w "$BIND_PASS" -b "$BASE_DN" \
  "(objectClass=user)" sAMAccountName memberOf -LLL
ldapsearch -x -H ldap://$DC_IP -D "$BIND_USER" -w "$BIND_PASS" -b "$BASE_DN" \
  "(objectClass=group)" sAMAccountName member -LLL

# Kerberoast
GetUserSPNs.py $DOMAIN/$BIND_USER:$BIND_PASS -dc-ip $DC_IP -request -outputfile "$RECON/spn-hashes.txt"

# BloodHound ingest
bloodhound-python -d $DOMAIN -u "$AD_USER" -p "$AD_PASSWORD" -dc $DC_IP -c All -o "$RECON/bloodhound_output"

# SMB shares and sessions (keep hosts list alongside other artifacts)
netexec smb "$RECON/hosts.txt" -u "$AD_USER" -p "$AD_PASSWORD" -d $DOMAIN --shares
netexec smb "$RECON/hosts.txt" -u "$AD_USER" -p "$AD_PASSWORD" -d $DOMAIN --sessions
```

## Suggested order of operations

1. Context (domain, DC, base DN, test bind).
2. Object dump (users, groups, computers via LDAP).
3. BloodHound (bloodhound-python), then path/ACL analysis.
4. Delegation and SPNs (Kerberoast, unconstrained/constrained/RBCD).
5. Trusts.
6. Sessions and local admin (NetExec).
7. Sensitive accounts (adminCount, AS-REP, DCSync).

## Tool reference (authenticated, Linux)

| Purpose              | Tool / package                                      |
|----------------------|-----------------------------------------------------|
| LDAP (authenticated) | `ldapsearch` (ldap-utils / openldap-clients)        |
| AD / SPNs / Kerberos | Impacket (GetADUsers, GetUserSPNs, GetNPUsers, etc.) |
| SMB / sessions / LAA | NetExec, `smbclient`, `rpcclient`      |
| BloodHound from Linux| bloodhound-python                                   |
| DNS                  | `dig`, `nslookup`                                   |
| Optional             | enum4linux-ng, certipy                              |

## Output format

The final consolidated report MUST contain all of the following sections in order:

1. **Target and scope confirmation**.
2. **Tooling inventory** -- list every distinct tool used during the assessment with its version (e.g., `ldapsearch 2.6.x`, `GetUserSPNs.py (Impacket 0.x)`, `netexec 1.x`, `bloodhound-python 1.x`). Include tool name, version, and what it was used for.
3. **Auth method used** (domain user bind, simple bind, StartTLS/LDAPS where applicable).
4. **High-value findings** (users, groups, delegation/SPN targets, risky ACLs, DCSync paths, active sessions/local admin).
5. **Evidence snippets** (command + key output line).
6. **Complete command audit log** -- every command executed across all phases, in chronological order (see Command Audit Log format above).
7. **Limitations** (permission denied, referrals, TLS constraints, unreachable hosts).

## Safety boundaries

- Do not run password spraying or brute-force by default.
- Do not exfiltrate full directory dumps unless explicitly requested and in scope.
- Prefer least-noisy enumeration first, then deepen only if needed.

## Scope and next steps

- Use only in authorized engagements (scope, rules of engagement).
- After recon: abuse ACLs; Kerberoast or delegation; DCSync if replication rights obtained; pass-the-hash/over-pass-the-hash when hashes are available (see Impacket pass-the-hash skill).
