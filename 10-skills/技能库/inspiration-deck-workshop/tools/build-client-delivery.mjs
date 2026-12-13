#!/usr/bin/env node
import fs from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";
import {
  buildCatalogData,
  defaultCatalogOut,
  exportCatalogPreviews,
  renderCatalogHtml,
  renderCatalogManifest,
  resolveCatalogOutDir
} from "./build-catalog-preview.mjs";
import { projectRoot, relativeFromProject, resolveProjectPath } from "./lib/paths.mjs";

export const deliveryCli = fileURLToPath(import.meta.url);
export const defaultDeliveryOut = "dist/phase-2d-client-package";
export const deliveryVersion = "phase-2d";

export function resolveDeliveryOutDir(out = defaultDeliveryOut) {
  const resolved = resolveProjectPath(out, "delivery output");
  const allowedRoot = resolveProjectPath(defaultDeliveryOut, "delivery output root");
  const relative = path.relative(allowedRoot, resolved);
  if (relative && (relative.startsWith("..") || path.isAbsolute(relative))) {
    throw new Error(`delivery output must stay under ${defaultDeliveryOut}: ${out}`);
  }
  return resolved;
}

function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

async function writeJson(file, value) {
  await fs.writeFile(file, `${JSON.stringify(value, null, 2)}\n`, "utf8");
}

async function writeText(file, value) {
  await fs.writeFile(file, value, "utf8");
}

function readOption(args, name, fallback) {
  const index = args.indexOf(name);
  if (index === -1) return fallback;
  return args[index + 1] ?? fallback;
}

function hasFlag(args, name) {
  return args.includes(name);
}

export async function buildDeliveryData() {
  const catalog = await buildCatalogData();
  return {
    catalog,
    counts: {
      decks: catalog.decks.length,
      themes: catalog.themes.length,
      layouts: catalog.layouts.length,
      animations: catalog.animations.length,
      fx: catalog.fx.length
    }
  };
}

export function renderDeliveryManifest(data, output = defaultDeliveryOut) {
  return {
    version: deliveryVersion,
    generatedAt: new Date().toISOString(),
    output,
    catalogOutput: `${output}/catalog`,
    counts: data.counts,
    files: {
      home: "index.html",
      checklist: "acceptance-checklist.html",
      notes: "review-notes.zh-CN.md",
      catalog: "catalog/index.html"
    },
    boundaries: {
      pptx: false,
      cloud: false,
      standaloneApp: false,
      account: false,
      collaboration: false,
      templateMarketplace: false
    }
  };
}

function renderMetricCards(counts) {
  const metrics = [
    ["decks", "完整 deck", "结构完整的演示起点"],
    ["themes", "主题配色", "可复用的视觉 token"],
    ["layouts", "单页布局", "常见页面骨架"],
    ["animations", "CSS 动画", "进入、强调与节奏"],
    ["fx", "Canvas FX", "关键页面视觉效果"]
  ];
  return metrics.map(([key, label, note]) => `
        <article class="metric">
          <strong>${escapeHtml(counts[key])}</strong>
          <span>${escapeHtml(label)}</span>
          <small>${escapeHtml(note)}</small>
        </article>`).join("");
}

