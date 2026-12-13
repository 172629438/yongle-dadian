import fs from "node:fs/promises";
import path from "node:path";
import { spawn } from "node:child_process";

export async function pathExists(filePath) {
  try {
    await fs.access(filePath);
    return true;
  } catch {
    return false;
  }
}

export function chromeCandidates(platform = process.platform, env = process.env) {
  const candidates = [];
  if (env.CHROME_PATH) candidates.push(env.CHROME_PATH);
  if (env.PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH) candidates.push(env.PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH);
  if (platform === "win32") {
    const roots = [env.LOCALAPPDATA, env.PROGRAMFILES, env["PROGRAMFILES(X86)"]].filter(Boolean);
    for (const root of roots) {
      candidates.push(path.join(root, "Google", "Chrome", "Application", "chrome.exe"));
      candidates.push(path.join(root, "Microsoft", "Edge", "Application", "msedge.exe"));
    }
  } else if (platform === "darwin") {
    candidates.push("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome");
    candidates.push("/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge");
  } else {
    candidates.push("/usr/bin/google-chrome");
    candidates.push("/usr/bin/chromium");
    candidates.push("/usr/bin/chromium-browser");
    candidates.push("/usr/bin/microsoft-edge");
  }
  return [...new Set(candidates)];
}

export async function findChromeExecutable() {
  for (const candidate of chromeCandidates()) {
    if (await pathExists(candidate)) return candidate;
  }
  return null;
}

export async function hasPlaywright() {
  try {
    await import("playwright");
    return true;
  } catch {
    return false;
  }
}

export async function browserStatus() {
  return {
    playwright: await hasPlaywright(),
    chromePath: await findChromeExecutable()
  };
}

export function runProcess(command, args, options = {}) {
  return new Promise((resolve, reject) => {
    const child = spawn(command, args, { stdio: "pipe", ...options });
    let stdout = "";
    let stderr = "";
    child.stdout?.on("data", (chunk) => { stdout += chunk; });
    child.stderr?.on("data", (chunk) => { stderr += chunk; });
    child.on("error", reject);
    child.on("close", (code) => {
      if (code === 0) resolve({ stdout, stderr });
      else reject(new Error(`${command} exited ${code}: ${stderr || stdout}`));
    });
  });
}
