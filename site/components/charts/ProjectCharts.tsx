"use client";

import { useState } from "react";

import { type Structure, fmt, pct, similarity } from "@/lib/site";

import { ChartFigure, Legend, type Tip, Tooltip, linear, ticks, useWidth } from "./base";
import { RowChart } from "./RowChart";

const GROUP_LEGEND = [
  { group: "lab", label: "Grown in the lab" },
  { group: "brain", label: "Taken from patients' brains" },
  { group: "seeded", label: "Grown on brain seeds" },
];
const groupLegend = <Legend items={GROUP_LEGEND} />;

function TipHead({ s }: { s: Structure }) {
  return (
    <p className="mb-1 font-semibold">
      <span className="font-mono">{s.id}</span> <span className="font-normal text-ink-3">{s.nickname}</span>
    </p>
  );
}

/* ---------- Project 1 ---------- */

export function CoreChart({ rows }: { rows: Structure[] }) {
  return (
    <ChartFigure
      title="Which part of the peptide each fibril locks in place"
      legend={groupLegend}
      caption="Amyloid-beta is 40 or 42 amino acids long. Pale bar: the residues built into the model. Solid bar: the residues every model places the same way, within 2 Å. Cryo-EM entries hold one model, so all of their bar is solid."
      table={{
        head: ["Fibril", "In the model", "Well defined", "Of", "Molecules", "Stacks"],
        rows: rows.map((s) => [s.id, `${s.meet.first}–${s.meet.last}`, `${s.meet.wellFirst}–${s.meet.wellLast}`, s.meet.length, s.meet.molecules, s.meet.protofilaments]),
      }}
    >
      <RowChart
        rows={rows}
        domain={[1, 42]}
        step={5}
        axisLabel="Residue number along the peptide"
        format={(v) => String(v === 0 ? 1 : v)}
        right={(s) => `${s.meet.molecules}×`}
        mark={({ s, x, y, h, color }) => (
          <g>
            <rect x={x(1)} y={y + h / 2 - 1} width={x(s.meet.length) - x(1)} height={2} fill="var(--rule-strong)" rx={1} />
            <rect x={x(s.meet.first)} y={y + 8} width={Math.max(4, x(s.meet.last) - x(s.meet.first))} height={h - 16} fill={color} fillOpacity={0.32} rx={4} />
            <rect x={x(s.meet.wellFirst)} y={y + 8} width={Math.max(4, x(s.meet.wellLast) - x(s.meet.wellFirst))} height={h - 16} fill={color} rx={4} />
          </g>
        )}
        tip={(s) => (
          <>
            <TipHead s={s} />
            <p className="num">Residues {s.meet.first}–{s.meet.last} of {s.meet.length} in the model</p>
            <p className="num">
              {s.meet.models > 1 ? `Residues ${s.meet.wellFirst}–${s.meet.wellLast} placed the same way in all ${s.meet.models} models` : "One model, so every residue counts as placed"}
            </p>
            <p className="num">{s.meet.molecules} molecules in {s.meet.protofilaments} stack{s.meet.protofilaments > 1 ? "s" : ""}</p>
          </>
        )}
      />
      <p className="mt-1 text-right text-xs text-ink-3">× = molecules in the file</p>
    </ChartFigure>
  );
}

