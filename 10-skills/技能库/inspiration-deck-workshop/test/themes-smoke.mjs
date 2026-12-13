import assert from "node:assert/strict";
import fs from "node:fs/promises";
import path from "node:path";
import { assertThemeFilesExist, readThemes, themesDir } from "../tools/lib/themes.mjs";

const requiredTokens = [
  "--bg",
  "--surface",
  "--surface-soft",
  "--surface-2",
  "--border",
  "--text-1",
  "--text-2",
  "--text-3",
  "--accent",
  "--accent-2",
  "--bg-accent",
  "--radius",
  "--shadow",
  "--grad",
];

const expectedThemeIds = [
  "clear-board",
  "mist-blue",
  "data-brief",
  "deep-code",
  "terminal-signal",
  "blueprint-grid",
  "soft-card",
  "editorial-space",
  "journal-spark",
  "future-gradient",
  "glass-light",
  "brand-pop",
  "paper-research",
  "consulting-pro",
  "minimal-stage",
  "neon-orbit",
  "quantum-grid",
  "black-gold-stage",
  "platinum-launch",
  "executive-ink",
  "signal-dashboard",
  "editorial-luxe",
  "vivid-pop"
];

const phase2aThemeIds = expectedThemeIds.slice(15);

function stripCssBlockComments(cssText) {
  return cssText.replace(/\/\*[\s\S]*?\*\//g, "");
}

const helperCheckCss = `
  /* --commented-out: red; */
  :root { --real-token: blue; }
`;
assert.doesNotMatch(stripCssBlockComments(helperCheckCss), /--commented-out\s*:/);
assert.match(stripCssBlockComments(helperCheckCss), /--real-token\s*:/);

const themes = await readThemes();
assert.equal(themes.length, 23);

const ids = themes.map((theme) => theme.id);
assert.equal(new Set(ids).size, ids.length);
assert.deepEqual(ids, expectedThemeIds);

for (const id of phase2aThemeIds) {
  assert.ok(ids.includes(id), `missing Phase 2A theme ${id}`);
}

for (const theme of themes) {
  assert.match(theme.id, /^[a-z][a-z0-9-]*$/);
  assert.equal(typeof theme.name, "string");
  assert.ok(theme.name.length > 0);
  assert.equal(typeof theme.group, "string");
  assert.ok(theme.group.length > 0);
  assert.equal(typeof theme.tone, "string");
  assert.ok(theme.tone.length > 0);
  assert.ok(Array.isArray(theme.recommendedFor));
  assert.ok(theme.recommendedFor.length > 0);
}

assert.deepEqual(await assertThemeFilesExist(), []);

for (const id of ids) {
  const css = await fs.readFile(path.join(themesDir, `${id}.css`), "utf8");
  const uncommentedCss = stripCssBlockComments(css);
  for (const token of requiredTokens) {
    assert.match(uncommentedCss, new RegExp(`${token}\\s*:`), `${id} missing ${token}`);
  }
}

console.log("themes-smoke passed");
