# Live HanaAgent MCP Smoke Test

Date: 2026-08-30

Status: **historical exploratory observation, not independently reproducible from this repository alone.** The raw gateway responses and fixed connector/runtime configuration are not committed.

## Purpose

Verify the HanaAgent-native routing sequence rather than direct connector-tool assumptions.

## Routing executed

1. Called `mcp_search_tools` with a capability query for multi-source paper discovery and lawful fallback download.
2. The gateway returned current matching tools, including unified search, fallback download, a read tool, and a Sci-Hub tool.
3. Called `mcp_describe_tool` before first use of unified search and fallback download.
4. Confirmed that the fallback schema exposes `use_scihub`.
5. Called unified search through `mcp_call`; no direct connector function was assumed in advance.
6. Did not call any download or Sci-Hub capability.

## Search call

Query:

```text
"structural battery" load-bearing electrochemical mechanical coupling
```

Sources: OpenAlex and Crossref. Depth: 2 results per source.

## Observed result

- The connector returned 4 records with no connector errors.
- Both OpenAlex records were relevant structural-battery reviews and included explicit abstracts plus candidate PDF URLs.
- One Crossref record was a lexical false positive about electrochemical-thermal coupling in ordinary lithium-ion batteries.
- One Crossref posted-content record directly addressed chemo-mechanical interface degradation in structural composite battery cathodes.
- Returned abstracts remain `ABSTRACT_READ` only after the abstract text is actually inspected.
- Returned `pdf_url` values remain candidate assets until publication identity passes; this test did not download or read them.
- The posted-content record must remain distinguishable from a peer-reviewed journal article.

## Design conclusions

1. `mcp_search_tools → mcp_describe_tool → mcp_call` works as the intended HanaAgent route.
2. Dynamic discovery exposes unsafe optional tools as well as safe tools; the Skill must select by policy, not availability.
3. Unified search still requires concept screening and publication-type handling.
4. Search success does not establish PDF identity, full-text readability, evidence quality, or study independence.
5. `download_with_fallback` may be used only with `use_scihub=false`; no download was needed in this smoke test.
