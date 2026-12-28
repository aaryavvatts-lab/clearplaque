"use client";

import { type ReactNode, useEffect, useRef, useState } from "react";

/** Width of the chart's box, so text stays at real pixel sizes on every screen. */
export function useWidth<T extends HTMLElement>(fallback = 720) {
  const ref = useRef<T>(null);
  const [width, setWidth] = useState(fallback);
  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    const ro = new ResizeObserver(([e]) => setWidth(Math.max(280, Math.round(e.contentRect.width))));
    ro.observe(el);
    return () => ro.disconnect();
  }, []);
  return [ref, width] as const;
}

export function linear(d0: number, d1: number, r0: number, r1: number) {
  const f = (x: number) => r0 + ((x - d0) / (d1 - d0)) * (r1 - r0);
  f.invert = (y: number) => d0 + ((y - r0) / (r1 - r0)) * (d1 - d0);
  return f;
}

export function ticks(lo: number, hi: number, step: number) {
  const out: number[] = [];
  for (let v = Math.ceil(lo / step - 1e-9) * step; v <= hi + 1e-9; v += step) out.push(Number(v.toFixed(6)));
  return out;
}

export type Tip = { x: number; y: number; content: ReactNode } | null;

export function Tooltip({ tip, width }: { tip: Tip; width: number }) {
  if (!tip) return null;
  const left = Math.min(Math.max(tip.x, 90), width - 90);
  return (
    <div
      role="status"
      className="pointer-events-none absolute z-10 -translate-x-1/2 -translate-y-full rounded-lg border border-rule bg-surface px-3 py-2 text-xs leading-snug text-ink"
      style={{ left, top: tip.y - 10, boxShadow: "var(--shadow)", minWidth: 120, maxWidth: 220 }}
    >
      {tip.content}
    </div>
  );
}

export function GroupDot({ group, className = "" }: { group: string; className?: string }) {
  return <span className={`inline-block size-2.5 shrink-0 rounded-full ${className}`} style={{ background: `var(--${group}-mark)` }} aria-hidden="true" />;
}

export function Legend({ items }: { items: { group?: string; color?: string; label: string; dashed?: boolean }[] }) {
  return (
    <ul className="flex flex-wrap gap-x-5 gap-y-1.5 text-xs text-ink-2">
      {items.map((i) => (
        <li key={i.label} className="flex items-center gap-1.5">
          {i.dashed ? (
            <span className="inline-block w-4 border-t-2 border-dashed" style={{ borderColor: i.color }} aria-hidden="true" />
          ) : (
            <span className="inline-block size-2.5 rounded-full" style={{ background: i.color ?? `var(--${i.group}-mark)` }} aria-hidden="true" />
          )}
          {i.label}
        </li>
      ))}
    </ul>
  );
}

type FigureProps = {
  title: string;
  caption?: ReactNode;
  legend?: ReactNode;
  table: { head: string[]; rows: (string | number)[][] };
  children: ReactNode;
};

/** A chart with its title, legend, a plain caption and the numbers behind it as a table. */
export function ChartFigure({ title, caption, legend, table, children }: FigureProps) {
  const [open, setOpen] = useState(false);
  return (
    <figure className="rounded-[22px] border border-rule bg-surface p-5 sm:p-7">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <h3 className="heading max-w-xl text-lg sm:text-xl">{title}</h3>
        <button
          type="button"
          onClick={() => setOpen((o) => !o)}
          aria-expanded={open}
          className="rounded-full border border-rule px-3 py-1.5 text-xs font-medium text-ink-2 transition-colors hover:bg-surface-2 hover:text-ink"
        >
          {open ? "Show the chart" : "Show the numbers"}
        </button>
      </div>
      {legend && <div className="mt-3">{legend}</div>}
      <div className="mt-5">
        {open ? (
          <div className="overflow-x-auto">
            <table className="num w-full min-w-[420px] border-collapse text-left text-sm">
              <thead>
                <tr className="border-b border-rule-strong text-xs text-ink-3">
                  {table.head.map((h) => (
                    <th key={h} scope="col" className="py-2 pr-4 font-semibold">{h}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {table.rows.map((r, i) => (
                  <tr key={i} className="border-b border-rule">
                    {r.map((c, j) => (j === 0 ? <th key={j} scope="row" className="py-2 pr-4 font-mono text-xs font-medium">{c}</th> : <td key={j} className="py-2 pr-4">{c}</td>))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          children
        )}
      </div>
      {caption && <figcaption className="mt-4 max-w-2xl text-sm text-ink-2">{caption}</figcaption>}
    </figure>
  );
}
