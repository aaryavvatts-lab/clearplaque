import type { Metadata } from "next";
import Link from "next/link";

import { DocPage } from "@/components/DocPage";
import { projects } from "@/lib/projects";
import { GROUP_SHORT, REPO, type Structure, fixName, methodLabel, structures } from "@/lib/site";

export const metadata: Metadata = {
  title: "About and methods",
  description: "Who made ClearPlaque, how the five measurements work, and every source behind them.",
};

function authors(s: Structure) {
  const names = s.citation.authors.map((a) => fixName(a.split(",")[0]));
  return names.length > 2 ? `${names[0]} et al.` : names.join(" and ");
}

export default function About() {
  return (
    <DocPage
      title="About and methods"
      intro="ClearPlaque asks one question: does the Alzheimer's fibril in the textbook look like the ones in patients' brains? Here is how it was answered, and where every number comes from."
    >
      <h2>Who made this</h2>
      <p>
        I am Aaryav Sharma. I built ClearPlaque to learn how protein structures are measured, and to see for myself whether
        the fibril model I kept running into matched what scientists have since found in real brain tissue. All the code,
        results and figures are open on <a href={REPO}>GitHub</a>, so anyone can check them or run them again.
      </p>
      <p>
        The five-step idea came from a post by <a href="https://www.instagram.com/vardhan.bio/">@vardhan.bio</a>, which
        measured the 2005 model. ClearPlaque rebuilds those measurements from scratch, checks them against the original
        numbers, and runs them on ten more structures.
      </p>

      <h2>The five projects</h2>
      <ol>
        {projects.map((p) => (
          <li key={p.slug}>
            <Link href={`/projects/${p.slug}/`}>{p.title}</Link>: {p.question}
          </li>
        ))}
      </ol>

      <h2>How the measurements work</h2>
      <p>
        Every structure is downloaded from the RCSB Protein Data Bank and checked against a saved SHA-256 fingerprint, so the
        same file goes in every time. The files are read with gemmi, and only the protein&apos;s heavy atoms are kept.
      </p>
      <ul>
        <li>
          <strong>Layers</strong> are found from backbone contacts between molecules, meaning a nitrogen within 3.5 Å of an
          oxygen, and not from the order chains are listed in a file. This matters for fibrils with two stacks side by side.
        </li>
        <li>
          <strong>Every model counts.</strong> NMR entries hold several models of the same fibril. Each one is measured, and
          the results report both model 1 and the spread across all of them.
        </li>
        <li>
          <strong>Salt bridges</strong> are charged side-chain pairs within 4 Å: aspartate or glutamate with lysine or
          arginine, plus the charged ends of the peptide.
        </li>
        <li>
          <strong>β-strand shape</strong> is judged two ways: from backbone angles (φ between −180° and −45°, ψ above 90° or
          below −150°), and with DSSP through pydssp.
        </li>
        <li>
          <strong>Folds</strong> are compared by laying two stacked layers of each pair of fibrils on top of each other with
          the Kabsch method and measuring the RMSD of the Cα and Cβ atoms they share.
        </li>
        <li>
          <strong>Register</strong> is tested by sliding one layer against the next, by the original post&apos;s
          matched-against-mismatched control, and by reading residue numbers off backbone hydrogen bonds.
        </li>
      </ul>
      <p>
        The 2005 model reproduces the original post exactly: 5 molecules of 26 residues, 4.66 ± 0.22 Å between layers, D23 to
        K28 at 2.6 Å, 19 of 24 residues in β-strand shape, and 17.3 Å for mismatched pairs. Automated tests pin
        these numbers. There are 170 tests in all, and most run on built shapes whose answers are known in advance.
      </p>

      <h2>The 11 structures</h2>
      <div className="overflow-x-auto">
        <table className="num w-full min-w-[640px] border-collapse text-left text-sm">
          <thead>
            <tr className="border-b border-rule-strong text-xs text-ink-3">
              <th scope="col" className="py-2 pr-4 font-semibold">PDB</th>
              <th scope="col" className="py-2 pr-4 font-semibold">Source</th>
              <th scope="col" className="py-2 pr-4 font-semibold">Peptide</th>
              <th scope="col" className="py-2 pr-4 font-semibold">Method</th>
              <th scope="col" className="py-2 font-semibold">Paper</th>
            </tr>
          </thead>
          <tbody>
            {structures.map((s) => (
              <tr key={s.id} className="border-b border-rule align-top">
                <th scope="row" className="py-2.5 pr-4 font-mono font-medium">
                  <a href={`https://www.rcsb.org/structure/${s.id}`}>{s.id}</a>
                </th>
                <td className="py-2.5 pr-4">{GROUP_SHORT[s.group]}</td>
                <td className="py-2.5 pr-4">{s.peptide}</td>
                <td className="py-2.5 pr-4">{methodLabel(s)}</td>
                <td className="py-2.5">
                  {authors(s)}, <em>{s.citation.journal}</em> {s.citation.year}.{" "}
                  {s.citation.doi && <a href={`https://doi.org/${s.citation.doi}`}>doi:{s.citation.doi}</a>}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <h2>Tools and data</h2>
      <ul>
        <li>
          Structures: the <a href="https://www.rcsb.org">RCSB Protein Data Bank</a> (Berman et al., <em>Nucleic Acids Res</em>{" "}
          2000).
        </li>
        <li>
          Reading structures: <a href="https://gemmi.readthedocs.io">gemmi</a> (Wojdyr, <em>J Open Source Softw</em> 2022).
        </li>
        <li>
          Secondary structure: DSSP (Kabsch and Sander, <em>Biopolymers</em> 1983), run with{" "}
          <a href="https://github.com/ShintaroMinami/PyDSSP">pydssp</a>.
        </li>
        <li>Maths and figures: NumPy and Matplotlib.</li>
        <li>
          3D views on this site: <a href="https://3dmol.csb.pitt.edu">3Dmol.js</a> (Rego and Koes, <em>Bioinformatics</em>{" "}
          2015).
        </li>
      </ul>

      <h2>A note on use</h2>
      <p>
        ClearPlaque is a learning and research project. It describes the shapes of published protein structures. It says
        nothing about diagnosing or treating anyone, and it is not medical advice. See the <Link href="/terms/">terms of
        use</Link>.
      </p>
    </DocPage>
  );
}
