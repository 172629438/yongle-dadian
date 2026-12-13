import assert from "node:assert/strict";
import fs from "node:fs/promises";
import path from "node:path";
import { projectRoot } from "../tools/lib/paths.mjs";
import { validateDeck } from "../tools/lib/validate.mjs";

const showcaseDir = path.join(projectRoot, "templates", "visual-showcase");
const indexPath = path.join(showcaseDir, "index.html");
const metaPath = path.join(showcaseDir, "deck.meta.json");

const phase2aThemeIds = [
  "neon-orbit",
  "quantum-grid",
  "black-gold-stage",
  "platinum-launch",
  "executive-ink",
  "signal-dashboard",
  "editorial-luxe",
  "vivid-pop"
];

const phase2aLayoutIds = [
  "cinematic-cover",
  "split-hero",
  "data-command",
  "metric-story",
  "product-stage",
  "contrast-cards",
  "timeline-ribbon",
  "quote-impact",
  "image-editorial",
  "closing-statement"
];

const expectedLayoutAnchors = [
  "视觉升级套装",
  "把复杂想法讲成一个画面",
  "经营信号指挥舱",
  "指标不是数字，是变化的证据",
  "把产品能力推到舞台中央",
  "把取舍讲清楚",
  "三段推进路线",
  "一句话定调",
  "像杂志一样组织知识",
  "最后留下一个决定"
];

function stripHtmlComments(html) {
  return html.replace(/<!--[\s\S]*?-->/g, "");
}

function getTagAttributeValue(tag, attrName) {
  const attrPattern = new RegExp(`\\s${attrName}\\s*=\\s*("[^"]*"|'[^']*'|[^\\s>]+)`, "i");
  const match = tag.match(attrPattern);
  return match ? match[1].replace(/^["']|["']$/g, "") : null;
}

function getSlideSectionTags(html) {
  const sectionTags = stripHtmlComments(html).match(/<section\b[^>]*>/gi) ?? [];

  return sectionTags.filter((sectionTag) => {
    const classValue = getTagAttributeValue(sectionTag, "class");
    return classValue?.split(/\s+/).includes("slide") ?? false;
  });
}

function getSlideSectionBlocks(html) {
  const sectionBlocks = stripHtmlComments(html).match(/<section\b[^>]*>[\s\S]*?<\/section>/gi) ?? [];

  return sectionBlocks.map((sectionBlock) => {
    const openingTag = sectionBlock.match(/<section\b[^>]*>/i)?.[0] ?? "";
    return { openingTag, html: sectionBlock };
  }).filter(({ openingTag }) => {
    const classValue = getTagAttributeValue(openingTag, "class");
    return classValue?.split(/\s+/).includes("slide") ?? false;
  });
}

function extractSectionAttributeValues(html, attrName) {
  const values = [];

  for (const sectionTag of getSlideSectionTags(html)) {
    const value = getTagAttributeValue(sectionTag, attrName);
    if (!value) {
      continue;
    }

    values.push(value);
  }

  return values;
}

const helperCheckHtml = `
  <!-- <section class="slide" data-theme="commented-out" data-layout="commented-out"></section> -->
  <section data-theme="plain-section" data-layout="plain-section"></section>
  <section class="slide feature" data-theme="first-theme" data-layout="first-layout"></section>
  <section class="slide" data-theme="second-theme" data-layout="second-layout"></section>
  <section class="slide"><div data-layout="nested-layout">nested anchor</div></section>
`;
assert.deepEqual(extractSectionAttributeValues(helperCheckHtml, "data-theme"), ["first-theme", "second-theme"]);
assert.deepEqual(extractSectionAttributeValues(helperCheckHtml, "data-layout"), ["first-layout", "second-layout"]);
assert.equal(getSlideSectionBlocks(helperCheckHtml).length, 3);
assert.equal(getTagAttributeValue(getSlideSectionBlocks(helperCheckHtml)[2].openingTag, "data-layout"), null);

const validation = await validateDeck(showcaseDir);
assert.equal(validation.ok, true, `visual-showcase must validate: ${validation.issues.join("; ")}`);
assert.equal(validation.slideCount, 20);

const html = await fs.readFile(indexPath, "utf8");
const meta = JSON.parse(await fs.readFile(metaPath, "utf8"));
const themeValues = extractSectionAttributeValues(html, "data-theme");
const layoutValues = extractSectionAttributeValues(html, "data-layout");
const slideBlocks = getSlideSectionBlocks(html);

assert.equal(meta.id, "visual-showcase");
assert.equal(meta.slides, 20);
assert.equal(meta.theme, "neon-orbit");

assert.deepEqual(themeValues, phase2aThemeIds);
assert.deepEqual(layoutValues, phase2aLayoutIds);

assert.doesNotMatch(html, /lorem ipsum/i);
assert.doesNotMatch(html, /TODO|TBD/);
assert.doesNotMatch(html, /placeholder/i);

for (const anchor of expectedLayoutAnchors) {
  const index = expectedLayoutAnchors.indexOf(anchor);
  const layoutId = phase2aLayoutIds[index];
  const matchingSlide = slideBlocks.find(({ openingTag }) => getTagAttributeValue(openingTag, "data-layout") === layoutId);
  assert.ok(matchingSlide?.html.includes(anchor), `visual-showcase ${layoutId} slide missing anchor ${anchor}`);
}

console.log("visual-showcase-smoke passed");
