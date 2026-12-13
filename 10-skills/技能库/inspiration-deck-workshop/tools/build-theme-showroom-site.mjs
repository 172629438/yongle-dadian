import { mkdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const dist = path.join(root, "dist");
const serverDir = path.join(dist, "server");

const contentTypes = new Map([
  [".html", "text/html; charset=utf-8"],
  [".css", "text/css; charset=utf-8"],
  [".js", "application/javascript; charset=utf-8"],
  [".json", "application/json; charset=utf-8"],
  [".svg", "image/svg+xml"],
  [".png", "image/png"],
  [".jpg", "image/jpeg"],
  [".jpeg", "image/jpeg"],
  [".webp", "image/webp"]
]);

const files = [
  ["index.html", path.join(root, "templates", "theme-animation-gallery", "index.html")],
  ["assets/base.css", path.join(root, "assets", "base.css")],
  ["assets/fonts.css", path.join(root, "assets", "fonts.css")],
  ["assets/animations/animations.css", path.join(root, "assets", "animations", "animations.css")]
];

const themeDir = path.join(root, "assets", "themes");
for (const theme of [
  "clear-board",
  "mist-blue",
  "data-brief",
  "deep-code",
  "terminal-signal",
  "blueprint-grid",
  "soft-card",
  "editorial-space",
  "journal-spark",
  "future-gradient",
  "glass-light",
  "brand-pop",
  "paper-research",
  "consulting-pro",
  "minimal-stage",
  "neon-orbit",
  "quantum-grid",
  "black-gold-stage",
  "platinum-launch",
  "executive-ink",
  "signal-dashboard",
  "editorial-luxe",
  "vivid-pop"
]) {
  files.push([`assets/themes/${theme}.css`, path.join(themeDir, `${theme}.css`)]);
}

const entries = Object.fromEntries(files.map(([route, filePath]) => {
  const ext = path.extname(filePath);
  return [`/${route}`, {
    contentType: contentTypes.get(ext) || "application/octet-stream",
    body: readFileSync(filePath, "utf8")
  }];
}));

rmSync(dist, { recursive: true, force: true });
mkdirSync(serverDir, { recursive: true });

const worker = `const files = ${JSON.stringify(entries)};\n\nfunction responseFor(pathname) {\n  const key = pathname === "/" ? "/index.html" : pathname;\n  const file = files[key];\n  if (!file) return null;\n  return new Response(file.body, {\n    headers: {\n      "content-type": file.contentType,\n      "cache-control": key === "/index.html" ? "no-cache" : "public, max-age=31536000, immutable"\n    }\n  });\n}\n\nexport default {\n  async fetch(request) {\n    const url = new URL(request.url);\n    return responseFor(url.pathname) || responseFor("/index.html");\n  }\n};\n`;

writeFileSync(path.join(serverDir, "index.js"), worker);