export function renderDeliveryHomeHtml(data, manifest) {
  return `<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>灵感演示工坊客户验收包</title>
  <style>
    :root {
      color-scheme: light;
      --bg: #f7f8fb;
      --ink: #172026;
      --muted: #5f6b76;
      --line: #d8e0e7;
      --panel: #ffffff;
      --panel-soft: #eef4f8;
      --accent: #0f766e;
      --accent-2: #8a4cc2;
      --accent-3: #d97706;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      color: var(--ink);
      background: var(--bg);
      font-family: "Microsoft YaHei", "PingFang SC", "Noto Sans CJK SC", Arial, sans-serif;
      line-height: 1.55;
    }
    header, main { padding: 48px min(6vw, 72px); }
    header {
      min-height: 460px;
      display: grid;
      align-content: end;
      gap: 28px;
      background:
        linear-gradient(118deg, rgba(15, 118, 110, 0.16), transparent 44%),
        linear-gradient(315deg, rgba(138, 76, 194, 0.14), transparent 42%),
        #fff;
      border-bottom: 1px solid var(--line);
    }
    h1 {
      max-width: 960px;
      margin: 0;
      font-size: clamp(36px, 6vw, 72px);
      line-height: 1.04;
      letter-spacing: 0;
    }
    h2 { margin: 0 0 14px; font-size: clamp(26px, 3vw, 36px); letter-spacing: 0; }
    h3 { margin: 0 0 8px; font-size: 19px; letter-spacing: 0; }
    p { max-width: 880px; margin: 0; color: var(--muted); }
    a {
      color: var(--accent);
      font-weight: 700;
      text-decoration-thickness: 2px;
      text-underline-offset: 3px;
    }
    code {
      font-family: Consolas, "Courier New", monospace;
      font-size: 0.95em;
      overflow-wrap: anywhere;
    }
    .metrics, .links, .checks {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
      gap: 14px;
      margin-top: 28px;
    }
    .metric, .link-card, .check-card {
      border: 1px solid var(--line);
      border-radius: 8px;
      background: var(--panel);
      padding: 18px;
      box-shadow: 0 10px 28px rgba(15, 23, 42, 0.06);
    }
    .metric strong { display: block; font-size: 38px; line-height: 1; margin-bottom: 10px; }
    .metric span, .check-card strong { display: block; color: var(--ink); font-weight: 700; }
    .metric small { display: block; margin-top: 5px; color: var(--muted); }
    main { display: grid; gap: 42px; }
    .link-card, .check-card { display: grid; gap: 10px; align-content: start; }
    .check-card strong { color: var(--accent-2); }
    @media (max-width: 680px) {
      header, main { padding: 34px 20px; }
      header { min-height: auto; }
      .metrics, .links, .checks { grid-template-columns: 1fr; }
    }
  </style>
</head>
<body id="delivery-home">
  <header>
    <div>
      <h1>灵感演示工坊客户验收包</h1>
      <p>这个本地静态交付包用于客户验收当前演示资产库。它汇总完整 deck、主题配色、单页布局、CSS 动画和 Canvas FX，并提供可离线打开的资产总览与验收清单。</p>
    </div>
    <div class="metrics">
${renderMetricCards(manifest.counts)}
    </div>
  </header>
  <main>
    <section id="delivery-links">
      <h2>客户验收入口</h2>
      <div class="links">
        <article class="link-card">
          <h3>资产总览</h3>
          <p>查看完整 deck、主题、布局、动画与 FX 的客户可读索引。</p>
          <a href="${escapeHtml(manifest.files.catalog)}">打开 catalog/index.html</a>
        </article>
        <article class="link-card">
          <h3>验收清单</h3>
          <p>按页面、数量、边界和本地静态可读性逐项确认。</p>
          <a href="${escapeHtml(manifest.files.checklist)}">打开 acceptance-checklist.html</a>
        </article>
        <article class="link-card">
          <h3>说明文档</h3>
          <p>查看打开方式、验收重点、范围边界和本地交付说明。</p>
          <a href="${escapeHtml(manifest.files.notes)}">打开 review-notes.zh-CN.md</a>
        </article>
      </div>
    </section>
    <section id="delivery-boundaries">
      <h2>范围边界</h2>
      <div class="checks">
        <article class="check-card">
          <strong>本地静态</strong>
          <p>所有入口都是本地 HTML、JSON 和图片文件，不需要账号、联网或云端服务。</p>
        </article>
        <article class="check-card">
          <strong>不包含 PPTX</strong>
          <p>本包不新增 PPTX 导出能力，也不改变 HTML、PNG、PDF 的当前主线。</p>
        </article>
        <article class="check-card">
          <strong>不包含云端发布</strong>
          <p>不提供上传、在线分享、托管、协作、模板市场或独立伴随应用。</p>
        </article>
      </div>
    </section>
  </main>
</body>
</html>
`;
}

export function renderAcceptanceChecklistHtml(data, manifest) {
  const checks = [
    ["打开验收包首页", "确认 index.html 能直接显示中文标题、客户验收入口和五个资产数量。"],
    ["打开资产总览", "点击 catalog/index.html，确认完整 deck、主题、布局、动画与 FX 区块可读。"],
    ["确认资产数量", `确认数量为 ${manifest.counts.decks} deck、${manifest.counts.themes} theme、${manifest.counts.layouts} layout、${manifest.counts.animations} animation、${manifest.counts.fx} FX。`],
    ["确认图片比例", "确认 16:9 deck、layout、motion 预览不拉伸，social-carousel 保持 4:5。"],
    ["确认大图浏览", "在 catalog 中点击图片，确认可以上一张、下一张浏览。"],
    ["确认范围边界", "确认页面没有承诺 PPTX、云端发布、账号、协作、模板市场或独立伴随应用。"],
    ["确认本地交付", "确认 package 只引用本地文件，不要求启动服务或联网。"]
  ];
  return `<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>灵感演示工坊客户验收清单</title>
  <style>
    :root {
      color-scheme: light;
      --bg: #f7f8fb;
      --ink: #172026;
      --muted: #5f6b76;
      --line: #d8e0e7;
      --panel: #ffffff;
      --accent: #0f766e;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      padding: 42px min(6vw, 72px);
      background: var(--bg);
      color: var(--ink);
      font-family: "Microsoft YaHei", "PingFang SC", "Noto Sans CJK SC", Arial, sans-serif;
      line-height: 1.55;
    }
    h1 { margin: 0 0 10px; font-size: clamp(34px, 5vw, 58px); letter-spacing: 0; }
    p { color: var(--muted); max-width: 860px; }
    ol { display: grid; gap: 12px; padding-left: 24px; margin-top: 30px; }
    li {
      border: 1px solid var(--line);
      border-radius: 8px;
      background: var(--panel);
      padding: 16px 18px;
    }
    strong { display: block; margin-bottom: 4px; }
    a { color: var(--accent); font-weight: 700; }
  </style>
</head>
<body id="acceptance-checklist">
  <h1>灵感演示工坊客户验收清单</h1>
  <p>按以下顺序检查本地静态交付包。每一项都应能在不联网、不登录、不启动服务的情况下完成。</p>
  <p><a href="${escapeHtml(manifest.files.catalog)}">返回资产总览 catalog/index.html</a></p>
  <ol>
${checks.map(([title, body]) => `    <li><strong>${escapeHtml(title)}</strong>${escapeHtml(body)}</li>`).join("\n")}
  </ol>
</body>
</html>
`;
}

