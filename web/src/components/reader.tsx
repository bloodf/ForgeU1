"use client";

import { Check, Copy, PanelLeft, X } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import type { Heading } from "@/lib/docs";

export function CodeBlock({ children }: { children: React.ReactNode }) {
  const pre = useRef<HTMLPreElement>(null);
  const [state, setState] = useState("Copy");
  async function copy() {
    try {
      await navigator.clipboard.writeText(pre.current?.textContent ?? "");
      setState("Copied");
    } catch {
      setState("Select text to copy");
    }
    setTimeout(() => setState("Copy"), 2200);
  }
  return (
    <div className="sample">
      <button onClick={copy} aria-live="polite">
        {state === "Copied" ? <Check size={14} /> : <Copy size={14} />}
        {state}
      </button>
      <pre ref={pre}>{children}</pre>
    </div>
  );
}

export function Contents({ headings }: { headings: Heading[] }) {
  const [active, setActive] = useState("");
  const nav = useRef<HTMLElement>(null);
  useEffect(() => {
    const nodes = headings.map((h) => document.getElementById(h.id));
    function update() {
      const visible = nodes.filter((node) => node && node.getBoundingClientRect().top <= 128);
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
    <nav className="article-toc" ref={nav} aria-label="On this page">
      <strong>On this page</strong>
      {headings.map((h) => (
        <a
          key={h.id}
          href={"#" + h.id}
          aria-current={active === h.id ? "location" : undefined}
          style={{ paddingLeft: 12 * (h.level - 1) }}
        >
          {h.text}
        </a>
      ))}
    </nav>
  );
}

export function Sidebar({ children }: { children: React.ReactNode }) {
  const [open, setOpen] = useState(false);
  const side = useRef<HTMLElement>(null);
  useEffect(() => {
    const link = side.current?.querySelector<HTMLElement>("[aria-current]");
    if (side.current && link) side.current.scrollTop = link.offsetTop - side.current.clientHeight / 2;
  }, [open]);
  return (
    <aside className="docs-side" ref={side} data-open={open}>
      <button className="docs-toggle" onClick={() => setOpen(!open)} aria-expanded={open}>
        {open ? <X size={16} /> : <PanelLeft size={16} />} Documentation
      </button>
      <nav
        aria-label="Documentation"
        onClick={(e) => {
          if ((e.target as HTMLElement).closest("a")) setOpen(false);
        }}
      >
        {children}
      </nav>
    </aside>
  );
}
