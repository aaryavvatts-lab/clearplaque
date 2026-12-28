"use client";

import { useCallback, useState } from "react";

import { MoleculeViewer } from "@/components/MoleculeViewer";

type Props = { stacks: string[][]; spacing: string; sd: string };

export function HeroFibril({ stacks, spacing, sd }: Props) {
  const [shown, setShown] = useState(0);
  const [total, setTotal] = useState(stacks.flat().length);
  const onProgress = useCallback((s: number, t: number) => {
    setShown(s);
    setTotal(t);
  }, []);
  const done = shown === total;

  return (
    <figure className="relative mx-auto w-full max-w-[560px]">
      <div className="well relative aspect-square w-full overflow-hidden rounded-full">
        <MoleculeViewer
          pdbId="2BEG"
          group="lab"
          stacks={stacks}
          assemble
          onProgress={onProgress}
          label="3D model of the 2BEG amyloid-beta fibril: five flat molecules stacked like the rungs of a ladder. Drag to turn it."
          className="absolute inset-[6%]"
        />
      </div>
      <figcaption className="mt-5 flex flex-wrap items-baseline justify-center gap-x-5 gap-y-1 text-sm text-ink-2">
        <span>
          <span className="font-mono text-xs text-ink">2BEG</span> · the 2005 model
        </span>
        <span className="num" aria-live="polite">
          {done ? `${total} layers` : `layer ${shown} of ${total}`}
        </span>
        <span className="num">
          <span className="font-semibold text-ink">{spacing} Å</span> apart (± {sd})
        </span>
      </figcaption>
      <p className="mt-1 text-center text-xs text-ink-3">Drag to turn it</p>
    </figure>
  );
}
