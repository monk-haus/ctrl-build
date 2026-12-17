import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";

const root = join(process.cwd(), "content");

function load(folder: string, name: string) {
  const file = join(root, folder, `${name}.svg`);
  if (!existsSync(file)) return undefined;
  return readFileSync(file, "utf8").replaceAll("<path ", '<path pathLength="1" ');
}

export function drawing(name: string) {
  return load("drawings", name);
}

export function plan(name: string) {
  return load("plans", name);
}

export function section(name: string) {
  return load("sections", name);
}
