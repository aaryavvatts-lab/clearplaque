"use client";

import { useState } from "react";

import { MoleculeViewer, type ViewMode } from "@/components/MoleculeViewer";
import type { Group, Structure } from "@/lib/site";

type Props = {
  structures: Structure[];
  initial: string;
  mode: ViewMode;
  captions: Record<string, string>;
  pickable?: boolean;
  ladderResidue?: number;
};

export function ViewerCard({ structures, initial, mode, captions, pickable = false, ladderResidue }: Props) {
  const [id, setId] = useState(initial);
  const s = structures.find((x) => x.id === id)!;
  const caption = captions[s.id] ?? "";
  return (
    <figure className="overflow-hidden rounded-[22px] border border-rule bg-surface">
      <div className="well relative aspect-[4/3] w-full sm:aspect-[16/10]">
        <MoleculeViewer
          key={`${s.id}-${mode}`}
          pdbId={s.id}
          group={s.group as Group}
          stacks={s.meet.stacks}
          mode={mode}
          ladderResidue={ladderResidue}
          label={`3D model of ${s.id}, ${s.nickname}. ${caption}`}
          className="absolute inset-0"
        />
        <span className="absolute left-4 top-4 rounded-full bg-surface/90 px-2.5 py-1 font-mono text-xs text-ink">{s.id}</span>
        <span className="absolute bottom-4 right-4 text-xs text-ink-3">Drag to turn</span>
      </div>
      <div className="border-t border-rule px-5 py-4">
        {pickable && (
          <div className="mb-3 flex flex-wrap gap-1.5" role="radiogroup" aria-label="Choose a fibril to view">
            {structures.map((x) => (
              <button
                key={x.id}
                type="button"
                role="radio"
                aria-checked={x.id === id}
                onClick={() => setId(x.id)}
                className={`flex items-center gap-1.5 rounded-full border px-2.5 py-1 font-mono text-xs transition-colors ${
                  x.id === id ? "border-ink bg-ink text-ground" : "border-rule text-ink-2 hover:bg-surface-2"
                }`}
              >
                <span className="size-2 rounded-full" style={{ background: `var(--${x.group}-mark)` }} aria-hidden="true" />
                {x.id}
              </button>
            ))}
          </div>
        )}
        <figcaption className="text-sm text-ink-2">
          <span className="font-medium text-ink">{s.nickname}.</span> {caption}
        </figcaption>
      </div>
    </figure>
  );
}
