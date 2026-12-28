"use client";

import Link from "next/link";
import { useState } from "react";

import { MoleculeViewer } from "@/components/MoleculeViewer";
import { type Group, GROUP_ORDER, GROUP_SHORT, type Structure, cite, fmt, methodLabel } from "@/lib/site";

const ROW = { lab: "A", brain: "B", seeded: "C" } as const;

type Props = { structures: Structure[]; anchorId: string };

export function PlateExplorer({ structures, anchorId }: Props) {
  const [id, setId] = useState(anchorId);
  const s = structures.find((x) => x.id === id)!;
  const rows = GROUP_ORDER.map((g) => ({ g, items: structures.filter((x) => x.group === g) }));
  const top = s.clasp.types[0];
  const shape =
    s.id === anchorId
      ? "the reference fold"
      : `${fmt(s.rmsdToAnchor, 1)} Å from 2BEG`;

  return (
    <div className="grid gap-8 lg:grid-cols-[minmax(0,1fr)_minmax(0,1.05fr)] lg:gap-12">
      <div>
        <div className="rounded-[28px] border border-rule bg-surface p-4 sm:p-6" style={{ boxShadow: "var(--shadow)" }}>
          <div role="radiogroup" aria-label="Choose a fibril" className="space-y-5">
            {rows.map(({ g, items }) => (
              <div key={g}>
                <div className="mb-2 flex items-center gap-2">
                  <span className="font-mono text-xs text-ink-3">{ROW[g]}</span>
                  <span className={`size-2 rounded-full`} style={{ background: `var(--${g}-mark)` }} aria-hidden="true" />
                  <span className="label !text-ink-2">{GROUP_SHORT[g]}</span>
                </div>
                <div className="grid grid-cols-3 gap-2.5 sm:grid-cols-6">
                  {items.map((x, i) => {
                    const on = x.id === id;
                    return (
                      <button
                        key={x.id}
                        type="button"
                        role="radio"
                        aria-checked={on}
                        onClick={() => setId(x.id)}
                        className="group flex flex-col items-center gap-1.5 rounded-2xl py-1.5 outline-offset-2"
                      >
                        <span
                          className="well relative grid aspect-square w-full max-w-16 place-items-center rounded-full transition-[background-color,box-shadow,transform] duration-300 ease-[var(--ease-out-expo)] group-hover:scale-[1.04]"
                          style={on ? { background: `var(--${g}-mark)`, boxShadow: `0 0 calc(var(--glow) * 22px) color-mix(in oklab, var(--${g}-mark) 70%, transparent), inset 0 2px 3px rgb(0 0 0 / .18)` } : undefined}
                        >
                          <span className={`font-mono text-[10px] ${on ? "font-semibold text-[#04121f]" : "text-ink-3"}`}>
                            {ROW[g]}{i + 1}
                          </span>
                        </span>
                        <span className={`font-mono text-[11px] ${on ? "text-ink" : "text-ink-3"}`}>{x.id}</span>
                        <span className="sr-only">, {x.nickname}</span>
                      </button>
                    );
                  })}
                </div>
              </div>
            ))}
          </div>
        </div>

        <dl className="mt-6 grid grid-cols-2 gap-x-6 gap-y-4 text-sm sm:grid-cols-3">
          <div><dt className="label">Layer spacing</dt><dd className="num mt-0.5 text-base font-semibold">{fmt(s.ladder.pooledMedian)} Å</dd></div>
          <div><dt className="label">Stacked in register</dt><dd className="mt-0.5 text-base font-semibold">{s.control.verdict === "in register" ? `Yes, ${s.control.modelsInRegister} of ${s.control.models} models` : "Mixed"}</dd></div>
          <div><dt className="label">Molecules · stacks</dt><dd className="num mt-0.5 text-base font-semibold">{s.meet.molecules} · {s.meet.protofilaments}</dd></div>
          <div><dt className="label">Ordered residues</dt><dd className="num mt-0.5 text-base font-semibold">{s.meet.first}–{s.meet.last} of {s.meet.length}</dd></div>
          <div><dt className="label">Main salt bridge</dt><dd className="mt-0.5 text-base font-semibold">{top ? top.kind : "none under 4 Å"}</dd></div>
          <div><dt className="label">Fold</dt><dd className="num mt-0.5 text-base font-semibold">{shape}</dd></div>
        </dl>
      </div>

      <div>
        <div className="well relative mx-auto aspect-square w-full max-w-[520px] overflow-hidden rounded-full">
          <MoleculeViewer
            key={s.id}
            pdbId={s.id}
            group={s.group as Group}
            stacks={s.meet.stacks}
            label={`3D model of ${s.id}, ${s.nickname}: ${s.meet.molecules} molecules in ${s.meet.protofilaments} stack${s.meet.protofilaments > 1 ? "s" : ""}.`}
            className="absolute inset-[7%]"
          />
        </div>
        <div className="mx-auto mt-5 max-w-[520px] text-center" aria-live="polite">
          <p className="heading text-xl">
            <span className="font-mono text-base text-ink-3">{s.id}</span> {s.nickname}
          </p>
          <p className="mt-1 text-sm text-ink-2">
            <span style={{ color: `var(--${s.group})` }} className="font-semibold">{s.groupLabel}</span> · {s.peptide} · {methodLabel(s)} ·{" "}
            <a className="link" href={`https://doi.org/${s.citation.doi}`}>{cite(s)}</a>
          </p>
          <p className="mt-2 text-xs text-ink-3">
            <Link className="link" href={`https://www.rcsb.org/structure/${s.id}`}>Open {s.id} on the RCSB PDB</Link>
          </p>
        </div>
      </div>
    </div>
  );
}
