# Inspiration Deck Workshop

Inspiration Deck Workshop is a cross-platform static HTML presentation toolkit for local coding agents. It keeps decks as plain HTML/CSS/JS while providing a Node CLI and thin PowerShell/Bash wrappers for creating decks, validating structure, writing manifests, and exporting PNG/PDF output.

Phase 0 focuses on a working starter path: project skeleton, starter template, basic runtime, deck creation, validation, and manifest generation. Phase 1E adds browser diagnostics plus PNG/PDF export through the Node CLI and thin script wrappers.

Note: npm scripts become functional after the CLI is added in Phase 0 Task 3. Until then, Task 1 only establishes project metadata and scaffold directories.

License: not declared during the first phase.

## Phase 0 Verification

Run:

```bash
node tools/cli.mjs doctor
node test/validate-smoke.mjs
node tools/cli.mjs validate templates/starter --write-manifest
node tools/cli.mjs validate examples/demo --write-manifest
```

After validation, confirm both manifests exist:

```bash
test -f templates/starter/manifest.json
test -f examples/demo/manifest.json
```

## Phase 1A Verification

Phase 1A adds 15 built-in themes and a theme showcase deck at `templates/theme-showcase/index.html`. The showcase contains 16 slides: one cover slide plus one preview slide for each theme.

Run:

```bash
node tools/cli.mjs doctor
node test/validate-smoke.mjs
node test/themes-smoke.mjs
node tools/cli.mjs list themes
node tools/cli.mjs validate templates/starter --write-manifest
node tools/cli.mjs validate templates/theme-showcase --write-manifest
npm test
npm run test:themes
```

For a browser smoke check, serve the repository root and open the showcase:

```bash
python -m http.server 54124 --bind 127.0.0.1
```

Then visit `http://127.0.0.1:54124/templates/theme-showcase/index.html` and confirm keyboard navigation, overview mode, and theme stylesheet switching across the theme preview slides.

## Phase 1B Verification

Phase 1B adds 15 single-page layouts, a layout showcase at `templates/layout-showcase/index.html`, and layout smoke coverage.

Run:

```bash
node test/layouts-smoke.mjs
node tools/cli.mjs list layouts
node tools/cli.mjs validate templates/layout-showcase --write-manifest
```

For a browser smoke check, serve the repository root and open `http://127.0.0.1:54125/templates/layout-showcase/index.html`. Confirm the 16-slide showcase, keyboard navigation, overview mode, and distinct layout slide titles.

## Phase 1C Verification

Phase 1C completes six ready-to-copy deck templates under `templates/decks/`: `tech-talk`, `business-report`, `product-launch`, `social-carousel`, `course-module`, and `proposal-pitch`. Create a deck from any of them with:

```bash
node tools/cli.mjs new my-deck --template <deck-id>
```

List available deck templates with:

```bash
node tools/cli.mjs list decks
```

Run the Phase 1C smoke suite with:

```bash
node tools/cli.mjs doctor
node test/validate-smoke.mjs
node test/themes-smoke.mjs
node test/layouts-smoke.mjs
node test/decks-smoke.mjs
node tools/cli.mjs list themes
node tools/cli.mjs list layouts
node tools/cli.mjs list decks
npm test
npm run test:themes
npm run test:layouts
npm run test:decks
```

Manifest generation remains explicit. Use `--write-manifest` only when refreshing deterministic template artifacts; plain `validate` is non-mutating. Phase 1C does not promise PPTX export, canvas editing, or export workflows.

For a browser smoke check, serve the repository root and inspect at least `templates/decks/tech-talk/index.html` and `templates/decks/social-carousel/index.html`. Confirm initial render, slide navigation, overview mode with `O`, and notes overlay behavior with `N`; `tech-talk` includes speaker notes, while `social-carousel` should not expose notes.

## Phase 1D Verification

Phase 1D adds 15 CSS animations in `assets/animations/animations.css`, 5 lightweight HTML canvas FX in `assets/animations/fx-runtime.js`, and two showcase decks:

- `templates/animation-showcase/index.html`
- `templates/fx-showcase/index.html`

Run the Phase 1D closeout suite with:

```bash
node tools/cli.mjs doctor
node test/validate-smoke.mjs
node test/themes-smoke.mjs
node test/layouts-smoke.mjs
node test/decks-smoke.mjs
node test/animations-smoke.mjs
node test/fx-smoke.mjs
node tools/cli.mjs list templates
node tools/cli.mjs validate templates/animation-showcase --write-manifest
node tools/cli.mjs validate templates/fx-showcase --write-manifest
npm test
npm run test:themes
npm run test:layouts
npm run test:decks
npm run test:animations
npm run test:fx
```

For a browser smoke check, serve the repository root and inspect `templates/animation-showcase/index.html` and `templates/fx-showcase/index.html`. Confirm ArrowRight navigation, `O` overview mode, active-slide CSS animation retriggers, FX canvas rendering only on active FX slides, and no console errors.

The Canvas FX are lightweight deck-local HTML canvas effects. They are not a standalone visual companion app, and Phase 1D does not promise PPTX export or any new export workflow.

## Phase 1E Verification

Phase 1E adds browser diagnostics, PNG export, PDF export, and cross-platform wrapper coverage.

Run the closeout suite with:

