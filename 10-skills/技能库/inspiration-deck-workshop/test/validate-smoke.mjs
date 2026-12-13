import assert from "node:assert/strict";
import { execFile } from "node:child_process";
import fs from "node:fs/promises";
import os from "node:os";
import path from "node:path";
import { promisify } from "node:util";
import { validateDeck } from "../tools/lib/validate.mjs";
import { examplesDir, projectRoot, resolveInside, templatesDir } from "../tools/lib/paths.mjs";

const execFileAsync = promisify(execFile);

const result = await validateDeck(path.join(projectRoot, "templates", "starter"));
assert.equal(result.ok, true);
assert.equal(result.slideCount, 3);
assert.equal(result.hasRuntime, true);

const showcase = await validateDeck(path.join(projectRoot, "templates", "theme-showcase"));
assert.equal(showcase.ok, true);
assert.equal(showcase.slideCount, 16);
assert.equal(showcase.hasRuntime, true);

const layoutShowcase = await validateDeck(path.join(projectRoot, "templates", "layout-showcase"));
assert.equal(layoutShowcase.ok, true);
assert.equal(layoutShowcase.slideCount, 16);
assert.equal(layoutShowcase.hasRuntime, true);

const missing = await validateDeck(path.join(projectRoot, "definitely-missing-deck"));
assert.equal(missing.ok, false);
assert.match(missing.issues[0], /Missing index\.html/);

const tempRoot = await fs.mkdtemp(path.join(os.tmpdir(), "deck-validate-"));
const orderedAttrsDeck = path.join(tempRoot, "ordered-attrs");
await fs.mkdir(orderedAttrsDeck);
await fs.writeFile(
  path.join(orderedAttrsDeck, "index.html"),
  `<div class="deck">
    <link rel="stylesheet" id="theme-link" href="https://example.test/theme.css">
    <section data-title="First" class="slide"></section>
    <!-- runtime.js in a comment must not count -->
    <script src="../assets/runtime.js"></script>
  </div>`,
  "utf8"
);
const orderedAttrs = await validateDeck(orderedAttrsDeck);
assert.equal(orderedAttrs.ok, true);
assert.equal(orderedAttrs.slideCount, 1);
assert.equal(orderedAttrs.hasRuntime, true);

const commentOnlyStructureDeck = path.join(tempRoot, "comment-only-structure");
await fs.mkdir(commentOnlyStructureDeck);
await fs.writeFile(
  path.join(commentOnlyStructureDeck, "index.html"),
  `<!--
    <div class="deck">
      <link id="theme-link" rel="stylesheet" href="https://example.test/theme.css">
      <section data-title="Ghost" class="slide"></section>
      <aside class="notes"></aside>
      <script src="../assets/runtime.js"></script>
    </div>
  -->`,
  "utf8"
);
const commentOnlyStructure = await validateDeck(commentOnlyStructureDeck);
assert.equal(commentOnlyStructure.ok, false);
assert.equal(commentOnlyStructure.slideCount, 0);
assert.equal(commentOnlyStructure.notesCount, 0);
assert.match(commentOnlyStructure.issues.join("\n"), /Missing \.deck container/);
assert.match(commentOnlyStructure.issues.join("\n"), /Deck must contain at least one \.slide/);

const commentOnlyDeck = path.join(tempRoot, "comment-only");
await fs.mkdir(commentOnlyDeck);
await fs.writeFile(
  path.join(commentOnlyDeck, "index.html"),
  `<div class="deck">
    <section data-title="First" class="slide"></section>
    <!-- runtime.js -->
  </div>`,
  "utf8"
);
const commentOnly = await validateDeck(commentOnlyDeck);
assert.equal(commentOnly.ok, false);
assert.equal(commentOnly.hasRuntime, false);
assert.match(commentOnly.issues.join("\n"), /Missing runtime\.js script/);

const commentedScriptDeck = path.join(tempRoot, "commented-script");
await fs.mkdir(commentedScriptDeck);
await fs.writeFile(
  path.join(commentedScriptDeck, "index.html"),
  `<div class="deck">
    <section data-title="First" class="slide"></section>
    <!-- <script src="../assets/runtime.js"></script> -->
  </div>`,
  "utf8"
);
const commentedScript = await validateDeck(commentedScriptDeck);
assert.equal(commentedScript.ok, false);
assert.equal(commentedScript.hasRuntime, false);
assert.match(commentedScript.issues.join("\n"), /Missing runtime\.js script/);

