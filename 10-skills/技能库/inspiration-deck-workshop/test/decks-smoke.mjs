import assert from "node:assert/strict";
import fs from "node:fs/promises";
import path from "node:path";
import { assertDeckTemplateFilesExist, decksDir, readDeckTemplates } from "../tools/lib/decks.mjs";
import { validateDeck } from "../tools/lib/validate.mjs";

const mojibakeSentinels = ["�", "锟", "鐏", "渚", "娼", "妞", "閻", "娑", "缁€", "閸", "閹"];
const phase2bAnimationIds = [
  "hero-slam",
  "reveal-mask",
  "metric-pop",
  "card-cascade",
  "image-drift",
  "signal-scan"
];
const phase2bPremiumClasses = [
  "premium-stage",
  "premium-kicker",
  "premium-title-xl",
  "premium-grid-12",
  "premium-panel",
  "premium-metric",
  "premium-caption",
  "premium-ribbon",
  "premium-media-frame"
];
const expected = new Map([
  ["tech-talk", {
    slides: 8,
    notes: 8,
    theme: "quantum-grid",
    recommendedThemes: ["quantum-grid", "neon-orbit"],
    anchors: ["系统架构", "本地 AI 工作流", "验证管线", "实现经验"]
  }],
  ["business-report", {
    slides: 8,
    notes: 8,
    theme: "signal-dashboard",
    recommendedThemes: ["signal-dashboard", "executive-ink"],
    anchors: ["核心指标", "经营信号指挥舱", "交付质量", "下一步行动"]
  }],
  ["product-launch", {
    slides: 8,
    notes: 8,
    theme: "platinum-launch",
    recommendedThemes: ["platinum-launch", "black-gold-stage"],
    anchors: ["产品定位", "产品舞台", "能力揭示", "发布节奏"]
  }],
  ["social-carousel", {
    slides: 6,
    notes: 0,
    theme: "vivid-pop",
    recommendedThemes: ["vivid-pop", "editorial-luxe"],
    anchors: ["保存清单", "三步工作流", "可收藏结论"]
  }],
  ["course-module", {
    slides: 8,
    notes: 8,
    theme: "editorial-luxe",
    recommendedThemes: ["editorial-luxe", "executive-ink"],
    anchors: ["学习目标", "把笔记转成演示", "完整示例", "练习提示"]
  }],
  ["proposal-pitch", {
    slides: 8,
    notes: 8,
    theme: "black-gold-stage",
    recommendedThemes: ["black-gold-stage", "executive-ink"],
    anchors: ["投入产出", "为什么是现在", "执行计划", "请求"]
  }],
  ["project-roadmap", {
    slides: 8,
    notes: 8,
    theme: "executive-ink",
    recommendedThemes: ["executive-ink", "signal-dashboard"],
    anchors: ["路线图", "里程碑", "关键依赖", "下一阶段"]
  }],
  ["research-brief", {
    slides: 8,
    notes: 8,
    theme: "editorial-luxe",
    recommendedThemes: ["editorial-luxe", "quantum-grid"],
    anchors: ["研究问题", "关键洞察", "证据样本", "建议行动"]
  }],
  ["workshop-playbook", {
    slides: 8,
    notes: 8,
    theme: "vivid-pop",
    recommendedThemes: ["vivid-pop", "editorial-luxe"],
    anchors: ["工作坊目标", "共创流程", "练习卡", "产出清单"]
  }],
  ["campaign-review", {
    slides: 8,
    notes: 8,
    theme: "platinum-launch",
    recommendedThemes: ["platinum-launch", "signal-dashboard"],
    anchors: ["活动目标", "核心表现", "渠道洞察", "复盘结论"]
  }]
]);

const decks = await readDeckTemplates();
assert.equal(decks.length, expected.size);
assert.equal(new Set(decks.map((deck) => deck.id)).size, expected.size);
assert.deepEqual(await assertDeckTemplateFilesExist(), []);

for (const deck of decks) {
  const expectation = expected.get(deck.id);
  assert.ok(expectation, `${deck.id} missing expectation`);

  const deckDir = path.join(decksDir, deck.id);
  const html = await fs.readFile(path.join(deckDir, "index.html"), "utf8");
  const stylePath = path.join(deckDir, "style.css");
  const visibleHtml = html.replace(/<aside\b[\s\S]*?<\/aside>/gi, "");
  const result = await validateDeck(deckDir);

  assert.equal(result.ok, true, `${deck.id} must validate: ${result.issues.join(", ")}`);
  assert.equal(result.slideCount, expectation.slides);
  assert.equal(result.notesCount, expectation.notes);
  assert.match(html, /assets\/layouts\/layouts\.css/);
  assert.match(html, new RegExp(`assets/themes/${expectation.theme}\\.css`), `${deck.id} should use Phase 2B theme ${expectation.theme}`);
  assert.match(html, /assets\/layouts\/premium\.css/, `${deck.id} must include premium.css`);
  assert.match(html, /href="\.\/style\.css"/, `${deck.id} must include deck-local style.css`);

  const style = await fs.readFile(stylePath, "utf8");
  assert.doesNotMatch(style, /lorem ipsum|TODO|TBD|placeholder/i, `${deck.id} style contains placeholder markers`);

  const premiumClassCount = phase2bPremiumClasses.filter((className) => html.includes(className)).length;
  assert.ok(premiumClassCount >= 3, `${deck.id} should use at least three premium classes`);

  const animationUseCount = phase2bAnimationIds.filter((id) => html.includes(`data-anim="${id}"`) || html.includes(`anim-${id}`)).length;
  assert.ok(animationUseCount >= 2, `${deck.id} should use at least two Phase 2A animations`);

  for (const anchor of expectation.anchors) {
    assert.ok(html.includes(anchor), `${deck.id} missing anchor ${anchor}`);
  }
  assert.doesNotMatch(html, /\?{3,}/, `${deck.id} contains damaged question-mark text`);
  for (const sentinel of mojibakeSentinels) {
    assert.equal(html.includes(sentinel), false, `${deck.id} contains mojibake sentinel ${sentinel}`);
  }
  assert.doesNotMatch(visibleHtml, /备注|讲者|speaker|reminder|notes/i, `${deck.id} leaks speaker guidance`);

  const meta = JSON.parse(await fs.readFile(path.join(deckDir, "deck.meta.json"), "utf8"));
  assert.equal(meta.id, deck.id);
  assert.equal(meta.slides, expectation.slides);
  assert.equal(meta.theme, expectation.theme);
  assert.deepEqual(meta.recommendedThemes, expectation.recommendedThemes);
  assert.equal(meta.hasSpeakerNotes, expectation.notes > 0);
}

console.log("decks-smoke passed");