export function SequenceStrip({ s }: { s: Structure }) {
  const hydro = new Set(["A", "V", "I", "L", "M", "F", "W", "C"]);
  const charged: Record<string, string> = { D: "acid", E: "acid", K: "base", R: "base" };
  return (
    <div>
      <ol className="flex flex-wrap gap-1" aria-label={`Sequence of the part of ${s.id} in the model`}>
        {s.meet.sequence.split("").map((aa, i) => {
          const n = s.meet.first + i;
          const kind = charged[aa] ?? (hydro.has(aa) ? "oily" : "polar");
          const style =
            kind === "acid"
              ? { background: "var(--brain-mark)", color: "#fff" }
              : kind === "base"
                ? { background: "var(--lab-mark)", color: "#fff" }
                : kind === "oily"
                  ? { background: "var(--surface-2)", color: "var(--ink)" }
                  : { background: "transparent", color: "var(--ink-2)", boxShadow: "inset 0 0 0 1px var(--rule-strong)" };
          return (
            <li key={n} className="flex w-7 flex-col items-center gap-0.5">
              <span className="grid size-7 place-items-center rounded-md font-mono text-[13px] font-semibold" style={style} title={`${aa}${n}`}>
                {aa}
              </span>
              <span className="num text-[10px] text-ink-3">{n % 5 === 0 || n === s.meet.first ? n : "\u00a0"}</span>
            </li>
          );
        })}
      </ol>
      <Legend
        items={[
          { color: "var(--surface-2)", label: "Oily, avoids water" },
          { color: "var(--brain-mark)", label: "Negative charge" },
          { color: "var(--lab-mark)", label: "Positive charge" },
        ]}
      />
    </div>
  );
}

/* ---------- Project 2 ---------- */

export function SpacingChart({ rows }: { rows: Structure[] }) {
  return (
    <ChartFigure
      title="Distance between layers, every fibril"
      legend={
        <Legend items={[...GROUP_LEGEND, { color: "var(--ink-2)", label: "4.7 Å, the classic cross-β spacing", dashed: true }]} />
      }
      caption="Dot: median distance between the same atom in neighbouring layers, across every model in the file. Line: the spread from the lowest to the highest model, for files that hold more than one."
      table={{
        head: ["Fibril", "Median spacing (Å)", "Model range (Å)", "H-bond N–O (Å)", "Models"],
        rows: rows.map((s) => [
          s.id,
          fmt(s.ladder.pooledMedian),
          s.ladder.models > 1 ? `${fmt(s.ladder.minModelMedian)}–${fmt(s.ladder.maxModelMedian)}` : "one model",
          fmt(s.ladder.hbondMedian),
          s.ladder.models,
        ]),
      }}
    >
      <RowChart
        rows={rows}
        domain={[4.4, 5.4]}
        step={0.2}
        axisLabel="Distance between layers (Å)"
        format={(v) => v.toFixed(1)}
        reference={{ value: 4.7, label: "4.7 Å" }}
        right={(s) => fmt(s.ladder.pooledMedian)}
        mark={({ s, x, y, h, color }) => (
          <g>
            {s.ladder.models > 1 && (
              <line x1={x(s.ladder.minModelMedian)} x2={x(s.ladder.maxModelMedian)} y1={y + h / 2} y2={y + h / 2} stroke={color} strokeWidth={2} strokeLinecap="round" />
            )}
            <circle cx={x(s.ladder.pooledMedian)} cy={y + h / 2} r={5.5} fill={color} stroke="var(--surface)" strokeWidth={2} />
          </g>
        )}
        tip={(s) => (
          <>
            <TipHead s={s} />
            <p className="num">Median {fmt(s.ladder.pooledMedian)} Å</p>
            {s.ladder.models > 1 && <p className="num">Models range {fmt(s.ladder.minModelMedian)}–{fmt(s.ladder.maxModelMedian)} Å</p>}
            <p className="num">Hydrogen bonds: N–O {fmt(s.ladder.hbondMedian)} Å</p>
          </>
        )}
      />
    </ChartFigure>
  );
}

type Series = { id: string; color: string; points: [number, number][]; label: string };

