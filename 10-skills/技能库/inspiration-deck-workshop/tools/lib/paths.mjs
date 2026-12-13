import path from "node:path";
import { fileURLToPath } from "node:url";

export const projectRoot = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..", "..");
export const templatesDir = path.join(projectRoot, "templates");
export const examplesDir = path.join(projectRoot, "examples");

export function resolveDeckPath(input) {
  return path.resolve(projectRoot, input || ".");
}

export function resolveProjectPath(input, label = "path") {
  if (!input) throw new Error(`Missing ${label}`);
  const resolved = path.resolve(projectRoot, input);
  const relative = path.relative(projectRoot, resolved);
  if (relative && (relative.startsWith("..") || path.isAbsolute(relative))) {
    throw new Error(`${label} resolves outside project root: ${input}`);
  }
  return resolved;
}

export function relativeFromProject(input) {
  return path.relative(projectRoot, input).split(path.sep).join("/");
}

export function resolveInside(root, input, label = "path") {
  if (!input) throw new Error(`Missing ${label}`);
  const parts = input.split(/[\\/]+/);
  if (parts.includes("..")) throw new Error(`${label} must not contain path traversal: ${input}`);
  const resolved = path.resolve(root, input);
  const relative = path.relative(root, resolved);
  if (relative && (relative.startsWith("..") || path.isAbsolute(relative))) {
    throw new Error(`${label} resolves outside allowed directory: ${input}`);
  }
  return resolved;
}