export function renderReviewNotesMarkdown(data, manifest) {
  return `# 灵感演示工坊客户验收说明

## 打开方式

从项目根目录打开 \`${manifest.output}/index.html\`。如果浏览器限制本地文件访问，也可以从项目根目录启动一个临时本地静态服务后打开该目录。

## 验收入口

- 首页：\`${manifest.files.home}\`
- 资产总览：\`${manifest.files.catalog}\`
- 验收清单：\`${manifest.files.checklist}\`
- 交付 manifest：\`delivery.manifest.json\`

## 当前资产数量

- 完整 deck：${manifest.counts.decks}
- 主题配色：${manifest.counts.themes}
- 单页布局：${manifest.counts.layouts}
- CSS 动画：${manifest.counts.animations}
- Canvas FX：${manifest.counts.fx}

## 范围边界

- 不包含 PPTX。
- 不包含云端发布。
- 不包含账号。
- 不包含协作。
- 不包含模板市场。
- 不包含独立伴随应用。

## 本地静态说明

\`${manifest.output}\` 是生成的客户验收产物，默认不提交到 git。交付包只包装现有本地静态资产和资产总览，不引入在线服务、账户体系或协作流程。
`;
}

async function copyDirectory(source, target) {
  await fs.rm(target, { recursive: true, force: true });
  await fs.mkdir(target, { recursive: true });
  const entries = await fs.readdir(source, { withFileTypes: true });
  for (const entry of entries) {
    const sourcePath = path.join(source, entry.name);
    const targetPath = path.join(target, entry.name);
    if (entry.isDirectory()) {
      await copyDirectory(sourcePath, targetPath);
    } else if (entry.isFile()) {
      await fs.copyFile(sourcePath, targetPath);
    }
  }
}

async function writeSourceCatalog(data, exportPreviews) {
  const sourceOutDir = resolveCatalogOutDir(defaultCatalogOut);
  const sourceOutput = relativeFromProject(sourceOutDir);
  const catalogManifest = renderCatalogManifest(data.catalog, sourceOutput);
  await fs.mkdir(sourceOutDir, { recursive: true });
  await Promise.all([
    writeJson(path.join(sourceOutDir, "catalog.manifest.json"), catalogManifest),
    writeText(path.join(sourceOutDir, "index.html"), renderCatalogHtml(data.catalog, catalogManifest))
  ]);
  if (exportPreviews) {
    await exportCatalogPreviews(data.catalog, sourceOutDir);
  }
  return sourceOutDir;
}

async function writePackagedCatalogIndex(data, catalogOutDir, catalogOutput) {
  const catalogManifest = renderCatalogManifest(data.catalog, catalogOutput);
  await Promise.all([
    writeJson(path.join(catalogOutDir, "catalog.manifest.json"), catalogManifest),
    writeText(path.join(catalogOutDir, "index.html"), renderCatalogHtml(data.catalog, catalogManifest))
  ]);
}

export async function buildClientDeliveryPackage(options = {}) {
  const outDir = resolveDeliveryOutDir(options.out ?? defaultDeliveryOut);
  const output = relativeFromProject(outDir);
  const data = await buildDeliveryData();
  const manifest = renderDeliveryManifest(data, output);
  const catalogOutDir = path.join(outDir, "catalog");

  await fs.mkdir(outDir, { recursive: true });
  const sourceCatalogDir = await writeSourceCatalog(data, Boolean(options.exportPreviews));
  await copyDirectory(sourceCatalogDir, catalogOutDir);
  await writePackagedCatalogIndex(data, catalogOutDir, manifest.catalogOutput);

  await Promise.all([
    writeJson(path.join(outDir, "delivery.manifest.json"), manifest),
    writeText(path.join(outDir, "index.html"), renderDeliveryHomeHtml(data, manifest)),
    writeText(path.join(outDir, "acceptance-checklist.html"), renderAcceptanceChecklistHtml(data, manifest)),
    writeText(path.join(outDir, "review-notes.zh-CN.md"), renderReviewNotesMarkdown(data, manifest))
  ]);

  return { out: output, counts: manifest.counts };
}

async function main(args = process.argv.slice(2)) {
  const out = readOption(args, "--out", defaultDeliveryOut);
  const exportPreviews = hasFlag(args, "--export-previews");
  const result = await buildClientDeliveryPackage({ out, exportPreviews });
  console.log(JSON.stringify({ ok: true, ...result }, null, 2));
}

if (path.resolve(process.argv[1] || "") === path.resolve(projectRoot, relativeFromProject(deliveryCli))) {
  main().catch((error) => {
    console.error(error.message);
    process.exitCode = 1;
  });
}
