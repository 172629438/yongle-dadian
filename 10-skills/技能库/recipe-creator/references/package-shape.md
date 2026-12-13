# Recipe package shape and Hana casting boundaries

## A Recipe is a normal Skill package

```text
<recipe-name>/
  SKILL.md
  assets/<template>.card.html      # complete installed template
  assets/<optional-image>.jpg      # selected explicitly when minting
  references/<longer-guidance>.md
```

Use frontmatter like:

```yaml
---
name: harbour-tide-table
description: "Mint a tide table card for a named harbour. Use when someone asks for tides, a tide chart, or high water at a harbour."
profile: card-skill
---
```

`description` is the discovery surface that stays available to the model. Say
what a user asks for, not a list of implementation files. The Recipe itself
uses `profile: card-skill`; the general Recipe Creator Skill does not.
Omit an author `version` field. Edit the Recipe contents directly; Hana detects
updates from package hashes and preserves user-modified copies.
Use the installed name/ref returned by `extension_manager` when constructing
template references; a working directory's name need not be the final install
identity. Hana's per-Agent activation is managed by `extension_manager`, not
by assuming a frontmatter default will keep an installed Recipe disabled.

## Template source versus a card package

Hana's `show_card.template` accepts only an **installed, validated** reference
of the form `recipe-name/assets/file.card.html`. For a complete HTML template,
Hana copies that document into the minted package; it does not automatically
carry sibling media files beside the template. The optional `assets` parameter
selects existing recipe, session-file or authorized local-file resources to
copy into this particular card. A media-free template stays self-contained.
Its optional `state` replaces the template's entire default state; it does not
merge fields. Put every field the minted card needs in that replacement object.

A directory card package is a different source shape: it has a complete
`index.html` plus relative `assets/`, such as:

```text
<workspace-card-directory>/
  index.html
  assets/<image-or-style-file>
```

It is not currently a `show_card.template` source. Create a complete current
snapshot under the workspace card directory named by the host guide, then mint
it with `show_card.file`. A `file` source cannot take a separate `state`
parameter. Do not invent a private directory-template flag or claim that
Recipe installation validates arbitrary `assets/name/index.html` directories.

For a workspace directory card, keep media in that card package's own `assets/`
directory and use relative paths. For a complete installed template, select
media explicitly when minting, for example:

```json
{
  "title": "Harbour overview",
  "template": "harbour-tide-table/assets/overview.card.html",
  "assets": [{
    "path": "assets/coast.jpg",
    "resource": { "kind": "recipe", "name": "harbour-tide-table", "path": "assets/coast.jpg" }
  }]
}
```

The template or its state refers to `assets/coast.jpg`. This is a per-card copy,
not a shared absolute path or an implicit copy of the entire Recipe. Asset
paths stay below `assets/`; collisions, traversal and unauthorized sources
fail explicitly. The current asset-source kinds are `recipe`, `session-file`
and `local-file`, not a URL download. Legacy fragment sources do not accept
non-empty assets lists; a complete document is the media-capable form.

Tiny decorative `data:` URIs remain possible, but large media does not belong
inside tool arguments. A live external URL may wait for host permission, so
the initial snapshot must remain meaningful without it.

## Complete documents, manifest, and state

An installed template is a complete HTML document with a readable `<title>`.
Use one optional manifest and one optional static state snapshot:

```html
<script type="application/json" data-card-manifest>
{
  "spec": "1.0",
  "toolBindings": { "stamp-time": { "tool": "time.now" } },
  "stateSchema": {
    "type": "object",
    "properties": { "stampedAt": { "type": "string" } }
  }
}
</script>
<script type="application/json" data-card-state>
{ "stampedAt": "Not stamped yet" }
</script>
```

`card.state` is one card instance's memory. Use it for content the reader
should see again. `stateSchema` documents that shape and may make an invalid
write fail; it is not a permission. Keep runtime state within the host's
64 KiB budget.

Restore saved state before enabling controls that overwrite it. Cards minted
from the same Recipe are separate instances: do not give them a shared
`localStorage` key or copy one instance's progress into another. The host
bridge owns persistence, including its advertised `local_fallback` mode. If
the bridge is absent, keep the burned-in snapshot readable and describe any
temporary edits as lasting only while that file is open; do not invent a
second persistent store or promise a save that did not succeed.

`dataSchema` is different: it describes a separate host-owned document. The
Agent writes that document through Hana's `update_card_data` tool using the
card entity id; the card reads it through `card.data.get()`. It grants no
card-side write authority and must not be used as a second state store.

When a Recipe owns localized UI labels, put `uiLanguage` in the Recipe's state
contract. Choose an explicit language from the request or conversation, and
changing it must not overwrite title, body, or other user content.

## Optional display and Hana layout

`display.preferredWidthPx` is an optional manifest preference, not a
permission. Use it only within the valid range documented by the host guide;
do not invent another width field. For full-height layouts, use the host's
`data-card-sizing="viewport"` regime rather than unconditional viewport units.

For default Hana chat cards, reserve only the top-right rectangle, 100 CSS
pixels wide by 40 CSS pixels high, for host controls. Keep text, data graphics
and interactive controls out of that rectangle; backgrounds and purely
decorative artwork may bleed into it. The rest of the top row is available
for normal content. On Chalkboard, detached windows or other surfaces,
respect the actual host controls: this rectangle is not a universal limit.
Read the host
guide for current bridge and delivery details, and the house-style reference
only when an explicitly Hana-styled card needs its visual language.
