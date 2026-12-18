const points: Record<string, [number, number]> = {
  "alba-hero": [0.9, 0.5],
  "vavin-wide": [0.45, 0.5],
  "marren-hero": [0.5, 0.5],
  "sennhof-hero": [0.62, 0.5],
  "atelier-wide": [0.35, 0.5],
};

export function focus(name: string): [number, number] {
  return points[name] ?? [0.5, 0.5];
}

export function position(name: string) {
  const [across, down] = focus(name);
  return `${across * 100}% ${down * 100}%`;
}
