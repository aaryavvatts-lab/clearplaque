import type { Metadata } from "next";
import Link from "next/link";

import { DocPage } from "@/components/DocPage";

export const metadata: Metadata = {
  title: "Privacy policy",
  description: "ClearPlaque collects no personal data. Here is exactly what happens when you visit.",
};

export default function Privacy() {
  return (
    <DocPage
      title="Privacy policy"
      intro="Short version: ClearPlaque does not collect, sell or share your personal data. There are no accounts, no forms, no ads and no analytics."
      updated="27 December 2026"
    >
      <h2>Who runs this site</h2>
      <p>
        ClearPlaque (clearplaque.vercel.app) is a personal learning project by Aaryav Sharma. In this policy, &quot;I&quot;
        and &quot;me&quot; mean Aaryav Sharma.
      </p>

      <h2>What I collect</h2>
      <p>Nothing that identifies you. The site has:</p>
      <ul>
        <li>no sign-up, login or user accounts;</li>
        <li>no contact forms, comment boxes or newsletters;</li>
        <li>no analytics, tracking pixels, advertising or social media widgets;</li>
        <li>no tracking cookies of any kind.</li>
      </ul>

      <h2>What your browser stores</h2>
      <p>
        If you press the light/dark switch, your browser saves that one choice under the name <code>theme</code> in its local
        storage, so the site remembers it next time. It holds only the word &quot;light&quot; or &quot;dark&quot;. It never
        leaves your device, and the site never sends it anywhere. You can delete it at any time by clearing this site&apos;s
        data in your browser settings. See the <Link href="/cookies/">cookie policy</Link> for more.
      </p>

      <h2>Hosting</h2>
      <p>
        The site is hosted by Vercel Inc. Like any web host, Vercel&apos;s servers receive the technical details every browser
        sends when it asks for a page, such as your IP address, browser type and the page requested. Vercel uses this to deliver
        the site and keep it secure, and may keep it in short-lived server logs. I don&apos;t use these logs to identify or
        track visitors. Vercel&apos;s handling of this data is covered by the{" "}
        <a href="https://vercel.com/legal/privacy-policy">Vercel privacy policy</a>.
      </p>
      <p>
        Fonts, 3D models and every other file on the site are served from the same host. Your browser does not contact any
        other company just by loading a page here.
      </p>

      <h2>Links to other sites</h2>
      <p>
        Some links take you to other sites, such as GitHub, Google Colab, the RCSB Protein Data Bank, journal pages and
        Instagram. Those sites have their own privacy policies, and I have no control over what they collect.
      </p>

      <h2>Children</h2>
      <p>The site collects no personal data from anyone, including children.</p>

      <h2>Your rights</h2>
      <p>
        Because I hold no personal data about you, there is nothing for me to access, correct or delete. For data held by the
        host, see Vercel&apos;s policy above. Laws such as the GDPR and CCPA still give you rights over any data that is
        processed about you, and you can contact me with any question about them.
      </p>

      <h2>Changes</h2>
      <p>
        If this policy changes, the new version will be posted on this page with a new date at the top.
      </p>

      <h2>Contact</h2>
      <p>
        Questions about privacy can go to me through my{" "}
        <a href="https://github.com/aaryavvatts-lab">GitHub profile</a>, or as an issue on the{" "}
        <a href="https://github.com/aaryavvatts-lab/clearplaque/issues">project&apos;s GitHub page</a>.
      </p>
    </DocPage>
  );
}
