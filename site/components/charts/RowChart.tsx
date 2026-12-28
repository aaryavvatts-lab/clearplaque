"use client";

import { type ReactNode, useState } from "react";

import { GROUP_SHORT, type Group, type Structure } from "@/lib/site";

import { type Tip, Tooltip, linear, ticks, useWidth } from "./base";

export type RowMark = (args: {
  s: Structure;
  x: ReturnType<typeof linear>;
  y: number;
  h: number;
  color: string;
}) => ReactNode;

type Props = {
  rows: Structure[];
  domain: [number, number];
  step: number;
  unit?: string;
  axisLabel: string;
  mark: RowMark;
  tip: (s: Structure) => ReactNode;
  reference?: { value: number; label: string };
  format?: (v: number) => string;
  right?: (s: Structure) => string;
};

/** One row per fibril, grouped by where it came from. */
export function RowChart({ rows, domain, step, axisLabel, mark, tip, reference, format = String, right }: Props) {
  const [ref, width] = useWidth<HTMLDivElement>();
  const [hover, setHover] = useState<Tip>(null);
  const narrow = width < 520;
  const labelW = narrow ? 52 : 196;
  const rightW = right ? (narrow ? 34 : 64) : 12;
  const rowH = 30;
  const gap = 14;
  const groups = rows.reduce<Group[]>((g, s) => (g.includes(s.group) ? g : [...g, s.group]), []);
  const top = 8;
  // each row moves down one row height, plus a gap wherever the group changes
  const layout = rows.map((s, i) => {
    const breaks = rows.slice(1, i + 1).filter((r, k) => r.group !== rows[k].group).length;
    return { s, y: top + i * rowH + breaks * gap };
  });
  const bottom = (layout.at(-1)?.y ?? top) + rowH; // where the plot area ends
  const height = bottom + 40;
  const x = linear(domain[0], domain[1], labelW + 8, width - rightW);
  const tks = ticks(domain[0], domain[1], step);

  return (
    <div ref={ref} className="relative" onMouseLeave={() => setHover(null)}>
      <svg width={width} height={height} role="img" aria-label={axisLabel} className="block overflow-visible">
        {tks.map((t) => (
          <g key={t}>
            <line x1={x(t)} x2={x(t)} y1={top - 4} y2={bottom} stroke="var(--rule)" strokeWidth={1} />
            <text x={x(t)} y={bottom + 18} textAnchor="middle" className="num fill-ink-3 text-[11px]">{format(t)}</text>
          </g>
        ))}
        <text x={(x(domain[0]) + x(domain[1])) / 2} y={bottom + 36} textAnchor="middle" className="fill-ink-3 text-[11px]">{axisLabel}</text>
        {reference && (
          <g>
            <line x1={x(reference.value)} x2={x(reference.value)} y1={top - 6} y2={bottom} stroke="var(--ink-2)" strokeWidth={1.25} strokeDasharray="4 3" />
            {!narrow && (
              <text x={x(reference.value) + 5} y={top + 2} className="fill-ink-2 text-[11px]">{reference.label}</text>
            )}
          </g>
        )}
        {layout.map(({ s, y }) => {
          const color = `var(--${s.group}-mark)`;
          const active = hover && (hover as { id?: string }).id === s.id;
          return (
            <g
              key={s.id}
              onMouseMove={(e) => {
                const box = (e.currentTarget.ownerSVGElement as SVGSVGElement).getBoundingClientRect();
                setHover({ x: e.clientX - box.left, y: y + 4, content: tip(s), id: s.id } as Tip & { id: string });
              }}
              onTouchStart={() => setHover({ x: width / 2, y: y + 4, content: tip(s), id: s.id } as Tip & { id: string })}
            >
              <rect x={0} y={y} width={width} height={rowH} fill={active ? "var(--surface-2)" : "transparent"} rx={6} />
              <text x={8} y={y + rowH / 2 + 4} className="fill-ink font-mono text-[11.5px]">{s.id}</text>
              {!narrow && (
                <text x={52} y={y + rowH / 2 + 4} className="fill-ink-3 text-[11.5px]">
                  {s.nickname}
                </text>
              )}
              {mark({ s, x, y, h: rowH, color })}
              {right && (
                <text x={width - 4} y={y + rowH / 2 + 4} textAnchor="end" className="num fill-ink-2 text-[11.5px]">{right(s)}</text>
              )}
            </g>
          );
        })}
      </svg>
      <Tooltip tip={hover} width={width} />
      <p className="sr-only">Groups: {groups.map((g) => GROUP_SHORT[g]).join(", ")}.</p>
    </div>
  );
}
