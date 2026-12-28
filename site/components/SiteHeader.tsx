"use client";

import { ChevronDown, Menu, X } from "lucide-react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useRef, useState } from "react";

import { Wordmark } from "@/components/Logo";
import { ThemeToggle } from "@/components/ThemeToggle";
import { projects } from "@/lib/projects";

function GitHubIcon() {
  return (
    <svg viewBox="0 0 24 24" aria-hidden="true" className="size-[18px]" fill="currentColor">
      <path d="M12 .5a11.5 11.5 0 0 0-3.64 22.41c.58.11.79-.25.79-.56v-2c-3.2.7-3.88-1.37-3.88-1.37-.53-1.33-1.28-1.69-1.28-1.69-1.05-.72.08-.7.08-.7 1.16.08 1.77 1.19 1.77 1.19 1.03 1.77 2.7 1.26 3.36.96.1-.75.4-1.26.73-1.55-2.55-.29-5.24-1.28-5.24-5.69 0-1.26.45-2.29 1.19-3.1-.12-.29-.52-1.46.11-3.05 0 0 .97-.31 3.17 1.18a11 11 0 0 1 5.77 0c2.2-1.49 3.17-1.18 3.17-1.18.63 1.59.23 2.76.11 3.05.74.81 1.19 1.84 1.19 3.1 0 4.42-2.7 5.4-5.26 5.68.41.36.78 1.06.78 2.14v3.17c0 .31.21.68.8.56A11.5 11.5 0 0 0 12 .5Z" />
    </svg>
  );
}

export function SiteHeader() {
  const pathname = usePathname();
  const [open, setOpen] = useState(false); // mobile sheet
  const [menu, setMenu] = useState(false); // desktop projects menu
  const [scrolled, setScrolled] = useState(false);
  const menuRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect -- close menus after navigating
    setOpen(false);
    setMenu(false);
  }, [pathname]);

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 8);
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  useEffect(() => {
    if (!menu && !open) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        setMenu(false);
        setOpen(false);
      }
    };
    const onClick = (e: MouseEvent) => {
      if (menu && menuRef.current && !menuRef.current.contains(e.target as Node)) setMenu(false);
    };
    document.addEventListener("keydown", onKey);
    document.addEventListener("mousedown", onClick);
    return () => {
      document.removeEventListener("keydown", onKey);
      document.removeEventListener("mousedown", onClick);
    };
  }, [menu, open]);

  useEffect(() => {
    document.body.style.overflow = open ? "hidden" : "";
  }, [open]);

  const navLink = "rounded-full px-3 py-2 text-sm font-medium text-ink-2 transition-colors hover:bg-surface-2 hover:text-ink";

  return (
    <header
      className={`sticky top-0 z-50 border-b transition-colors duration-300 ${
        scrolled || open ? "border-rule bg-ground" : "border-transparent bg-ground/0"
      }`}
    >
      <a href="#main" className="sr-only focus:not-sr-only focus:absolute focus:left-4 focus:top-3 focus:z-50 focus:rounded-md focus:bg-surface focus:px-3 focus:py-2">
        Skip to content
      </a>
      <div className="mx-auto flex h-16 max-w-[1240px] items-center justify-between px-5 sm:px-8">
        <Link href="/" aria-label="ClearPlaque home" className="rounded-md">
          <Wordmark />
        </Link>

        <nav aria-label="Main" className="hidden items-center gap-1 md:flex">
          <div className="relative" ref={menuRef}>
            <button
              type="button"
              className={`${navLink} flex items-center gap-1`}
              aria-expanded={menu}
              aria-controls="projects-menu"
              onClick={() => setMenu((m) => !m)}
            >
              Projects <ChevronDown size={15} className={`transition-transform ${menu ? "rotate-180" : ""}`} />
            </button>
            {menu && (
              <div
                id="projects-menu"
                className="absolute left-1/2 top-12 w-[22rem] -translate-x-1/2 rounded-2xl border border-rule bg-surface p-2"
                style={{ boxShadow: "var(--shadow)" }}
              >
                <ul>
                  {projects.map((p) => (
                    <li key={p.slug}>
                      <Link
                        href={`/projects/${p.slug}/`}
                        className="flex items-baseline gap-3 rounded-xl px-3 py-2.5 transition-colors hover:bg-surface-2"
                        aria-current={pathname?.startsWith(`/projects/${p.slug}`) ? "page" : undefined}
                      >
                        <span className="num w-5 text-xs font-semibold text-ink-3">{p.n}</span>
                        <span>
                          <span className="block font-medium text-ink">{p.title}</span>
                          <span className="block text-xs text-ink-3">{p.question}</span>
                        </span>
                      </Link>
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>
          <Link href="/#fibrils" className={navLink}>
            The 11 fibrils
          </Link>
          <Link href="/about/" className={navLink} aria-current={pathname?.startsWith("/about") ? "page" : undefined}>
            About
          </Link>
          <span className="mx-1 h-5 w-px bg-rule" aria-hidden="true" />
          <a href="https://github.com/aaryavvatts-lab/clearplaque" className="grid size-10 place-items-center rounded-full text-ink-2 transition-colors hover:bg-surface-2 hover:text-ink" aria-label="Code on GitHub">
            <GitHubIcon />
          </a>
          <ThemeToggle />
        </nav>

        <div className="flex items-center gap-1 md:hidden">
          <ThemeToggle />
          <button
            type="button"
            className="grid size-10 place-items-center rounded-full text-ink transition-colors hover:bg-surface-2"
            aria-expanded={open}
            aria-controls="mobile-nav"
            aria-label={open ? "Close menu" : "Open menu"}
            onClick={() => setOpen((o) => !o)}
          >
            {open ? <X size={20} /> : <Menu size={20} />}
          </button>
        </div>
      </div>

      {open && (
        <nav id="mobile-nav" aria-label="Main" className="h-[calc(100dvh-4rem)] overflow-y-auto border-t border-rule bg-ground px-5 pb-10 pt-4 md:hidden">
          <p className="label mb-2">The five projects</p>
          <ul className="mb-6 divide-y divide-rule border-y border-rule">
            {projects.map((p) => (
              <li key={p.slug}>
                <Link href={`/projects/${p.slug}/`} className="flex items-baseline gap-3 py-3.5">
                  <span className="num w-5 text-sm font-semibold text-ink-3">{p.n}</span>
                  <span className="text-lg font-medium">{p.title}</span>
                </Link>
              </li>
            ))}
          </ul>
          <ul className="space-y-1 text-lg font-medium">
            <li><Link href="/" className="block py-2">Home</Link></li>
            <li><Link href="/#fibrils" className="block py-2" onClick={() => setOpen(false)}>The 11 fibrils</Link></li>
            <li><Link href="/about/" className="block py-2">About and methods</Link></li>
            <li><a href="https://github.com/aaryavvatts-lab/clearplaque" className="block py-2">Code on GitHub</a></li>
          </ul>
        </nav>
      )}
    </header>
  );
}
