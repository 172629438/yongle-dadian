import fs from "node:fs/promises";
import path from "node:path";
import { projectRoot } from "./paths.mjs";

export const layoutsDir = path.join(projectRoot, "templates", "layouts");
export const layoutsMetaPath = path.join(layoutsDir, "layouts.json");

export async function readLayouts() {
  const raw = await fs.readFile(layoutsMetaPath, "utf8");
  const layouts = JSON.parse(raw);
  if (!Array.isArray(layouts)) throw new Error("layouts.json must be an array");
  return layouts;
}

export async function listLayoutIds() {
  const layouts = await readLayouts();
  return layouts.map((layout) => layout.id);
}

export async function assertLayoutFilesExist() {
  const layouts = await readLayouts();
  const missing = [];
  for (const layout of layouts) {
    try {
      await fs.access(path.join(layoutsDir, layout.id, "index.html"));
      await fs.access(path.join(layoutsDir, layout.id, "deck.meta.json"));
    } catch {
      missing.push(layout.id);
    }
  }
  return missing;
}