const projectTempRoot = await fs.mkdtemp(path.join(projectRoot, ".validate-smoke-"));
const missingThemeDeck = path.join(projectTempRoot, "missing-theme");
await fs.mkdir(missingThemeDeck);
await fs.writeFile(
  path.join(missingThemeDeck, "index.html"),
  `<div class="deck">
    <link id="theme-link" rel="stylesheet" href="./missing-theme.css">
    <section data-title="First" class="slide"></section>
    <script src="../assets/runtime.js"></script>
  </div>`,
  "utf8"
);
const missingTheme = await validateDeck(missingThemeDeck);
assert.equal(missingTheme.ok, false);
assert.match(missingTheme.issues.join("\n"), /Theme CSS not found: \.\/missing-theme\.css/);

const absentThemeLinkDeck = path.join(tempRoot, "absent-theme-link");
await fs.mkdir(absentThemeLinkDeck);
await fs.writeFile(
  path.join(absentThemeLinkDeck, "index.html"),
  `<div class="deck">
    <section data-title="First" class="slide"></section>
    <script src="../assets/runtime.js"></script>
  </div>`,
  "utf8"
);
const absentThemeLink = await validateDeck(absentThemeLinkDeck);
assert.equal(absentThemeLink.ok, false);
assert.match(absentThemeLink.issues.join("\n"), /Missing theme-link stylesheet/);

const metaMismatchDeck = path.join(tempRoot, "meta-mismatch");
await fs.mkdir(metaMismatchDeck);
await fs.writeFile(
  path.join(metaMismatchDeck, "index.html"),
  `<div class="deck">
    <link id="theme-link" rel="stylesheet" href="https://example.test/theme.css">
    <section data-title="First" class="slide"></section>
    <script src="../assets/runtime.js"></script>
  </div>`,
  "utf8"
);
await fs.writeFile(path.join(metaMismatchDeck, "deck.meta.json"), JSON.stringify({ slides: 2 }), "utf8");
const metaMismatch = await validateDeck(metaMismatchDeck);
assert.equal(metaMismatch.ok, false);
assert.match(metaMismatch.issues.join("\n"), /deck\.meta\.json slides mismatch: expected 2, found 1/);

const invalidMetaDeck = path.join(tempRoot, "invalid-meta");
await fs.mkdir(invalidMetaDeck);
await fs.writeFile(
  path.join(invalidMetaDeck, "index.html"),
  `<div class="deck">
    <link id="theme-link" rel="stylesheet" href="https://example.test/theme.css">
    <section data-title="First" class="slide"></section>
    <script src="../assets/runtime.js"></script>
  </div>`,
  "utf8"
);
await fs.writeFile(path.join(invalidMetaDeck, "deck.meta.json"), "{", "utf8");
const invalidMeta = await validateDeck(invalidMetaDeck);
assert.equal(invalidMeta.ok, false);
assert.match(invalidMeta.issues.join("\n"), /Invalid deck\.meta\.json:/);

const absoluteThemeDeck = path.join(projectTempRoot, "absolute-theme");
await fs.mkdir(absoluteThemeDeck);
await fs.writeFile(path.join(absoluteThemeDeck, "theme.css"), "body { color: black; }\n", "utf8");
await fs.writeFile(
  path.join(absoluteThemeDeck, "index.html"),
  `<div class="deck">
    <link id="theme-link" rel="stylesheet" href="${path.join(absoluteThemeDeck, "theme.css")}">
    <section data-title="First" class="slide"></section>
    <script src="../../assets/runtime.js"></script>
  </div>`,
  "utf8"
);
const absoluteTheme = await validateDeck(absoluteThemeDeck);
assert.equal(absoluteTheme.ok, false);
assert.match(absoluteTheme.issues.join("\n"), /Unsupported theme CSS href:/);

