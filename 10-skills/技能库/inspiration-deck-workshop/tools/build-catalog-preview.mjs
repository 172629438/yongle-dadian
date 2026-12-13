#!/usr/bin/env node
import fs from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { readDeckTemplates, decksDir } from "./lib/decks.mjs";
import { exportPng } from "./lib/export.mjs";
import { readLayouts, layoutsDir } from "./lib/layouts.mjs";
import { projectRoot, relativeFromProject, resolveProjectPath, templatesDir } from "./lib/paths.mjs";
import { readThemes, themesDir } from "./lib/themes.mjs";

export const catalogCli = fileURLToPath(import.meta.url);
export const defaultCatalogOut = "dist/phase-2c-catalog";

export const animationIds = [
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

export const fxIds = [
  "particle-field",
  "starfield",
  "knowledge-graph",
  "data-stream",
  "spark-burst"
];

const themeTokenNames = ["--bg", "--surface", "--text-1", "--accent", "--accent-2"];
const themeTokenFallbacks = {
  "--bg": "#ffffff",
  "--surface": "#f6f8fb",
  "--text-1": "#111827",
  "--accent": "#2563eb",
  "--accent-2": "#14b8a6"
};

function readOption(args, name, fallback) {
  const idx = args.indexOf(name);
  return idx >= 0 ? args[idx + 1] : fallback;
}

function hasFlag(args, name) {
  return args.includes(name);
}

function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

function compactList(values) {
  return Array.isArray(values) ? values.filter(Boolean).join("、") : "";
}

function displayName(id) {
  return id
    .split("-")
    .filter(Boolean)
    .map((part) => part.charAt(0).toUpperCase() + part.slice(1))
    .join(" ");
}

function deckRatioClass(deck) {
  return deck.ratio === "4:5" ? "is-portrait" : "is-wide";
}

async function readThemeTokens(themeId) {
  const cssPath = path.join(themesDir, `${themeId}.css`);
  let css = "";
  try {
    css = await fs.readFile(cssPath, "utf8");
  } catch {
    css = "";
  }

  const tokens = {};
  for (const tokenName of themeTokenNames) {
    const pattern = new RegExp(`${tokenName.replace("-", "\\-")}\\s*:\\s*([^;]+);`);
    const match = pattern.exec(css);
    tokens[tokenName] = match ? match[1].trim() : themeTokenFallbacks[tokenName];
  }
  return tokens;
}

export function resolveCatalogOutDir(out = defaultCatalogOut) {
  const resolved = resolveProjectPath(out, "catalog output");
  const allowedRoot = resolveProjectPath(defaultCatalogOut, "catalog output root");
  const relative = path.relative(allowedRoot, resolved);
  if (relative && (relative.startsWith("..") || path.isAbsolute(relative))) {
    throw new Error(`catalog output must stay under ${defaultCatalogOut}: ${out}`);
  }
  return resolved;
}

export async function buildCatalogData() {
  const [decks, themes, layouts] = await Promise.all([
    readDeckTemplates(),
    readThemes(),
    readLayouts()
  ]);

  const themesWithTokens = await Promise.all(themes.map(async (theme) => ({
    ...theme,
    css: relativeFromProject(path.join(themesDir, `${theme.id}.css`)),
    tokens: await readThemeTokens(theme.id)
  })));

  return {
    decks: decks.map((deck) => ({
      ...deck,
      path: relativeFromProject(path.join(decksDir, deck.id))
    })),
    themes: themesWithTokens,
    layouts: layouts.map((layout) => ({
      ...layout,
      path: relativeFromProject(path.join(layoutsDir, layout.id))
    })),
    animations: animationIds.map((id) => ({ id, name: displayName(id) })),
    fx: fxIds.map((id) => ({ id, name: displayName(id) }))
  };
}

export function renderCatalogManifest(data, output = defaultCatalogOut) {
  return {
    version: "phase-2c",
    generatedAt: new Date().toISOString(),
    output,
    counts: {
      decks: data.decks.length,
      themes: data.themes.length,
      layouts: data.layouts.length,
      animations: data.animations.length,
      fx: data.fx.length
    },
    decks: data.decks.map(({ id, name, scenario, ratio, theme, slides, path, hasSpeakerNotes }) => ({
      id,
      name,
      scenario,
      ratio,
      theme,
      slides,
      path,
      hasSpeakerNotes
    })),
    themes: data.themes.map(({ id, name, group, tone, recommendedFor, css, tokens }) => ({
      id,
      name,
      group,
      tone,
      recommendedFor,
      css,
      tokens
    })),
    layouts: data.layouts.map(({ id, name, group, purpose, recommendedFor, path }) => ({
      id,
      name,
      group,
      purpose,
      recommendedFor,
      path
    })),
    animations: data.animations.map(({ id, name }) => ({ id, name })),
    fx: data.fx.map(({ id, name }) => ({ id, name }))
  };
}

function renderCountCards(manifest) {
  const labels = [
    ["decks", "完整 deck", "可直接复用的叙事结构"],
    ["themes", "主题配色", "来自 CSS token 的色彩系统"],
    ["layouts", "单页布局", "用于组合页面骨架"],
    ["animations", "动画与 FX", "进入、强调与节奏控制"],
    ["fx", "视觉 FX", "关键页面的现场感素材"]
  ];
  return labels.map(([key, label, note]) => `
        <article class="metric">
          <strong>${manifest.counts[key]}</strong>
          <span>${label}</span>
          <small>${note}</small>
        </article>`).join("");
}

function renderDeckCards(decks) {
  return decks.map((deck) => `
        <article class="asset-card ${deckRatioClass(deck)}" data-id="${escapeHtml(deck.id)}">
          <button class="image-button" type="button" data-viewer data-src="decks/${escapeHtml(deck.id)}/slide-01.png" data-title="${escapeHtml(deck.name || deck.id)}">
            <img src="decks/${escapeHtml(deck.id)}/slide-01.png" alt="${escapeHtml(deck.name || deck.id)} 首屏预览" loading="lazy">
          </button>
          <div class="card-copy">
            <div class="asset-id">${escapeHtml(deck.id)}</div>
            <h3>${escapeHtml(deck.name || deck.id)}</h3>
            <p>${escapeHtml(deck.scenario || "适合快速搭建结构完整的演示。")}</p>
            <dl>
              <dt>比例</dt><dd>${escapeHtml(deck.ratio || "16:9")}</dd>
              <dt>主题</dt><dd>${escapeHtml(deck.theme || "默认主题")}</dd>
              <dt>页数</dt><dd>${escapeHtml(deck.slides || "")}</dd>
              <dt>讲者备注</dt><dd>${deck.hasSpeakerNotes ? "含讲者备注" : "无讲者备注"}</dd>
            </dl>
          </div>
        </article>`).join("");
}

function renderThemeCards(themes) {
  return themes.map((theme) => {
    const swatches = themeTokenNames.map((tokenName) => {
      const value = theme.tokens[tokenName];
      return `
              <span title="${escapeHtml(`${tokenName}: ${value}`)}" style="background:${escapeHtml(value)}"></span>`;
    }).join("");
    return `
        <article class="theme-card" data-id="${escapeHtml(theme.id)}">
          <div class="asset-id">${escapeHtml(theme.id)}</div>
          <h3>${escapeHtml(theme.name || theme.id)}</h3>
          <p>${escapeHtml(theme.tone || "稳定、清晰、适合演示场景。")}</p>
          <div class="swatches">${swatches}
          </div>
          <dl>
            <dt>分组</dt><dd>${escapeHtml(theme.group || "通用")}</dd>
            <dt>适用</dt><dd>${escapeHtml(compactList(theme.recommendedFor) || "演示页面")}</dd>
          </dl>
        </article>`;
  }).join("");
}

function renderLayoutCards(layouts) {
  return layouts.map((layout) => `
        <article class="layout-card" data-id="${escapeHtml(layout.id)}">
          <button class="image-button" type="button" data-viewer data-src="layouts/${escapeHtml(layout.id)}/slide-01.png" data-title="${escapeHtml(layout.name || layout.id)}">
            <img src="layouts/${escapeHtml(layout.id)}/slide-01.png" alt="${escapeHtml(layout.name || layout.id)} 版式预览" loading="lazy">
          </button>
          <div class="card-copy">
            <div class="asset-id">${escapeHtml(layout.id)}</div>
            <h3>${escapeHtml(layout.name || layout.id)}</h3>
            <p>${escapeHtml(layout.purpose || "用于组织单页内容和叙事节奏。")}</p>
            <dl>
              <dt>分组</dt><dd>${escapeHtml(layout.group || "通用")}</dd>
              <dt>适用</dt><dd>${escapeHtml(compactList(layout.recommendedFor) || "单页表达")}</dd>
            </dl>
          </div>
        </article>`).join("");
}

function renderIdPills(items, type) {
  return items.map((item) => `<li><span>${escapeHtml(type)}</span><code>${escapeHtml(item.id)}</code><small>${escapeHtml(item.name)}</small></li>`).join("");
}

export function renderCatalogHtml(data, manifest) {
  return `<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>灵感演示工坊资产总览</title>
  <style>
    :root {
      color-scheme: light;
      --bg: #f6f8fb;
      --ink: #172026;
      --muted: #5e6a74;
      --line: #d8e0e7;
      --panel: #ffffff;
      --panel-soft: #eef4f8;
      --accent: #0f766e;
      --accent-2: #9b4dca;
      --accent-3: #d97706;
      --shadow: 0 18px 48px rgba(15, 23, 42, 0.12);
    }
    * { box-sizing: border-box; }
    html { scroll-behavior: smooth; }
    body {
      margin: 0;
      background: var(--bg);
      color: var(--ink);
      font-family: "Microsoft YaHei", "PingFang SC", "Noto Sans CJK SC", Arial, sans-serif;
      line-height: 1.5;
    }
    a { color: inherit; }
    header, section {
      padding: 56px min(6vw, 76px);
    }
    header {
      min-height: 520px;
      display: grid;
      align-content: end;
      gap: 32px;
      background:
        linear-gradient(120deg, rgba(15, 118, 110, 0.14), transparent 44%),
        linear-gradient(315deg, rgba(155, 77, 202, 0.14), transparent 42%),
        #ffffff;
      border-bottom: 1px solid var(--line);
    }
    .hero-copy {
      display: grid;
      gap: 16px;
      max-width: 980px;
    }
    h1 {
      max-width: 880px;
      margin: 0;
      font-size: clamp(40px, 6vw, 76px);
      line-height: 1.02;
      letter-spacing: 0;
    }
    h2 {
      margin: 0;
      font-size: clamp(26px, 3vw, 38px);
      letter-spacing: 0;
    }
    h3 {
      margin: 8px 0;
      font-size: 18px;
      letter-spacing: 0;
    }
    p {
      max-width: 760px;
      margin: 0;
      color: var(--muted);
    }
    .section-head {
      display: grid;
      gap: 10px;
      margin-bottom: 24px;
    }
    .metrics {
      display: grid;
      grid-template-columns: repeat(5, minmax(0, 1fr));
      gap: 14px;
    }
    .metric {
      border: 1px solid var(--line);
      background: rgba(255, 255, 255, 0.84);
      border-radius: 8px;
      padding: 18px;
      box-shadow: 0 10px 24px rgba(15, 23, 42, 0.06);
    }
    .metric strong {
      display: block;
      font-size: 36px;
      line-height: 1;
      margin-bottom: 10px;
    }
    .metric span {
      display: block;
      color: var(--ink);
      font-size: 15px;
      font-weight: 700;
    }
    .metric small {
      display: block;
      margin-top: 4px;
      color: var(--muted);
      font-size: 12px;
    }
    .grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
      gap: 18px;
    }
    .asset-card,
    .theme-card,
    .layout-card {
      border: 1px solid var(--line);
      background: var(--panel);
      border-radius: 8px;
      overflow: hidden;
      display: flex;
      flex-direction: column;
      box-shadow: 0 10px 30px rgba(15, 23, 42, 0.07);
    }
    .theme-card {
      min-height: 260px;
      padding: 18px;
      gap: 8px;
    }
    .card-copy {
      padding: 16px;
      display: grid;
      gap: 8px;
    }
    .image-button {
      appearance: none;
      border: 0;
      padding: 0;
      margin: 0;
      background: var(--panel-soft);
      cursor: zoom-in;
      display: block;
      width: 100%;
    }
    .image-button:focus-visible {
      outline: 3px solid var(--accent-2);
      outline-offset: -3px;
    }
    img {
      display: block;
      width: 100%;
      background: linear-gradient(135deg, #dfe7ef, #f9fbfd);
    }
    .asset-card.is-portrait img {
      aspect-ratio: 4 / 5;
      object-fit: cover;
    }

    .asset-card.is-wide img,
    .layout-card img {
      aspect-ratio: 16 / 9;
      object-fit: cover;
    }
    .asset-id {
      color: var(--accent);
      font-family: Consolas, "Courier New", monospace;
      font-size: 13px;
    }
    dl {
      display: grid;
      grid-template-columns: max-content 1fr;
      gap: 4px 10px;
      margin: 4px 0 0;
      color: var(--muted);
      font-size: 13px;
    }
    dt { color: var(--ink); }
    dd { margin: 0; }
    small { color: var(--muted); }
    .swatches {
      display: flex;
      gap: 8px;
      margin: auto 0 8px;
    }
    .swatches span {
      width: 34px;
      height: 34px;
      border: 1px solid var(--line);
      border-radius: 50%;
      box-shadow: inset 0 0 0 1px rgba(255, 255, 255, 0.48);
    }
    .motion-columns {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 24px;
    }
    .motion-list {
      display: grid;
      grid-template-columns: 1fr;
      gap: 10px;
      padding: 0;
      margin: 18px 0 0;
      list-style: none;
    }
    .motion-list li {
      display: grid;
      grid-template-columns: 58px minmax(0, 1fr);
      align-items: center;
      gap: 10px;
      border-bottom: 1px solid var(--line);
      padding: 10px 0;
    }
    .motion-list span {
      color: var(--muted);
      font-size: 12px;
    }
    .motion-list small {
      grid-column: 2;
    }
    code {
      color: var(--accent-2);
      font-family: Consolas, "Courier New", monospace;
      font-size: 13px;
      overflow-wrap: anywhere;
    }
    .delivery-panel {
      max-width: 860px;
      border-top: 1px solid var(--line);
      padding-top: 20px;
    }
    .manifest-link {
      display: inline-flex;
      width: fit-content;
      margin-top: 16px;
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 10px 12px;
      background: var(--panel);
      color: var(--accent);
      font-family: Consolas, "Courier New", monospace;
      font-size: 13px;
      text-decoration: none;
    }
    dialog[data-viewer-dialog] {
      width: min(1080px, calc(100vw - 32px));
      border: 0;
      border-radius: 8px;
      padding: 0;
      background: var(--panel);
      color: var(--ink);
      box-shadow: var(--shadow);
    }
    dialog::backdrop {
      background: rgba(15, 23, 42, 0.62);
    }
    .viewer-shell {
      display: grid;
      gap: 0;
    }
    .viewer-bar {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 16px;
      padding: 12px 14px;
      border-bottom: 1px solid var(--line);
    }
    .viewer-bar strong {
      overflow-wrap: anywhere;
    }
    .viewer-actions {
      display: flex;
      align-items: center;
      gap: 8px;
      flex-shrink: 0;
    }
    .viewer-count {
      color: var(--muted);
      font-size: 13px;
      min-width: 52px;
      text-align: center;
    }
    .viewer-close,
    .viewer-step {
      border: 1px solid var(--line);
      border-radius: 8px;
      background: var(--panel-soft);
      color: var(--ink);
      cursor: pointer;
      font: inherit;
      padding: 8px 12px;
    }
    .viewer-close:focus-visible,
    .viewer-step:focus-visible {
      outline: 3px solid var(--accent-2);
      outline-offset: 2px;
    }
    .viewer-step:disabled {
      cursor: not-allowed;
      opacity: 0.46;
    }
    .viewer-image {
      width: 100%;
      max-height: 78vh;
      object-fit: contain;
      background: #0f172a;
    }
    @media (max-width: 980px) {
      .metrics {
        grid-template-columns: repeat(2, minmax(0, 1fr));
      }
      .motion-columns {
        grid-template-columns: 1fr;
      }
    }
    @media (max-width: 680px) {
      header, section { padding: 36px 20px; }
      header { min-height: auto; }
      .metrics,
      .grid {
        grid-template-columns: 1fr;
      }
      .metric strong { font-size: 32px; }
      .motion-list li {
        grid-template-columns: 48px minmax(0, 1fr);
      }
    }
  </style>
</head>
<body>
  <header>
    <div class="hero-copy">
      <h1>灵感演示工坊资产总览</h1>
      <p>集中查看本地演示模板、主题配色、单页布局、动画与 FX，方便在制作 HTML 演示时快速选择合适的起点。</p>
    </div>
    <div class="metrics">
${renderCountCards(manifest)}
    </div>
  </header>

  <main>
    <section id="decks">
      <div class="section-head">
        <h2>完整 deck</h2>
        <p>这些模板已经包含叙事结构、页面节奏和基础讲稿信息，适合直接复制后替换内容。</p>
      </div>
      <div class="grid">
${renderDeckCards(data.decks)}
      </div>
    </section>

    <section id="themes">
      <div class="section-head">
        <h2>主题配色</h2>
        <p>主题通过 CSS token 控制背景、表面、文字和强调色，便于统一调整整套演示的气质。</p>
      </div>
      <div class="grid">
${renderThemeCards(data.themes)}
      </div>
    </section>

    <section id="layouts">
      <div class="section-head">
        <h2>单页布局</h2>
        <p>版式用于搭建单页骨架，覆盖开场、内容、数据、结构、决策和收尾等常见表达。</p>
      </div>
      <div class="grid">
${renderLayoutCards(data.layouts)}
      </div>
    </section>

    <section id="motion">
      <div class="section-head">
        <h2>动画与 FX</h2>
        <p>动效适合安排进入、强调和节奏变化；视觉特效适合在关键页面建立更强的现场感。</p>
      </div>
      <div class="motion-columns">
        <div>
          <h3>动画 id</h3>
          <ul class="motion-list">
${renderIdPills(data.animations, "动画")}
          </ul>
        </div>
        <div>
          <h3>FX id</h3>
          <ul class="motion-list">
${renderIdPills(data.fx, "FX")}
          </ul>
        </div>
      </div>
    </section>

    <section id="delivery">
      <div class="delivery-panel">
        <h2>本地交付</h2>
        <p>这个 catalog 是静态、本地的索引页面，只引用本地 HTML、PNG 和 JSON 资产；它不会扩展为 PPTX 导出、云端发布或独立伴随应用，也不改变当前项目边界。</p>
        <a class="manifest-link" href="catalog.manifest.json">catalog.manifest.json</a>
      </div>
    </section>
  </main>

  <dialog data-viewer-dialog>
    <div class="viewer-shell">
      <div class="viewer-bar">
        <strong data-viewer-title>预览</strong>
        <div class="viewer-actions">
          <button class="viewer-step" type="button" data-viewer-prev aria-label="上一张">上一张</button>
          <span class="viewer-count" data-viewer-count>1 / 1</span>
          <button class="viewer-step" type="button" data-viewer-next aria-label="下一张">下一张</button>
          <button class="viewer-close" type="button" data-viewer-close>关闭</button>
        </div>
      </div>
      <img class="viewer-image" data-viewer-image alt="">
    </div>
  </dialog>

  <script>
    const viewer = document.querySelector("[data-viewer-dialog]");
    const viewerImage = document.querySelector("[data-viewer-image]");
    const viewerTitle = document.querySelector("[data-viewer-title]");
    const viewerClose = document.querySelector("[data-viewer-close]");
    const viewerPrev = document.querySelector("[data-viewer-prev]");
    const viewerNext = document.querySelector("[data-viewer-next]");
    const viewerCount = document.querySelector("[data-viewer-count]");
    const viewerItems = Array.from(document.querySelectorAll("[data-viewer]"));
    let viewerIndex = 0;

    function showViewerImage(index) {
      viewerIndex = (index + viewerItems.length) % viewerItems.length;
      const trigger = viewerItems[viewerIndex];
      viewerImage.src = trigger.dataset.src;
      viewerImage.alt = trigger.dataset.title || "预览";
      viewerTitle.textContent = trigger.dataset.title || "预览";
      viewerCount.textContent = String(viewerIndex + 1) + " / " + String(viewerItems.length);
      const singleImage = viewerItems.length <= 1;
      viewerPrev.disabled = singleImage;
      viewerNext.disabled = singleImage;
    }

    viewerItems.forEach((trigger, index) => {
      trigger.addEventListener("click", () => {
        showViewerImage(index);
        viewer.showModal();
      });
    });

    viewerPrev.addEventListener("click", () => showViewerImage(viewerIndex - 1));
    viewerNext.addEventListener("click", () => showViewerImage(viewerIndex + 1));
    viewerClose.addEventListener("click", () => viewer.close());
    viewer.addEventListener("click", (event) => {
      if (event.target === viewer) viewer.close();
    });
    viewer.addEventListener("keydown", (event) => {
      if (event.key === "ArrowLeft") showViewerImage(viewerIndex - 1);
      if (event.key === "ArrowRight") showViewerImage(viewerIndex + 1);
    });
  </script>
</body>
</html>
`;
}

export async function exportCatalogPreviews(data, outDir) {
  const resolvedOutDir = resolveCatalogOutDir(outDir);
  const manifests = [];
  for (const deck of data.decks) {
    manifests.push(await exportPng(path.join(decksDir, deck.id), path.join(resolvedOutDir, "decks", deck.id)));
  }
  for (const layout of data.layouts) {
    manifests.push(await exportPng(path.join(layoutsDir, layout.id), path.join(resolvedOutDir, "layouts", layout.id)));
  }
  manifests.push(await exportPng(
    path.join(templatesDir, "animation-showcase"),
    path.join(resolvedOutDir, "motion", "animation-showcase")
  ));
  manifests.push(await exportPng(
    path.join(templatesDir, "fx-showcase"),
    path.join(resolvedOutDir, "motion", "fx-showcase")
  ));
  return manifests;
}

async function main(args = process.argv.slice(2)) {
  const out = readOption(args, "--out", defaultCatalogOut);
  const outDir = resolveCatalogOutDir(out);
  const output = relativeFromProject(outDir);
  const data = await buildCatalogData();
  const manifest = renderCatalogManifest(data, output);
  const html = renderCatalogHtml(data, manifest);

  await fs.mkdir(outDir, { recursive: true });
  await Promise.all([
    fs.writeFile(path.join(outDir, "index.html"), html, "utf8"),
    fs.writeFile(path.join(outDir, "catalog.manifest.json"), `${JSON.stringify(manifest, null, 2)}\n`, "utf8")
  ]);

  if (hasFlag(args, "--export-previews")) {
    await exportCatalogPreviews(data, outDir);
  }

  console.log(JSON.stringify({ ok: true, out: output, counts: manifest.counts }));
}

if (path.resolve(process.argv[1] || "") === path.resolve(catalogCli)) {
  try {
    await main();
  } catch (error) {
    console.error(error.message);
    process.exitCode = 1;
  }
}
