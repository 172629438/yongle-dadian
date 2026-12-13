import fs from "node:fs/promises";
import path from "node:path";
import { projectRoot } from "./paths.mjs";

export const decksDir = path.join(projectRoot, "templates", "decks");
export const decksMetaPath = path.join(decksDir, "decks.json");

export async function readDeckTemplates() {
  const raw = await fs.readFile(decksMetaPath, "utf8");
  const decks = JSON.parse(raw);
  if (!Array.isArray(decks)) throw new Error("decks.json must be an array");
  return decks;
}

export async function listDeckTemplateIds() {
  const decks = await readDeckTemplates();
  return decks.map((deck) => deck.id);
}

export async function assertDeckTemplateFilesExist() {
  const decks = await readDeckTemplates();
  const missing = [];
  for (const deck of decks) {
    try {
      await fs.access(path.join(decksDir, deck.id, "index.html"));
      await fs.access(path.join(decksDir, deck.id, "deck.meta.json"));
      await fs.access(path.join(decksDir, deck.id, "README.md"));
    } catch {
      missing.push(deck.id);
    }
  }
  return missing;
}
