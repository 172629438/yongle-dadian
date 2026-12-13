import { existsSync, readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
import { validateDeck } from "../tools/lib/validate.mjs";

const root = dirname(dirname(fileURLToPath(import.meta.url)));
const fxRuntimePath = join(root, "assets", "animations", "fx-runtime.js");
const runtimePath = join(root, "assets", "runtime.js");
const fxShowcasePath = join(root, "templates", "fx-showcase");
const fxShowcaseIndexPath = join(fxShowcasePath, "index.html");

const fxIds = [
  "particle-field",
  "starfield",
  "knowledge-graph",
  "data-stream",
  "spark-burst",
];

const damagedSentinels = [
  "\uFFFD",
  "\u951F?",
  "\u95B3?",
  "\u95BF\u719F\u67BB\u62F7?",
  "\u95BB?",
];

const failures = [];

function assert(condition, message) {
  if (!condition) failures.push(message);
}

function readUtf8(path, label) {
  try {
    return readFileSync(path, "utf8");
  } catch (error) {
    failures.push(`${label} should be UTF-8 readable: ${error.message}`);
    return "";
  }
}

assert(existsSync(fxRuntimePath), "assets/animations/fx-runtime.js should exist");

const fxRuntime = readUtf8(fxRuntimePath, "fx-runtime.js");
const runtime = readUtf8(runtimePath, "runtime.js");
const fxShowcase = readUtf8(fxShowcaseIndexPath, "fx-showcase/index.html");

assert(/window\.InspirationFX\s*=/.test(fxRuntime), "fx-runtime.js should expose window.InspirationFX");
assert(/start\s*\(\s*slide\s*\)/.test(fxRuntime), "fx-runtime.js should expose start(slide)");
assert(/stop\s*\(\s*slide\s*\)/.test(fxRuntime), "fx-runtime.js should expose stop(slide)");
assert(/stopAll\s*\(\s*\)/.test(fxRuntime), "fx-runtime.js should expose stopAll()");

for (const id of fxIds) {
  assert(fxRuntime.includes(id), `fx-runtime.js missing FX id "${id}"`);
  assert(fxShowcase.includes(`data-fx="${id}"`), `fx-showcase missing data-fx="${id}"`);
}

assert(/prefers-reduced-motion\s*:\s*reduce/.test(fxRuntime), "fx-runtime.js should check prefers-reduced-motion: reduce");
assert(/requestAnimationFrame/.test(fxRuntime), "fx-runtime.js should use requestAnimationFrame");
assert(/cancelAnimationFrame/.test(fxRuntime), "fx-runtime.js should cancel animation frames");
assert(/className\s*=\s*["']fx-canvas["']|classList\.add\(\s*["']fx-canvas["']\s*\)/.test(fxRuntime), "fx-runtime.js should create/use .fx-canvas");
assert(/aria-hidden/.test(fxRuntime), "fx-runtime.js should mark canvas aria-hidden");

assert(/InspirationFX\?\.\s*stop\(/.test(runtime), "runtime.js should stop InspirationFX before changing slides");
assert(/InspirationFX\?\.\s*start\(/.test(runtime), "runtime.js should start InspirationFX after activating slides");

for (const [label, source] of [
  ["fx-runtime.js", fxRuntime],
  ["runtime.js", runtime],
  ["fx-showcase/index.html", fxShowcase],
]) {
  for (const marker of damagedSentinels) {
    assert(!source.includes(marker), `${label} contains damaged encoding sentinel`);
  }
}

const fxShowcaseResult = await validateDeck(fxShowcasePath);
assert(fxShowcaseResult.ok, `templates/fx-showcase should validate: ${fxShowcaseResult.issues.join("; ")}`);
assert(fxShowcaseResult.slideCount === 6, `templates/fx-showcase should contain 6 slides, found ${fxShowcaseResult.slideCount}`);

if (failures.length) {
  console.error("fx smoke test failed:");
  for (const failure of failures) console.error(`- ${failure}`);
  process.exit(1);
}

console.log(`fx smoke test passed: ${fxIds.length} FX ids covered`);
