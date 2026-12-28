/** Wordmark: three stacked strands, the layers of a fibril. */
export function LogoMark({ className = "" }: { className?: string }) {
  return (
    <svg viewBox="0 0 24 24" aria-hidden="true" className={className}>
      <rect x="3" y="4.5" width="15" height="3.2" rx="1.6" fill="currentColor" opacity="0.45" />
      <rect x="4.5" y="10.4" width="15" height="3.2" rx="1.6" fill="currentColor" opacity="0.7" />
      <rect x="6" y="16.3" width="15" height="3.2" rx="1.6" fill="var(--brain-mark)" />
    </svg>
  );
}

export function Wordmark() {
  return (
    <span className="flex items-center gap-2 text-ink">
      <LogoMark className="size-6 text-lab" />
      <span className="heading text-[1.125rem]">ClearPlaque</span>
    </span>
  );
}
