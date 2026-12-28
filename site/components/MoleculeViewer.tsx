"use client";
/* eslint-disable @typescript-eslint/no-explicit-any -- 3Dmol objects are loosely typed */

import { useEffect, useRef, useState } from "react";

import type { Group } from "@/lib/site";

export type ViewMode = "layers" | "ladder" | "clasp";

type Props = {
  pdbId: string;
  group: Group;
  stacks: string[][];
  mode?: ViewMode;
  /** reveal the layers one by one, bottom to top */
  assemble?: boolean;
  /** residue whose matching atoms are joined across layers in "ladder" mode */
  ladderResidue?: number;
  label: string;
  className?: string;
  onProgress?: (shown: number, total: number) => void;
};

type XYZ = { x: number; y: number; z: number };

const css = (name: string) => getComputedStyle(document.documentElement).getPropertyValue(name).trim();

function mix(a: string, b: string, t: number) {
  const pa = parseInt(a.slice(1), 16);
  const pb = parseInt(b.slice(1), 16);
  const ch = (s: number) => [(s >> 16) & 255, (s >> 8) & 255, s & 255];
  const [ar, ag, ab] = ch(pa);
  const [br, bg, bb] = ch(pb);
  const c = (x: number, y: number) => Math.round(x + (y - x) * t);
  return `#${((1 << 24) | (c(ar, br) << 16) | (c(ag, bg) << 8) | c(ab, bb)).toString(16).slice(1)}`;
}

const sub = (a: XYZ, b: XYZ): XYZ => ({ x: a.x - b.x, y: a.y - b.y, z: a.z - b.z });
const dot = (a: XYZ, b: XYZ) => a.x * b.x + a.y * b.y + a.z * b.z;
const cross = (a: XYZ, b: XYZ): XYZ => ({ x: a.y * b.z - a.z * b.y, y: a.z * b.x - a.x * b.z, z: a.x * b.y - a.y * b.x });
const norm = (a: XYZ): XYZ => {
  const l = Math.hypot(a.x, a.y, a.z) || 1;
  return { x: a.x / l, y: a.y / l, z: a.z / l };
};
const dist = (a: XYZ, b: XYZ) => Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z);

/** Turn the model so its long axis points up the screen and the layers read as rungs. */
function standUp(model: any, stack: string[]) {
  const atoms: any[] = model.selectedAtoms({});
  const centre = (chain: string) => {
    const ca = atoms.filter((a) => a.chain === chain && a.atom === "CA");
    const n = ca.length || 1;
    return { x: ca.reduce((s, a) => s + a.x, 0) / n, y: ca.reduce((s, a) => s + a.y, 0) / n, z: ca.reduce((s, a) => s + a.z, 0) / n };
  };
  let axis: XYZ = { x: 0, y: 0, z: 0 };
  for (let i = 1; i < stack.length; i++) {
    const s = sub(centre(stack[i]), centre(stack[i - 1]));
    axis = { x: axis.x + s.x, y: axis.y + s.y, z: axis.z + s.z };
  }
  const up = norm(axis);
  const helper = Math.abs(up.x) < 0.9 ? { x: 1, y: 0, z: 0 } : { x: 0, y: 0, z: 1 };
  const right = norm(cross(helper, up));
  const front = cross(right, up);
  const all = atoms.length;
  const c = atoms.reduce((s, a) => ({ x: s.x + a.x / all, y: s.y + a.y / all, z: s.z + a.z / all }), { x: 0, y: 0, z: 0 });
  for (const a of atoms) {
    const p = sub(a, c);
    const x = dot(p, right), y = dot(p, up), z = dot(p, front);
    a.x = x; a.y = y; a.z = z;
  }
}

