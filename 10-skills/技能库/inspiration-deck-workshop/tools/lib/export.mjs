import fs from "node:fs/promises";
import path from "node:path";
import { pathToFileURL } from "node:url";
import { findChromeExecutable, runProcess } from "./browser.mjs";
import { relativeFromProject } from "./paths.mjs";
import { validateDeck } from "./validate.mjs";

export function deckUrl(deckDir, slideNumber = 1) {
  return `${pathToFileURL(path.join(deckDir, "index.html")).href}#/${slideNumber}`;
}

export function exportManifest(deckDir, format, out, validation, files) {
  return {
    deckPath: relativeFromProject(deckDir),
    format,
    out: relativeFromProject(out),
    slideCount: validation.slideCount,
    files: files.map(relativeFromProject),
    status: "exported"
  };
}

export function exportViewportForRatio(ratio = "16:9") {
  if (ratio === "4:5") return { width: 1080, height: 1350 };
  return { width: 1600, height: 900 };
}

async function readDeckRatio(deckDir) {
  try {
    const meta = JSON.parse(await fs.readFile(path.join(deckDir, "deck.meta.json"), "utf8"));
    return meta.ratio || "16:9";
  } catch {
    return "16:9";
  }
}

export async function ensureValidDeck(deckDir) {
  const validation = await validateDeck(deckDir);
  if (!validation.ok) {
    throw new Error(`Cannot export invalid deck: ${validation.issues.join("; ")}`);
  }
  return validation;
}

export async function ensureOutDir(outDir) {
  await fs.mkdir(outDir, { recursive: true });
}

function shouldRetryLegacyHeadless(error) {
  const message = String(error?.message || "").toLowerCase();
  return message.includes("headless") || message.includes("unknown option") || message.includes("unknown flag");
}

async function runChromeHeadless(chrome, args) {
  try {
    return await runProcess(chrome, ["--headless=new", ...args]);
  } catch (error) {
    if (!shouldRetryLegacyHeadless(error)) throw error;
    return runProcess(chrome, ["--headless", ...args]);
  }
}

export function pngChromeArgs(outFile, url, viewport) {
  return [
    "--disable-gpu",
    "--force-prefers-reduced-motion",
    "--hide-scrollbars",
    `--window-size=${viewport.width},${viewport.height}`,
    `--screenshot=${outFile}`,
    url
  ];
}

export async function exportPng(deckDir, outDir, options = {}) {
  const validation = await ensureValidDeck(deckDir);
  const chrome = options.chromePath || await findChromeExecutable();
  if (!chrome) {
    throw new Error("PNG export requires Chrome/Edge. Set CHROME_PATH or install Chrome/Edge.");
  }

  await ensureOutDir(outDir);
  const viewport = exportViewportForRatio(await readDeckRatio(deckDir));
  const files = [];
  for (let i = 1; i <= validation.slideCount; i += 1) {
    const outFile = path.join(outDir, `slide-${String(i).padStart(2, "0")}.png`);
    await runChromeHeadless(chrome, pngChromeArgs(outFile, deckUrl(deckDir, i), viewport));
    files.push(outFile);
  }

  const manifest = exportManifest(deckDir, "png", outDir, validation, files);
  await fs.writeFile(path.join(outDir, "manifest.json"), JSON.stringify(manifest, null, 2), "utf8");
  return manifest;
}

export async function exportPdf(deckDir, outFile, options = {}) {
  const validation = await ensureValidDeck(deckDir);
  const chrome = options.chromePath || await findChromeExecutable();
  if (!chrome) {
    throw new Error("PDF export requires Chrome/Edge. Set CHROME_PATH or install Chrome/Edge.");
  }

  await ensureOutDir(path.dirname(outFile));
  await runChromeHeadless(chrome, [
    "--disable-gpu",
    `--print-to-pdf=${outFile}`,
    "--print-to-pdf-no-header",
    pathToFileURL(path.join(deckDir, "index.html")).href
  ]);

  const manifest = exportManifest(deckDir, "pdf", outFile, validation, [outFile]);
  await fs.writeFile(`${outFile}.manifest.json`, JSON.stringify(manifest, null, 2), "utf8");
  return manifest;
}
