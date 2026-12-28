import { ArrowLeft, ArrowRight, ExternalLink } from "lucide-react";
import Link from "next/link";
import type { ReactNode } from "react";

import { type Project, projects } from "@/lib/projects";
import { COLAB, REPO } from "@/lib/site";

type Stat = { value: string; label: string };

export function ProjectFrame({
  project, stats, steps, viewer, children, meaning,
}: {
  project: Project;
  stats: Stat[];
  steps: ReactNode[];
  viewer: ReactNode;
  children: ReactNode;
  meaning: ReactNode;
}) {
  const i = projects.findIndex((p) => p.slug === project.slug);
  const prev = projects[i - 1];
  const next = projects[i + 1];
  return (
    <article>
      <header className="mx-auto max-w-[1240px] px-5 pb-10 pt-8 sm:px-8 md:pt-14">
        <nav aria-label="Breadcrumb" className="text-sm text-ink-3">
          <ol className="flex items-center gap-2">
            <li><Link href="/#projects" className="hover:text-ink">Projects</Link></li>
            <li aria-hidden="true">/</li>
            <li className="num" aria-current="page">{project.n} of {projects.length}</li>
          </ol>
        </nav>
        <div className="mt-6 grid gap-8 lg:grid-cols-[1.25fr_1fr] lg:items-end lg:gap-16">
          <div>
            <h1 className="display text-[2.4rem] sm:text-5xl lg:text-[3.6rem]">
              <span className="num mr-3 text-ink-3">{project.n}</span>
              {project.title}
            </h1>
            <p className="mt-5 text-xl text-ink-2">{project.question}</p>
          </div>
          <div className="border-l-2 pl-5" style={{ borderColor: "var(--accent)" }}>
            <p className="label mb-1.5">Short answer</p>
            <p className="text-lg font-medium leading-snug">{project.answer}</p>
          </div>
        </div>
        <dl className="mt-10 grid grid-cols-1 divide-y divide-rule border-y border-rule sm:grid-cols-3 sm:divide-x sm:divide-y-0">
          {stats.map((s) => (
            <div key={s.label} className="py-5 sm:px-6 sm:first:pl-0">
              <dt className="text-sm text-ink-3">{s.label}</dt>
              <dd className="num heading mt-1 text-3xl">{s.value}</dd>
            </div>
          ))}
        </dl>
      </header>

      <section aria-labelledby="how" className="mx-auto grid max-w-[1240px] gap-10 px-5 pb-16 sm:px-8 lg:grid-cols-[1.35fr_1fr] lg:gap-14">
        {viewer}
        <div>
          <h2 id="how" className="heading text-2xl">How it works</h2>
          <ol className="mt-6 space-y-6">
            {steps.map((s, k) => (
              <li key={k} className="grid grid-cols-[2rem_1fr] gap-3">
                <span className="num grid size-7 place-items-center rounded-full border border-rule-strong text-xs font-semibold text-ink-2">{k + 1}</span>
                <div className="text-ink-2 [&_strong]:font-semibold [&_strong]:text-ink">{s}</div>
              </li>
            ))}
          </ol>
        </div>
      </section>

      <section aria-label="Results" className="border-t border-rule bg-ground">
        <div className="mx-auto max-w-[1240px] space-y-8 px-5 py-16 sm:px-8">
          <h2 className="heading text-2xl sm:text-3xl">Results across all 11 fibrils</h2>
          {children}
        </div>
      </section>

      <section aria-labelledby="meaning" className="border-t border-rule bg-surface">
        <div className="mx-auto grid max-w-[1240px] gap-8 px-5 py-16 sm:px-8 lg:grid-cols-[1fr_1.4fr]">
          <h2 id="meaning" className="heading text-2xl sm:text-3xl">What it means</h2>
          <div className="prose-cp text-lg text-ink-2">{meaning}</div>
        </div>
      </section>

      <section aria-labelledby="run" className="mx-auto max-w-[1240px] px-5 py-16 sm:px-8">
        <div className="flex flex-col gap-6 rounded-[22px] border border-rule p-6 sm:flex-row sm:items-center sm:justify-between sm:p-8">
          <div>
            <h2 id="run" className="heading text-xl">Run it yourself</h2>
            <p className="mt-1 max-w-xl text-ink-2">
              The notebook downloads the structures from the Protein Data Bank and rebuilds every number on this page. It runs free in the browser.
            </p>
          </div>
          <div className="flex flex-wrap gap-3">
            <a href={`${COLAB}/${project.folder}/notebook.ipynb`} className="inline-flex items-center gap-2 rounded-full bg-accent px-5 py-3 font-medium text-accent-ink transition-[filter] hover:brightness-110">
              Open in Colab <ExternalLink size={16} />
            </a>
            <a href={`${REPO}/tree/main/projects/${project.folder}`} className="inline-flex items-center gap-2 rounded-full border border-rule-strong px-5 py-3 font-medium transition-colors hover:bg-surface-2">
              Read the code
            </a>
          </div>
        </div>
      </section>

      <nav aria-label="More projects" className="border-t border-rule">
        <div className="mx-auto grid max-w-[1240px] sm:grid-cols-2">
          {prev ? (
            <Link href={`/projects/${prev.slug}/`} className="group flex items-center gap-4 border-b border-rule px-5 py-8 transition-colors hover:bg-surface sm:border-b-0 sm:border-r sm:px-8">
              <ArrowLeft size={20} className="text-ink-3 transition-transform group-hover:-translate-x-1" />
              <span>
                <span className="block text-sm text-ink-3">Previous · {prev.n}</span>
                <span className="heading text-xl">{prev.title}</span>
              </span>
            </Link>
          ) : (
            <Link href="/" className="group flex items-center gap-4 border-b border-rule px-5 py-8 transition-colors hover:bg-surface sm:border-b-0 sm:border-r sm:px-8">
              <ArrowLeft size={20} className="text-ink-3 transition-transform group-hover:-translate-x-1" />
              <span>
                <span className="block text-sm text-ink-3">Back to</span>
                <span className="heading text-xl">Home</span>
              </span>
            </Link>
          )}
          {next ? (
            <Link href={`/projects/${next.slug}/`} className="group flex items-center justify-end gap-4 px-5 py-8 text-right transition-colors hover:bg-surface sm:px-8">
              <span>
                <span className="block text-sm text-ink-3">Next · {next.n}</span>
                <span className="heading text-xl">{next.title}</span>
              </span>
              <ArrowRight size={20} className="text-ink-3 transition-transform group-hover:translate-x-1" />
            </Link>
          ) : (
            <Link href="/about/" className="group flex items-center justify-end gap-4 px-5 py-8 text-right transition-colors hover:bg-surface sm:px-8">
              <span>
                <span className="block text-sm text-ink-3">Next</span>
                <span className="heading text-xl">How this was done</span>
              </span>
              <ArrowRight size={20} className="text-ink-3 transition-transform group-hover:translate-x-1" />
            </Link>
          )}
        </div>
      </nav>
    </article>
  );
}
