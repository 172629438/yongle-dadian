import assert from "node:assert/strict";
import fs from "node:fs/promises";
import path from "node:path";
import { assertLayoutFilesExist, layoutsDir, readLayouts } from "../tools/lib/layouts.mjs";
import { validateDeck } from "../tools/lib/validate.mjs";

const cjkPattern = /[\u4e00-\u9fff]/g;
const mojibakeSentinels = [
  "\u704f",
  "\u4f80",
  "\u6f70",
  "\u6924",
  "\u9428",
  "\u6d93",
  "\u7ec0",
  "\u9359",
  "\u93b5",
  "\uffe5",
  "\ufffd"
];
const visibleSpeakerOnlyPattern = /\u5907\u6ce8|\u8bb2\u8005|speaker|reminder|notes/i;
const expectedAnchors = {
  cover: "\u6f14\u793a\u5de5\u574a",
  agenda: "\u56db\u6b65\u5bf9\u9f50",
  section: "\u4ece\u7d20\u6750\u5230\u7ed3\u6784",
  bullets: "\u4e09\u6761\u89c4\u5219",
  "two-column": "\u53ef\u7ef4\u62a4\u5e03\u5c40\u5e93",
  "three-cards": "\u4e09\u7c7b\u5e38\u89c1\u521b\u4f5c\u4efb\u52a1",
  "big-number": "\u5355\u9875\u5e03\u5c40",
  "kpi-grid": "\u4ea4\u4ed8\u5065\u5eb7\u5ea6",
  table: "\u4efb\u52a1\u6392\u671f",
  chart: "\u8bfb\u56fe\u7ed3\u8bba",
  timeline: "\u8def\u7ebf\u56fe",
  process: "\u6d41\u7a0b",
  architecture: "\u67b6\u6784",
  comparison: "\u65b9\u6848\u53d6\u820d",
  closing: "\u4e0b\u4e00\u6b65",
  "cinematic-cover": "视觉升级套装",
  "split-hero": "把复杂想法讲成一个画面",
  "data-command": "经营信号指挥舱",
  "metric-story": "指标不是数字，是变化的证据",
  "product-stage": "把产品能力推到舞台中央",
  "contrast-cards": "把取舍讲清楚",
  "timeline-ribbon": "三段推进路线",
  "quote-impact": "一句话定调",
  "image-editorial": "像杂志一样组织知识",
  "closing-statement": "最后留下一个决定"
};

function assertNoMojibake(text, label) {
  for (const sentinel of mojibakeSentinels) {
    assert.equal(text.includes(sentinel), false, `${label} contains mojibake sentinel ${sentinel}`);
  }
}

function stripHtmlComments(html) {
  return html.replace(/<!--[\s\S]*?-->/g, "");
}

function getSlideSectionBlocks(html) {
  const sectionBlocks = stripHtmlComments(html).match(/<section\b[^>]*>[\s\S]*?<\/section>/gi) ?? [];

  return sectionBlocks.filter((sectionBlock) => {
    const openingTag = sectionBlock.match(/<section\b[^>]*>/i)?.[0] ?? "";
    const classValue = openingTag.match(/\sclass\s*=\s*("[^"]*"|'[^']*'|[^\s>]+)/i)?.[1]?.replace(/^["']|["']$/g, "");
    return classValue?.split(/\s+/).includes("slide") ?? false;
  });
}

function cjkCount(text) {
  return (text.match(cjkPattern) || []).length;
}

const expectedLayoutIds = [
  "cover",
  "agenda",
  "section",
  "bullets",
  "two-column",
  "three-cards",
  "big-number",
  "kpi-grid",
  "table",
  "chart",
  "timeline",
  "process",
  "architecture",
  "comparison",
  "closing",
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

const layouts = await readLayouts();
assert.equal(layouts.length, 25);
assert.equal(new Set(layouts.map((layout) => layout.id)).size, 25);
assert.deepEqual(layouts.map((layout) => layout.id), expectedLayoutIds);

for (const layout of layouts) {
  assertNoMojibake(JSON.stringify(layout), `${layout.id} metadata`);
  assert.match(layout.id, /^[a-z][a-z0-9-]*$/);
  assert.ok(layout.name);
  assert.ok(layout.group);
  assert.ok(layout.purpose);
  assert.ok(cjkCount(layout.name) > 0, `${layout.id} metadata name needs CJK text`);
  assert.ok(cjkCount(layout.purpose) > 0, `${layout.id} metadata purpose needs CJK text`);
  assert.ok(Array.isArray(layout.recommendedFor));
  assert.ok(layout.recommendedFor.length > 0);
}

const missing = await assertLayoutFilesExist();
assert.deepEqual(missing, []);

for (const layout of layouts) {
  const html = await fs.readFile(path.join(layoutsDir, layout.id, "index.html"), "utf8");
  const slideBlocks = getSlideSectionBlocks(html);
  const slideHtml = slideBlocks.join("\n");
  const visibleSlideHtml = slideHtml.replace(/<aside\b[^>]*\bclass=["'][^"']*\bnotes\b[^"']*["'][^>]*>[\s\S]*?<\/aside>/gi, "");
  const validation = await validateDeck(path.join(layoutsDir, layout.id));
  assert.equal(validation.ok, true, `${layout.id} must validate: ${validation.issues.join(", ")}`);
  assert.equal(validation.slideCount, 1, `${layout.id} must be a one-slide deck`);
  assert.equal(slideBlocks.length, 1, `${layout.id} must contain exactly one slide section`);
  assert.match(html, /assets\/layouts\/layouts\.css/, `${layout.id} missing layouts.css`);
  assert.doesNotMatch(html, /\?{3,}/, `${layout.id} contains damaged question-mark text`);
  assertNoMojibake(html, `${layout.id} html`);
  assert.ok(cjkCount(visibleSlideHtml) >= 40, `${layout.id} needs meaningful CJK text`);
  assert.ok(visibleSlideHtml.includes(expectedAnchors[layout.id]), `${layout.id} missing known-good anchor`);
  assert.doesNotMatch(visibleSlideHtml, visibleSpeakerOnlyPattern, `${layout.id} exposes speaker-only wording`);

  const meta = JSON.parse(await fs.readFile(path.join(layoutsDir, layout.id, "deck.meta.json"), "utf8"));
  assert.equal(meta.slides, 1, `${layout.id} deck.meta.json slides must be 1`);
  assert.equal(meta.layout, layout.id, `${layout.id} deck.meta.json layout mismatch`);
}

console.log("layouts-smoke passed");
