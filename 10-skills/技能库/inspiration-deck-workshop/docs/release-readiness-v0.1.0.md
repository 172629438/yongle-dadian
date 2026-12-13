# Release Readiness: v0.1.0

Date: 2026-07-09

Status: ready for final packaging or tagging after the owner chooses a release workflow.

## Scope

`v0.1.0` covers the Phase 0 through Phase 1E local toolkit:

- Static HTML/CSS/JS deck runtime.
- Starter template, theme showcase, layout showcase, animation showcase, and FX showcase.
- Six ready-to-copy deck templates under `templates/decks/`.
- Node CLI for `doctor`, `list`, `new`, `validate`, and `export`.
- Thin PowerShell and Bash wrappers.
- PNG export, one image per slide.
- PDF export using browser print CSS with 16:9 landscape pages.
- Smoke tests for validation, themes, layouts, deck templates, animations, FX, doctor, export, and scripts.

## Release Boundaries

This release intentionally does not include:

- A `LICENSE` file.
- PPTX export.
- Cloud export, SaaS, account, collaboration, or marketplace features.
- A standalone visual companion app.
- Reference project author info, branding, README prose, template copy, or code headers.

`validate` remains non-mutating by default. Use `--write-manifest` only when intentionally refreshing deterministic manifest artifacts.

## Verification Evidence

The Phase 1E closeout ran the following checks successfully:

```powershell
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

Real browser export smoke also passed locally with Chrome:

```powershell
node tools/cli.mjs export templates/starter --format png --out dist/phase-1e-smoke/starter-png
node tools/cli.mjs export templates/starter --format pdf --out dist/phase-1e-smoke/starter.pdf
```

Observed export evidence:

- PNG export created 3 non-empty slide files and `manifest.json`.
- PDF export created a non-empty PDF and manifest.
- PDF MediaBox was `1152 x 648`, ratio `1.7777777777777777`.
- Generated smoke output was removed after verification.

## Packaging Checklist

Before tagging or packaging, verify:

```powershell
git status --short --untracked-files=all
npm test
npm run test:themes
npm run test:layouts
npm run test:decks
npm run test:animations
npm run test:fx
npm run test:doctor
npm run test:export
npm run test:scripts
git diff --check
```

Optional real export check when Chrome/Edge is available:

```powershell
node tools/cli.mjs export templates/starter --format png --out dist/release-smoke/starter-png
node tools/cli.mjs export templates/starter --format pdf --out dist/release-smoke/starter.pdf
Remove-Item -Recurse -Force dist/release-smoke
```

Keep generated `dist/` artifacts out of the release unless the owner explicitly asks to include sample exports.

## Phase 2A Preview Note

Phase 2A is a visual expansion on top of the v0.1.0 baseline. It does not change the release boundary for PPTX, cloud features, standalone apps, or licensing. Preview exports should stay untracked unless the owner asks to package visual samples.

## Phase 2B-A Preview Note

Phase 2B-A upgrades complete deck templates on top of the v0.1.0 local toolkit baseline. It does not change the release boundary for PPTX, cloud features, standalone apps, or licensing. Generated deck preview exports should remain untracked unless the owner asks to package samples.

## Phase 2B-B Preview Note

Phase 2B-B adds four scenario deck templates on top of the v0.1.0 local toolkit baseline. It does not change the release boundary for PPTX, cloud features, standalone apps, template marketplaces, or licensing. Generated preview exports should remain untracked unless the owner asks to package samples.

## Phase 2C Preview Note

Phase 2C adds a static client showcase catalog for existing local toolkit assets. It does not add new deck templates, PPTX export, cloud features, standalone apps, template marketplaces, account systems, collaboration features, or licensing changes. Generated catalog artifacts under `dist/phase-2c-catalog` should remain untracked unless the owner asks to package samples.

## Phase 2D Preview Note

Phase 2D adds a local static client delivery review package around the existing Phase 2C catalog. It does not add PPTX export, cloud features, standalone apps, template marketplaces, account systems, collaboration features, download workflows, online sharing, or licensing changes. Generated delivery artifacts under `dist/phase-2d-client-package` should remain untracked unless the owner asks to package samples.

Observed Phase 2D delivery evidence:

- `dist/phase-2d-client-package/index.html` exists as the review home page.
- `dist/phase-2d-client-package/acceptance-checklist.html` exists as the acceptance checklist.
- `dist/phase-2d-client-package/review-notes.zh-CN.md` exists as the Chinese review note.
- `dist/phase-2d-client-package/delivery.manifest.json` reports 10 decks, 23 themes, 25 layouts, 21 animations, and 5 FX effects.
- `npm run test:delivery` and the full Phase 2 validation suite passed locally on 2026-07-11.

## Suggested Release Notes

```text
v0.1.0 - Phase 1 local HTML deck toolkit

- Adds local HTML deck runtime, starter path, built-in themes, layouts, deck templates, animations, and FX showcases.
- Adds Node CLI commands for doctor, list, new, validate, and PNG/PDF export.
- Adds PowerShell and Bash wrappers for creation, validation, and export.
- Adds browser diagnostics and export smoke coverage.
- Keeps validate non-mutating by default.
- Does not include PPTX export, cloud features, a standalone companion app, or a declared LICENSE.
```

## Next Owner Choice

The repository is ready for one of these non-code actions:

1. Tag locally, for example `v0.1.0`.
2. Push and create a private release branch or pull request.
3. Create an archive package that excludes `.git/` and generated `dist/` output.
4. Keep the repository as-is and start a separate Phase 2 plan.
