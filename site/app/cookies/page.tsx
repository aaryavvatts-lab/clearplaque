import type { Metadata } from "next";
import Link from "next/link";

import { DocPage } from "@/components/DocPage";

export const metadata: Metadata = {
  title: "Cookie policy",
  description: "ClearPlaque sets no cookies. One setting, your light or dark choice, is kept in your browser.",
};

export default function Cookies() {
  return (
    <DocPage
      title="Cookie policy"
      intro="ClearPlaque does not set any cookies. That is why you never see a cookie banner here."
      updated="27 December 2026"
    >
      <h2>Cookies</h2>
      <p>
        A cookie is a small text file a website asks your browser to keep and send back on later visits. They are often used to
        track people across visits or across sites. This site sets none: no tracking cookies, no analytics cookies, no
        advertising cookies and no third-party cookies.
      </p>

      <h2>The one thing your browser keeps</h2>
      <p>
        If you press the light/dark switch, your browser saves your choice in its local storage so the site opens the same way
        next time.
      </p>
      <div className="overflow-x-auto">
        <table className="w-full min-w-[520px] border-collapse text-left text-sm">
          <thead>
            <tr className="border-b border-rule-strong text-xs text-ink-3">
              <th scope="col" className="py-2 pr-4 font-semibold">Name</th>
              <th scope="col" className="py-2 pr-4 font-semibold">What it holds</th>
              <th scope="col" className="py-2 pr-4 font-semibold">Why</th>
              <th scope="col" className="py-2 font-semibold">How long</th>
            </tr>
          </thead>
          <tbody>
            <tr className="border-b border-rule align-top">
              <th scope="row" className="py-2.5 pr-4 font-mono font-medium">theme</th>
              <td className="py-2.5 pr-4">&quot;light&quot; or &quot;dark&quot;</td>
              <td className="py-2.5 pr-4">Remembers the colour scheme you picked</td>
              <td className="py-2.5">Until you clear it</td>
            </tr>
          </tbody>
        </table>
      </div>
      <p>
        It is set only when you press the switch. Until then, the site simply follows your device&apos;s own light or dark
        setting and stores nothing. The value stays on your device and is never sent to a server. Because it is needed only for
        a setting you asked for, and identifies no one, it does not need consent under the ePrivacy rules.
      </p>

      <h2>How to remove it</h2>
      <p>
        Clear this site&apos;s data in your browser settings (often under Privacy, or Site settings). The site will go back to
        following your device&apos;s setting.
      </p>

      <h2>Other sites</h2>
      <p>
        Links to GitHub, Google Colab, the Protein Data Bank, journals or Instagram take you to sites with their own cookie
        rules. Read more in the <Link href="/privacy/">privacy policy</Link>.
      </p>
    </DocPage>
  );
}
