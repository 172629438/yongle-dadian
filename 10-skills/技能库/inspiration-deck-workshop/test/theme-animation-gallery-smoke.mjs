import assert from "node:assert/strict";
import fs from "node:fs/promises";
import path from "node:path";
import { projectRoot } from "../tools/lib/paths.mjs";
import { readThemes } from "../tools/lib/themes.mjs";

const galleryDir = path.join(projectRoot, "templates", "theme-animation-gallery");
const indexPath = path.join(galleryDir, "index.html");

function extractJsonArray(html, varName) {
  const match = html.match(new RegExp(`const\\s+${varName}\\s*=\\s*(\\[[\\s\\S]*?\\]);`));
  assert.ok(match, `missing ${varName} array`);
  return JSON.parse(match[1]);
}

const themes = await readThemes();
const html = await fs.readFile(indexPath, "utf8");
const galleryThemes = extractJsonArray(html, "THEMES");
const galleryAnimations = extractJsonArray(html, "ANIMATIONS");

assert.equal(galleryThemes.length, themes.length);
assert.deepEqual(
  galleryThemes.map((theme) => theme.id),
  themes.map((theme) => theme.id)
);

for (const theme of themes) {
  assert.ok(html.includes(`assets/themes/${theme.id}.css`), `missing stylesheet preload for ${theme.id}`);
}

assert.ok(galleryAnimations.length >= 21);
assert.ok(galleryAnimations.every((animation) => animation.className.startsWith("anim-")));
assert.ok(html.includes("assets/animations/animations.css"));
assert.ok(html.includes("prefers-reduced-motion: reduce"));
assert.ok(html.includes('id="theme-link"'));
assert.ok(html.includes("live-stage"));
assert.ok(html.includes("theme-select"));
assert.ok(html.includes("stage-theme-select"));
assert.ok(html.includes("theme-filters"));
assert.ok(html.includes("data-theme-filter"));
assert.ok(html.includes("theme-button"));
assert.ok(html.includes("animation-button"));
assert.ok(html.includes("tour-button"));
assert.ok(html.includes("URLSearchParams"));
assert.ok(html.includes("applyTheme("));
assert.ok(html.includes("applyAnimation("));
assert.doesNotMatch(html, /TODO|TBD|lorem ipsum/i);

console.log("theme-animation-gallery-smoke passed");
