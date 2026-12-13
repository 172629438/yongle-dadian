# HanaAgent Tool and Resource Routing

## Purpose

Use HanaAgent's current capabilities without assuming a fixed tool inventory. Separate four identities:

1. the user's intended research object;
2. the academic publication and its versions;
3. the HanaAgent resource or SessionFile;
4. the evidence passage actually read.

A valid identity at one layer does not prove the next.

## Current-run truth rule

Tool knowledge is not tool execution. A visible tool list, connector name in the prompt, Skill instruction, working directory, or remembered capability cannot support a claim that HanaAgent checked, found, searched, opened, or read something.

Only describe an action after the current run contains its actual tool result. Without that result:

- UI/resource identity is unresolved;
- MCP capability is undiscovered;
- an academic query is not searched;
- memory is not reverified;
- source-specific facts remain unavailable.

Do not compensate with plausible filenames, source lists, paper titles, bibliographic details, mechanisms, or quantitative values.

## Resolve visible and attached resources

When the user says “this,” “current,” “open,” “selected,” or “pinned,” call `current_status(action="get", key="ui_context")` before choosing a file. The Skill directory, its references, evaluation fixtures, and the Agent's current working directory are instruction/work resources, not the referenced paper unless the user explicitly identifies them. If UI context is empty or ambiguous, ask one concise identification question and stop. This is a hard stop: do not scan the workspace, inspect unrelated project files, guess a path, present acquisition routes, or replace the user's resource with a web copy before identity is resolved.

For uploaded or session-produced files:

1. call `current_status(action="get", key="session_files")` when the relevant file identity is not already known;
2. use the SessionFile `fileId` as the stable session contract;
3. read through ResourceIO-aware tools when possible;
4. call `materialize(fileId="<session-file-id>")` only when a path-based reader, parser, or command actually needs a local absolute path;
5. never reconstruct HanaAgent cache paths from labels or visible filenames.

SessionFile establishes resource identity and delivery ownership. It does not establish paper identity, scientific quality, or full-text readability.

## Web orientation

Use `web_search` for lightweight discovery and `web_fetch` for known pages and authoritative source text. Start a browser only when interaction, login, dynamic rendering, or visual inspection is genuinely required.

Web results may establish terminology, official documentation, institutional facts, standards context, and candidate sources. Search snippets do not become abstracts or paper evidence.

## Discover and call MCP tools

Treat external connectors as optional and changeable.

1. Search by capability with `mcp_search_tools`, such as multi-source paper discovery, DOI metadata lookup, open-access lookup, PDF download, or paper text extraction.
2. Before the first call to a selected external tool in the conversation, inspect its current schema and example with `mcp_describe_tool`.
3. Invoke it through `mcp_call` using the returned server ID, exact tool name, and current arguments schema.
4. Record source, query purpose, important filters, returned evidence level, and material errors.

When a sufficiently specific academic query is supplied, perform this sequence immediately if the gateway tools are available; do not delay the pilot search with routine scope questions. Do not infer that read-only access blocks read-only MCP search; trust the actual permission review or call error. If gateway tools are absent, report that exact capability boundary and mark the query not searched. Do not silently replace the route with `web_search`. Never infer connector identity, supported sources, source count, tool calls, paper results, date-sensitive facts, or citation counts from the prompt, Skill, visible tool reference, or memory; require a corresponding current-run tool result.

Do not paste or maintain a fixed inventory of every connector tool. A connector may add, remove, rename, disable, or reconfigure tools.

If an expected MCP call fails in a way that may reflect connection or authentication state, inspect `mcp_connectors_status` before changing the scientific search strategy. Distinguish:

- connector stopped or unauthenticated;
- tool unavailable or disabled for this Agent;
- upstream API failure or rate limit;
- zero relevant scientific results.

Only the last item is a retrieval result, and even it is bounded by query and coverage.

## paper-search-mcp policy

When a compatible `paper-search-mcp` connector is available:

- prefer a discovered unified multi-source search capability for the pilot search;
- use source-specific search when disciplinary coverage, filters, or retrieval quality adds decision value;
- inspect metadata, abstract, download, and read capabilities separately;
- treat returned `pdf_url` or successful download as a candidate asset until paper identity passes;
- prefer source-native, repository, and open-access routes.

Never invoke a Sci-Hub tool. If a discovered fallback downloader exposes a `use_scihub` argument, pass `false` explicitly. If the current schema cannot guarantee that unauthorized fallback is disabled, do not use that fallback.

The Skill does not install or configure the connector. Direct the user to the official project and HanaAgent's Settings → Connectors when capability is missing.

## Read Office and PDF documents

Inspect current document-reading capability rather than assuming a parser exists.

- When `office_read_document` is available, prefer it for PDF, DOCX, XLSX, XLSM, text, Markdown, CSV, TSV, and HTML; otherwise inspect the current document-extraction capability rather than guessing.
- For a PDF, distinguish readable text from image-only or scanned pages. If no OCR capability is available, state that the document cannot yet support text-level claims.
- Use page ranges or continuation metadata for long PDFs instead of silently truncating them.
- Treat extracted text as `FULLTEXT_TEXT_READ` only after the asset passes paper identity and the relevant body text was actually read.
- Use `FULLTEXT_LOCATED` only when the supporting passage, table, figure, equation, page, section, or data row is identified.
- Do not infer content from a filename, preview image, PDF availability, or parser success status.

When a document tool's own Skill or guide is available, follow it. Do not route a paper-translation request into this research Skill merely because the input is a PDF.

## State files and authorized writes

Use structured file tools:

- `read`, `grep`, `find`, or ResourceIO-aware readers for inspection;
- `write` for a new state file or full replacement;
- `edit` for targeted updates to an existing state file.

Write only within the current workspace or another authorized folder. Before writing `research_state.md` into an unrelated repository, tell the user the target location and ask.

After creating or materially changing a user-visible deliverable, use `stage_files` with the resulting SessionFile identity or absolute path. Do not repeatedly stage an unchanged file.

## Subagents and background work

Use a subagent only when independent research branches, broad source exploration, or review would otherwise flood the main context. Keep simple retrieval and direct file inspection in the main Agent.

When delegating:

- provide the complete question, scope, evidence states, exclusions, and required source traceability;
- use read-only access unless the subagent must create a bounded output;
- do not let a subagent's prose automatically upgrade evidence access states;
- merge returned evidence only after checking identities, locators, and independence.

Continue useful main-thread work while a background task runs. Check status after foreground work is complete; do not poll repeatedly.

## Memory boundary

HanaAgent memory and prior session summaries can restore:

- user preferences;
- prior scope decisions;
- terminology;
- known identifiers;
- the location of a research state file.

They cannot establish a changing factual claim, paper result, quantitative value, mechanism, consensus, or research gap. Never say that memory or prior history was checked unless a current-run memory/context result actually supplied the relevant record. Reopen the source or mark the statement as unverified prior context. Do not substitute general domain knowledge for missing remembered evidence or invent a quantitative detail to make the memory sound complete.

## Failure reporting

For a material tool or access failure, report:

- the capability attempted;
- whether the failure was connector, authorization, source, format, parser, or coverage related;
- which access state remains valid;
- whether the gap could change the conclusion;
- the safest next option.

Do not hide a failed path by switching tools until the failure's cause and evidence consequence are understood.
