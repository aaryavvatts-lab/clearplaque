import type { ReactNode } from "react";

/** A plain reading page: About, Privacy, Terms, Cookies. */
export function DocPage({ title, intro, updated, children }: { title: string; intro?: ReactNode; updated?: string; children: ReactNode }) {
  return (
    <article className="mx-auto max-w-[1240px] px-5 pb-24 pt-10 sm:px-8 md:pt-16">
      <header className="max-w-3xl">
        <h1 className="display text-[2.4rem] sm:text-5xl">{title}</h1>
        {intro && <p className="mt-5 text-xl text-ink-2">{intro}</p>}
        {updated && <p className="mt-4 text-sm text-ink-3">Last updated {updated}</p>}
      </header>
      <div className="doc mt-12 max-w-3xl text-ink-2">{children}</div>
    </article>
  );
}
