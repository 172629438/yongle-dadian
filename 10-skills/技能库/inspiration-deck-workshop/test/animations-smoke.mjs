import { existsSync, readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
import { validateDeck } from "../tools/lib/validate.mjs";

const root = dirname(dirname(fileURLToPath(import.meta.url)));
const cssPath = join(root, "assets", "animations", "animations.css");
const showcaseDir = join(root, "templates", "animation-showcase");
const showcasePath = join(showcaseDir, "index.html");

const animationIds = [
  "fade-up",
  "fade-down",
  "fade-left",
  "fade-right",
  "rise-in",
  "zoom-in",
  "blur-in",
  "stagger-list",
  "counter-up",
  "line-draw",
  "highlight-sweep",
  "soft-pulse",
  "float-slow",
  "slide-reveal",
  "typing",
  "hero-slam",
  "reveal-mask",
  "metric-pop",
  "card-cascade",
  "image-drift",
  "signal-scan",
];

const showcaseAnimationIds = animationIds.slice(0, 15);

const failures = [];

function assert(condition, message) {
  if (!condition) failures.push(message);
}

function stripCssBlockComments(cssText) {
  return cssText.replace(/\/\*[\s\S]*?\*\//g, "");
}

function cssIdentPattern(prefix, id) {
  return new RegExp(`${prefix}${id}(?![\\w-])`);
}

function stripHtmlComments(html) {
  return html.replace(/<!--[\s\S]*?-->/g, "");
}

function getTagAttributeValue(tag, attrName) {
  const attrPattern = new RegExp(`\\s${attrName}\\s*=\\s*("[^"]*"|'[^']*'|[^\\s>]+)`, "i");
  const match = tag.match(attrPattern);
  return match ? match[1].replace(/^["']|["']$/g, "") : null;
}

function getSlideSectionBlocks(html) {
  const sectionBlocks = stripHtmlComments(html).match(/<section\b[^>]*>[\s\S]*?<\/section>/gi) ?? [];

  return sectionBlocks.filter((sectionBlock) => {
    const openingTag = sectionBlock.match(/<section\b[^>]*>/i)?.[0] ?? "";
    const classValue = getTagAttributeValue(openingTag, "class");
    return classValue?.split(/\s+/).includes("slide") ?? false;
  });
}

function extractSlideAttributeTokens(html, attrName) {
  const tokens = new Set();
  const attrPattern = new RegExp(`\\s${attrName}\\s*=\\s*("[^"]*"|'[^']*'|[^\\s>]+)`, "gi");

  for (const sectionBlock of getSlideSectionBlocks(html)) {
    for (const match of sectionBlock.matchAll(attrPattern)) {
      const value = match[1].replace(/^["']|["']$/g, "");

      for (const token of value.trim().split(/\s+/)) {
        if (token) {
          tokens.add(token);
        }
      }
    }
  }

  return tokens;
}

const helperCheckCss = `
  /* .anim-commented-out { animation: commented-out 1s; } */
  /* @keyframes commented-out { from { opacity: 0; } } */
  .anim-real { animation: real 1s; }
  @keyframes real { from { opacity: 0; } }
`;
assert(!/\.anim-commented-out\b/.test(stripCssBlockComments(helperCheckCss)), "CSS comments should not expose .anim-* classes");
assert(!/@keyframes\s+commented-out\b/.test(stripCssBlockComments(helperCheckCss)), "CSS comments should not expose @keyframes");
assert(cssIdentPattern("\\.anim-", "real").test(stripCssBlockComments(helperCheckCss)), "CSS comment stripping should preserve real .anim-* classes");
assert(cssIdentPattern("@keyframes\\s+", "real").test(stripCssBlockComments(helperCheckCss)), "CSS comment stripping should preserve real @keyframes");
assert(!cssIdentPattern("\\.anim-", "fade-up").test(".anim-fade-up-disabled {}"), "suffixed .anim-* classes should not pass");
assert(!cssIdentPattern("@keyframes\\s+", "fade-up").test("@keyframes fade-up-disabled {}"), "suffixed @keyframes should not pass");

const helperCheckHtml = `
  <!-- <section class="slide" data-anim="commented-out"></section> -->
  <section><div data-anim="plain-section"></div></section>
  <section class="slide feature"><div data-anim="real-one real-two"></div></section>
`;
assert(!extractSlideAttributeTokens(helperCheckHtml, "data-anim").has("commented-out"), "HTML comments should not expose slide data-anim values");
assert(!extractSlideAttributeTokens(helperCheckHtml, "data-anim").has("plain-section"), "non-slide sections should not expose data-anim values");
assert(extractSlideAttributeTokens(helperCheckHtml, "data-anim").has("real-one"), "slide data-anim tokens should be extracted");
assert(extractSlideAttributeTokens(helperCheckHtml, "data-anim").has("real-two"), "slide data-anim tokens should be extracted");

assert(existsSync(cssPath), "assets/animations/animations.css should exist");

let css = "";
try {
  css = readFileSync(cssPath, "utf8");
} catch (error) {
  failures.push(`animations.css should be UTF-8 readable: ${error.message}`);
}

const uncommentedCss = stripCssBlockComments(css);

for (const id of animationIds) {
  assert(cssIdentPattern("\\.anim-", id).test(uncommentedCss), `missing .anim-${id} class`);
  assert(cssIdentPattern("@keyframes\\s+", id).test(uncommentedCss), `missing @keyframes ${id}`);
}

for (const marker of ["�", "鈥", "锟斤拷", "鐭"]) {
  assert(!css.includes(marker), `damaged encoding sentinel found: ${marker}`);
}

assert(
  /@media\s*\(\s*prefers-reduced-motion\s*:\s*reduce\s*\)/.test(uncommentedCss),
  "missing prefers-reduced-motion reduce media query",
);
assert(/\[data-anim\]\s*,\s*\[data-anim\]\s+\*/.test(uncommentedCss), "missing reduced-motion [data-anim] descendant selector");
assert(/animation\s*:\s*none\s*!important/.test(uncommentedCss), "missing reduced-motion animation disable");
assert(/transition\s*:\s*none\s*!important/.test(uncommentedCss), "missing reduced-motion transition disable");

const showcase = await validateDeck(showcaseDir);
assert(showcase.ok, `templates/animation-showcase should validate: ${showcase.issues.join("; ")}`);
assert(showcase.slideCount === 16, `animation showcase should have 16 slides, found ${showcase.slideCount}`);

let showcaseHtml = "";
try {
  showcaseHtml = readFileSync(showcasePath, "utf8");
} catch (error) {
  failures.push(`animation showcase should be UTF-8 readable: ${error.message}`);
}

const showcaseAnimValues = extractSlideAttributeTokens(showcaseHtml, "data-anim");

for (const id of showcaseAnimationIds) {
  assert(showcaseAnimValues.has(id), `animation showcase missing slide section data-anim="${id}"`);
}

if (failures.length) {
  console.error("animations smoke test failed:");
  for (const failure of failures) console.error(`- ${failure}`);
  process.exit(1);
}

console.log(`animations smoke test passed: ${animationIds.length} animations covered`);
