import { ArrowDown, ArrowRight } from "lucide-react";
import Link from "next/link";

import { CrossSection } from "@/components/CrossSection";
import { HeroFibril } from "@/components/HeroFibril";
import { PlateExplorer } from "@/components/PlateExplorer";
import { projects } from "@/lib/projects";
import { anchor, byId, data, fmt, structures } from "@/lib/site";

export default function Home() {
  const h = data.headline;
  const [lo, hi] = h.spacing_median_range;
  // Only the Aβ42 brain fibrils can be compared residue for residue with the Aβ42 2005 model.
  const brainRmsd = ["7Q4B", "7Q4M"].map((id) => h.anchor_rmsd_to_brain[id as keyof typeof h.anchor_rmsd_to_brain]);
  const typeI = byId["7Q4B"];
  const counts = { lab: 0, brain: 0, seeded: 0 };
  structures.forEach((s) => (counts[s.group] += 1));

  return (
    <>
      {/* Hero */}
      <section className="mx-auto grid max-w-[1240px] items-center gap-10 px-5 pb-16 pt-8 sm:px-8 md:pt-14 lg:grid-cols-[1.05fr_1fr] lg:gap-16 lg:pb-24">
        <div>
          <h1 className="display text-[2.5rem] sm:text-5xl lg:text-[3.6rem] xl:text-[3.9rem]">
            The Alzheimer&apos;s fibril in the textbook is not the one in the brain.
          </h1>
          <p className="prose-cp mt-6 text-lg text-ink-2">
            Alzheimer&apos;s plaques are made of fibrils: thousands of copies of a small peptide called amyloid-beta,
            stacked into long threads. I ran the same five measurements on {structures.length} fibril structures, from the
            2005 model in the textbooks to fibrils taken from patients&apos; brains.
          </p>
          <div className="mt-8 flex flex-wrap gap-3">
            <a
              href="#projects"
              className="inline-flex items-center gap-2 rounded-full bg-accent px-5 py-3 font-medium text-accent-ink transition-[filter,transform] hover:brightness-110 active:scale-[0.98]"
            >
              See the five projects <ArrowDown size={17} />
            </a>
            <a
              href="#fibrils"
              className="inline-flex items-center gap-2 rounded-full border border-rule-strong px-5 py-3 font-medium text-ink transition-colors hover:bg-surface-2"
            >
              Explore all {structures.length} fibrils
            </a>
          </div>
        </div>
        <HeroFibril stacks={anchor.meet.stacks} spacing={fmt(anchor.ladder.m1Mean)} sd={fmt(anchor.ladder.m1Sd)} />
      </section>

      {/* The answer */}
      <section aria-labelledby="answer" className="border-y border-rule bg-surface">
        <div className="mx-auto max-w-[1240px] px-5 py-16 sm:px-8 lg:py-20">
          <h2 id="answer" className="heading max-w-2xl text-2xl sm:text-3xl">What the measurements show</h2>
          <ol className="mt-10 divide-y divide-rule border-y border-rule">
            <li className="grid gap-6 py-8 md:grid-cols-[1fr_1.1fr_auto] md:items-center">
              <h3 className="heading text-xl sm:text-2xl">Every fibril stacks the same way.</h3>
              <p className="text-ink-2">
                In all {structures.length} structures the layers sit{" "}
                <strong className="num font-semibold text-ink">{fmt(lo)} to {fmt(hi)} Å</strong> apart, and every one is stacked
                in register: each molecule sits right on top of its twin.
              </p>
              <div className="flex gap-4 text-sm font-medium md:flex-col md:gap-1.5">
                <Link className="link" href="/projects/measure-the-ladder/">Project 2</Link>
                <Link className="link" href="/projects/run-the-control/">Project 5</Link>
              </div>
            </li>
            <li className="grid gap-6 py-8 md:grid-cols-[1fr_1.1fr_auto] md:items-center">
              <div>
                <h3 className="heading text-xl sm:text-2xl">The brain folds it into a different shape.</h3>
                <div className="mt-5 grid max-w-sm grid-cols-2 gap-4">
                  <figure>
                    <CrossSection s={anchor} title="2BEG cross-section: a U shape" />
                    <figcaption className="mt-1 text-xs text-ink-3"><span className="font-mono">2BEG</span>, lab, 2005</figcaption>
                  </figure>
                  <figure>
                    <CrossSection s={typeI} title="7Q4B cross-section: S shapes" scale={50} />
                    <figcaption className="mt-1 text-xs text-ink-3"><span className="font-mono">7Q4B</span>, patient brain</figcaption>
                  </figure>
                </div>
              </div>
              <p className="text-ink-2">
                The 2005 model is a U. The Aβ42 fibrils from patients&apos; brains are S-shaped, and once overlaid they sit{" "}
                <strong className="num font-semibold text-ink">{fmt(Math.min(...brainRmsd), 1)} to {fmt(Math.max(...brainRmsd), 1)} Å</strong>{" "}
                away from it, measured as RMSD. Their nearest matches are newer lab fibrils.
              </p>
              <div className="text-sm font-medium"><Link className="link" href="/projects/check-the-shape/">Project 4</Link></div>
            </li>
            <li className="grid gap-6 py-8 md:grid-cols-[1fr_1.1fr_auto] md:items-center">
              <h3 className="heading text-xl sm:text-2xl">And it locks it together differently.</h3>
              <p className="text-ink-2">
                The 2005 model is held by a salt bridge from aspartate 23 on one layer to lysine 28 on the next, at{" "}
                <strong className="num font-semibold text-ink">{fmt(anchor.clasp.d23k28!.model_1.d23_below_k28_above[0], 1)} Å</strong>. None of the
                fibrils taken from patients&apos; brains use it between layers. They lock in other ways, or not with salt bridges at all.
              </p>
              <div className="text-sm font-medium"><Link className="link" href="/projects/find-the-clasp/">Project 3</Link></div>
            </li>
          </ol>
        </div>
      </section>

      {/* The five projects */}
      <section id="projects" aria-labelledby="projects-h" className="mx-auto max-w-[1240px] px-5 py-20 sm:px-8 lg:py-28">
        <div className="max-w-2xl">
          <h2 id="projects-h" className="heading text-2xl sm:text-3xl">Five projects, one question each</h2>
          <p className="mt-4 text-ink-2">
            They build on each other, so they read best in order. Every number comes from code you can run yourself.
          </p>
        </div>
        <ol className="mt-10 border-t border-rule">
          {projects.map((p) => (
            <li key={p.slug} className="border-b border-rule">
              <Link
                href={`/projects/${p.slug}/`}
                className="group grid grid-cols-[2.25rem_1fr_auto] items-baseline gap-x-4 gap-y-1 py-6 transition-colors sm:grid-cols-[3rem_1.1fr_1.3fr_10rem_auto] sm:items-center sm:py-7"
              >
                <span className="num heading text-xl text-ink-3 transition-colors group-hover:text-accent sm:text-2xl">{p.n}</span>
                <span className="heading text-xl sm:text-2xl">{p.title}</span>
                <ArrowRight size={20} className="row-span-1 self-center text-ink-3 transition-[transform,color] duration-300 ease-[var(--ease-out-expo)] group-hover:translate-x-1 group-hover:text-accent sm:order-last" />
                <span className="col-start-2 col-end-4 text-ink-2 sm:col-auto">{p.question}</span>
                <span className="col-start-2 col-end-4 mt-2 sm:col-auto sm:mt-0">
                  <span className="num block text-lg font-semibold">{p.stat}</span>
                  <span className="block text-xs text-ink-3">{p.statLabel}</span>
                </span>
              </Link>
            </li>
          ))}
        </ol>
      </section>

      {/* The plate */}
      <section id="fibrils" aria-labelledby="fibrils-h" className="border-t border-rule bg-surface">
        <div className="mx-auto max-w-[1240px] px-5 py-20 sm:px-8 lg:py-28">
          <div className="max-w-2xl">
            <h2 id="fibrils-h" className="heading text-2xl sm:text-3xl">The {structures.length} fibrils</h2>
            <p className="mt-4 text-ink-2">
              {counts.lab} were grown in the lab. {counts.brain} were taken from the brains of people who had Alzheimer&apos;s.{" "}
              {counts.seeded} were grown on seeds from patients&apos; brains, which copies the brain fibril&apos;s shape. Pick a
              well to load that fibril in 3D.
            </p>
          </div>
          <div className="mt-12">
            <PlateExplorer structures={structures} anchorId={anchor.id} />
          </div>
        </div>
      </section>

      {/* Why it matters */}
      <section aria-labelledby="why" className="mx-auto max-w-[1240px] px-5 py-20 sm:px-8 lg:py-28">
        <div className="grid gap-8 lg:grid-cols-[1fr_1.4fr]">
          <h2 id="why" className="heading text-2xl sm:text-3xl">Why the shape matters</h2>
          <div className="prose-cp text-lg text-ink-2">
            <p>
              Antibody drugs and brain-scan tracers for Alzheimer&apos;s work by binding to amyloid-beta clumps. What they can
              grip depends on the surface of the fibril, and that surface depends on how each layer folds.
            </p>
            <p>
              For years the best picture available was a fibril grown in a test tube. Electron microscopes can now solve
              fibrils pulled straight from patients&apos; brain tissue. These projects put the two side by side, with the
              same measurements and the same code, so anyone can see where they agree and where they do not.
            </p>
            <p className="mt-6 text-base">
              <Link className="link font-medium" href="/about/">How this was done, and every source</Link>
            </p>
          </div>
        </div>
      </section>
    </>
  );
}