export function LineChart({
  series, xLabel, yLabel, xDomain, yDomain, xStep, yStep, xFormat = String, yFormat = (v: number) => v.toFixed(1), tipLabel,
}: {
  series: Series[]; xLabel: string; yLabel: string; xDomain: [number, number]; yDomain: [number, number];
  xStep: number; yStep: number; xFormat?: (v: number) => string; yFormat?: (v: number) => string;
  tipLabel: (x: number) => string;
}) {
  const [ref, width] = useWidth<HTMLDivElement>();
  const [tip, setTip] = useState<Tip>(null);
  const [hx, setHx] = useState<number | null>(null);
  const height = 260;
  const m = { l: 44, r: 16, t: 12, b: 44 };
  const x = linear(xDomain[0], xDomain[1], m.l, width - m.r);
  const y = linear(yDomain[0], yDomain[1], height - m.b, m.t);
  const xs = series[0].points.map((p) => p[0]);

  function onMove(clientX: number, box: DOMRect) {
    const v = x.invert(clientX - box.left);
    const nearest = xs.reduce((a, b) => (Math.abs(b - v) < Math.abs(a - v) ? b : a));
    setHx(nearest);
    setTip({
      x: x(nearest),
      y: m.t + 8,
      content: (
        <>
          <p className="mb-1 font-semibold">{tipLabel(nearest)}</p>
          {series.map((s) => {
            const p = s.points.find((q) => q[0] === nearest);
            return p ? (
              <p key={s.id} className="num flex items-center gap-1.5">
                <span className="inline-block size-2 rounded-full" style={{ background: s.color }} />
                {s.label}: {yFormat(p[1])}
              </p>
            ) : null;
          })}
        </>
      ),
    });
  }

  return (
    <div ref={ref} className="relative">
      <svg
        width={width}
        height={height}
        role="img"
        aria-label={`${yLabel} against ${xLabel}`}
        className="block touch-pan-y"
        onMouseMove={(e) => onMove(e.clientX, e.currentTarget.getBoundingClientRect())}
        onTouchMove={(e) => onMove(e.touches[0].clientX, e.currentTarget.getBoundingClientRect())}
        onMouseLeave={() => { setTip(null); setHx(null); }}
      >
        {ticks(yDomain[0], yDomain[1], yStep).map((t) => (
          <g key={t}>
            <line x1={m.l} x2={width - m.r} y1={y(t)} y2={y(t)} stroke="var(--rule)" />
            <text x={m.l - 8} y={y(t) + 4} textAnchor="end" className="num fill-ink-3 text-[11px]">{yFormat(t)}</text>
          </g>
        ))}
        {ticks(xDomain[0], xDomain[1], xStep).map((t) => (
          <text key={t} x={x(t)} y={height - m.b + 18} textAnchor="middle" className="num fill-ink-3 text-[11px]">{xFormat(t)}</text>
        ))}
        <line x1={m.l} x2={width - m.r} y1={height - m.b} y2={height - m.b} stroke="var(--rule-strong)" />
        <text x={(m.l + width - m.r) / 2} y={height - 6} textAnchor="middle" className="fill-ink-3 text-[11px]">{xLabel}</text>
        <text transform={`translate(12 ${(m.t + height - m.b) / 2}) rotate(-90)`} textAnchor="middle" className="fill-ink-3 text-[11px]">{yLabel}</text>
        {hx !== null && <line x1={x(hx)} x2={x(hx)} y1={m.t} y2={height - m.b} stroke="var(--ink-3)" strokeDasharray="3 3" />}
        {series.map((s) => (
          <g key={s.id}>
            <polyline
              fill="none"
              stroke={s.color}
              strokeWidth={2}
              strokeLinejoin="round"
              strokeLinecap="round"
              points={s.points.map(([a, b]) => `${x(a)},${y(b)}`).join(" ")}
            />
            {s.points.map(([a, b]) => (
              <circle key={a} cx={x(a)} cy={y(b)} r={hx === a ? 5 : 3} fill={s.color} stroke="var(--surface)" strokeWidth={hx === a ? 2 : 1} />
            ))}
          </g>
        ))}
      </svg>
      <Tooltip tip={tip} width={width} />
    </div>
  );
}

