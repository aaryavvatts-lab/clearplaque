import type { Metadata } from "next";
import Link from "next/link";

import { DocPage } from "@/components/DocPage";
import { REPO } from "@/lib/site";

export const metadata: Metadata = {
  title: "Terms of use",
  description: "The terms for using ClearPlaque: an educational project, not medical advice, offered as is.",
};

export default function Terms() {
  return (
    <DocPage
      title="Terms of use"
      intro="By using this site you agree to these terms. They are short, and written to be read."
      updated="27 December 2026"
    >
      <h2>What this site is</h2>
      <p>
        ClearPlaque is a free, personal learning and research project by Aaryav Sharma. It measures the shapes of protein
        fibrils from public structure files and explains the results.
      </p>

      <h2>Not medical advice</h2>
      <p>
        <strong>Nothing on this site is medical advice.</strong> It does not diagnose, treat, prevent or predict any disease,
        including Alzheimer&apos;s disease, and it should not guide any decision about anyone&apos;s health. If you have
        questions about Alzheimer&apos;s disease or memory problems, talk to a doctor or another qualified health professional.
      </p>

      <h2>No guarantee</h2>
      <p>
        I have checked the work with care, and the code is open so anyone can verify it. Even so, the site, its results and its
        code are provided &quot;as is&quot;, without any warranty of any kind, express or implied, including accuracy,
        completeness or fitness for a particular purpose. Published structures can be revised by their authors, and
        measurements depend on the methods described on the <Link href="/about/">About page</Link>.
      </p>

      <h2>Limits on liability</h2>
      <p>
        To the fullest extent the law allows, I am not liable for any loss or damage of any kind that comes from using, or not
        being able to use, this site, its results or its code.
      </p>

      <h2>Using the work</h2>
      <ul>
        <li>
          The source code is released under the <a href={`${REPO}/blob/main/LICENSE`}>MIT license</a>. You may use, copy and
          change it under those terms.
        </li>
        <li>
          The text and figures on this site are © 2026 Aaryav Sharma. You are welcome to share them for teaching or
          non-commercial use, with a credit and a link back.
        </li>
        <li>
          The structure files come from the RCSB Protein Data Bank, whose data are free for anyone to use. The research behind
          each structure belongs to the authors cited on the About page.
        </li>
        <li>
          The 3D views use 3Dmol.js, which is open-source software under its own license.
        </li>
      </ul>

      <h2>Fair use of the site</h2>
      <p>
        Please don&apos;t try to break, overload or misuse the site, or use it for anything unlawful.
      </p>

      <h2>Other sites</h2>
      <p>
        Links to other sites are there for convenience. I don&apos;t control those sites and am not responsible for their
        content or policies.
      </p>

      <h2>Privacy</h2>
      <p>
        The site collects no personal data. See the <Link href="/privacy/">privacy policy</Link> and the{" "}
        <Link href="/cookies/">cookie policy</Link>.
      </p>

      <h2>Changes</h2>
      <p>These terms may change. The current version is always on this page, with its date at the top.</p>

      <h2>Contact</h2>
      <p>
        Questions about these terms can go to me through my <a href="https://github.com/aaryavvatts-lab">GitHub profile</a>.
      </p>
    </DocPage>
  );
}
