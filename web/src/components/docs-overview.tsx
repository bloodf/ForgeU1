import Link from "next/link";
import { ArrowUpRight, Clock3, Download, Layers3, List, Pencil, Puzzle, Settings2 } from "lucide-react";
import { SearchDocs } from "@/components/header";
import { CategoryIcon } from "@/components/reader";
import type { getDocs, getGuideGroups } from "@/lib/docs";
import { getMessages } from "@/lib/messages";
import type { Locale } from "@/lib/i18n";
import { docUrl, repo } from "@/lib/site";

const quickStart = [
  [Download, "Install ForgeU1", "install", "Prepare a USB drive and flash the base firmware."],
  [Layers3, "Modular updates", "modular_updates", "Update the extended layer and roll back a change."],
  [
    Settings2,
    "Firmware config",
    "firmware_config",
    "Set up the display, cameras and services in your browser.",
  ],
  [Puzzle, "Companion plugins", "plugins", "Connect OrcaSlicer, Spoolman and other tools."],
] as const;

export function DocsBanner({ doc, locale }: { doc: ReturnType<typeof getDocs>[number]; locale: Locale }) {
  const m = getMessages(locale);
  const minutes = Math.max(1, Math.ceil(doc.markdown.split(/\s+/).length / 200));
  const sections = doc.headings.filter((heading) => heading.level > 1).length;
  return (
    <header className="docs-banner panel">
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img
        className="docs-banner-dark"
        src="https://cdn.snapmaker.com/assets/u1-redesign/u1-screen-corexy/corexy-pc.webp"
        alt=""
        aria-hidden="true"
        width={2120}
        height={1050}
      />
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img
        className="docs-banner-light"
        src="https://cdn.snapmaker.com/assets/u1-redesign/u1-hero/banner-bg-pc.webp"
        alt=""
        aria-hidden="true"
        width={3840}
        height={1880}
      />
      <div className="crumb">
        <Link href={docUrl("index", locale)}>{m.docs}</Link> /{" "}
        <span>
          <CategoryIcon category={doc.category} />
          {doc.categoryLabel}
        </span>
      </div>
      <div className="guide-title">{m.title}</div>
      <div className="guide-meta">
        <span>
          <Clock3 size={15} />
          {minutes} {m.minutes}
        </span>
        <span>
          <List size={16} />
          {sections} {m.sections}
        </span>
        <a href={`${repo}/edit/develop/docs/${doc.slug}.md`}>
          <Pencil size={14} />
          {m.edit}
        </a>
      </div>
      <SearchDocs />
    </header>
  );
}

export function Hub({ docs, guideGroups, locale }: { docs: ReturnType<typeof getDocs>; guideGroups: ReturnType<typeof getGuideGroups>; locale: Locale }) {
  const m = getMessages(locale);
  const titles: Record<string, string> = { install: m.install, modular_updates: m.modularUpdates, firmware_config: m.config, plugins: m.companions };
  const summaries: Record<string, string> = { install: m.quickInstall, modular_updates: m.quickUpdates, firmware_config: m.quickConfig, plugins: m.quickPlugins };
  return (
    <div className="hub">
      <h2>{m.quickStart}</h2>
      <div className="quick-start">
        {quickStart.map(([Icon, title, slug, summary]) => (
          <Link className="hub-card panel" href={docUrl(slug, locale)} key={slug}>
            <div className="tile-icons">
              <Icon />
              <ArrowUpRight size={17} />
            </div>
            <h3>{titles[slug] || title}</h3>
            <p>{summaries[slug] || summary}</p>
          </Link>
        ))}
      </div>
      <h2>{m.browseAll} ({docs.length})</h2>
      <div className="categories">
        {guideGroups.map(({ category, label, guides }) => (
          <section className="panel" key={category}>
            <h3>
              <CategoryIcon category={category} />
              {label}
              <span className="guide-count">{guides.length}</span>
            </h3>
            <ul>
              {guides.map(({ slug, title }) => (
                <li key={slug}>
                  <Link href={slug === "index" ? "#guide-reader" : docUrl(slug, locale)}>{title}</Link>
                </li>
              ))}
            </ul>
          </section>
        ))}
      </div>
    </div>
  );
}