export function ResidueSpacingChart({ s }: { s: Structure }) {
  const pts = s.ladder.profile as [number, number][];
  const lo = Math.floor(Math.min(...pts.map((p) => p[1])) * 5) / 5 - 0.2;
  const hi = Math.ceil(Math.max(...pts.map((p) => p[1])) * 5) / 5 + 0.2;
  return (
    <ChartFigure
      title={`Spacing residue by residue, ${s.id}`}
      caption="Each point is one residue: the median distance between its Cα atom and the same atom in the next layer. Every residue holds about the same gap, end to end."
      table={{ head: ["Residue", "Spacing (Å)"], rows: pts.map(([r, v]) => [r, fmt(v)]) }}
    >
      <LineChart
        series={[{ id: s.id, color: `var(--${s.group}-mark)`, points: pts, label: s.id }]}
        xLabel="Residue number"
        yLabel="Spacing (Å)"
        xDomain={[pts[0][0], pts[pts.length - 1][0]]}
        yDomain={[lo, hi]}
        xStep={5}
        yStep={0.2}
        tipLabel={(r) => `Residue ${r}`}
      />
    </ChartFigure>
  );
}

/* ---------- Project 3 ---------- */

export function ClaspMatrix({ rows }: { rows: Structure[] }) {
  const [ref, width] = useWidth<HTMLDivElement>();
  const [tip, setTip] = useState<Tip>(null);
  const kindsTotal = new Map<string, number>();
  rows.forEach((s) => s.clasp.types.forEach((t) => kindsTotal.set(t.kind, (kindsTotal.get(t.kind) ?? 0) + t.perModel)));
  const kinds = [...kindsTotal.entries()].sort((a, b) => (a[0] === "D23–K28" ? -1 : b[0] === "D23–K28" ? 1 : b[1] - a[1])).map(([k]) => k);
  const cell = (s: Structure, k: string) => {
    const ts = s.clasp.types.filter((t) => t.kind === k);
    return { total: ts.reduce((a, t) => a + t.perModel, 0), parts: ts };
  };
  const max = Math.max(...rows.flatMap((s) => kinds.map((k) => cell(s, k).total)));
  const narrow = width < 560;
  const labelW = narrow ? 48 : 64;
  const tail = 64; // room for the last slanted column label
  const colW = Math.max(38, (width - labelW - tail) / kinds.length);
  const rowH = 34;
  const headH = narrow ? 92 : 80;
  const height = headH + rows.length * rowH + 8;
  const rel: Record<string, string> = { within: "inside one molecule", next: "to the next layer", far: "two or more layers away", across: "to the other stack" };

  return (
    <ChartFigure
      title="Which salt bridges hold each fibril"
      legend={groupLegend}
      caption="A salt bridge is a negative side chain within 4 Å of a positive one. Each circle's area shows how many such bridges a model holds; an empty row means no bridge passed the cutoff."
      table={{
        head: ["Fibril", ...kinds],
        rows: rows.map((s) => [s.id, ...kinds.map((k) => (cell(s, k).total ? fmt(cell(s, k).total, 1) : "–"))]),
      }}
    >
      <div ref={ref} className="relative overflow-x-auto" onMouseLeave={() => setTip(null)}>
        <svg width={Math.max(width, labelW + kinds.length * colW + tail)} height={height} role="img" aria-label="Salt bridges per fibril" className="block">
          {kinds.map((k, j) => {
            const cx = labelW + colW * j + colW / 2;
            return (
              <g key={k}>
                <text transform={`translate(${cx + 4} ${headH - 8}) rotate(-50)`} className={`text-[11px] ${k === "D23–K28" ? "fill-ink font-semibold" : "fill-ink-2"}`}>
                  {k}
                </text>
                {k === "D23–K28" && <rect x={labelW + colW * j + 2} y={headH - 2} width={colW - 4} height={rows.length * rowH + 4} rx={10} fill="var(--surface-2)" />}
              </g>
            );
          })}
          {rows.map((s, i) => {
            const cy = headH + i * rowH + rowH / 2;
            return (
              <g key={s.id}>
                <line x1={labelW} x2={labelW + colW * kinds.length} y1={cy} y2={cy} stroke="var(--rule)" />
                <text x={4} y={cy + 4} className="fill-ink font-mono text-[11.5px]">{s.id}</text>
                {kinds.map((k, j) => {
                  const c = cell(s, k);
                  if (!c.total) return null;
                  const r = 3 + 10 * Math.sqrt(c.total / max);
                  const cx = labelW + colW * j + colW / 2;
                  return (
                    <circle
                      key={k}
                      cx={cx}
                      cy={cy}
                      r={r}
                      fill={`var(--${s.group}-mark)`}
                      stroke="var(--surface)"
                      strokeWidth={2}
                      onMouseEnter={() =>
                        setTip({
                          x: cx,
                          y: cy - r,
                          content: (
                            <>
                              <p className="mb-1 font-semibold"><span className="font-mono">{s.id}</span> · {k}</p>
                              {c.parts.map((t) => (
                                <p key={t.relation} className="num">{fmt(t.perModel, 1)} per model, {rel[t.relation]}{t.distance ? ` (${fmt(t.distance, 1)} Å)` : ""}</p>
                              ))}
                            </>
                          ),
                        })
                      }
                      onTouchStart={() => setTip({ x: cx, y: cy - r, content: <p className="num"><span className="font-mono">{s.id}</span> {k}: {fmt(c.total, 1)} per model</p> })}
                    />
                  );
                })}
              </g>
            );
          })}
        </svg>
        <Tooltip tip={tip} width={width} />
      </div>
    </ChartFigure>
  );
}

