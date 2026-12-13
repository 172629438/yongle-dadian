import assert from "node:assert/strict";
import {
  buildCatalogData,
  defaultCatalogOut,
  renderCatalogHtml,
  renderCatalogManifest,
  resolveCatalogOutDir
} from "../tools/build-catalog-preview.mjs";

const expectedAnimationIds = [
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
  "signal-scan"
];

const expectedFxIds = [
  "particle-field",
  "starfield",
  "knowledge-graph",
  "data-stream",
  "spark-burst"
];

const data = await buildCatalogData();
const manifest = renderCatalogManifest(data, "dist/phase-2c-catalog");
const html = renderCatalogHtml(data, manifest);

assert.equal(data.decks.length, 10, "catalog should include 10 complete decks");
assert.equal(data.themes.length, 23, "catalog should include 23 themes");
assert.equal(data.layouts.length, 25, "catalog should include 25 layouts");
assert.deepEqual(data.animations.map((item) => item.id), expectedAnimationIds);
assert.deepEqual(data.fx.map((item) => item.id), expectedFxIds);

assert.deepEqual(manifest.counts, {
  decks: 10,
  themes: 23,
  layouts: 25,
  animations: 21,
  fx: 5
});
assert.equal(manifest.version, "phase-2c");
assert.equal(manifest.output, "dist/phase-2c-catalog");
assert.equal(defaultCatalogOut, "dist/phase-2c-catalog");
assert.equal(manifest.decks.find((deck) => deck.id === "tech-talk")?.hasSpeakerNotes, true);
assert.equal(manifest.decks.find((deck) => deck.id === "social-carousel")?.hasSpeakerNotes, false);
assert.doesNotThrow(() => resolveCatalogOutDir(defaultCatalogOut));
assert.doesNotThrow(() => resolveCatalogOutDir("dist/phase-2c-catalog/manual-check"));
assert.throws(
  () => resolveCatalogOutDir("templates/starter"),
  /catalog output must stay under dist\/phase-2c-catalog/
);
assert.throws(
  () => resolveCatalogOutDir("dist/preview-gallery"),
  /catalog output must stay under dist\/phase-2c-catalog/
);

for (const id of ["tech-talk", "business-report", "project-roadmap", "campaign-review"]) {
  assert.ok(html.includes(id), `catalog HTML should mention deck ${id}`);
}

for (const id of ["clear-board", "platinum-launch", "executive-ink", "vivid-pop"]) {
  assert.ok(html.includes(id), `catalog HTML should mention theme ${id}`);
}

for (const id of ["cover", "timeline-ribbon", "closing-statement"]) {
  assert.ok(html.includes(id), `catalog HTML should mention layout ${id}`);
}

for (const id of ["hero-slam", "signal-scan", "spark-burst"]) {
  assert.ok(html.includes(id), `catalog HTML should mention motion id ${id}`);
}

assert.match(html, /灵感演示工坊资产总览/);
assert.doesNotMatch(html, /TODO|TBD|lorem ipsum/i);
assert.doesNotMatch(html, /Subagent|red light|green light|smoke test/i);
assert.doesNotMatch(html, /standalone companion app is available|PPTX export is available|cloud export is available/i);
assert.match(html, /id="decks"/);
assert.match(html, /id="themes"/);
assert.match(html, /id="layouts"/);
assert.match(html, /id="motion"/);
assert.match(html, /id="delivery"/);
assert.match(html, /catalog.manifest.json/);
assert.match(html, /data-viewer/);
assert.match(html, /data-viewer-prev/);
assert.match(html, /data-viewer-next/);
assert.match(html, /data-viewer-count/);
assert.match(html, /showViewerImage/);
assert.match(html, /讲者备注/);
assert.match(html, /含讲者备注/);
assert.match(html, /无讲者备注/);

for (const label of ["完整 deck", "主题配色", "单页布局", "动画与 FX"]) {
  assert.ok(html.includes(label), `catalog HTML should include ${label}`);
}

console.log("catalog-smoke passed");
