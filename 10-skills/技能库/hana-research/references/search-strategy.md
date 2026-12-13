# Search Strategy

## Search as progressive refinement

Use the least expensive source capable of answering the current question. Increase depth only when the direction is confirmed or a consequential claim requires stronger evidence.

A typical progression is:

1. conversation, research state, and supplied resources;
2. HanaAgent `web_search` and `web_fetch` for terminology and field orientation;
3. a small academic pilot search through a discovered MCP capability;
4. focused multi-source or source-specific paper retrieval;
5. lawful full-text acquisition, identity verification, and reading;
6. evidence-gap or contradiction-driven retrieval.

This progression is adaptive. Do not restart from the beginning when the user provides a precise question, known papers, uploaded files, or existing state.

## Capability negotiation

Before relying on an academic connector, inspect capabilities actually available in the current HanaAgent session.

Distinguish:

- paper discovery;
- stable identifiers and metadata;
- explicit abstracts;
- PDF, XML, or HTML acquisition;
- readable full text;
- citation relationships;
- source-specific filters;
- connector authentication and Agent enablement.

Use HanaAgent's MCP gateway rather than assuming external tools are directly loaded: discover the capability, inspect the selected tool schema before first use, then call it through the gateway. See [hanaagent-tool-routing.md](hanaagent-tool-routing.md).

For `paper-search-mcp`, prefer a discovered unified search capability for initial academic discovery, then use source-specific search, download, or read capabilities when their coverage or retrieval quality adds decision value. Prefer source-native and open-access paths.

Never call a Sci-Hub tool. When a discovered fallback downloader exposes `use_scihub`, set it explicitly to `false`. Otherwise use a fallback only when its current schema and description guarantee that unauthorized sources are disabled.

Tool names and capabilities may change. Do not maintain a fixed inventory.

If the connector is absent, disabled, or unauthenticated, explain the current boundary and point to:

https://github.com/openags/paper-search-mcp

The user manages it through HanaAgent Settings → Connectors and per-Agent tool controls. Do not install, host, fork, or maintain it as part of this Skill.

Use only public/open access, the user's lawful institutional access, or user-supplied files. Do not bypass paywalls or access controls.

## Evidence access states

Record what was actually obtained:

- `SEARCH_HIT`: discovery result or snippet only;
- `METADATA_ONLY`: title, authors, year, venue, identifiers;
- `ABSTRACT_READ`: an explicit abstract was opened and read;
- `FULLTEXT_FILE_AVAILABLE`: an accessible asset passed the paper-identity Gate;
- `FULLTEXT_TEXT_READ`: verified article body text was parsed or read;
- `FULLTEXT_LOCATED`: the passage, table, figure, equation, section, page, or data row supporting a claim was located in verified full text.

Treat every discovered, attached, or downloaded PDF, HTML page, XML file, repository copy, or supplement as a candidate asset first. Verify title, authors, stable identifier, document type, and publication-version relationship. Until identity passes, retain the paper's existing access state and record the asset separately.

SessionFile identity, a successful parser return, and a tool named “read paper” do not independently justify a stronger evidence state.

## Web orientation

Use `web_search` to discover language and candidate sources. Use `web_fetch` to inspect authoritative pages.

Prefer:

1. standards bodies, government agencies, scientific organizations, and official documentation;
2. universities and research institutes;
3. publisher, journal, repository, and database pages;
4. high-quality reviews for vocabulary and citation discovery;
5. general pages only for orientation.

Search snippets are leads. They are not abstracts or scientific evidence. Web orientation may propose vocabulary and branches, but it must not seed an assumed conclusion that paper search merely confirms.

## Concept and query evolution

Maintain a concept model rather than a flat keyword list. Concepts may represent:

- object, population, material, system, or phenomenon;
- process, exposure, intervention, or method;
- context, environment, boundary condition, or application;
- outcome, response, performance metric, or failure mode;
- mechanism, mediator, moderator, or explanatory factor;
- comparison, exclusion, or competing interpretation.

Within a concept, expand synonyms, abbreviations, spelling variants, controlled vocabulary, formulas, legacy terms, and field-specific phrases. Across concepts, combine only meaningful intersections.

As research proceeds:

- the vocabulary pool may expand;
- individual queries should become more discriminating;
- exclusions should remove known ambiguities;
- evidence gaps should generate targeted queries;
- ineffective terms should be retired or marked uncertain.

Record where an important term came from and what ambiguity or retrieval gap it resolves.

## Search purposes

Do not require fixed round labels. Select purposes dynamically:

- vocabulary discovery;
- strict intersection of core concepts;
- known-paper verification;
- citation or related-paper expansion;
- method or measurement retrieval;
- contradictory or null-result retrieval;
- recent update search;
- evidence-gap search.

Every substantial query should have a purpose. Avoid exhaustive keyword permutations.

## Source selection

Choose sources according to the question and available evidence, not a universal database ranking. Broad indexes, disciplinary databases, repositories, preprint servers, standards databases, and patent sources play different roles.

Preserve the connector/source, tool capability, query purpose, important filters, and errors for decision-relevant searches. A connector or source failure is a coverage limitation, not evidence of absence.

## Candidate identity and deduplication

Prefer stable identities:

1. DOI;
2. PMID, PMCID, arXiv ID, or another source-stable identifier;
3. normalized title with authors and year.

Recognize that a preprint, conference paper, journal extension, correction, repository copy, supplement, and database record may be related publications or the same underlying study. Merge duplicate records while preserving version relationships.

Do not count multiple records, reports, reviews, or versions as independent evidence.

## Known-paper validation

When the user supplies known papers, verify whether they are retrieved and correctly identified. If one is missing, investigate:

- terminology or spelling;
- date or document-type filters;
- indexing delay;
- source coverage;
- title or identifier mismatch;
- query depth or ranking;
- connector/tool availability;
- SessionFile or paper-identity mismatch.

Use the result to improve strategy. Do not guarantee completeness from known-paper recall alone.

## Prioritizing papers for reading

Prioritize by decision value:

- direct relevance to the current claim;
- ability to distinguish competing explanations;
- methodological adequacy for the question;
- access to conditions, data, or limitations;
- independence from existing evidence;
- role as an original study, method, replication, boundary case, or contradiction;
- recency when the field changes rapidly;
- scholarly influence and venue only as secondary navigation signals.

Journal prestige, citation count, author institution, and novelty cannot substitute for article-level evidence quality.

## Gap-driven retrieval

After preliminary synthesis, search only for gaps capable of changing the answer, such as a missing design, untested condition, conflicting outcome, alternative mechanism, null result, uncertain independence, key inaccessible full text, or outdated coverage.

Explain why another round is worth its cost.

## Stopping

Stop or pause when:

- the user's decision can be supported at the agreed evidence level;
- new searches produce little decision-relevant information;
- remaining gaps require user-provided full text or unavailable capability;
- unresolved disagreement cannot be reduced with accessible evidence;
- further work belongs to a formal review protocol;
- the user chooses to narrow, pause, or conclude.

Phrase absence cautiously:

> No relevant study was identified in the sources, queries, dates, connector state, and access conditions used in this session.

Do not claim that no literature exists unless supported by a suitable documented search design, and retain the scope boundary even then.
