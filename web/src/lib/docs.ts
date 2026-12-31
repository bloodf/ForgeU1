import { existsSync, readFileSync } from "node:fs";
import { getMessages } from "./messages";
import { defaultLocale, type Locale } from "./i18n";
import path from "node:path";
import { parse } from "yaml";
import { docUrl, repo } from "./site";

// Order, link aliases and heading IDs follow scripts/build_docs_bundle.py.
export const CATEGORIES = [
  ["start", "Get started"],
  ["updates", "Updates and recovery"],
  ["tweaks", "Settings and tweaks"],
  ["filament", "Filament, RFID and Spoolman"],
  ["access", "Camera, display and remote access"],
  ["design", "Development and design"],
] as const;

const TAXONOMY = {
  start: ["index", "install", "firmware_config", "data_persistence", "plugins"],
  updates: ["firmware_upgrade", "modular_updates", "bespok3d", "ssh_access", "faulty_toolhead"],
  tweaks: ["tweaks", "klipper_includes", "klipper_hooks", "skew_correction", "panda_breath", "hostname"],
  filament: ["nfc_spoolman_setup", "spoolman", "design/rfid", "filament_feeders", "afc-lite", "multiace", "backup_toolhead", "switch_print_extruder"],
  access: [
    "camera_support",
    "remote_screen",
    "helixscreen",
    "touchscreen_translations",
    "cloud",
    "vpn",
    "monitoring",
    "notifications",
    ...["assistant", "https", "syncthing"].filter((slug) => existsSync(path.resolve(process.cwd(), "..", "docs", slug + ".md"))),
  ],
  design: [
    "development",
    "mods",
    "fork_changes",
    "u1_apis",
    "design/printer_versions",
    "design/service_hooks",
    "design/third_party",
    "design/filament_detect",
    "design/openspool",
    "design/spoolman",
    "design/rsync_openssl",
  ],
};

