import assert from "node:assert/strict";
import {
  buildDeliveryData,
  defaultDeliveryOut,
  renderAcceptanceChecklistHtml,
  renderDeliveryHomeHtml,
  renderDeliveryManifest,
  renderReviewNotesMarkdown,
  resolveDeliveryOutDir
} from "../tools/build-client-delivery.mjs";

const data = await buildDeliveryData();
const manifest = renderDeliveryManifest(data, defaultDeliveryOut);
const homeHtml = renderDeliveryHomeHtml(data, manifest);
const checklistHtml = renderAcceptanceChecklistHtml(data, manifest);
const notesMarkdown = renderReviewNotesMarkdown(data, manifest);

assert.equal(defaultDeliveryOut, "dist/phase-2d-client-package");
assert.deepEqual(manifest.counts, {
  decks: 10,
  themes: 23,
  layouts: 25,
  animations: 21,
  fx: 5
});
assert.equal(manifest.version, "phase-2d");
assert.equal(manifest.output, "dist/phase-2d-client-package");
assert.equal(manifest.catalogOutput, "dist/phase-2d-client-package/catalog");
assert.equal(manifest.boundaries.pptx, false);
assert.equal(manifest.boundaries.cloud, false);
assert.equal(manifest.boundaries.standaloneApp, false);
assert.equal(manifest.boundaries.account, false);
assert.equal(manifest.boundaries.collaboration, false);
assert.equal(manifest.boundaries.templateMarketplace, false);

assert.doesNotThrow(() => resolveDeliveryOutDir(defaultDeliveryOut));
assert.doesNotThrow(() => resolveDeliveryOutDir("dist/phase-2d-client-package/manual-check"));
assert.throws(
  () => resolveDeliveryOutDir("templates/starter"),
  /delivery output must stay under dist\/phase-2d-client-package/
);
assert.throws(
  () => resolveDeliveryOutDir("dist/phase-2c-catalog"),
  /delivery output must stay under dist\/phase-2d-client-package/
);
assert.throws(
  () => resolveDeliveryOutDir("../outside"),
  /outside project root/
);

for (const html of [homeHtml, checklistHtml]) {
  assert.match(html, /灵感演示工坊/);
  assert.match(html, /客户验收/);
  assert.match(html, /10/);
  assert.match(html, /23/);
  assert.match(html, /25/);
  assert.match(html, /21/);
  assert.match(html, /5/);
  assert.match(html, /catalog\/index.html/);
  assert.doesNotMatch(html, /TODO|TBD|lorem ipsum/i);
  assert.doesNotMatch(html, /Subagent|red light|green light|smoke test/i);
  assert.doesNotMatch(
    html,
    /PPTX export is available|cloud export is available|standalone companion app is available/i
  );
}

assert.match(homeHtml, /id="delivery-home"/);
assert.match(homeHtml, /id="delivery-links"/);
assert.match(homeHtml, /id="delivery-boundaries"/);
assert.match(homeHtml, /客户验收包/);

for (const phrase of ["资产总览", "验收清单", "说明文档", "本地静态", "不包含 PPTX", "不包含云端发布"]) {
  assert.match(homeHtml, new RegExp(phrase));
}

assert.match(checklistHtml, /id="acceptance-checklist"/);
assert.match(checklistHtml, /客户验收清单/);

for (const phrase of ["打开验收包首页", "确认资产数量", "确认大图浏览", "确认范围边界"]) {
  assert.match(checklistHtml, new RegExp(phrase));
}

assert.match(notesMarkdown, /# 灵感演示工坊客户验收说明/);
assert.match(notesMarkdown, /dist\/phase-2d-client-package/);
assert.match(notesMarkdown, /catalog\/index.html/);
assert.match(notesMarkdown, /不包含 PPTX/);
assert.match(notesMarkdown, /不包含云端发布/);
assert.match(notesMarkdown, /不包含账号/);
assert.match(notesMarkdown, /不包含协作/);
assert.doesNotMatch(notesMarkdown, /TODO|TBD|lorem ipsum/i);
assert.doesNotMatch(notesMarkdown, /Subagent|red light|green light|smoke test/i);
assert.doesNotMatch(
  notesMarkdown,
  /PPTX export is available|cloud export is available|standalone companion app is available/i
);

console.log("client-delivery-smoke passed");
