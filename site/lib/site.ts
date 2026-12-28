import site from "@/data/site.json";

export type Group = "lab" | "brain" | "seeded";

export type Structure = (typeof site.structures)[number] & { group: Group };

export const data = site as unknown as {
  anchor: string;
  groups: Record<Group, string>;
  headline: typeof site.headline;
  structures: Structure[];
  similarity: { ids: string[]; pairs: Record<string, { rmsd: number; overlap: number | null; common: number }> };
};

export const structures = data.structures;
export const byId = Object.fromEntries(structures.map((s) => [s.id, s])) as Record<string, Structure>;
export const anchor = byId[data.anchor];

export const GROUP_ORDER: Group[] = ["lab", "brain", "seeded"];
export const GROUP_SHORT: Record<Group, string> = {
  lab: "Lab-grown",
  brain: "Patient brain",
  seeded: "Brain-seeded",
};

export function similarity(a: string, b: string) {
  return data.similarity.pairs[`${a}|${b}`] ?? data.similarity.pairs[`${b}|${a}`];
}

/** Round once, at display time. */
export function fmt(x: number | null | undefined, digits = 2) {
  if (x === null || x === undefined || Number.isNaN(x)) return "–";
  return x.toFixed(digits);
}
export function pct(x: number | null | undefined, digits = 0) {
  if (x === null || x === undefined) return "–";
  return `${(x * 100).toFixed(digits)}%`;
}

export function methodLabel(s: Structure) {
  if (s.method.includes("ELECTRON")) return `cryo-EM, ${fmt(s.resolution, s.resolution && s.resolution % 0.1 ? 2 : 1)} Å`;
  return "NMR";
}

export function cite(s: Structure) {
  const c = s.citation;
  const first = fixName(c.authors[0].split(",")[0]);
  return `${first} et al., ${c.journal}, ${c.year}`;
}

export const REPO = "https://github.com/aaryavvatts-lab/clearplaque";
export const COLAB = "https://colab.research.google.com/github/aaryavvatts-lab/clearplaque/blob/main/projects";

const NAMES: Record<string, string> = { Luhrs: "Lührs", Walti: "Wälti" };
export function fixName(n: string) {
  return NAMES[n] ?? n;
}
