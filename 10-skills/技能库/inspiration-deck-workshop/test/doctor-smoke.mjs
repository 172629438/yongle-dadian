import assert from "node:assert/strict";
import { execFile } from "node:child_process";
import { promisify } from "node:util";
import { chromeCandidates } from "../tools/lib/browser.mjs";

const execFileAsync = promisify(execFile);

const { stdout } = await execFileAsync("node", ["tools/cli.mjs", "doctor"]);
assert.match(stdout, /Inspiration Deck Workshop doctor/);
assert.match(stdout, /projectRoot=/);
assert.match(stdout, /node=/);
assert.match(stdout, /platform=/);
assert.match(stdout, /playwright=(available|missing)/);
assert.match(stdout, /chrome=/);
assert.match(stdout, /pathHasSpaces=(true|false)/);
assert.match(stdout, /pathHasNonAscii=(true|false)/);

assert.ok(chromeCandidates("win32", {
  LOCALAPPDATA: "C:\\Users\\demo\\AppData\\Local",
  PROGRAMFILES: "C:\\Program Files",
  "PROGRAMFILES(X86)": "C:\\Program Files (x86)"
}).some((entry) => entry.endsWith("chrome.exe")));

assert.ok(chromeCandidates("darwin", {}).some((entry) => entry.includes("Google Chrome.app")));
assert.ok(chromeCandidates("linux", {}).some((entry) => entry.includes("chromium")));

console.log("doctor-smoke passed");
