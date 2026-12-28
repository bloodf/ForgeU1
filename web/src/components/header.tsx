"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { ArrowUpRight, FileText, Hash, Languages, Menu, Moon, Search, Sun, X } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import type { SearchItem } from "@/lib/docs";
import { useMessages } from "@/components/messages";
import { docUrl, releases, repo } from "@/lib/site";
import { isLocale, localeNames, locales, localizedPath, type Locale } from "@/lib/i18n";

export function Brand({ locale = "en-GB" }: { locale?: Locale }) {
  return (
    <Link href={localizedPath("/", locale)} className="brand inline-flex items-center gap-2">
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img src="/forge.svg" alt="" width={32} height={32} />
      ForgeU1
    </Link>
  );
}

function toggleTheme() {
  const root = document.documentElement;
  root.dataset.theme = root.dataset.theme === "light" ? "dark" : "light";
  try {
    localStorage.setItem("theme", root.dataset.theme);
  } catch {
    /* Storage is optional. */
  }
}

function results(index: SearchItem[], query: string, locale: Locale) {
  const term = query.toLowerCase().trim();
  const matches = (s: string) => s.toLowerCase().includes(term);
  return index
    .flatMap(({ title, slug, categoryLabel, category, excerpt, headings }) => {
      const url = docUrl(slug, locale);
      const items = [];
      const titleMatch = matches(title) || matches(slug);
      if (titleMatch || matches(categoryLabel) || matches(category) || matches(excerpt)) {
        items.push({ url, text: title, context: categoryLabel, score: titleMatch ? 0 : 2 });
      }
      if (term) {
        for (const h of headings) {
          if (h.level > 1 && (matches(h.text) || matches(h.id))) {
            items.push({ url: url + "#" + h.id, text: h.text, context: title, score: 1 });
          }
        }
      }
      return items;
    })
    .sort((a, b) => a.score - b.score);
}

const searchEvent = "forge:search";

export function SearchDocs() {
  const m = useMessages();
  return (
    <button
      className="btn"
      aria-haspopup="dialog"
      onClick={() => window.dispatchEvent(new Event(searchEvent))}
    >
      <Search size={16} /> {m.search} <kbd>⌘K</kbd>
    </button>
  );
}

