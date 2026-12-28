import type { Structure } from "@/lib/site";

/** One layer of a fibril seen straight down its long axis, drawn from real Cα positions. */
export function CrossSection({ s, size = 160, scale = 45, title }: { s: Structure; size?: number; scale?: number; title?: string }) {
  const h = size * 0.78;
  const k = size / (2 * scale);
  return (
    <svg viewBox={`${-size / 2} ${-h / 2} ${size} ${h}`} width="100%" role="img" aria-label={title ?? `Cross-section of ${s.id}`} className="block">
      {s.shape.crossSection.map((layer) => {
        const pts = layer.xy.map(([x, y]) => `${(x * k).toFixed(1)},${(-y * k).toFixed(1)}`).join(" ");
        const [x0, y0] = layer.xy[0];
        return (
          <g key={layer.chain}>
            <polyline points={pts} fill="none" stroke={`var(--${s.group}-mark)`} strokeWidth={2.2} strokeLinejoin="round" strokeLinecap="round" />
            <circle cx={x0 * k} cy={-y0 * k} r={2.6} fill={`var(--${s.group}-mark)`} />
          </g>
        );
      })}
    </svg>
  );
}
