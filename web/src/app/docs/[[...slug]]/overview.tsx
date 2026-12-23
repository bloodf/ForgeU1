import Link from "next/link";
import { ArrowUpRight, Clock3, Download, Layers3, List, Pencil, Puzzle, Settings2 } from "lucide-react";
import { SearchDocs } from "@/components/header";
import { CategoryIcon } from "@/components/reader";
import { docs, guideGroups } from "@/lib/docs";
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

export function DocsBanner({ doc }: { doc: (typeof docs)[number] }) {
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
        <Link href="/docs">Docs</Link> /{" "}
        <span>
          <CategoryIcon category={doc.category} />
          {doc.categoryLabel}
        </span>
      </div>
      <div className="guide-title">ForgeU1 documentation</div>
      <div className="guide-meta">
        <span>
          <Clock3 size={15} />
          {minutes} min read
        </span>
        <span>
          <List size={16} />
          {sections} {sections === 1 ? "section" : "sections"}
        </span>
        <a href={`${repo}/edit/develop/docs/${doc.slug}.md`}>
          <Pencil size={14} />
          Edit on GitHub
        </a>
      </div>
      <SearchDocs />
    </header>
  );
}

export function Hub() {
  return (
    <div className="hub">
      <h2>Quick start</h2>
      <div className="quick-start">
        {quickStart.map(([Icon, title, slug, summary]) => (
          <Link className="hub-card panel" href={docUrl(slug)} key={slug}>
            <div className="tile-icons">
              <Icon />
              <ArrowUpRight size={17} />
            </div>
            <h3>{title}</h3>
            <p>{summary}</p>
          </Link>
        ))}
      </div>
      <h2>Browse all {docs.length} guides</h2>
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
                  <Link href={slug === "index" ? "#guide-reader" : docUrl(slug)}>{title}</Link>
                </li>
              ))}
            </ul>
          </section>
        ))}
      </div>
    </div>
  );
}
