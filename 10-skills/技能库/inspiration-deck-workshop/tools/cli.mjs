#!/usr/bin/env node
import fs from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { copyDir } from "./lib/copy.mjs";
import { validateDeck } from "./lib/validate.mjs";
import { writeManifest } from "./lib/manifest.mjs";
import { browserStatus } from "./lib/browser.mjs";
import { exportPdf, exportPng } from "./lib/export.mjs";
import { examplesDir, projectRoot, templatesDir, resolveProjectPath, resolveInside } from "./lib/paths.mjs";
import { decksDir, readDeckTemplates } from "./lib/decks.mjs";
import { readLayouts } from "./lib/layouts.mjs";
import { readThemes, themesDir } from "./lib/themes.mjs";

const args = process.argv.slice(2);
const command = args[0];
export const projectCli = fileURLToPath(import.meta.url);

function readOption(name, fallback) {
  const idx = args.indexOf(name);
  return idx >= 0 ? args[idx + 1] : fallback;
}

function hasFlag(name) {
  return args.includes(name);
}

async function doctor() {
  const status = await browserStatus();
  console.log("Inspiration Deck Workshop doctor");
  console.log(`projectRoot=${projectRoot}`);
  console.log(`node=${process.version}`);
  console.log(`platform=${process.platform}`);
  console.log(`playwright=${status.playwright ? "available" : "missing"}`);
  console.log(`chrome=${status.chromePath || "missing"}`);
  console.log(`pathHasSpaces=${/\s/.test(projectRoot)}`);
  console.log(`pathHasNonAscii=${/[^\x00-\x7F]/.test(projectRoot)}`);
}

async function list(kind) {
  if (kind === "templates") {
    const entries = await fs.readdir(templatesDir, { withFileTypes: true });
    const templateNames = [];
    for (const entry of entries) {
      if (!entry.isDirectory()) continue;
      try {
        await fs.access(path.join(templatesDir, entry.name, "index.html"));
        templateNames.push(entry.name);
      } catch {
        // Library folders under templates are intentionally hidden.
      }
    }
    templateNames.sort().forEach((name) => console.log(name));
    return;
  }
  if (kind === "layouts") {
    const layouts = await readLayouts();
    layouts.forEach((layout) => console.log(`${layout.id}\t${layout.name}\t${layout.group}`));
    return;
  }
  if (kind === "decks") {
    const decks = await readDeckTemplates();
    decks.forEach((deck) => console.log(`${deck.id}\t${deck.name}\t${deck.scenario}`));
    return;
  }
  if (kind === "themes") {
    const themes = await readThemes();
    themes.forEach((theme) => console.log(`${theme.id}\t${theme.name}\t${theme.group}`));
    return;
  }
  throw new Error(`Unknown list kind: ${kind}`);
}

async function templateHasIndex(dir) {
  try {
    await fs.access(path.join(dir, "index.html"));
    return true;
  } catch {
    return false;
  }
}

async function resolveTemplateSource(template) {
  const direct = resolveInside(templatesDir, template, "template");
  if (await templateHasIndex(direct)) return direct;
  const deckTemplate = resolveInside(decksDir, template, "deck template");
  if (await templateHasIndex(deckTemplate)) return deckTemplate;
  throw new Error(`Unknown template: ${template}`);
}

function isInsideDir(root, candidate) {
  const relative = path.relative(root, candidate);
  return Boolean(relative) && !relative.startsWith("..") && !path.isAbsolute(relative);
}

async function normalizeCopiedDeckAssetPaths(src, dest) {
  if (!isInsideDir(decksDir, src)) return;
  const indexPath = path.join(dest, "index.html");
  const html = await fs.readFile(indexPath, "utf8");
  await fs.writeFile(indexPath, html.replaceAll("../../../assets/", "../../assets/"), "utf8");
}

