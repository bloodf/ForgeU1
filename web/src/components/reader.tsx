"use client";

import Link from "next/link";
import {
  BookOpen,
  Camera,
  Check,
  ChevronRight,
  CodeXml,
  Copy,
  Disc3,
  List,
  PanelLeft,
  RefreshCcw,
  Search,
  Settings2,
  SquareTerminal,
  X,
} from "lucide-react";
import { useMessages } from "@/components/messages";
import { docUrl } from "@/lib/site";
import { useEffect, useRef, useState } from "react";
import type { Heading, GuideGroup } from "@/lib/docs";
import type { Locale } from "@/lib/i18n";

export function CategoryIcon({ category }: { category: GuideGroup["category"] }) {
  const Icon = {
    start: BookOpen,
    updates: RefreshCcw,
    tweaks: Settings2,
    filament: Disc3,
    access: Camera,
    design: CodeXml,
  }[category];
  return <Icon size={18} aria-hidden="true" />;
}

export function CodeBlock({ language, children }: { language: string; children: React.ReactNode }) {
  const m = useMessages();
  const pre = useRef<HTMLPreElement>(null);
  const [state, setState] = useState(m.copy);
  async function copy() {
    try {
      await navigator.clipboard.writeText(pre.current?.textContent ?? "");
      setState(m.copied);
    } catch {
      setState(m.copyError);
    }
    setTimeout(() => setState(m.copy), 2200);
  }
  return (
    <div className="sample">
      <div className="sample-bar">
        <span>
          <SquareTerminal size={16} />
          {language}
        </span>
        <button onClick={copy} aria-live="polite">
          {state === m.copied ? <Check size={14} /> : <Copy size={14} />}
          {state}
        </button>
      </div>
      <pre ref={pre}>{children}</pre>
    </div>
  );
}

export function Contents({ headings }: { headings: Heading[] }) {
  const m = useMessages();
  const [active, setActive] = useState("");
  const nav = useRef<HTMLElement>(null);
  useEffect(() => {
    const nodes = headings.map((h) => document.getElementById(h.id));
    function update() {
      const visible = nodes.filter((node) => node && node.getBoundingClientRect().top <= 150);
      setActive(visible.at(-1)?.id ?? "");
    }
    update();
    window.addEventListener("scroll", update, { passive: true });
    window.addEventListener("resize", update);
    return () => {
      window.removeEventListener("scroll", update);
      window.removeEventListener("resize", update);
    };
  }, [headings]);
  useEffect(() => {
    const current = nav.current?.querySelector<HTMLElement>("[aria-current]");
    if (current && nav.current) {
      const box = nav.current.getBoundingClientRect();
      const row = current.getBoundingClientRect();
      if (row.top < box.top || row.bottom > box.bottom)
        nav.current.scrollTop += row.top - box.top - box.height / 2;
    }
  }, [active]);
  if (!headings.length) return null;
  return (
    <nav className="article-toc panel" ref={nav} aria-label={m.contents}>
      <strong>
        <List size={16} /> {m.contents}
      </strong>
      {headings.map((h) => (
        <a
          key={h.id}
          href={"#" + h.id}
          aria-current={active === h.id ? "location" : undefined}
          style={{ paddingInlineStart: 12 * (h.level - 1) }}
        >
          {h.text}
        </a>
      ))}
    </nav>
  );
}

export function Sidebar({ groups, slug, locale }: { groups: GuideGroup[]; slug: string; locale: Locale }) {
  const m = useMessages();
  const [open, setOpen] = useState(false);
  const [query, setQuery] = useState("");
  const nav = useRef<HTMLElement>(null);
  const toggle = useRef<HTMLButtonElement>(null);
  const term = query.trim().toLowerCase();
  const filtered = groups
    .map(({ category, label, guides }) => ({
      category,
      label,
      guides: guides.filter((guide) =>
        [label, category, guide.title, guide.slug, guide.excerpt].some((value) =>
          value.toLowerCase().includes(term),
        ),
      ),
    }))
    .filter((group) => group.guides.length);

  useEffect(() => {
    const link = nav.current?.querySelector<HTMLElement>("[aria-current]");
    if (nav.current && link && !term) {
      nav.current.scrollTop = link.offsetTop - nav.current.clientHeight / 2;
    }
  }, [open, term]);

  return (
    <aside
      className="docs-side panel"
      data-open={open}
      onKeyDown={(e) => {
        if (e.key === "Escape" && open) {
          setOpen(false);
          toggle.current?.focus();
        }
      }}
    >
      <button
        className="docs-toggle"
        ref={toggle}
        onClick={() => setOpen(!open)}
        aria-expanded={open}
        aria-controls="guide-browser"
      >
        {open ? <X size={17} /> : <PanelLeft size={17} />} {m.documentation}
      </button>
      <div id="guide-browser">
        <label className="filter-guides">
          <Search size={16} />
          <input
            type="search"
            aria-label={m.filter}
            placeholder={m.filter}
            value={query}
            onChange={(e) => setQuery(e.target.value)}
          />
        </label>
        <nav aria-label={m.documentation} ref={nav}>
          {!filtered.length && <p role="status">{m.noGuides}</p>}
          {filtered.map(({ category, label, guides }) => (
            <details
              key={category + Boolean(term)}
              open={Boolean(term) || category === "start" || guides.some((guide) => guide.slug === slug)}
            >
              <summary>
                <CategoryIcon category={category} />
                <span>{label}</span>
                <span className="guide-count">{guides.length}</span>
                <ChevronRight size={14} />
              </summary>
              {guides.map((guide) => (
                <Link
                  href={docUrl(guide.slug, locale)}
                  key={guide.slug}
                  aria-current={guide.slug === slug ? "page" : undefined}
                  onClick={() => setOpen(false)}
                >
                  {guide.title}
                </Link>
              ))}
            </details>
          ))}
        </nav>
      </div>
    </aside>
  );
}