function plain(text: string) {
  return text
    .replace(/\[!\[([^\]]*)\]\([^)]*\)\]\([^)]*\)/g, "$1")
    .replace(/!?\[([^\]]*)\]\([^)]*\)/g, "$1")
    .replace(/<[^>]+>/g, "")
    .replace(/`+([^`]+)`+/g, "$1")
    .replace(/\*\*|~~/g, "")
    .replace(/(?<![\p{L}\p{N}_])_(?!\s)(.+?)(?<!\s)_(?![\p{L}\p{N}_])/gu, "$1")
    .replace(/\*([^*\n]+)\*/g, "$1")
    .replace(/\s+/g, " ")
    .trim();
}

export type Heading = { level: number; text: string; id: string };

function extractHeadings(markdown: string) {
  const headings: Heading[] = [];
  const seen = new Set<string>();
  let fence = "";
  for (const line of markdown.split("\n")) {
    const marker = line.match(/^[ \t]{0,3}(`{3,}|~{3,})(.*)$/);
    if (marker) {
      if (!fence) fence = marker[1];
      else if (marker[1].startsWith(fence) && !marker[2].trim()) fence = "";
      continue;
    }
    const match = !fence && line.match(/^[ \t]{0,3}(#{1,4})[ \t]+(.+)/);
    if (!match) continue;
    const raw = match[2].replace(/[ \t]+#+[ \t]*$/, "").trim();
    const explicit = raw.match(/\s*\{#([^}]+)\}\s*$/);
    const headingText = explicit ? raw.slice(0, explicit.index).trim() : raw;
    if (!raw) continue;
    const text = plain(headingText);
    const base =
      text
        .toLowerCase()
        .replaceAll(" ", "-")
        .replace(/[^\p{L}\p{M}\p{N}_-]/gu, "") || "section";
    let id = explicit?.[1] || base;
    if (!explicit) for (let n = 1; seen.has(id); n++) id = `${base}-${n}`;
    seen.add(id);
    headings.push({ level: match[1].length, text, id });
  }
  return headings;
}

function stripHeadingIds(markdown: string) {
  let fence = "";
  return markdown.split("\n").map((line) => {
    const marker = line.match(/^[ \t]{0,3}(`{3,}|~{3,})(.*)$/);
    if (marker) {
      if (!fence) fence = marker[1];
      else if (marker[1].startsWith(fence) && !marker[2].trim()) fence = "";
      return line;
    }
    return fence ? line : line.replace(/^( {0,3}#{1,4}[^\n]*?)\s*\{#[^}]+\}\s*$/, "$1");
  }).join("\n");
}

export function getDocs(locale: Locale = defaultLocale) {
const m = getMessages(locale);
const labels = { start: m.catStart, updates: m.catUpdates, tweaks: m.catTweaks, filament: m.catFilament, access: m.catAccess, design: m.catDesign };
return CATEGORIES.flatMap(([category]) =>
  TAXONOMY[category].map((slug) => {
    const translated = path.resolve(process.cwd(), "content", "docs", locale, slug + ".md");
    const fallback = locale !== defaultLocale && !existsSync(translated);
    const file = locale !== defaultLocale && !fallback ? translated : path.resolve(process.cwd(), "..", "docs", slug + ".md");
    const source = readFileSync(file, "utf8")
      .replace(/^\uFEFF/, "")
      .replace(/\r\n?/g, "\n");
    const front = source.match(/^---\n([\s\S]*?)\n---(?:\n|$)/);
    const metadata = front ? parse(front[1]) : {};
    const markdown = source
      .slice(front?.[0].length ?? 0)
      .replace(/<!--[\s\S]*?-->/g, "")
      .trim();
    const headings = extractHeadings(markdown);
    const title: string = metadata.title || headings.find((h) => h.level === 1)?.text || slug;
    const first = markdown.split(/\n\s*\n/).find((p) => !/^(#|!|\[!|>|\||```|<)/.test(p));
    const excerpt = plain(first || title).slice(0, 250);
    return { slug, title, category, categoryLabel: labels[category], markdown: stripHeadingIds(markdown), headings, excerpt, fallback };
  }),
);
}

export const docs = getDocs();
export function getSearchIndex(docs: ReturnType<typeof getDocs>) { return docs.map(({ slug, title, category, categoryLabel, headings, excerpt }) => ({
  slug,
  title,
  category,
  categoryLabel,
  headings,
  excerpt,
})); }
export const searchIndex = getSearchIndex(docs);
export type SearchItem = (typeof searchIndex)[number];

export function getGuideGroups(docs: ReturnType<typeof getDocs>) { return CATEGORIES.map(([category]) => ({
  category,
  label: docs.find((doc) => doc.category === category)?.categoryLabel || category,
  guides: docs
    .filter((doc) => doc.category === category)
    .map(({ slug, title, excerpt }) => ({ slug, title, excerpt })),
})); }
export const guideGroups = getGuideGroups(docs);

export type GuideGroup = (typeof guideGroups)[number];

const aliases: Record<string, string> = {
  "rfid_support#alternative-detection-systems": "design/rfid#enabling-openrfid",
  "firmware_config#heated-bed-type": "tweaks#heated-bed-type",
  "camera_support#moonraker-camera-configuration": "camera_support#configuration",
  "firmware_upgrade#fork-github-releases-updates": "firmware_upgrade#forgeu1-github-releases-updates",
  "nfc_spoolman_setup#1-extended-firmware": "nfc_spoolman_setup#1-forgeu1",
};

// Called after react-markdown has parsed the links, including raw HTML images.
export function resolveUrl(url: string, slug: string, locale: Locale = defaultLocale) {
  if (url === "https://afcproject.dev/initial-startup/01-overview.html#snapmaker-u1")
    return docUrl("development", locale) + "#experimental-afc-mod";
  const local = url
    .replace(/^https:\/\/(?:forgeu1\.vercel\.app|forgeu1\.dev)\/docs(?=\/|#|$)/, "")
    .replace(/^https:\/\/(?:forgeu1\.vercel\.app|forgeu1\.dev)\//, "/")
    .replace(/^https:\/\/snapmakeru1-extended-firmware\.pages\.dev\//, "/")
    .replace(
      /^https:\/\/github\.com\/(?:bloodf\/(?:ForgeU1|SnapmakerU1-Extended-Firmware)|paxx12-snapmaker-u1\/SnapmakerU1-Extended-Firmware)\/blob\/(?:main|develop)\/docs\//,
      "/",
    );
  if (/^(?:[a-z]+:|\/\/)/i.test(local)) {
    return local
      .replace(/^https:\/\/github\.com\/paxx12\/SnapmakerU1\/releases(?=\/|$)/, repo + "/releases")
      .replace(
        "shields.io/github/v/release/paxx12/SnapmakerU1",
        "shields.io/github/v/release/bloodf/ForgeU1",
      )
      .replace(
        "shields.io/github/v/release/bloodf/SnapmakerU1-Extended-Firmware",
        "shields.io/github/v/release/bloodf/ForgeU1",
      );
  }
  if (!local || local.startsWith("#")) return local;
  const [file, fragment] = local.split("#");
  const normalized = path.posix.resolve(
    "/docs",
    path.posix.dirname(slug),
    file.startsWith("/") ? "/docs" + file : file,
  );
  if (!normalized.startsWith("/docs/") && normalized !== "/docs")
    return repo + "/blob/develop" + normalized + (fragment ? "#" + fragment : "");
  const relative = normalized.slice(6);
  if (/^(images|screenshots)\//.test(relative)) return "/docs-assets/" + relative;
  const target = relative.replace(/\.(md|html)$/, "") || "index";
  const key = target + (fragment ? "#" + fragment : "");
  const [page, anchor] = (Object.hasOwn(aliases, key) ? aliases[key] : key).split("#");
  return docUrl(page, locale) + (anchor ? "#" + anchor : "");
}