```bash
node tools/cli.mjs doctor
node test/validate-smoke.mjs
node test/themes-smoke.mjs
node test/layouts-smoke.mjs
node test/decks-smoke.mjs
node test/animations-smoke.mjs
node test/fx-smoke.mjs
node test/doctor-smoke.mjs
node test/export-smoke.mjs
node test/script-smoke.mjs
node tools/cli.mjs list templates
npm test
npm run test:themes
npm run test:layouts
npm run test:decks
npm run test:animations
npm run test:fx
npm run test:doctor
npm run test:export
npm run test:scripts
```

`doctor` reports Node, platform, Playwright availability, Chrome/Edge detection, and path warnings for spaces or non-ASCII characters. Export requires Chrome/Edge or an equivalent Chromium executable discoverable by the CLI.

Export PNG slides:

```bash
node tools/cli.mjs export templates/starter --format png --out dist/starter-png
```

Export a PDF:

```bash
node tools/cli.mjs export templates/starter --format pdf --out dist/starter.pdf
```

Use the wrappers when preferred:

```powershell
.\scripts\export.ps1 templates/starter -Format png -Out dist/starter-png
.\scripts\export.ps1 templates/starter -Format pdf -Out dist/starter.pdf
.\scripts\validate.ps1 templates/starter
.\scripts\new-deck.ps1 demo -Template starter -Theme clear-board
```

```bash
./scripts/export.sh templates/starter --format png --out dist/starter-png
./scripts/export.sh templates/starter --format pdf --out dist/starter.pdf
./scripts/validate.sh templates/starter
./scripts/new-deck.sh demo --template starter --theme clear-board
```

Plain `validate` remains non-mutating; use `--write-manifest` only when intentionally refreshing manifests. Phase 1E does not implement PPTX export, cloud export, or a standalone companion app.

## Phase 2A Visual Upgrade Preview

Phase 2A adds a premium visual pack: 8 advanced themes, 10 advanced layouts, stronger animation utilities, and `templates/visual-showcase/index.html`.

Run:

```bash
npm run test:themes
npm run test:layouts
npm run test:animations
npm run test:visual
node tools/cli.mjs validate templates/visual-showcase
node tools/cli.mjs export templates/visual-showcase --format png --out dist/phase-2a-preview/visual-showcase
```

The preview export is for review only and should remain untracked unless intentionally retained.

## Phase 2B-A Complete Deck Upgrade

Phase 2B-A upgrades the six complete deck templates under `templates/decks/` so they use the Phase 2A premium visual system.

Run:

```bash
npm run test:decks
node tools/cli.mjs validate templates/decks/tech-talk
node tools/cli.mjs validate templates/decks/business-report
node tools/cli.mjs validate templates/decks/product-launch
node tools/cli.mjs validate templates/decks/proposal-pitch
node tools/cli.mjs validate templates/decks/course-module
node tools/cli.mjs validate templates/decks/social-carousel
```

Preview exports should remain untracked unless intentionally retained for review.

## Phase 2B-B Scenario Template Pack

Phase 2B-B adds four complete scenario deck templates under `templates/decks/`: `project-roadmap`, `research-brief`, `workshop-playbook`, and `campaign-review`.

Run:

```bash
node tools/cli.mjs list decks
npm run test:decks
node tools/cli.mjs validate templates/decks/project-roadmap
node tools/cli.mjs validate templates/decks/research-brief
node tools/cli.mjs validate templates/decks/workshop-playbook
node tools/cli.mjs validate templates/decks/campaign-review
```

Preview exports should remain untracked unless intentionally retained for review.

## Phase 2C Client Showcase Catalog

Phase 2C adds a static client-facing catalog generator for the existing asset library: 10 complete decks, 23 themes, 25 layouts, 21 CSS animations, and 5 Canvas FX effects.

Generate the catalog:

```bash
node tools/build-catalog-preview.mjs --out dist/phase-2c-catalog
node tools/build-catalog-preview.mjs --out dist/phase-2c-catalog --export-previews
```

Run checks:

```bash
npm run test:catalog
npm run test:decks
npm run test:themes
npm run test:layouts
npm run test:animations
npm run test:fx
```

The generated catalog is a review artifact and should remain untracked unless the owner explicitly asks to package it.

## Phase 2D Client Delivery Review Package

Phase 2D wraps the Phase 2C catalog in a local static client review package. It includes a review home page, an acceptance checklist, Chinese review notes, a delivery manifest, and a nested catalog preview.

Open `templates/theme-animation-gallery/index.html` to review all 23 themes with CSS animation effects in one complete HTML gallery.

Generate the delivery package:

```bash
node tools/build-client-delivery.mjs --out dist/phase-2d-client-package
node tools/build-client-delivery.mjs --out dist/phase-2d-client-package --export-previews
```

Run checks:

```bash
npm test
npm run test:delivery
npm run test:catalog
npm run test:decks
npm run test:themes
npm run test:layouts
npm run test:animations
npm run test:fx
npm run test:doctor
npm run test:export
npm run test:scripts
npm run test:visual
npm run test:theme-gallery
```

Open `dist/phase-2d-client-package/index.html` to review the package. The generated package is a local review artifact and should remain untracked unless the owner explicitly asks to package samples.

Phase 2D does not add PPTX export, cloud features, standalone apps, template marketplaces, account systems, collaboration features, online sharing, or licensing changes.