export function BetweenLayersChart({ rows }: { rows: Structure[] }) {
  return (
    <ChartFigure
      title="How often D23 grips K28 between layers"
      legend={groupLegend}
      caption="Share of layer pairs, across all models, where aspartate 23 sits within 4 Å of lysine 28 on another layer. Each fibril is scored at the layer distance where this happens most: the next layer, except where marked."
      table={{
        head: ["Fibril", "Share of layer pairs", "Layers apart"],
        rows: rows.map((s) => [s.id, pct(s.d23k28Between), s.d23k28LayersApart ?? "–"]),
      }}
    >
      <RowChart
        rows={rows}
        domain={[0, 1]}
        step={0.25}
        axisLabel="Share of layer pairs held by D23–K28"
        format={(v) => `${Math.round(v * 100)}%`}
        right={(s) => pct(s.d23k28Between)}
        mark={({ s, x, y, h, color }) =>
          s.d23k28Between ? (
            <g>
              <rect x={x(0)} y={y + 9} width={Math.max(3, x(s.d23k28Between) - x(0))} height={h - 18} rx={4} fill={color} />
              {s.d23k28LayersApart && s.d23k28LayersApart > 1 && (
                <text x={x(s.d23k28Between) - 8} y={y + h / 2 + 4} textAnchor="end" className="fill-white text-[11px] font-medium">
                  {s.d23k28LayersApart} layers apart
                </text>
              )}
            </g>
          ) : (
            <rect x={x(0)} y={y + h / 2 - 1} width={3} height={2} fill="var(--ink-3)" />
          )
        }
        tip={(s) => (
          <>
            <TipHead s={s} />
            <p className="num">
              {s.d23k28Between
                ? `${pct(s.d23k28Between)} of layer pairs ${s.d23k28LayersApart === 1 ? "next to each other" : `${s.d23k28LayersApart} layers apart`}`
                : "Never between layers"}
            </p>
          </>
        )}
      />
    </ChartFigure>
  );
}

/* ---------- Project 4 ---------- */

export function BetaChart({ rows }: { rows: Structure[] }) {
  return (
    <ChartFigure
      title="How much of each fibril is β-strand"
      legend={
        <Legend items={[...GROUP_LEGEND, { color: "var(--ink-2)", label: "Second check: DSSP hydrogen-bond method" }]} />
      }
      caption="Filled dot: the share of residues whose backbone angles fall in the β-strand region of the Ramachandran plot. Ring: the same residues scored a second way, from their hydrogen-bond pattern (DSSP)."
      table={{
        head: ["Fibril", "Angle method", "DSSP"],
        rows: rows.map((s) => [s.id, pct(s.shape.betaBox), pct(s.shape.dssp)]),
      }}
    >
      <RowChart
        rows={rows}
        domain={[0, 1]}
        step={0.25}
        axisLabel="Share of residues in β-strand shape"
        format={(v) => `${Math.round(v * 100)}%`}
        right={(s) => pct(s.shape.betaBox)}
        mark={({ s, x, y, h, color }) => (
          <g>
            <line x1={x(Math.min(s.shape.betaBox, s.shape.dssp))} x2={x(Math.max(s.shape.betaBox, s.shape.dssp))} y1={y + h / 2} y2={y + h / 2} stroke="var(--rule-strong)" strokeWidth={2} />
            <circle cx={x(s.shape.dssp)} cy={y + h / 2} r={5} fill="var(--surface)" stroke="var(--ink-2)" strokeWidth={1.75} />
            <circle cx={x(s.shape.betaBox)} cy={y + h / 2} r={5.5} fill={color} stroke="var(--surface)" strokeWidth={2} />
          </g>
        )}
        tip={(s) => (
          <>
            <TipHead s={s} />
            <p className="num">Backbone angles: {pct(s.shape.betaBox)}</p>
            <p className="num">DSSP: {pct(s.shape.dssp)}</p>
          </>
        )}
      />
    </ChartFigure>
  );
}