async function resolveThemeCss(themeId) {
  const themes = await readThemes();
  if (!themes.some((theme) => theme.id === themeId)) {
    throw new Error(`Unknown theme: ${themeId}`);
  }
  const themeCss = path.join(themesDir, `${themeId}.css`);
  try {
    await fs.access(themeCss);
  } catch {
    throw new Error(`Theme CSS not found: ${themeId}`);
  }
  return themeCss;
}

async function applyDeckTheme(dest, themeId, themeCss) {
  const indexPath = path.join(dest, "index.html");
  const themeHref = path.relative(path.dirname(indexPath), themeCss).split(path.sep).join("/");
  const html = await fs.readFile(indexPath, "utf8");
  let themeLinkUpdated = false;
  const updatedHtml = html.replace(
    /<link\b(?=[^>]*\bid=["']theme-link["'])[^>]*>/i,
    (tag) => tag.replace(/\bhref=(["'])[^"']*\1/i, () => {
      themeLinkUpdated = true;
      return `href="${themeHref}"`;
    })
  );
  if (!themeLinkUpdated) throw new Error("Missing theme-link href in copied deck");
  await fs.writeFile(indexPath, updatedHtml, "utf8");

  const metaPath = path.join(dest, "deck.meta.json");
  try {
    const meta = JSON.parse(await fs.readFile(metaPath, "utf8"));
    meta.theme = themeId;
    await fs.writeFile(metaPath, `${JSON.stringify(meta, null, 2)}\n`, "utf8");
  } catch (error) {
    if (error.code !== "ENOENT") throw error;
  }
}

async function createDeck() {
  const name = args[1];
  if (!name) throw new Error("Usage: new <name> --template starter --theme clear-board");
  const template = readOption("--template", "starter");
  const theme = readOption("--theme", "clear-board");
  const src = await resolveTemplateSource(template);
  const themeCss = await resolveThemeCss(theme);
  const dest = resolveInside(examplesDir, name, "deck name");
  try {
    await fs.access(dest);
    throw new Error(`Output already exists: ${dest}`);
  } catch (error) {
    if (error.code !== "ENOENT") throw error;
  }
  await copyDir(src, dest);
  await normalizeCopiedDeckAssetPaths(src, dest);
  await applyDeckTheme(dest, theme, themeCss);
  console.log(`created ${dest}`);
}

async function validateCommand() {
  const deckDir = resolveProjectPath(args[1], "deck path");
  const result = await validateDeck(deckDir);
  const output = { ...result };
  if (hasFlag("--write-manifest")) {
    try {
      await fs.access(deckDir);
      output.manifest = await writeManifest(deckDir, result);
    } catch (error) {
      if (error.code !== "ENOENT") throw error;
    }
  }
  if (!result.ok) {
    console.error(result.issues.join("\n"));
    process.exitCode = 1;
  }
  console.log(JSON.stringify(output, null, 2));
}

async function exportCommand() {
  const deckDir = resolveProjectPath(args[1], "deck path");
  const format = readOption("--format", "png");
  const out = resolveProjectPath(readOption("--out", defaultExportOut(format, deckDir)), "output path");

  if (format === "png") {
    const manifest = await exportPng(deckDir, out);
    console.log(JSON.stringify(manifest, null, 2));
    return;
  }
  if (format === "pdf") {
    const manifest = await exportPdf(deckDir, out);
    console.log(JSON.stringify(manifest, null, 2));
    return;
  }

  throw new Error(`Unsupported export format: ${format}`);
}

export function defaultExportOut(format, deckDir) {
  const deckName = path.basename(deckDir);
  return format === "pdf" ? `dist/${deckName}.pdf` : `dist/${deckName}`;
}

async function main() {
  if (command === "doctor") await doctor();
  else if (command === "list") await list(args[1]);
  else if (command === "new") await createDeck();
  else if (command === "validate") await validateCommand();
  else if (command === "export") await exportCommand();
  else {
    console.log("Usage: node tools/cli.mjs <doctor|list|new|validate|export>");
    process.exitCode = 1;
  }
}

if (projectCli === process.argv[1]) {
  try {
    await main();
  } catch (error) {
    console.error(error.message);
    process.exitCode = 1;
  }
}
