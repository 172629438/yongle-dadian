---
name: recipe-creator
default-enabled: true
description: "Create, improve, extract, or convert a reusable Hana card Recipe from a user request, an existing card, or an existing Skill. Use when the user asks to make a card reusable, save a card pattern, build a card template/Recipe, turn a Skill into a Recipe, add a card UI to a Skill, or says they will need this kind of card again. When the same kind of card is requested again, proactively offer to turn the proven pattern into a Recipe. 创建、改进、从现有卡片提炼，或将已有 Skill 转化为可复用的 Hana 卡片 Recipe。用户要求把卡片做成配方、保存可复用模板、制作卡片配方、把 Skill 做成配方或给 Skill 配图形界面，或表示以后还会需要同类卡片时使用；同类卡片第二次出现时，应主动建议提炼为 Recipe。"
metadata:
  icon: assets/icon.png
---

# Recipe Creator

Use this Skill to create a reusable **Recipe**: a standard Agent Skill package
whose frontmatter declares `profile: card-skill` and whose templates mint one
kind of interactive card. This Skill itself is an ordinary Skill; do not add a
recipe profile to this file.

## Start from the request that exists

Start whenever the user explicitly wants a reusable card pattern. Do not make
them prove that they will ask twice. A second similar request is a useful moment
to offer a Recipe proactively, not a qualification test.

There are four useful starting points:

- **Create**: the user describes a new repeated need. Capture its trigger,
  desired first view, controls, data sources, and what must stay consistent.
- **Improve**: read the existing Recipe, its template, and the concrete failure
  or feedback before proposing changes. Preserve parts that already meet the
  user's need.
- **Extract**: when a card is visible in the conversation, inspect it first.
  Derive its state, controls, bindings, visual choices, and defaults from what
  is already there; ask only about choices the card cannot answer.
- **Convert**: when the user points to an existing Skill to turn into a Recipe
  or give a card UI, read the full source Skill package first (`SKILL.md`,
  `references/`, `scripts/`, `assets/`). Share an honest fit verdict before
  designing templates (keep as a plain Skill, upgrade 1–3 high-value moments
  into Recipe cards, or build a v2 App with `hana-app-creator`). Read
  `references/convert-skill.md` before drafting.

Write a short Recipe brief before implementation: likely user phrases, initial
snapshot, persistent state, controls and outcomes, optional host capabilities,
three-host behavior, visual invariants, and the installation target. Ask about
only the decisions that materially change that brief.

## Use the right sources

Read the current host contract named in the `show_card` tool description before
writing or changing a Hana card. It is the authority for the live bridge,
resource location, titlebar, delivery, and supported host tools. When the user
does not ask for another visual system, prefer reusing the built-in
`hana-card-style` kit (`recipes/hana-card-style/assets/hana-card-style.css`, optional
`recipes/hana-card-style/assets/hana-card-style.js`, and `recipes/hana-card-style/references/components.md`) with
`display.styleProfile: "custom"`, and consult `hana-folio` or utility
house-style references when presentation layouts or artwork fit. Each built-in
package is an optional Hana adaptation, not part of the portable card protocol:
any of them may be disabled and none is required to create a Recipe. Carry only
the specific CSS, JS, or media assets each template actually uses (explicitly
via `show_card.assets`, or copied into the Recipe's own `assets/` for standalone
portability).

Read these references when their decision is relevant:

- `references/package-shape.md` for Recipe files, template sources, manifests,
  state, host data, `uiLanguage`, display, and Hana-specific casting boundaries.
- `references/binding-criteria.md` for bindings, `emit`, `track`, permissions,
  envelopes, and extension capability checks.
- `references/three-hosts.md` for degradation, standalone safety, and the
  validation checklist.
- `references/convert-skill.md` when turning an existing Skill into a Recipe:
  fit triage, splitting workflows into focused cards, mapping actions to direct
  bindings versus `emit`, style reuse, source provenance, and preventing trigger
  collisions with the source Skill.

The complete examples under `assets/examples/` are starting points for testing
the contracts they demonstrate. They are not an instruction to copy a visual
style unchanged.

## Build a draft, then make it real

1. Write a draft Recipe package: frontmatter, concise trigger description,
   template path and state contract, interaction rules, capability/degradation
   behavior, and a complete installed template. Local media can accompany a
   complete template through show_card's explicit assets list; its relative
   destinations match the paths the template renders. A template does not
   automatically carry neighboring files. A separate complete directory card
   package remains useful for a custom workspace/file source.
2. Give each template a useful real snapshot and a human-readable `<title>`.
   A template must be a working card, not an empty wireframe.
3. Validate the package with the host validator. Fix validation failures rather
   than adding a fallback that hides them.
4. Mint one card from the draft using a real representative request. When a
   direct one-off card is a meaningful baseline, mint that too and compare the
   two with the user. The Recipe should make the repeated task clearer,
   faster, or more reliable.
5. Open the produced card outside the host as well. Check the snapshot,
   controls, placeholders, and wording in the capability-limited states.
6. Present the result for review. Change only what the feedback or validation
   shows, re-mint the affected example, and iterate until the user is satisfied.

Do not force a fixed number of interviews, comparisons, or iterations. A simple
card may need one review; a capability-rich card needs more evidence.

## Finish and hand over

Keep the Recipe portable: it describes card behavior and tool needs as intent;
the mint for the current host wires concrete tool names and parameters. State
what the card can do when a capability is absent instead of inventing a hidden
fallback.

Package the completed directory as a `.skill` or `.recipe` archive when the
user needs a bundle; Hana also accepts the prepared directory directly. Read
the current `extension_manager` schema and install through that tool:

```json
{
  "kind": "recipe",
  "action": "install",
  "source": { "type": "local", "path": "<absolute path to the prepared Recipe directory>" }
}
```

Do not write directly into managed Skills or Recipes directories. Installation
is shared and enablement is per Agent. If the manager returns
`awaiting_confirmation`, present the staged summary and wait for the required
user confirmation; a staged package is not installed. After that confirmation,
use `action: "confirm"` with the returned `stagedId`, or inspect the installed
extension if the UI completed it. A confirmed install enables the Recipe for
the installation's Agent; inspect the actual state and use the manager's
`enable` or `disable` action when the user requested a particular setting.
Do not promise that an agent-installed Recipe automatically stays disabled.

Once installation is authorized, finish ordinary preparation and packaging
without repeatedly asking for the same approval. Honor any confirmation the
manager still requires, and report installation and activation separately.

When a Recipe was converted from an installed Skill, leave the source Skill
untouched and install the Recipe under a distinct name. After confirmation,
remind the user to disable the original Skill (or use `extension_manager`'s
`disable` action once they confirm) so parallel Skill and Recipe discovery lists
do not compete on the same trigger phrases.