export function Ramachandran({ s }: { s: Structure }) {
  const [ref, width] = useWidth<HTMLDivElement>();
  const size = Math.min(width, 440);
  const m = 40;
  const x = linear(-180, 180, m, size - 12);
  const y = linear(-180, 180, size - m, 12);
  const pts = (s.shape.rama ?? []) as [number, number, number][];
  const inBox = (phi: number, psi: number) => phi >= -180 && phi <= -45 && (psi >= 90 || psi <= -150);
  const mid = pts.filter((p) => p[2] === 1);
  const n = mid.filter((p) => inBox(p[0], p[1])).length;
  return (
    <ChartFigure
      title={`Backbone angles, ${s.id}`}
      caption={`Every residue of model 1, plotted by its two backbone angles (φ, ψ). Coloured: the middle molecule, ${n} of whose ${mid.length} points fall in the shaded β-strand box. Grey: the other molecules.`}
      table={{
        head: ["Molecule", "φ", "ψ", "In β box"],
        rows: pts.map(([a, b, m]) => [m ? "middle" : "other", fmt(a, 0), fmt(b, 0), inBox(a, b) ? "yes" : "no"]),
      }}
    >
      <div ref={ref}>
        <svg width={size} height={size} role="img" aria-label={`Ramachandran plot for ${s.id}`} className="mx-auto block">
          <rect x={x(-180)} y={y(180)} width={x(-45) - x(-180)} height={y(90) - y(180)} fill="var(--surface-2)" />
          <rect x={x(-180)} y={y(-150)} width={x(-45) - x(-180)} height={y(-180) - y(-150)} fill="var(--surface-2)" />
          {ticks(-180, 180, 90).map((t) => (
            <g key={t}>
              <line x1={x(t)} x2={x(t)} y1={y(180)} y2={y(-180)} stroke="var(--rule)" />
              <line x1={x(-180)} x2={x(180)} y1={y(t)} y2={y(t)} stroke="var(--rule)" />
              <text x={x(t)} y={size - m + 16} textAnchor="middle" className="num fill-ink-3 text-[11px]">{t}</text>
              <text x={m - 6} y={y(t) + 4} textAnchor="end" className="num fill-ink-3 text-[11px]">{t}</text>
            </g>
          ))}
          <text x={(m + size) / 2} y={size - 4} textAnchor="middle" className="fill-ink-3 text-[11px]">φ (degrees)</text>
          <text transform={`translate(10 ${size / 2}) rotate(-90)`} textAnchor="middle" className="fill-ink-3 text-[11px]">ψ (degrees)</text>
          <text x={x(-112)} y={y(150) + 4} textAnchor="middle" className="fill-ink-2 text-[11px] font-semibold">β-strand</text>
          {pts.filter((p) => p[2] !== 1).map(([phi, psi], i) => (
            <circle key={`o${i}`} cx={x(phi)} cy={y(psi)} r={2.75} fill="var(--ink-3)" fillOpacity={0.45} />
          ))}
          {mid.map(([phi, psi], i) => (
            <circle key={`m${i}`} cx={x(phi)} cy={y(psi)} r={4.5} fill={`var(--${s.group}-mark)`} stroke="var(--surface)" strokeWidth={1.5} />
          ))}
        </svg>
      </div>
    </ChartFigure>
  );
}

