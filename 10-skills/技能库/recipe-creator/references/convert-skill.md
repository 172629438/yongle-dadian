# Converting an existing Skill into a Recipe

Read the complete source Skill package before proposing a design: `SKILL.md`,
`references/`, `scripts/`, `assets/`, declared tool or MCP dependencies, and
any upstream metadata. Do not design from the Skill's description alone.

## 1. Triage fit honestly first

Not every Skill benefits from a graphical card. Every installed Recipe stays as
a discovery line in the model's context, and wrapping a plain-text workflow in a
redundant card makes simple tasks slower. Give one clear recommendation before
writing templates:

- **Keep as a plain Skill**: pure rules, style guides, review checklists,
  thinking methods, or tasks whose full answer fits cleanly in chat prose.
- **Upgrade to a Recipe**: multi-field input or approval gates, dense
  structured or media-rich results that users scan or annotate, living status
  worth refreshing or pinning, or repeated fixed actions.
- **Recommend a v2 App (`hana-app-creator`)**: long-running background
  services, multi-step local file writes, frequent free-form CLI execution with
  arbitrary runtime flags, or a full standalone workbench.

State the trade-offs plainly. Do not turn triage into a refusal gate when the
user explicitly wants to proceed: if they still want a Recipe, narrow the first
version to the 1–2 moments where a card clearly beats plain text.

## 2. Split by intent into small cards

Do not fold an entire Skill manual into one giant workbench card. Identify the
1–3 highest-value moments in the workflow, such as:

- an **input or decision gate** that collects bounded options, scope, or
  confirmations in one pass;
- a **result or review card** for dense comparisons, media previews, timelines,
  or item-by-item annotations;
- a **living status or quick-action panel** that stays useful when pinned or
  reopened.

Build one focused template per intent and keep reasoning, prose rules, and
edge-case guidance in `SKILL.md` and `references/`. Route by user intent in
`SKILL.md` so users never have to memorize template names.

When a conversion splits into multiple cards or involves non-trivial binding
trade-offs, confirm the blueprint once before writing templates — either with a
concise brief or by minting one lightweight one-off review card listing the fit
verdict, proposed cards, action routing (`invoke` vs `emit`), style choice, and
whether to disable the source Skill.

## 3. Reuse Hana's card style by default

When no other visual language is requested, build on the optional built-in
`hana-card-style` kit rather than hand-authoring a new stylesheet from scratch:

- Read `hana-card-style`'s `recipes/hana-card-style/references/components.md` for reading blocks,
  metrics, tables, badges, media frames, local controls, keyboard tabs
  (`[data-hs-tabs]`), data-driven charts (`renderChart`), and the six-color
  categorical palette.
- Keep its page geometry: square outer edge (`hs-page`, no outer border-radius,
  border, or shadow — the host frame clips outer corners), a thin white mat on
  body images (none on full-bleed banners or headers), and sideways tabs or a
  fixed-height pager when content exceeds one frame instead of a long scrolling
  strip.
- Declare `"display": { "styleProfile": "custom" }` in the template's
  `data-card-manifest` JSON so host global visual defaults step aside while
  `--hana-*` theme tokens and standalone defaults remain active.
- Carry only what the template uses: `assets/hana-card-style.css` alone for
  static cards; add `assets/hana-card-style.js` only when local interactive
  controllers or charts are required. Never copy the entire kit or its example
  gallery into a minted card.
- Pick the delivery form that matches your target:
  - **Hana-installed reuse**: pull the chosen file(s) at mint time through
    `show_card.assets`, for example `{ "path": "assets/hana-card-style.css", "resource": { "kind": "recipe", "name": "hana-card-style", "path": "assets/hana-card-style.css" } }`.
  - **Self-contained portable bundle** (works when `hana-card-style` is
    disabled or on another showcard host): copy the chosen CSS/JS file(s) into
    the new Recipe's own `assets/` directory and pass them through
    `show_card.assets` referencing that Recipe.
