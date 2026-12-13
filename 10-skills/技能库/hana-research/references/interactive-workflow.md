# Interactive Research Workflow

## Purpose

Treat literature research as a collaboration that can change the question, not as a one-shot report generator. Move only as deep as the current decision requires. Pause when new evidence creates a meaningful branch, risk, or need for user input.

The stages below are states that HanaAgent may revisit. They are not a mandatory sequence for every task.

## Entry modes

Infer the entry mode from the conversation and available state. Ask only when the distinction changes the next action.

### Direction finding

Use when the user has a broad interest, an observation, a material or system, but no stable research question.

Goal:

- discover the field's language and major branches;
- expose assumptions and adjacent directions;
- help the user formulate candidate questions.

### Question deepening

Use when the user has a question but its scope, variables, comparison, or intended conclusion remains unclear.

Goal:

- make the question answerable;
- identify the evidence dimensions required;
- distinguish background, mechanism, performance, method, risk, and gap questions.

### Focused evidence review

Use when the user already has a precise question, known papers, a protocol, or explicit inclusion boundaries.

Goal:

- verify identities and coverage;
- retrieve the most decision-relevant evidence;
- synthesize within the confirmed scope.

### Known-paper or claim verification

Use when the user provides a DOI, title, SessionFile, current document, PDF, or scientific claim.

Goal:

- resolve the resource and verify the paper or claim first;
- avoid restarting broad discovery unless verification exposes a larger gap.

## Lightweight orientation

For broad or uncertain topics, begin with HanaAgent `web_search` and `web_fetch` when available. Use authoritative pages to learn terminology, subfields, institutions, standards, and candidate primary sources.

Do not treat search snippets or general web pages as empirical paper evidence. Trace consequential scientific claims to primary literature before relying on them in synthesis.

Skip or abbreviate orientation when the user supplies a precise research question, a mature query strategy, an uploaded paper set, or an existing research state.

## Direction checkpoint before heavy paper search

Before broad academic retrieval, return a compact field map:

- current interpretation of the user's goal;
- important terms or ambiguities discovered;
- plausible research branches;
- what paper search would resolve;
- a recommended direction;
- one decision question.

Wait for the user's answer unless they explicitly delegated the choice or requested uninterrupted execution.

## Risk-triggered checkpoints

Use these state names in working notes when useful. They describe decision conditions, not a mandatory sequence:

- `SCOPE_UNCLEAR`
- `MCP_CAPABILITY_INSUFFICIENT`
- `RESOURCE_IDENTITY_UNCLEAR`
- `DIRECTION_CONFIRMATION_REQUIRED`
- `COVERAGE_GAP`
- `FULLTEXT_REQUIRED`
- `CONFLICT_REQUIRES_DECISION`
- `READY_TO_DELIVER`

For each triggered checkpoint, state the trigger, HanaAgent's recommendation, the user's meaningful options, and the safe degraded path if the user defers. Simple, precise, or explicitly delegated tasks may skip checkpoints that cannot change the outcome.

### Resource checkpoint

Trigger when a deictic reference, visible UI item, attachment label, or duplicate filename leaves the intended input uncertain.

Inspect UI context or SessionFile records first. Skill/project files are not candidate papers merely because they were read to execute the task. If resource identity remains ambiguous, ask one concise identification question and stop. This hard stop forbids workspace scanning, unrelated project inspection, path guessing, acquisition menus, silent selection among similarly named files, or replacement with a web copy.

### Scope checkpoint

Trigger when the question has multiple reasonable populations, systems, settings, outcomes, comparisons, time ranges, or evidence standards.

Present the consequence of each option and recommend one. Ask one question.

### Coverage checkpoint

Trigger when a major source, date range, language, discipline, or publication type remains uncovered, or when connector/source failures materially limit the map.

State what was covered, what was not, and whether the gap could change the conclusion.

### Direction checkpoint

Trigger when initial results reveal distinct research branches, a mistaken term, an overlooked variable, or a more promising question.

Do not silently redirect the research. Explain what changed and ask the user whether to revise the direction.

### Full-text checkpoint

Trigger when a consequential conclusion requires methods, conditions, numbers, figures, tables, limitations, or mechanism details unavailable from the abstract or current extraction.

List only the papers worth the user's effort. For each, explain:

- stable identifier and lawful link when available;
- why it is decision-relevant;
- what cannot be verified without the full text;
- whether an accessible substitute exists;
- whether a candidate asset exists but still needs identity or parsing verification.

Offer to continue at abstract level with an explicit limitation, wait for a user-provided SessionFile/PDF, or pursue an alternative source. If the user does not decide, preserve the claim as unresolved and do not silently upgrade it.

### Conflict checkpoint

Trigger when comparable studies materially disagree or when competing explanations remain plausible.

Before weighing the disagreement, check whether publications represent independent studies or reuse the same dataset, sample, project, implementation, or policy intervention. Then classify conflict by scope, conditions, measurement, design, analysis, or reporting. Offer choices such as further retrieval, narrowing scope, or retaining parallel conclusions.

### Delivery checkpoint

Trigger before turning exploratory work into a formal report, proposal input, or decision document.

Confirm the intended evidence standard and unresolved items that must remain visible.

## Progress updates

A checkpoint update should be concise and decision-oriented. Do not narrate Skill loading, internal evaluation instructions, or routine tool plumbing. Adapt headings rather than forcing a template. It normally contains:

- what is currently understood;
- what changed in this round;
- evidence level and important limitations;
- HanaAgent's recommended next step;
- one question the user can decide.

Do not repeat the entire history. Show the delta.

## Asking well

- Ask one decision at a time.
- Propose a recommended answer and briefly explain why.
- Avoid asking for information that tools, UI context, session files, or existing state can provide.
- Avoid turning the session into an intake questionnaire.
- Preserve the user's terminology while introducing more precise field terms.
- When the user is uncertain, offer concrete alternatives grounded in preliminary findings.
- When the user delegates, make the decision and report it at the next meaningful checkpoint.

## When not to interrupt

Do not pause for routine searches, metadata normalization, deduplication, citation formatting, ordinary ResourceIO resolution, or minor query refinements. Continue when the next action is reversible and unlikely to change the research direction.

## Ending or pausing

Before a long pause, context reset, session handoff, or formal delivery, recommend creating or updating `research_state.md` as described in [research-state-and-delivery.md](research-state-and-delivery.md).

A task can end with an unresolved result. State the most informative next source, tool capability, evidence, or experiment instead of manufacturing closure.