export function Header({ index, locale }: { index: SearchItem[]; locale: Locale }) {
  const m = useMessages();
  const path = usePathname();
  const [menu, setMenu] = useState(false);
  const dialog = useRef<HTMLDialogElement>(null);
  const input = useRef<HTMLInputElement>(null);
  const [query, setQuery] = useState("");
  const [active, setActive] = useState(0);
  const hits = results(index, query, locale);
  const unprefixed = path.replace(/^\/(?:pt-BR|pt-PT|es-ES|fr-FR|de-DE|it-IT|pl-PL|tr-TR|ja-JP|ko-KR|zh-CN|zh-TW|ru-RU|he-IL)(?=\/|$)/, "") || "/";

  function open() {
    setMenu(false);
    setQuery("");
    setActive(0);
    dialog.current?.showModal();
    input.current?.focus();
    document.getElementById("results")?.scrollTo(0, 0);
  }
  useEffect(() => {
    function key(e: KeyboardEvent) {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        if (dialog.current?.open) dialog.current.close();
        else open();
      }
      if (e.key === "Escape") setMenu(false);
    }
    window.addEventListener("keydown", key);
    window.addEventListener(searchEvent, open);
    return () => {
      window.removeEventListener("keydown", key);
      window.removeEventListener(searchEvent, open);
    };
  }, []);
  useEffect(() => {
    document.getElementById("hit-" + active)?.scrollIntoView({ block: "nearest" });
  }, [active, query]);

  return (
    <header className="site-header">
      <div className="header-inner flex items-center h-full">
        <div onClick={() => setMenu(false)}>
          <Brand locale={locale} />
        </div>
        <nav aria-label={m.navigation} id="main-nav" data-open={menu} onClick={() => setMenu(false)}>
          <Link href={localizedPath("/", locale) + "#features"}>{m.features}</Link>
          <Link href={localizedPath("/", locale) + "#modular"}>{m.modular}</Link>
          <Link href={localizedPath("/", locale) + "#plugins"}>{m.plugins}</Link>
          <Link className="mobile-only" href={localizedPath("/", locale) + "#profiles"}>
            {m.profiles}
          </Link>
          <Link href={docUrl("index", locale)} aria-current={unprefixed.startsWith("/docs") ? "page" : undefined}>
            {m.docs}
          </Link>
          <a className="mobile-only" href={releases}>
            {m.releases} <ArrowUpRight size={14} />
          </a>
          <a href={repo} className="mobile-only">
            GitHub <ArrowUpRight size={14} />
          </a>
        </nav>
        <div className="ms-auto flex items-center gap-2">
          <label className="icon-btn language-picker" title={localeNames[locale]}>
            <Languages size={19} aria-hidden="true" />
            <select aria-label={m.language} value={locale} onChange={(event) => {
              const selected = event.target.value;
              if (!isLocale(selected)) return;
              try { localStorage.setItem("locale", selected); } catch { /* Storage is optional. */ }
              window.location.assign(localizedPath(unprefixed, selected) + window.location.search + window.location.hash);
            }}>
              {locales.map((item) => <option key={item} value={item} lang={item}>{localeNames[item]}</option>)}
            </select>
          </label>
          <button
            type="button"
            className="search-btn"
            aria-label={m.searchLabel}
            aria-keyshortcuts="Meta+k Control+k"
            onClick={open}
          >
            <Search size={16} />
            <span>{m.search}</span>
            <kbd>⌘K</kbd>
          </button>
          <button
            type="button"
            className="icon-btn theme"
            aria-label={m.theme}
            onClick={toggleTheme}
          >
            <Sun size={19} />
            <Moon size={19} />
          </button>
          <a className="repo" href={releases}>
            <svg width="19" height="19" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
              <path d="M12 .5a12 12 0 0 0-3.8 23.4c.6.1.8-.3.8-.6v-2.2c-3.3.7-4-1.4-4-1.4-.5-1.4-1.3-1.8-1.3-1.8-1.1-.8.1-.7.1-.7 1.2.1 1.8 1.3 1.8 1.3 1.1 1.9 2.8 1.3 3.5 1 .1-.8.4-1.3.8-1.6-2.7-.3-5.5-1.3-5.5-6 0-1.3.5-2.4 1.3-3.2-.2-.3-.6-1.6.1-3.2 0 0 1-.4 3.3 1.2a11 11 0 0 1 6 0c2.3-1.6 3.3-1.2 3.3-1.2.7 1.6.3 2.9.1 3.2.8.8 1.3 1.9 1.3 3.2 0 4.7-2.8 5.7-5.5 6 .4.4.8 1.1.8 2.2v3.2c0 .3.2.7.8.6A12 12 0 0 0 12 .5Z" />
            </svg>
            {m.releases} <ArrowUpRight size={14} />
          </a>
          <button
            className="icon-btn menu-btn"
            aria-label={m.navigation}
            aria-expanded={menu}
            aria-controls="main-nav"
            onClick={() => setMenu(!menu)}
          >
            {menu ? <X /> : <Menu />}
          </button>
        </div>
      </div>
      <dialog
        ref={dialog}
        aria-label={m.search}
        className="search-dialog"
        onClick={(e) => {
          if (e.target === e.currentTarget) dialog.current?.close();
        }}
      >
        <div className="flex gap-3 items-center px-5 py-3 border-b">
          <Search size={21} />
          <input
            ref={input}
            type="search"
            aria-label={m.searchLabel}
            role="combobox"
            aria-expanded="true"
            aria-controls="results"
            aria-activedescendant={hits.length ? "hit-" + active : undefined}
            placeholder={m.searchLabel + "…"}
            className="flex-1 min-w-0 outline-none"
            value={query}
            onChange={(e) => {
              setQuery(e.target.value);
              setActive(0);
            }}
            onKeyDown={(e) => {
              if (!hits.length) return;
              if (e.key === "Enter") document.getElementById("hit-" + active)?.click();
              if (e.key === "ArrowDown" || e.key === "ArrowUp") {
                e.preventDefault();
                setActive((active + (e.key === "ArrowDown" ? 1 : -1) + hits.length) % hits.length);
              }
            }}
          />
          <button className="icon-btn" aria-label={m.closeSearch} onClick={() => dialog.current?.close()}>
            <X size={18} />
          </button>
        </div>
        <div id="results" role="listbox" aria-label={m.results}>
          {!hits.length && <p className="p-5">{m.noResults}</p>}
          {hits.map((hit, i) => (
            <Link
              href={hit.url}
              key={hit.url}
              id={"hit-" + i}
              role="option"
              tabIndex={-1}
              aria-selected={i === active}
              onClick={() => dialog.current?.close()}
            >
              {hit.score === 1 ? <Hash size={18} /> : <FileText size={18} />}
              <span>
                {hit.text}
                <small>{hit.context}</small>
              </span>
            </Link>
          ))}
        </div>
      </dialog>
    </header>
  );
}