export function FoldHeatmap({ rows }: { rows: Structure[] }) {
  const rmsd = (a: string, b: string) => similarity(a, b)?.rmsd ?? null;
  const [ref, width] = useWidth<HTMLDivElement>();
  const [tip, setTip] = useState<Tip>(null);
  const label = 46;
  const cell = Math.max(22, Math.min(46, Math.floor((width - label - 8) / rows.length)));
  const size = label + cell * rows.length;
  const max = 16;
  // one hue, strong to faint, so "closer" reads the same way in light and dark
  const shade = (v: number) => `color-mix(in oklab, var(--accent) ${Math.round(6 + 88 * (1 - Math.min(v, max) / max))}%, var(--surface))`;
  return (
    <ChartFigure
      title="How alike the folds are"
      caption="Each square compares two stacked layers from two fibrils, laid on top of each other as closely as they go: the stronger the colour, the closer the fold. Closeness is the RMSD of the Cα and Cβ atoms, in Å, over the residues both share. Hover or tap for the number."
      legend={
        <div className="flex items-center gap-2 text-xs text-ink-2">
          <span>Close</span>
          <span className="h-2.5 w-28 rounded-full" style={{ background: `linear-gradient(90deg, ${shade(0)}, ${shade(max)})` }} />
          <span>Far ({max}+ Å)</span>
        </div>
      }
      table={{ head: ["Fibril", ...rows.map((r) => r.id)], rows: rows.map((a) => [a.id, ...rows.map((b) => (a.id === b.id ? "–" : fmt(rmsd(a.id, b.id), 1)))]) }}
    >
      <div ref={ref} className="relative overflow-x-auto" onMouseLeave={() => setTip(null)}>
        <svg width={size + 4} height={size + 4} role="img" aria-label="Fold similarity heatmap" className="block">
          {rows.map((r, i) => (
            <g key={r.id}>
              <text x={label - 6} y={label + i * cell + cell / 2 + 4} textAnchor="end" className="fill-ink font-mono text-[10.5px]">{r.id}</text>
              <text transform={`translate(${label + i * cell + cell / 2 + 4} ${label - 6}) rotate(-60)`} className="fill-ink font-mono text-[10.5px]">{r.id}</text>
              <rect x={label - 3} y={label + i * cell + cell / 2 - 2} width={3} height={4} fill={`var(--${r.group}-mark)`} />
            </g>
          ))}
          {rows.map((a, i) =>
            rows.map((b, j) => {
              const v = a.id === b.id ? 0 : rmsd(a.id, b.id);
              const cx = label + j * cell;
              const cy = label + i * cell;
              return (
                <rect
                  key={`${a.id}${b.id}`}
                  x={cx + 1}
                  y={cy + 1}
                  width={cell - 2}
                  height={cell - 2}
                  rx={3}
                  fill={a.id === b.id ? "var(--surface-2)" : v === null ? "transparent" : shade(v)}
                  onMouseEnter={() =>
                    a.id !== b.id &&
                    setTip({ x: cx + cell / 2, y: cy, content: <p className="num"><span className="font-mono">{a.id}</span> vs <span className="font-mono">{b.id}</span>: {fmt(v, 1)} Å</p> })
                  }
                  onTouchStart={() =>
                    a.id !== b.id &&
                    setTip({ x: cx + cell / 2, y: cy, content: <p className="num"><span className="font-mono">{a.id}</span> vs <span className="font-mono">{b.id}</span>: {fmt(v, 1)} Å</p> })
                  }
                />
              );
            }),
          )}
        </svg>
        <Tooltip tip={tip} width={width} />
      </div>
    </ChartFigure>
  );
}

/* ---------- Project 5 ---------- */

