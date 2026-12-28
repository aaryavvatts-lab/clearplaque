import Link from "next/link";

export default function NotFound() {
  return (
    <section className="mx-auto flex max-w-[1240px] flex-col items-start px-5 py-28 sm:px-8">
      <p className="label">Page not found</p>
      <h1 className="display mt-3 text-[2.4rem] sm:text-5xl">This page is not in the stack.</h1>
      <p className="mt-5 max-w-xl text-lg text-ink-2">The link may be old, or the address may have a typo.</p>
      <div className="mt-8 flex flex-wrap gap-3">
        <Link href="/" className="inline-flex items-center rounded-full bg-accent px-5 py-3 font-medium text-accent-ink transition-[filter] hover:brightness-110">
          Go to the home page
        </Link>
        <Link href="/#projects" className="inline-flex items-center rounded-full border border-rule-strong px-5 py-3 font-medium transition-colors hover:bg-surface-2">
          See the five projects
        </Link>
      </div>
    </section>
  );
}
