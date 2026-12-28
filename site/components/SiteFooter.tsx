import Link from "next/link";

import { Wordmark } from "@/components/Logo";
import { projects } from "@/lib/projects";
import { REPO } from "@/lib/site";

export function SiteFooter() {
  return (
    <footer className="mt-auto border-t border-rule">
      <div className="mx-auto grid max-w-[1240px] gap-10 px-5 py-14 sm:px-8 md:grid-cols-[1.4fr_1fr_1fr_1fr]">
        <div className="max-w-sm">
          <Wordmark />
          <p className="mt-3 text-sm text-ink-2">
            Five measurements of the protein fibrils in Alzheimer&apos;s plaques, run on 11 public structures by Aaryav Sharma.
          </p>
          <p className="mt-3 text-xs text-ink-3">
            For learning and research only. Nothing here is medical advice.
          </p>
        </div>
        <div>
          <p className="label mb-3">Projects</p>
          <ul className="space-y-2 text-sm">
            {projects.map((p) => (
              <li key={p.slug}>
                <Link className="text-ink-2 hover:text-ink" href={`/projects/${p.slug}/`}>{p.title}</Link>
              </li>
            ))}
          </ul>
        </div>
        <div>
          <p className="label mb-3">Site</p>
          <ul className="space-y-2 text-sm">
            <li><Link className="text-ink-2 hover:text-ink" href="/about/">About and methods</Link></li>
            <li><Link className="text-ink-2 hover:text-ink" href="/#fibrils">The 11 fibrils</Link></li>
            <li><a className="text-ink-2 hover:text-ink" href={REPO}>Code on GitHub</a></li>
          </ul>
        </div>
        <div>
          <p className="label mb-3">Legal</p>
          <ul className="space-y-2 text-sm">
            <li><Link className="text-ink-2 hover:text-ink" href="/privacy/">Privacy policy</Link></li>
            <li><Link className="text-ink-2 hover:text-ink" href="/terms/">Terms of use</Link></li>
            <li><Link className="text-ink-2 hover:text-ink" href="/cookies/">Cookie policy</Link></li>
          </ul>
        </div>
      </div>
      <div className="mx-auto flex max-w-[1240px] flex-col gap-2 border-t border-rule px-5 py-6 text-xs text-ink-3 sm:flex-row sm:justify-between sm:px-8">
        <p>© 2026 Aaryav Sharma. Code under the MIT license.</p>
        <p>
          Structures from the <a className="link" href="https://www.rcsb.org">RCSB Protein Data Bank</a>. Inspired by a post from{" "}
          <a className="link" href="https://www.instagram.com/vardhan.bio/">@vardhan.bio</a>.
        </p>
      </div>
    </footer>
  );
}
