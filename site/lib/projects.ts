import { anchor, data, fmt, structures } from "@/lib/site";

export type Project = {
  slug: string;
  n: number;
  title: string;
  question: string;
  answer: string;
  stat: string;
  statLabel: string;
  folder: string;
};

const h = data.headline;
const [lo, hi] = h.spacing_median_range;

export const projects: Project[] = [
  {
    slug: "meet-the-fibril",
    n: 1,
    title: "Meet the fibril",
    question: "What is actually inside a fibril structure file?",
    answer: `Between 5 and 18 stacked molecules per structure. The 2005 model holds ${anchor.meet.molecules} molecules, each ${anchor.meet.residues} residues long.`,
    stat: `${Math.min(...structures.map((s) => s.meet.molecules))}–${Math.max(...structures.map((s) => s.meet.molecules))}`,
    statLabel: "molecules per fibril",
    folder: "01-meet-the-fibril",
  },
  {
    slug: "measure-the-ladder",
    n: 2,
    title: "Measure the ladder",
    question: "How far apart are the layers of a fibril?",
    answer: `${fmt(lo)} to ${fmt(hi)} Å in every fibril, lab or brain. The 2005 model measures ${fmt(anchor.ladder.m1Mean)} ± ${fmt(anchor.ladder.m1Sd)} Å.`,
    stat: `${fmt(anchor.ladder.m1Mean)} Å`,
    statLabel: "between layers in 2BEG",
    folder: "02-measure-the-ladder",
  },
  {
    slug: "find-the-clasp",
    n: 3,
    title: "Find the clasp",
    question: "What locks each fibril together?",
    answer: "In the 2005 model, D23 on one layer grips K28 on the next. None of the fibrils taken from patients' brains use that clasp between layers.",
    stat: `${fmt(anchor.clasp.d23k28!.model_1.d23_below_k28_above[0], 1)} Å`,
    statLabel: "D23 to K28, next layer",
    folder: "03-find-the-clasp",
  },
  {
    slug: "check-the-shape",
    n: 4,
    title: "Check the shape",
    question: "How does each layer fold, and do the folds match?",
    answer: "The 2005 model folds into a U. The Aβ42 fibrils from patients' brains are S-shaped, and their closest matches are newer lab fibrils.",
    stat: `${anchor.shape.middleBeta} of ${anchor.shape.middleAngles}`,
    statLabel: "residues in β-strand shape",
    folder: "04-check-the-shape",
  },
  {
    slug: "run-the-control",
    n: 5,
    title: "Run the control",
    question: "Is the stacking real, or would any two residues sit that close?",
    answer: `All 11 fibrils stack in register: each molecule sits right on its twin. Mismatched pairs in 2BEG sit ${fmt(anchor.control.mismatched, 1)} Å apart.`,
    stat: "11 of 11",
    statLabel: "stack in register",
    folder: "05-run-the-control",
  },
];

export const bySlug = Object.fromEntries(projects.map((p) => [p.slug, p]));
