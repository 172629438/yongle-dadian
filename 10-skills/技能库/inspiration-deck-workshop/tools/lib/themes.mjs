import fs from "node:fs/promises";
import path from "node:path";
import { projectRoot } from "./paths.mjs";

export const themesDir = path.join(projectRoot, "assets", "themes");
export const themesMetaPath = path.join(themesDir, "themes.json");

export async function readThemes() {
  const raw = await fs.readFile(themesMetaPath, "utf8");
  const themes = JSON.parse(raw);
  if (!Array.isArray(themes)) throw new Error("Theme metadata must be an array");
  return themes;
}

export async function listThemeIds() {
  const themes = await readThemes();
  return themes.map((theme) => theme.id);
}

export async function assertThemeFilesExist() {
  const themes = await readThemes();
  const missing = [];
  for (const theme of themes) {
    try {
      await fs.access(path.join(themesDir, `${theme.id}.css`));
    } catch {
      missing.push(theme.id);
    }
  }
  return missing;
}
