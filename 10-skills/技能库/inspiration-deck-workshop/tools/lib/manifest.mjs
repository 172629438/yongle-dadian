import fs from "node:fs/promises";
import path from "node:path";
import { relativeFromProject } from "./paths.mjs";

export async function writeManifest(deckDir, validation) {
  const manifest = {
    deckPath: relativeFromProject(deckDir),
    slideCount: validation.slideCount,
    hasRuntime: validation.hasRuntime,
    notesCount: validation.notesCount,
    status: validation.ok ? "valid" : "invalid",
    issues: validation.issues
  };
  const out = path.join(deckDir, "manifest.json");
  await fs.writeFile(out, JSON.stringify(manifest, null, 2), "utf8");
  return out;
}