- Consult `hana-folio` when presentation layouts or atmosphere artwork fit.
  Verify availability before referencing any built-in Recipe; if
  `hana-card-style` is disabled or unavailable, fall back to minimal
  self-contained CSS built on `--hana-*` variables with standalone defaults.

## 4. Map actions to showcard binding boundaries

Describe every tool need as **intent** in the Recipe prose and wire concrete
host tool names and schemas at mint time (see `references/binding-criteria.md`).
Split source Skill actions into two buckets:

- **Direct in-card `card.invoke` binding** — only when parameters fit the
  host's fixed contract:
  - Read-only file or directory reads (`file.read`, `file.list`), `time.now`,
    and host-approved `fetch.request` (with explicit `input.hosts`, where the
    host supports it).
  - `command.run`: runs without a shell or custom `env`; executable, `args`,
    and `cwd` are fixed at mint time and cannot be changed or appended at
    runtime. Use it for fixed status checks, preset runs, or pinned read-only
    commands — never free-form user arguments.
  - Borrowed external MCP tools (`mcp__*`): runtime card calls may populate
    only explicitly declared `slots`; all other fields stay fixed at mint time.
  - Side-effecting commands and borrowed MCP tools require an explicit user
    gesture (`userGesture`); do not expect them to auto-run when a card opens.
- **Wake the Agent via `card.emit`** — whenever an action needs newly chosen
  file paths, arbitrary CLI flags, multi-step reasoning, or write operations
  that the host does not expose as card bindings. Do not assume a host lends
  internal Agent tools directly to cards. Collect and validate structured input
  inside the card, then emit once to wake the Agent.

Respect runtime size and packaging limits:

- Keep `card.state` within the 64 KiB budget; use host-owned `card.data`
  documents when the Agent pushes larger read-only refresh payloads.
- Keep `card.emit` serialized JSON payloads at or under 8192 UTF-8 bytes (send
  IDs, selections, or compact diffs instead of full documents).
- Handle truncated external tool responses cleanly (hosts truncate large tool
  outputs above 256 KB with preview metadata).
- Keep the source Skill's helper `scripts/` inside the Recipe when the Agent
  runs them to gather or prepare data before minting. Remember that a
  single-file `*.card.html` template does not auto-copy sibling files; list
  local media, CSS, and JS explicitly in `show_card.assets`. Multi-file
  directory packages (`index.html` + `assets/`) use workspace `show_card.file`
  and cannot take a separate `state` parameter.

## 5. Isolate naming, record provenance, and prevent collisions

- Never edit a third-party or system-owned built-in Skill in place; future
  updates will overwrite local edits. Create a new Recipe package under a
  distinct name with `profile: card-skill` in its frontmatter, and omit a
  top-level author `version` field (see `references/package-shape.md`).
- Record source traceability inside frontmatter `metadata` (for example,
  `metadata.upstream` with the source Skill's name, origin repository or
  location, and baseline version or content hash) so upstream updates can be
  diffed and re-applied cleanly.
- In Hana, Skills and Recipes live in separate parallel discovery lists with no
  shadowing mechanism. If the new Recipe covers the same trigger phrases as an
  installed source Skill, remind the user after install confirmation to disable
  the original Skill (or disable it via `extension_manager` with explicit
  confirmation).
- Preserve portable degradation: on a Skill host without showcard support,
  `SKILL.md` should still describe a coherent workflow and fallback output.

## 6. Compare against the original Skill

Validate every template and inspect the minted card in a standalone browser
(`references/three-hosts.md`), confirming that copied CSS/JS assets resolve
offline and unavailable host controls explain their state without throwing.
Then run one representative request through the new Recipe and compare it
against the original plain-Skill conversation baseline. Keep only cards and
controls that demonstrably reduce turns, sharpen scanning or review, or make
confirmations safer.
