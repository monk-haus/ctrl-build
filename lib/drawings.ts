import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { focus } from "@/lib/focus";

const root = join(process.cwd(), "content");

function load(folder: string, name: string) {
  const file = join(root, folder, `${name}.svg`);
  if (!existsSync(file)) return undefined;
  return readFileSync(file, "utf8").replaceAll("<path ", '<path pathLength="1" ');
}

function measure(name: string) {
  const file = join(process.cwd(), "public", "images", "renders", `${name}-large.webp`);
  if (!existsSync(file)) return 16 / 9;
  const data = readFileSync(file);
  const chunk = data.toString("ascii", 12, 16);
  if (chunk === "VP8X") return (data.readUIntLE(24, 3) + 1) / (data.readUIntLE(27, 3) + 1);
  if (chunk === "VP8L") {
    const bits = data.readUInt32LE(21);
    return ((bits & 0x3fff) + 1) / (((bits >> 14) & 0x3fff) + 1);
  }
  return (data.readUInt16LE(26) & 0x3fff) / (data.readUInt16LE(28) & 0x3fff);
}

export function drawing(name: string) {
  const svg = load("drawings", name);
  if (!svg) return undefined;
  const [across, down] = focus(name);
  const frame = `preserveAspectRatio="none" style="--ratio:${measure(name).toFixed(4)};--across:${across};--down:${down}"`;
  return svg.replace(/preserveAspectRatio="[^"]*"/, frame);
}

export function plan(name: string) {
  return load("plans", name);
}

export function section(name: string) {
  return load("sections", name);
}
