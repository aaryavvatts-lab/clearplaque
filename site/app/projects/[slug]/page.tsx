import type { Metadata } from "next";
import { notFound } from "next/navigation";
import type { ReactNode } from "react";

import { CrossSection } from "@/components/CrossSection";
import { ProjectFrame } from "@/components/ProjectFrame";
import { ViewerCard } from "@/components/ViewerCard";
import {
  BetaChart,
  BetweenLayersChart,
  ClaspMatrix,
  CoreChart,
  FoldHeatmap,
  MatchedChart,
  OffsetChart,
  Ramachandran,
  ResidueSpacingChart,
  SequenceStrip,
  SpacingChart,
} from "@/components/charts/ProjectCharts";
import { type ViewMode } from "@/components/MoleculeViewer";
import { bySlug, projects } from "@/lib/projects";
import { type Structure, anchor, byId, data, fmt, pct, structures } from "@/lib/site";

export const dynamicParams = false;

export function generateStaticParams() {
  return projects.map((p) => ({ slug: p.slug }));
}

export async function generateMetadata({ params }: { params: Promise<{ slug: string }> }): Promise<Metadata> {
  const { slug } = await params;
  const p = bySlug[slug];
  if (!p) return {};
  return { title: p.title, description: `${p.question} ${p.answer}` };
}

type Content = {
  stats: { value: string; label: string }[];
  viewer: { mode: ViewMode; initial: string; pickable: boolean; captions: Record<string, string> };
  steps: ReactNode[];
  results: ReactNode;
  meaning: ReactNode;
};

const h = data.headline;
const [lo, hi] = h.spacing_median_range;
const captionsFor = (f: (s: Structure) => string) => Object.fromEntries(structures.map((s) => [s.id, f(s)]));
const brain42 = ["7Q4B", "7Q4M"].map((id) => byId[id]);
const plural = (n: number, word: string) => `${n} ${word}${n === 1 ? "" : "s"}`;

function Panel({ title, children, note }: { title: string; children: ReactNode; note?: ReactNode }) {
  return (
    <figure className="rounded-[22px] border border-rule bg-surface p-5 sm:p-7">
      <h3 className="heading text-lg sm:text-xl">{title}</h3>
      <div className="mt-5">{children}</div>
      {note && <figcaption className="mt-4 max-w-2xl text-sm text-ink-2">{note}</figcaption>}
    </figure>
  );
}

function CrossSectionGrid() {
  const reach = Math.max(...structures.flatMap((s) => s.shape.crossSection.flatMap((l) => l.xy.flat().map(Math.abs)))) + 3;
  return (
    <Panel
      title="Every fibril, seen straight down its long axis"
      note="One layer of each fibril, drawn from the real Cα positions at the same scale. The dot marks the first residue. Each drawing is viewed from the end that best matches its closest relative, so similar folds face the same way."
    >
      <ul className="grid grid-cols-2 gap-x-4 gap-y-6 sm:grid-cols-3 lg:grid-cols-4">
        {structures.map((s) => (
          <li key={s.id}>
            <CrossSection s={s} scale={reach} title={`Cross-section of ${s.id}, ${s.nickname}`} />
            <p className="mt-2 text-sm">
              <span className="font-mono font-medium">{s.id}</span> <span className="text-ink-3">{s.nickname}</span>
            </p>
          </li>
        ))}
      </ul>
    </Panel>
  );
}

