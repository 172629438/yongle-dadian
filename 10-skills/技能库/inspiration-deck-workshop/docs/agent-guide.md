# Agent Guide

Agents must create decks from templates first, validate before reporting completion, and keep speaker-only content inside `<aside class="notes">`.

Required flow:

1. Run `node tools/cli.mjs doctor`.
2. Run `node tools/cli.mjs new <name> --template starter --theme clear-board`.
3. Edit `examples/<name>/index.html`.
4. Run `node tools/cli.mjs validate examples/<name>`.
5. Export only when requested:
   - PNG: `node tools/cli.mjs export examples/<name> --format png --out dist/<name>-png`
   - PDF: `node tools/cli.mjs export examples/<name> --format pdf --out dist/<name>.pdf`
6. Report the verified HTML path, validation result, and any export paths that were actually created.

Plain `validate` is non-mutating. Use `--write-manifest` only when intentionally refreshing a manifest.