const traversalThemeDeck = path.join(projectTempRoot, "traversal-theme");
await fs.mkdir(traversalThemeDeck);
await fs.writeFile(
  path.join(traversalThemeDeck, "index.html"),
  `<div class="deck">
    <link id="theme-link" rel="stylesheet" href="../../../outside-theme.css">
    <section data-title="First" class="slide"></section>
    <script src="../../assets/runtime.js"></script>
  </div>`,
  "utf8"
);
const traversalTheme = await validateDeck(traversalThemeDeck);
assert.equal(traversalTheme.ok, false);
assert.match(traversalTheme.issues.join("\n"), /Theme CSS escapes project root: \.\.\/\.\.\/\.\.\/outside-theme\.css/);

const schemeThemeDeck = path.join(projectTempRoot, "scheme-theme");
await fs.mkdir(schemeThemeDeck);
await fs.writeFile(
  path.join(schemeThemeDeck, "index.html"),
  `<div class="deck">
    <link id="theme-link" rel="stylesheet" href="data:text/css,body{}">
    <section data-title="First" class="slide"></section>
    <script src="../../assets/runtime.js"></script>
  </div>`,
  "utf8"
);
const schemeTheme = await validateDeck(schemeThemeDeck);
assert.equal(schemeTheme.ok, false);
assert.match(schemeTheme.issues.join("\n"), /Unsupported theme CSS href: data:text\/css,body\{\}/);
await fs.rm(projectTempRoot, { recursive: true, force: true });

assert.equal(resolveInside(examplesDir, "demo"), path.join(examplesDir, "demo"));
assert.throws(() => resolveInside(examplesDir, "..\\outside"), /path traversal/);
assert.throws(() => resolveInside(examplesDir, path.resolve(projectRoot, "..", "outside")), /outside allowed directory/);
assert.throws(() => resolveInside(templatesDir, "../templates/starter"), /path traversal/);

const { stdout } = await execFileAsync("node", ["tools/cli.mjs", "list", "templates"], { cwd: projectRoot });
const templates = stdout.trim().split(/\r?\n/);
assert.deepEqual(templates, [...templates].sort());
assert.deepEqual(templates, ["animation-showcase", "fx-showcase", "layout-showcase", "starter", "theme-animation-gallery", "theme-showcase", "visual-showcase"]);

await assert.rejects(
  execFileAsync("node", ["tools/cli.mjs", "validate", "..\\outside-check"], { cwd: projectRoot }),
  (error) => {
    assert.equal(error.code, 1);
    assert.match(error.stderr, /outside project root/);
    return true;
  }
);

const starterManifest = path.join(projectRoot, "templates", "starter", "manifest.json");
const manifestBefore = await fs.readFile(starterManifest, "utf8");
const statusBefore = (await execFileAsync("git", ["status", "--short"], { cwd: projectRoot })).stdout;
const defaultValidate = await execFileAsync("node", ["tools/cli.mjs", "validate", "templates/starter"], { cwd: projectRoot });
assert.match(defaultValidate.stdout, /"ok": true/);
const manifestAfter = await fs.readFile(starterManifest, "utf8");
const statusAfter = (await execFileAsync("git", ["status", "--short"], { cwd: projectRoot })).stdout;
assert.equal(manifestAfter, manifestBefore);
assert.equal(statusAfter, statusBefore);

const deckCreateName = "deck-template-smoke-tech-talk";
const createdDeck = path.join(examplesDir, deckCreateName);
await fs.rm(createdDeck, { recursive: true, force: true });
const createStatusBefore = (await execFileAsync("git", ["status", "--short"], { cwd: projectRoot })).stdout;
try {
  await execFileAsync("node", ["tools/cli.mjs", "new", deckCreateName, "--template", "tech-talk"], { cwd: projectRoot });
  const createdResult = await validateDeck(createdDeck);
  assert.equal(createdResult.ok, true);
  assert.equal(createdResult.slideCount, 8);
} finally {
  await fs.rm(createdDeck, { recursive: true, force: true });
}
const createStatusAfter = (await execFileAsync("git", ["status", "--short"], { cwd: projectRoot })).stdout;
assert.equal(createStatusAfter, createStatusBefore);

console.log("validate-smoke passed");
