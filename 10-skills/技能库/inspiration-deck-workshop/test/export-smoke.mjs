import assert from "node:assert/strict";
import fs from "node:fs/promises";
import path from "node:path";
import { defaultExportOut, projectCli } from "../tools/cli.mjs";
import { findChromeExecutable } from "../tools/lib/browser.mjs";
import { deckUrl, exportManifest, exportPdf, exportViewportForRatio, pngChromeArgs } from "../tools/lib/export.mjs";
import { projectRoot } from "../tools/lib/paths.mjs";

const deckDir = path.join(projectRoot, "templates", "starter");
const url = deckUrl(deckDir, 2);
assert.ok(url.startsWith("file:///"));
assert.ok(url.endsWith("#/2"));
assert.equal(defaultExportOut("png", deckDir), "dist/starter");
assert.equal(defaultExportOut("pdf", deckDir), "dist/starter.pdf");
assert.equal(projectCli, path.join(projectRoot, "tools", "cli.mjs"));
assert.deepEqual(exportViewportForRatio("16:9"), { width: 1600, height: 900 });
assert.deepEqual(exportViewportForRatio("4:5"), { width: 1080, height: 1350 });

const pngArgs = pngChromeArgs(
  path.join(projectRoot, "dist", "starter", "slide-01.png"),
  deckUrl(deckDir, 1),
  exportViewportForRatio("16:9")
);
assert.ok(pngArgs.includes("--force-prefers-reduced-motion"));
assert.ok(pngArgs.includes("--window-size=1600,900"));
assert.ok(pngArgs.includes("--hide-scrollbars"));
assert.ok(pngArgs.includes(`--screenshot=${path.join(projectRoot, "dist", "starter", "slide-01.png")}`));

const manifest = exportManifest(
  deckDir,
  "png",
  path.join(projectRoot, "dist", "starter"),
  { slideCount: 3 },
  [
    path.join(projectRoot, "dist", "starter", "slide-01.png"),
    path.join(projectRoot, "dist", "starter", "slide-02.png")
  ]
);
assert.equal(manifest.deckPath, "templates/starter");
assert.equal(manifest.format, "png");
assert.equal(manifest.out, "dist/starter");
assert.equal(manifest.slideCount, 3);
assert.deepEqual(manifest.files, ["dist/starter/slide-01.png", "dist/starter/slide-02.png"]);
assert.equal(manifest.status, "exported");

const pdfManifest = exportManifest(
  deckDir,
  "pdf",
  path.join(projectRoot, "dist", "starter.pdf"),
  { slideCount: 3 },
  [path.join(projectRoot, "dist", "starter.pdf")]
);
assert.equal(pdfManifest.deckPath, "templates/starter");
assert.equal(pdfManifest.format, "pdf");
assert.equal(pdfManifest.out, "dist/starter.pdf");
assert.equal(pdfManifest.slideCount, 3);
assert.deepEqual(pdfManifest.files, ["dist/starter.pdf"]);
assert.equal(pdfManifest.status, "exported");

const baseCss = await fs.readFile(path.join(projectRoot, "assets", "base.css"), "utf8");
assert.match(baseCss, /@media\s+print/);
assert.match(baseCss, /@page\s*\{/);
assert.match(baseCss, /size:\s*16in\s+9in/);
assert.match(baseCss, /margin:\s*0/);
assert.match(baseCss, /\.slide/);
assert.match(baseCss, /width:\s*16in/);
assert.match(baseCss, /height:\s*9in/);
assert.match(baseCss, /(break-after:\s*page|page-break-after:\s*always)/);

const socialCarouselCss = await fs.readFile(
  path.join(projectRoot, "templates", "decks", "social-carousel", "style.css"),
  "utf8"
);
assert.match(socialCarouselCss, /@media\s+print/);
assert.match(socialCarouselCss, /@page\s*\{/);
assert.match(socialCarouselCss, /size:\s*4in\s+5in/);
assert.match(socialCarouselCss, /\.deck[\s\S]*width:\s*4in[\s\S]*height:\s*5in/);
assert.match(socialCarouselCss, /\.slide[\s\S]*width:\s*4in[\s\S]*height:\s*5in/);

function firstPdfPageSize(pdf) {
  const text = pdf.toString("latin1");
  const match = text.match(/\/MediaBox\s*\[\s*0\s+0\s+([\d.]+)\s+([\d.]+)\s*\]/);
  if (!match) return null;
  return { width: Number(match[1]), height: Number(match[2]) };
}

const chromePath = await findChromeExecutable();
if (chromePath) {
  const smokePdf = path.join(projectRoot, "dist", "export-smoke-page-size.pdf");
  const smokeManifest = `${smokePdf}.manifest.json`;
  try {
    await exportPdf(deckDir, smokePdf, { chromePath });
    const size = firstPdfPageSize(await fs.readFile(smokePdf));
    assert.ok(size, "generated PDF should expose a MediaBox");
    assert.ok(size.width > size.height, `generated PDF should be landscape, got ${size.width}x${size.height}`);
    assert.ok(Math.abs(size.width / size.height - 16 / 9) < 0.03, `generated PDF should be 16:9-ish, got ${size.width}x${size.height}`);
  } finally {
    await fs.rm(smokePdf, { force: true });
    await fs.rm(smokeManifest, { force: true });
  }
}

const exportPs = await fs.readFile(path.join(projectRoot, "scripts", "export.ps1"), "utf8");
const exportSh = await fs.readFile(path.join(projectRoot, "scripts", "export.sh"), "utf8");
assert.match(exportPs, /\[ValidateSet\("png",\s*"pdf"\)\]\[string\]\$Format = "png"/);
assert.match(exportPs, /node \$Cli export \$DeckPath --format \$Format/);
assert.match(exportPs, /exit \$LASTEXITCODE/);
assert.match(exportSh, /node "\$ROOT\/tools\/cli\.mjs" export "\$@"/);

console.log("export-smoke passed");