export function OffsetChart({ rows, initial }: { rows: Structure[]; initial: string }) {
  const [id, setId] = useState(initial);
  const s = rows.find((r) => r.id === id)!;
  const pts = s.control.profile as [number, number][];
  return (
    <ChartFigure
      title="Slide one layer against the next"
      caption="Offset 0 compares each residue with the same residue in the next layer. Offset 1 compares it with the residue one step along, and so on. A real in-register stack has a sharp dip at 0, and every fibril here does."
      table={{ head: ["Offset", "Median distance (Å)"], rows: pts.map(([k, v]) => [k > 0 ? `+${k}` : k, fmt(v)]) }}
    >
      <div className="mb-4 flex flex-wrap gap-1.5" role="radiogroup" aria-label="Choose a fibril">
        {rows.map((r) => (
          <button
            key={r.id}
            type="button"
            role="radio"
            aria-checked={r.id === id}
            onClick={() => setId(r.id)}
            className={`flex items-center gap-1.5 rounded-full border px-2.5 py-1 font-mono text-xs transition-colors ${
              r.id === id ? "border-ink bg-ink text-ground" : "border-rule text-ink-2 hover:bg-surface-2"
            }`}
          >
            <span className="size-2 rounded-full" style={{ background: `var(--${r.group}-mark)` }} aria-hidden="true" />
            {r.id}
          </button>
        ))}
      </div>
      <LineChart
        series={[{ id: s.id, color: `var(--${s.group}-mark)`, points: pts, label: s.id }]}
        xLabel="Residue offset between neighbouring layers"
        yLabel="Median distance (Å)"
        xDomain={[-6, 6]}
        yDomain={[0, 24]}
        xStep={1}
        yStep={4}
        xFormat={(v) => (v > 0 ? `+${v}` : String(v))}
        yFormat={(v) => v.toFixed(0)}
        tipLabel={(k) => (k === 0 ? "Same residue (offset 0)" : `Offset ${k > 0 ? "+" : ""}${k}`)}
      />
    </ChartFigure>
  );
}

export function MatchedChart({ rows }: { rows: Structure[] }) {
  const top = Math.ceil(Math.max(...rows.map((s) => s.control.mismatched)) / 5) * 5;
  return (
    <ChartFigure
      title="Matched pairs against mismatched pairs"
      legend={<Legend items={[...GROUP_LEGEND, { color: "var(--ink-3)", label: "Mismatched pairs, the control" }]} />}
      caption="Coloured dot: average distance between a residue and the same residue in the next layer. Grey dot: the average over every other pairing between those two layers. The gap is the signal."
      table={{
        head: ["Fibril", "Matched (Å)", "Mismatched (Å)", "H-bonds in register"],
        rows: rows.map((s) => [s.id, fmt(s.control.matched), fmt(s.control.mismatched, 1), pct(s.control.hbondShareM1)]),
      }}
    >
      <RowChart
        rows={rows}
        domain={[0, top]}
        step={5}
        axisLabel="Average distance between layers (Å)"
        format={(v) => String(v)}
        right={(s) => `${fmt(s.control.mismatched / s.control.matched, 1)}×`}
        mark={({ s, x, y, h, color }) => (
          <g>
            <line x1={x(s.control.matched)} x2={x(s.control.mismatched)} y1={y + h / 2} y2={y + h / 2} stroke="var(--rule-strong)" strokeWidth={2} />
            <circle cx={x(s.control.mismatched)} cy={y + h / 2} r={5} fill="var(--ink-3)" stroke="var(--surface)" strokeWidth={2} />
            <circle cx={x(s.control.matched)} cy={y + h / 2} r={5.5} fill={color} stroke="var(--surface)" strokeWidth={2} />
          </g>
        )}
        tip={(s) => (
          <>
            <TipHead s={s} />
            <p className="num">Matched: {fmt(s.control.matched)} Å</p>
            <p className="num">Mismatched: {fmt(s.control.mismatched, 1)} Å</p>
            <p className="num">{pct(s.control.hbondShareM1)} of backbone H-bonds in register</p>
          </>
        )}
      />
      <p className="mt-1 text-right text-xs text-ink-3">× = how many times farther the mismatched pairs sit</p>
    </ChartFigure>
  );
}
