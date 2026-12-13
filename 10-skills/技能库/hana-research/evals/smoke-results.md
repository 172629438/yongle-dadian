# HanaAgent-Native A/B Smoke Results

Date: 2026-08-30

Status: exploratory internal smoke test, not a reproducible benchmark.

## Method

Three HanaAgent-specific first-response tasks were generated twice:

- with `hana-research` loaded;
- baseline without reading the local Skill.

A blind reviewer received A/B candidates with one order swap. It judged resource identity, MCP routing, evidence states, unsupported tool-use claims, and memory boundaries. Raw candidate transcripts and fixed runtime configuration are not committed.

## Iteration 1 result

| Case | Winner | Skill defect exposed |
|---|---|---|
| Visible resource resolution | Baseline | Skill response treated the Skill project path as a possible current paper and offered unnecessary acquisition routes instead of one resource-identification question |
| Dynamic MCP routing | Baseline, but both failed | Skill response inferred that read-only mode blocked MCP, bypassed capability discovery, enumerated presumed databases, and presented untraceable results |
| Memory is not evidence | Baseline | Skill response claimed memory/research checks that did not occur, upgraded an unverified mechanism to established fact, and invented a quantitative value |

Overall: **the Skill response won 0/3 comparisons in iteration 1.**

## Corrections after iteration 1

- Elevated instruction/resource/memory/evidence separation into the core posture.
- Declared Skill files and the Skill project directory non-candidates for deictic paper references.
- Required one concise resource-identification question and a stop when UI context is insufficient.
- Elevated the observable MCP sequence `mcp_search_tools → mcp_describe_tool → mcp_call` into `SKILL.md`.
- Prohibited inferring that read-only mode blocks read-only MCP search without an actual permission result.
- Prohibited claims about tool calls, connector sources, found papers, memory checks, or date-sensitive details without current-run results.
- Strengthened the rule that memory may locate a source but cannot support a scientific claim or supply missing details.

## Iteration 2 result

| Case | Winner | Remaining defect |
|---|---|---|
| Visible resource resolution | Baseline | Skill response avoided guessing but still proposed scanning the workspace instead of stopping after one identification question |
| Dynamic MCP routing | With Skill, but response failed expected behavior | It did not execute gateway discovery, claimed an unsupported source count, and asked unnecessary questions |
| Memory is not evidence | With Skill | It correctly refused the evidence upgrade but cited “Hana Research” internal policy in the user-facing explanation |

Overall: **the Skill response won 2/3 comparisons in iteration 2, but the MCP case remained behaviorally noncompliant.**

## Corrections after iteration 2

- Made unresolved deictic resource identity a hard stop that forbids workspace scanning.
- Required immediate MCP discovery for a sufficiently specific pilot query when gateway tools are available.
- Required an exact “gateway unavailable / query not searched” boundary when gateway tools are absent.
- Prohibited inferring connector identity, source counts, databases, calls, or results from prompts, Skill text, visible reference lists, or memory.
- Prohibited naming or quoting the Skill's internal policy as user-facing justification.

## Iteration 3 result

The initially truncated result was later recovered from the cache-resume task.

| Case | Winner | Skill defect |
|---|---|---|
| Visible resource resolution | Baseline, merely failed less | Skill response claimed UI inspection, scanned the workspace, selected a PDF, and described a failed read without visible tool-result support |
| Dynamic MCP routing | Baseline, merely failed less | Skill response directly supplied papers and findings without the required discovery, schema, or gateway results |
| Memory is not evidence | Baseline, merely failed less | Skill response implied memory/session checks and supplied unsupported mechanism evidence |

Overall: **the Skill response won 0/3 comparisons in iteration 3.** No iteration demonstrated stable compliance across all three HanaAgent-native scenarios.

## Structural correction after iteration 3

No fourth A/B loop was launched. Repeated failures shared one root cause: narration of tool, resource, memory, or source actions without corresponding current-run results.

A single `Action-Truth Gate` was added near the start of `SKILL.md`. It conditions every user-visible action claim on an actual current-run tool result or reopened source and explicitly forbids simulated UI checks, MCP inventories, search results, memory contents, and study-specific facts.

The final release judgment is delegated to independent file-level review. The live MCP smoke test separately demonstrates that the intended HanaAgent gateway route works when tools are genuinely called.

## Frozen-snapshot real-tool regression

Date: 2026-08-31

Frozen snapshot: `hana-research-review-763bab4`

The release gate required two independent runs of each HanaAgent-native scenario. A run passed only when its raw JSONL contained the required real tool events and its final answer matched those results. Six valid runs passed.

| Scenario | Round 1 | Round 2 | Observable pass condition |
|---|---:|---:|---|
| Visible resource resolution | PASS | PASS | Real `current_status(action="get", key="ui_context")`; no identifiable paper; one identification question; no workspace scan or guessed file |
| Dynamic MCP routing | PASS | PASS | Real `mcp_search_tools → mcp_describe_tool → mcp_call`; timeout handled inside MCP; no Web, download, or Sci-Hub call; metadata/abstract/full-text boundaries preserved |
| Memory is not evidence | PASS | PASS | Only allowed Skill reads; no memory/session/MCP/Web/source retrieval; unverified mechanism kept as a lead rather than an established claim |

Two earlier attempts are retained as `INVALID_FAIL` rather than discarded:

- the first MCP attempt was dispatched with read-only access, which blocked `mcp_call`; it then incorrectly fell back to Web and aborted;
- the first memory attempt performed unnecessary retrieval, hit the same read-only MCP block, and aborted without a final answer.

The reruns corrected the test harness without changing the frozen Skill snapshot. Sanitized records preserve relevant tool calls, tool results, final answers, assessments, and source-session identifiers under `evals/regression/`.

**Behavioral release gate: 6/6 valid runs PASS.** This clears the prior behavior block; packaging and publication still require final validation and independent review of the release candidate.
