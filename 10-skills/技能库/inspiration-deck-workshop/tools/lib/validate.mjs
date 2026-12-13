import fs from "node:fs/promises";
import path from "node:path";
import { projectRoot } from "./paths.mjs";

function count(pattern, text) {
  return (text.match(pattern) || []).length;
}

function hasClass(attrs, className) {
  const match = /\bclass\s*=\s*["']([^"']*)["']/i.exec(attrs);
  return Boolean(match && match[1].split(/\s+/).includes(className));
}

function attrValue(attrs, name) {
  const pattern = new RegExp(`\\b${name}\\s*=\\s*["']([^"']*)["']`, "i");
  const match = pattern.exec(attrs);
  return match ? match[1] : null;
}

function slideSections(html) {
  const sections = [];
  const sectionPattern = /<section\b([^>]*)>/gi;
  for (const match of html.matchAll(sectionPattern)) {
    if (hasClass(match[1], "slide")) sections.push(match[1]);
  }
  return sections;
}

function withoutComments(html) {
  return html.replace(/<!--[\s\S]*?-->/g, "");
}

function themeLinkHref(html) {
  const linkPattern = /<link\b([^>]*)>/gi;
  for (const match of html.matchAll(linkPattern)) {
    if (attrValue(match[1], "id") === "theme-link") return attrValue(match[1], "href");
  }
  return null;
}

async function pathExists(filePath) {
  try {
    await fs.access(filePath);
    return true;
  } catch {
    return false;
  }
}

function isOutsideProject(filePath) {
  const relative = path.relative(projectRoot, filePath);
  return Boolean(relative && (relative.startsWith("..") || path.isAbsolute(relative)));
}

export async function validateDeck(deckDir) {
  const issues = [];
  const indexPath = path.join(deckDir, "index.html");
  let html = "";
  try {
    html = await fs.readFile(indexPath, "utf8");
  } catch {
    return {
      ok: false,
      slideCount: 0,
      notesCount: 0,
      hasRuntime: false,
      issues: [`Missing index.html at ${indexPath}`]
    };
  }

  const activeHtml = withoutComments(html);
  const hasDeck = /\bclass\s*=\s*["'][^"']*\bdeck\b[^"']*["']/i.test(activeHtml);
  const slides = slideSections(activeHtml);
  const slideCount = slides.length;
  const notesCount = count(/\bclass\s*=\s*["'][^"']*\bnotes\b[^"']*["']/gi, activeHtml);
  const hasRuntime = /<script\b[^>]*\bsrc\s*=\s*["'][^"']*runtime\.js[^"']*["'][^>]*>/i.test(activeHtml);
  const dataTitleCount = slides.filter((attrs) => /\bdata-title\s*=\s*["'][^"']+["']/i.test(attrs)).length;
  const themeHref = themeLinkHref(activeHtml);

  if (!hasDeck) issues.push("Missing .deck container");
  if (slideCount < 1) issues.push("Deck must contain at least one .slide");
  if (dataTitleCount !== slideCount) issues.push(`Every .slide needs data-title (${dataTitleCount}/${slideCount})`);
  if (!hasRuntime) issues.push("Missing runtime.js script");
  if (!themeHref) {
    issues.push("Missing theme-link stylesheet");
  } else if (!/^https?:\/\//i.test(themeHref)) {
    if (/^[a-z][a-z0-9+.-]*:/i.test(themeHref) || path.isAbsolute(themeHref)) {
      issues.push(`Unsupported theme CSS href: ${themeHref}`);
    } else {
      const themePath = path.resolve(path.dirname(indexPath), themeHref);
      if (isOutsideProject(themePath)) {
        issues.push(`Theme CSS escapes project root: ${themeHref}`);
      } else if (!(await pathExists(themePath))) {
        issues.push(`Theme CSS not found: ${themeHref}`);
      }
    }
  }

  const metaPath = path.join(deckDir, "deck.meta.json");
  try {
    const meta = JSON.parse(await fs.readFile(metaPath, "utf8"));
    if (Object.hasOwn(meta, "slides") && meta.slides !== slideCount) {
      issues.push(`deck.meta.json slides mismatch: expected ${meta.slides}, found ${slideCount}`);
    }
  } catch (error) {
    if (error.code !== "ENOENT") issues.push(`Invalid deck.meta.json: ${error.message}`);
  }

  return { ok: issues.length === 0, slideCount, notesCount, hasRuntime, issues };
}