function content(slug: string): Content | null {
  const a = anchor;
  switch (slug) {
    case "meet-the-fibril":
      return {
        stats: [
          { value: String(a.meet.molecules), label: "molecules in the 2005 model" },
          { value: `${a.meet.first}–${a.meet.last}`, label: `residues it covers, of ${a.meet.length}` },
          { value: `${a.meet.hydrophobic} of ${a.meet.residues}`, label: "of those are oily, or hydrophobic" },
        ],
        viewer: {
          mode: "layers",
          initial: a.id,
          pickable: true,
          captions: captionsFor(
            (s) =>
              `${s.meet.molecules} molecules in ${plural(s.meet.protofilaments, "stack")}, residues ${s.meet.first}–${s.meet.last}. Darker layers sit higher up the stack.`,
          ),
        },
        steps: [
          <>Read the structure file and keep the protein&apos;s heavy atoms. Water, hydrogens and duplicate positions are dropped.</>,
          <>
            <strong>Find the stacks.</strong> Two molecules are neighbours in a stack when the backbone of one touches the
            other: a nitrogen within 3.5 Å of an oxygen. Real neighbours share 12 to 41 of these contacts. Any other pair
            shares 3 at most, so there is no doubt about which molecule sits on which.
          </>,
          <>
            <strong>Read the basics.</strong> Which residues are built into the model, whether every chain matches the human
            amyloid-beta sequence, and how many residues are oily.
          </>,
          <>
            <strong>Check what the data pins down.</strong> NMR files hold several models. A residue that sits in the same
            place, within 2 Å, in every model is well defined. One that wanders from model to model is not.
          </>,
        ],
        results: (
          <>
            <CoreChart rows={structures} />
            <Panel
              title={`The ${a.meet.residues} residues of the 2005 model`}
              note={`${a.meet.hydrophobic} of the ${a.meet.residues} are oily. They pack into the middle of the fibril, away from water, which helps hold the stack together.`}
            >
              <SequenceStrip s={a} />
            </Panel>
          </>
        ),
        meaning: (
          <>
            <p>
              The 2005 model is small: {a.meet.molecules} molecules, and only the back {a.meet.residues} residues of each. The
              first {a.meet.first - 1} were left out of the model.
            </p>
            <p>
              The newer structures are bigger and more complete, with up to {Math.max(...structures.map((s) => s.meet.molecules))}{" "}
              molecules and two or three stacks side by side. Some include the whole peptide. In the NMR models the front end is
              the loosest part: 2NAO puts residues 1 to 13 in a different place in each model, while everything from residue 14
              on agrees.
            </p>
            <p>Every chain in every file matches human amyloid-beta, so the next four projects compare like with like.</p>
          </>
        ),
      };

    case "measure-the-ladder":
      return {
        stats: [
          { value: `${fmt(a.ladder.m1Mean)} ± ${fmt(a.ladder.m1Sd)} Å`, label: "between layers in 2BEG, model 1" },
          { value: `${fmt(lo)}–${fmt(hi)} Å`, label: "median spacing across all 11 fibrils" },
          { value: `${fmt(a.ladder.hbondMedian)} Å`, label: "hydrogen bond length in 2BEG" },
        ],
        viewer: {
          mode: "ladder",
          initial: a.id,
          pickable: true,
          captions: captionsFor(
            (s) => `The dashed line joins residue 30 in each layer to residue 30 in the next. Median spacing ${fmt(s.ladder.pooledMedian)} Å.`,
          ),
        },
        steps: [
          <>
            <strong>Measure the rungs.</strong> For every residue, take the distance from its Cα atom to the Cα of the same
            residue one layer up.
          </>,
          <>
            <strong>Use every model.</strong> NMR files hold several models, and 2BEG has ten. Each one is measured, and the
            spread between them is kept.
          </>,
          <>
            <strong>Check the bonds.</strong> The layers are held by hydrogen bonds from a backbone nitrogen to an oxygen on
            the next layer. Real ones are 2.8 to 3.7 Å long, so their length shows the layers are bonded, not just close.
          </>,
          <>
            <strong>Find the climb.</strong> The fibril twists slowly, so part of each step goes sideways. The climb along the
            fibril&apos;s long axis is reported too, and it is always a little shorter than the step.
          </>,
        ],
        results: (
          <>
            <SpacingChart rows={structures} />
            <ResidueSpacingChart s={a} />
          </>
        ),
        meaning: (
          <>
            <p>
              X-ray patterns of amyloid have shown a 4.7 to 4.8 Å repeat since the 1960s. Measured straight from the atoms, the
              2005 model gives {fmt(a.ladder.m1Mean)} Å, and its ten models range from {fmt(a.ladder.minModelMean)} to{" "}
              {fmt(a.ladder.maxModelMean)} Å.
            </p>
            <p>
              Every other fibril lands in the same narrow band, {fmt(lo)} to {fmt(hi)} Å, whether it was grown in a lab or taken
              from a brain. Whatever differs between lab and brain fibrils, it is not the spacing of the ladder.
            </p>
          </>
        ),
      };

    case "find-the-clasp": {
      const dk = a.clasp.d23k28!;
      const brain = structures.filter((s) => s.group === "brain");
      const where: Record<string, string> = {
        within: "inside one molecule",
        next: "between neighbouring layers",
        far: "between layers further apart",
        across: "across the two stacks",
      };
      return {
        stats: [
          { value: `${fmt(dk.model_1.d23_below_k28_above[0], 1)} Å`, label: "D23 to K28 on the next layer, 2BEG" },
          { value: pct(a.d23k28Between), label: "of 2BEG's layer pairs hold the clasp" },
          { value: `0 of ${brain.length}`, label: "brain fibrils use it between layers" },
        ],
        viewer: {
          mode: "clasp",
          initial: a.id,
          pickable: true,
          captions: captionsFor((s) => {
            const top = s.clasp.types[0];
            return top
              ? `Orange: aspartate 23. Blue: lysine 28. Dashes join pairs under 4 Å. Its most common salt bridge is ${top.kind}, ${where[top.relation]}.`
              : "Orange: aspartate 23. Blue: lysine 28. This fibril has no salt bridge under 4 Å.";
          }),
        },
        steps: [
          <>
            <strong>Find every salt bridge.</strong> A negative side chain, aspartate or glutamate, within 4 Å of a
            positive one, lysine or arginine. The two ends of the peptide carry a charge too, and count when the real end is
            in the file.
          </>,
          <>
            <strong>Say where it reaches:</strong> inside one molecule, to the next layer, to a layer further away, or across
            to the other stack.
          </>,
          <>
            <strong>Zoom in on D23–K28.</strong> Measure it inside each molecule and between layers one, two and three steps
            apart, in every model.
          </>,
        ],
        results: (
          <>
            <BetweenLayersChart rows={structures} />
            <ClaspMatrix rows={structures} />
          </>
        ),
        meaning: (
          <>
            <p>
              In the 2005 model, aspartate 23 on one molecule grips lysine 28 on the molecule above it, at{" "}
              {fmt(dk.model_1.d23_below_k28_above[0], 1)} Å. It does this in every layer pair of all ten models. This clasp is
              one of the best-known details of the textbook fibril.
            </p>
            <p>
              The lab-grown Aβ40 fibril 2LMN uses it too, reaching two layers up. But none of the fibrils taken from
              patients&apos; brains use it between layers. Type II (7Q4M) is held by the end of the chain bonding to K28 across
              the two stacks. The brain Aβ40 fibril (6SHS) pairs E11 with K16 inside each molecule. Type I (7Q4B) has no salt
              bridge under 4 Å at all.
            </p>
            <p>So the brain locks its fibrils in other ways, which matters for anything designed to grip that surface.</p>
          </>
        ),
      };
    }

    case "check-the-shape": {
      const rms = brain42.map((s) => s.rmsdToAnchor ?? 0);
      return {
        stats: [
          { value: `${a.shape.middleBeta} of ${a.shape.middleAngles}`, label: "2BEG residues in β-strand shape" },
          { value: pct(a.shape.betaBox), label: "across all ten 2BEG models" },
          { value: `${fmt(Math.min(...rms), 1)}–${fmt(Math.max(...rms), 1)} Å`, label: "from 2BEG to the brain Aβ42 folds" },
        ],
        viewer: {
          mode: "layers",
          initial: "7Q4B",
          pickable: true,
          captions: captionsFor((s) =>
            s.nearestFold
              ? `Closest fold: ${s.nearestFold}, ${fmt(s.nearestFoldRmsd, 1)} Å away. ${pct(s.shape.betaBox)} of residues in β-strand shape.`
              : "",
          ),
        },
        steps: [
          <>
            <strong>Check the backbone.</strong> Every residue has two backbone angles, φ and ψ. In a β-strand they fall in one
            region of the Ramachandran plot.
          </>,
          <>
            <strong>Get a second opinion.</strong> DSSP, the standard tool for this, judges the same residues from their
            hydrogen-bond pattern instead.
          </>,
          <>
            <strong>Look down the fibril.</strong> Draw one layer of each fibril as seen from the end, to show its fold.
          </>,
          <>
            <strong>Compare the folds.</strong> Lay two stacked layers of each pair of fibrils on top of each other as closely
            as they go, and measure how far apart the atoms still sit. This distance is called the RMSD. Using two layers keeps a fold from matching its
            own mirror image.
          </>,
        ],
        results: (
          <>
            <CrossSectionGrid />
            <FoldHeatmap rows={structures} />
            <div className="grid gap-8 lg:grid-cols-2">
              <BetaChart rows={structures} />
              <Ramachandran s={a} />
            </div>
          </>
        ),
        meaning: (
          <>
            <p>
              Every fibril here is built from β-strands. The difference is how each strand folds. The 2005 model is a U: two
              strands joined by a turn.
            </p>
            <p>
              The Aβ42 fibrils from patients&apos; brains are S-shaped, and once laid over 2BEG they still sit{" "}
              {fmt(Math.min(...rms), 1)} to {fmt(Math.max(...rms), 1)} Å away. Their closest matches are the newer S-shaped lab
              fibrils: type II sits {fmt(byId["7Q4M"].nearestFoldRmsd, 1)} Å from {byId["7Q4M"].nearestFold}, and type I sits{" "}
              {fmt(byId["7Q4B"].nearestFoldRmsd, 1)} Å from {byId["7Q4B"].nearestFold}.
            </p>
            <p>
              The brain Aβ40 fibril (6SHS) has a fold of its own, unlike any lab fibril here. So the picture in the textbook is a
              real fibril, but not the shape found in the brain.
            </p>
          </>
        ),
      };
    }

    case "run-the-control":
      return {
        stats: [
          { value: `${fmt(a.control.mismatched, 1)} Å`, label: `mismatched pairs in 2BEG, against ${fmt(a.control.matched)} Å matched` },
          {
            value: `${structures.filter((s) => s.control.verdict === "in register").length} of ${structures.length}`,
            label: "fibrils stacked in register",
          },
          { value: pct(a.control.hbondShareM1), label: "of 2BEG's hydrogen bonds line up exactly" },
        ],
        viewer: {
          mode: "ladder",
          initial: a.id,
          pickable: true,
          captions: captionsFor(
            (s) =>
              `Residue 30 sits over residue 30. Matched pairs ${fmt(s.control.matched)} Å apart, mismatched pairs ${fmt(s.control.mismatched, 1)} Å.`,
          ),
        },
        steps: [
          <>
            <strong>Slide the layers.</strong> Pair each residue with the residue 0, 1, 2 or more steps along in the next layer
            and take the median distance. If the stack is in register, the dip sits at 0.
          </>,
          <>
            <strong>Repeat the original control.</strong> Average the distance over every mismatched pair between two layers,
            and set it against the matched pairs.
          </>,
          <>
            <strong>Read the bonds.</strong> Find every backbone hydrogen bond between layers and read off which residue it
            joins to which. In register, every bond lands on the expected partner. This uses different atoms and a different
            rule from step 1, so the two check each other.
          </>,
        ],
        results: (
          <>
            <OffsetChart rows={structures} initial={a.id} />
            <MatchedChart rows={structures} />
          </>
        ),
        meaning: (
          <>
            <p>
              A number means little without something to compare it to. In 2BEG, matched pairs sit {fmt(a.control.matched)} Å
              apart and mismatched pairs {fmt(a.control.mismatched, 1)} Å, almost four times farther. Moving just one residue
              along already adds more than a full ångström.
            </p>
            <p>
              The same holds in all {structures.length} fibrils and in every model. The hydrogen bonds agree, so the stacking is
              real: each molecule lies right on top of the same molecule below.
            </p>
            <p>
              The layers stack the same way everywhere. What changes between the lab and the brain is how each layer folds
              (Project 4) and what locks it (Project 3).
            </p>
          </>
        ),
      };
  }
  return null;
}

export default async function ProjectPage({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  const project = bySlug[slug];
  const c = content(slug);
  if (!project || !c) notFound();
  return (
    <ProjectFrame
      project={project}
      stats={c.stats}
      steps={c.steps}
      viewer={
        <ViewerCard
          structures={structures}
          initial={c.viewer.initial}
          mode={c.viewer.mode}
          pickable={c.viewer.pickable}
          captions={c.viewer.captions}
        />
      }
      meaning={c.meaning}
    >
      {c.results}
    </ProjectFrame>
  );
}
