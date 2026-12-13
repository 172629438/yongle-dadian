# Windows and macOS Guide

The Node CLI is the source of truth. PowerShell and Bash scripts are thin wrappers.

Windows:

```powershell
.\scripts\new-deck.ps1 demo -Template starter -Theme clear-board
.\scripts\validate.ps1 .\examples\demo
.\scripts\export.ps1 .\examples\demo -Format png -Out dist\demo-png
.\scripts\export.ps1 .\examples\demo -Format pdf -Out dist\demo.pdf
```

macOS/Linux:

```bash
./scripts/new-deck.sh demo --template starter --theme clear-board
./scripts/validate.sh examples/demo
./scripts/export.sh examples/demo --format png --out dist/demo-png
./scripts/export.sh examples/demo --format pdf --out dist/demo.pdf
```

Export requires Chrome/Edge or an equivalent Chromium executable discoverable by the CLI. `validate` does not write manifests unless `--write-manifest` is passed through explicitly.