export function MoleculeViewer({ pdbId, group, stacks, mode = "layers", assemble = false, ladderResidue = 30, label, className = "", onProgress }: Props) {
  const host = useRef<HTMLDivElement>(null);
  const [state, setState] = useState<"loading" | "ready" | "error">("loading");
  const progress = useRef(onProgress);
  useEffect(() => {
    progress.current = onProgress;
  }, [onProgress]);

  useEffect(() => {
    let cancelled = false;
    let viewer: any = null;
    let timers: number[] = [];
    let io: IntersectionObserver | null = null;
    let onTheme: (() => void) | null = null;
    let onResize: (() => void) | null = null;
    const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
    const el = host.current;
    const order: string[] = [];
    const depth = Math.max(...stacks.map((s) => s.length));
    for (let i = 0; i < depth; i++) for (const s of stacks) if (s[i]) order.push(s[i]);

    (async () => {
      try {
        const [$3Dmol, pdb] = await Promise.all([
          import("3dmol"),
          fetch(`/structures/${pdbId}.pdb`).then((r) => {
            if (!r.ok) throw new Error(String(r.status));
            return r.text();
          }),
        ]);
        if (cancelled || !host.current) return;
        viewer = ($3Dmol as any).createViewer(host.current, {
          backgroundAlpha: 0,
          backgroundColor: "white",
          antialias: true,
          cartoonQuality: 7,
          lowerZoomLimit: 20,
          upperZoomLimit: 400,
        });
        const model = viewer.addModel(pdb, "pdb");
        standUp(model, stacks[0]);

        const paint = (visible: Set<string>) => {
          const base = css(`--${group}-mark`) || "#257de0";
          const pale = css("--surface") || "#ffffff";
          viewer.removeAllShapes();
          viewer.removeAllLabels();
          model.setStyle({}, {});
          stacks.forEach((stack) => {
            stack.forEach((chain, i) => {
              if (!visible.has(chain)) return;
              const t = stack.length > 1 ? i / (stack.length - 1) : 0;
              const color = mode === "layers" ? mix(base, pale, 0.08 + 0.42 * (1 - t)) : mix(base, pale, 0.55);
              model.setStyle({ chain }, { cartoon: { color, arrows: true, thickness: 0.5, opacity: mode === "layers" ? 1 : 0.9 } });
            });
          });
          const atoms: any[] = model.selectedAtoms({});
          const find = (chain: string, resi: number, names: string[]) =>
            atoms.filter((a) => a.chain === chain && a.resi === resi && names.includes(a.atom));

          if (mode === "ladder") {
            const stack = stacks[0];
            const ink = css("--ink") || "#0c161b";
            for (let i = 1; i < stack.length; i++) {
              const [a] = find(stack[i - 1], ladderResidue, ["CA"]);
              const [b] = find(stack[i], ladderResidue, ["CA"]);
              if (!a || !b || !visible.has(stack[i])) continue;
              viewer.addCylinder({ start: a, end: b, radius: 0.16, color: ink, dashed: true, dashLength: 0.35, gapLength: 0.25, fromCap: 1, toCap: 1 });
              viewer.addSphere({ center: a, radius: 0.45, color: ink });
              viewer.addSphere({ center: b, radius: 0.45, color: ink });
              if (i === Math.ceil(stack.length / 2)) {
                viewer.addLabel(`${dist(a, b).toFixed(1)} Å`, {
                  position: { x: (a.x + b.x) / 2 + 2.2, y: (a.y + b.y) / 2, z: (a.z + b.z) / 2 },
                  backgroundColor: css("--surface") || "#fff", backgroundOpacity: 0.92, fontColor: ink, fontSize: 13,
                  borderThickness: 0, inFront: true,
                });
              }
            }
          }

          if (mode === "clasp") {
            const acid = css("--brain-mark") || "#f47230";
            const basic = css("--lab-mark") || "#257de0";
            for (const stack of stacks) {
              for (const chain of stack) {
                if (!visible.has(chain)) continue;
                // third argument true adds the sticks on top of the ribbon instead of replacing it
                model.setStyle({ chain, resi: 23, atom: ["CA", "CB", "CG", "OD1", "OD2"] }, { stick: { color: acid, radius: 0.32 } }, true);
                model.setStyle({ chain, resi: 28, atom: ["CA", "CB", "CG", "CD", "CE", "NZ"] }, { stick: { color: basic, radius: 0.32 } }, true);
              }
              for (let i = 0; i < stack.length; i++) {
                for (let j = 0; j < stack.length; j++) {
                  const os = find(stack[i], 23, ["OD1", "OD2"]);
                  const [nz] = find(stack[j], 28, ["NZ"]);
                  if (!nz || !os.length || !visible.has(stack[i]) || !visible.has(stack[j])) continue;
                  const o = os.reduce((m, x) => (dist(x, nz) < dist(m, nz) ? x : m));
                  if (dist(o, nz) <= 4.0) {
                    viewer.addCylinder({ start: o, end: nz, radius: 0.12, color: css("--ink") || "#0c161b", dashed: true, dashLength: 0.25, gapLength: 0.2 });
                  }
                }
              }
            }
          }
          viewer.render();
        };

        const visible = new Set<string>(assemble && !reduce ? [] : order);
        paint(visible);
        viewer.zoomTo({}, 0);
        viewer.zoom(mode === "layers" ? 1.05 : 1.15, 0);
        viewer.rotate(-18, "x", 0);
        viewer.render();
        setState("ready");
        progress.current?.(visible.size, order.length);

        if (assemble && !reduce) {
          order.forEach((chain, k) => {
            timers.push(window.setTimeout(() => {
              visible.add(chain);
              paint(visible);
              progress.current?.(visible.size, order.length);
            }, 420 + k * Math.max(110, 900 / order.length)));
          });
        }

        if (!reduce) {
          io = new IntersectionObserver(([e]) => viewer?.spin(e.isIntersecting ? "y" : false, 0.35), { threshold: 0.05 });
          io.observe(host.current);
        }
        onTheme = () => paint(visible);
        window.addEventListener("themechange", onTheme);
        onResize = () => viewer?.resize();
        window.addEventListener("resize", onResize);
      } catch (err) {
        console.warn("3D view failed", err);
        if (!cancelled) setState("error");
      }
    })();

    return () => {
      cancelled = true;
      timers.forEach(clearTimeout);
      timers = [];
      io?.disconnect();
      if (onTheme) window.removeEventListener("themechange", onTheme);
      if (onResize) window.removeEventListener("resize", onResize);
      try {
        viewer?.spin(false);
        viewer?.clear();
      } catch {}
      if (el) el.innerHTML = "";
    };
  }, [pdbId, group, stacks, mode, assemble, ladderResidue]);

  return (
    <div className={className.includes("absolute") ? className : `relative ${className}`} role="img" aria-label={label}>
      <div ref={host} className="absolute inset-0 touch-pan-y" />
      {state === "loading" && (
        <div className="absolute inset-0 grid place-items-center" aria-hidden="true">
          <div className="flex flex-col items-center gap-2">
            {[0, 1, 2, 3].map((i) => (
              <span key={i} className="h-1.5 w-24 animate-pulse rounded-full bg-surface-2" style={{ animationDelay: `${i * 120}ms`, marginLeft: i * 6 }} />
            ))}
          </div>
        </div>
      )}
      {state === "error" && (
        <div className="absolute inset-0 grid place-items-center p-6 text-center text-sm text-ink-2">
          The 3D view could not start in this browser. Every number on this page still comes from the same structure file.
        </div>
      )}
    </div>
  );
}
