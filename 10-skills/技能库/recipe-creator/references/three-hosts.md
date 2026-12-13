# Capability, safety, and review checklist

## Design for the least capable reader

For each Recipe, decide behavior on three surfaces before polishing markup:

1. **Full Hana host**: state, declared tools, supported extensions, pinning,
   and delivery are available subject to authorization.
2. **State-only or limited host**: preserve the last useful snapshot, say when
   fresh data is unavailable, and disable or degrade controls that would fail.
3. **Standalone browser**: the card must remain readable and safe when someone
   opens the file directly. State may use local fallback; host calls must fail
   harmlessly and no background work can be assumed.

An optional extension is not a fourth host level. Negotiate it through
`card.capabilities()`. If `track` or `data.get` is absent, retain the snapshot
and make the optional control unavailable rather than inventing a substitute.

## Standalone safety

Tool-generated templates should carry a Content-Security-Policy that allows
their inline code but denies unapproved network access when opened outside a
host. Carry a small placeholder shim for blocked remote media. Follow the
current Hana host guide for its exact CSP and serving behavior; do not copy a
policy from an unrelated host or weaken a product policy merely to match an
example.

## Validate evidence, not just wording

Before handing over a Recipe, do all applicable checks:

- Validate each installed `.card.html` template and fix errors, including a
  non-empty `<title>`, valid manifest JSON, declared schemas, and no secrets.
- Mint a representative request from the draft. Confirm the initial snapshot
  is in the minted document and that an explicit template state replaces rather
  than merges defaults.
- Exercise a declared binding or record its controlled fake-host result; check
  the envelope before reading `result`.
- If the card uses host data or activity, verify `dataSchema`, `data.get`,
  later-only `onChange`, and `track` are used as separate channels.
- Open the output outside the host. Confirm it renders its snapshot, controls
  do not throw, and blocked resources have a usable placeholder.
- Show the result to the user and revise from observed feedback. Compare a
  direct one-off card when it is a useful baseline, not as ceremony.
