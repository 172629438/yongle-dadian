import assert from "node:assert/strict";
import { execFile } from "node:child_process";
import fs from "node:fs/promises";
import path from "node:path";
import { promisify } from "node:util";
import { projectRoot } from "../tools/lib/paths.mjs";

const execFileAsync = promisify(execFile);
const scriptDir = path.join(projectRoot, "scripts");

async function findPowerShell() {
  const candidates = process.platform === "win32" ? ["powershell", "pwsh"] : ["pwsh", "powershell"];
  for (const candidate of candidates) {
    try {
      await execFileAsync(candidate, ["-NoProfile", "-Command", "$PSVersionTable.PSVersion.ToString()"]);
      return candidate;
    } catch (error) {
      if (error.code !== "ENOENT") return candidate;
    }
  }
  return null;
}

const files = {
  exportPs: "export.ps1",
  exportSh: "export.sh",
  validatePs: "validate.ps1",
  validateSh: "validate.sh",
  newDeckPs: "new-deck.ps1",
  newDeckSh: "new-deck.sh"
};

const entries = Object.fromEntries(
  await Promise.all(
    Object.entries(files).map(async ([key, file]) => [
      key,
      await fs.readFile(path.join(scriptDir, file), "utf8")
    ])
  )
);

for (const [key, text] of Object.entries(entries)) {
  assert.match(text, /tools[\\/]+cli\.mjs/, `${key} should reference tools/cli.mjs`);
}

for (const [key, text] of Object.entries({
  exportPs: entries.exportPs,
  validatePs: entries.validatePs,
  newDeckPs: entries.newDeckPs
})) {
  assert.match(text, /\$LASTEXITCODE/, `${key} should preserve the node exit code`);
}

for (const [key, text] of Object.entries({
  exportSh: entries.exportSh,
  validateSh: entries.validateSh,
  newDeckSh: entries.newDeckSh
})) {
  assert.match(text, /set -euo pipefail/, `${key} should enable strict bash mode`);
}

assert.match(entries.exportPs, /ValidateSet\("png",\s*"pdf"\)/, "export.ps1 should allow png and pdf");
assert.match(entries.exportPs, /node \$Cli export \$DeckPath --format \$Format/, "export.ps1 should call cli export");
assert.match(entries.exportSh, /node "\$ROOT\/tools\/cli\.mjs" export "\$@"/, "export.sh should pass through to cli export");

assert.doesNotMatch(entries.validatePs, /--write-manifest/, "validate.ps1 should not write manifests by default");
assert.doesNotMatch(entries.validateSh, /--write-manifest/, "validate.sh should not write manifests by default");
assert.match(entries.validatePs, /node \$Cli validate \$DeckPath/, "validate.ps1 should call cli validate");
assert.match(entries.validateSh, /node "\$ROOT\/tools\/cli\.mjs" validate "\$@"/, "validate.sh should pass through to cli validate");

assert.match(entries.newDeckPs, /node \$Cli new \$Name/, "new-deck.ps1 should call cli new");
assert.match(entries.newDeckPs, /--template \$Template --theme \$Theme/, "new-deck.ps1 should translate PowerShell options to CLI flags");
assert.match(entries.newDeckSh, /node "\$ROOT\/tools\/cli\.mjs" new "\$@"/, "new-deck.sh should pass through to cli new");

const missingTemplate = "__missing_template__";
const probeDeckName = "__script_smoke_missing_template_probe__";
const probeDeckPath = path.join(projectRoot, "examples", probeDeckName);
await fs.rm(probeDeckPath, { recursive: true, force: true });

const powerShell = await findPowerShell();
if (powerShell) {
  const executionPolicyArgs = process.platform === "win32" ? ["-ExecutionPolicy", "Bypass"] : [];
  let probeFailed = false;
  let probeOutput = "";
  try {
    await execFileAsync(powerShell, [
      "-NoProfile",
      ...executionPolicyArgs,
      "-File",
      path.join(scriptDir, "new-deck.ps1"),
      probeDeckName,
      "-Template",
      missingTemplate,
      "-Theme",
      "clear-board"
    ]);
  } catch (error) {
    probeFailed = true;
    probeOutput = `${error.stdout ?? ""}${error.stderr ?? ""}`;
  }

  try {
    assert.equal(probeFailed, true, "new-deck.ps1 should fail when the requested template is missing");
    assert.match(
      probeOutput,
      new RegExp(`Unknown template: ${missingTemplate}`),
      "new-deck.ps1 should forward -Template to the CLI as --template"
    );

    await assert.rejects(
      fs.access(probeDeckPath),
      "new-deck.ps1 missing-template probe should not create output"
    );
  } finally {
    await fs.rm(probeDeckPath, { recursive: true, force: true });
  }
} else {
  console.log("script-smoke skipped PowerShell execution probe: no powershell or pwsh executable found");
}

const themedDeckName = "__script_smoke_theme_probe__";
const themedDeckPath = path.join(projectRoot, "examples", themedDeckName);
await fs.rm(themedDeckPath, { recursive: true, force: true });
try {
  await execFileAsync("node", [
    path.join(projectRoot, "tools", "cli.mjs"),
    "new",
    themedDeckName,
    "--template",
    "starter",
    "--theme",
    "mist-blue"
  ]);

  const themedIndex = await fs.readFile(path.join(themedDeckPath, "index.html"), "utf8");
  assert.match(
    themedIndex,
    /<link[^>]+id="theme-link"[^>]+href="\.\.\/\.\.\/assets\/themes\/mist-blue\.css"/,
    "cli new --theme should update the copied deck theme-link"
  );

  const themedMeta = JSON.parse(await fs.readFile(path.join(themedDeckPath, "deck.meta.json"), "utf8"));
  assert.equal(themedMeta.theme, "mist-blue", "cli new --theme should update copied deck metadata");
} finally {
  await fs.rm(themedDeckPath, { recursive: true, force: true });
}

const missingTheme = "__missing_theme__";
const missingThemeDeckName = "__script_smoke_missing_theme_probe__";
const missingThemeDeckPath = path.join(projectRoot, "examples", missingThemeDeckName);
await fs.rm(missingThemeDeckPath, { recursive: true, force: true });
let missingThemeFailed = false;
let missingThemeOutput = "";
try {
  await execFileAsync("node", [
    path.join(projectRoot, "tools", "cli.mjs"),
    "new",
    missingThemeDeckName,
    "--template",
    "starter",
    "--theme",
    missingTheme
  ]);
} catch (error) {
  missingThemeFailed = true;
  missingThemeOutput = `${error.stdout ?? ""}${error.stderr ?? ""}`;
}

try {
  assert.equal(missingThemeFailed, true, "cli new should fail when the requested theme is missing");
  assert.match(
    missingThemeOutput,
    new RegExp(`Unknown theme: ${missingTheme}`),
    "cli new should report the missing theme id"
  );
  await assert.rejects(
    fs.access(missingThemeDeckPath),
    "cli new missing-theme probe should not create output"
  );
} finally {
  await fs.rm(missingThemeDeckPath, { recursive: true, force: true });
}

console.log("script-smoke passed");
