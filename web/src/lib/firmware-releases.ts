// SPDX-License-Identifier: GPL-3.0-or-later
// SPDX-PackageHomePage: https://github.com/bloodf/ForgeU1
// SPDX-FileCopyrightText: Copyright (c) 2026 Heitor Ramon Ribeiro

import { siteUrl } from "@/lib/site";

export const DEFAULT_REPO = "bloodf/ForgeU1";
export const CACHE_SECONDS = 60;
const ERROR_CACHE_SECONDS = 5;
export const DEVELOP_RELEASE_TAG = "rolling";
export const CHANNELS = ["stable", "testing", "develop"] as const;
export type FirmwareChannel = (typeof CHANNELS)[number];

const NUMERIC_ID_RE = /^[1-9]\d{0,14}$/;
const PROFILE_RE = /^[A-Za-z0-9-]{1,64}$/;

interface CacheEntry {
  expiresAt: number;
  data?: unknown;
  error?: { message: string; status: number };
}

const API_CACHE_MAX_ENTRIES = 16;
const apiCache = new Map<string, CacheEntry>();

function setCacheEntry(path: string, entry: CacheEntry): void {
  const now = Date.now();
  for (const [key, { expiresAt }] of apiCache) {
    if (expiresAt <= now) apiCache.delete(key);
  }
  apiCache.delete(path);
  if (apiCache.size >= API_CACHE_MAX_ENTRIES) {
    // A `Map` iterates in insertion order, so the first key is the oldest.
    apiCache.delete(apiCache.keys().next().value!);
  }
  apiCache.set(path, entry);
}

export function isValidNumericId(value: string): boolean {
  return NUMERIC_ID_RE.test(value);
}

export function isValidBuildProfile(value: string): boolean {
  return PROFILE_RE.test(value);
}

export function resolveReleaseVersion(release: GitHubRelease): string {
  const tag = (release.tag_name || "").trim();
  if (tag && tag.toLowerCase() !== DEVELOP_RELEASE_TAG) {
    return tag.replace(/^v/i, "");
  }
  return (release.name || tag).replace(/^(?:Rolling:\s*)?v/i, "");
}

type SemverToken = number | string;

interface SemverKey {
  core: number[];
  rank: number;
  tokens: SemverToken[];
}

const SEMVER_RE = /^(\d+)\.(\d+)\.(\d+)(?:-([A-Za-z0-9._-]+))?(?:\+[A-Za-z0-9._-]+)?$/;
const LEGACY_FORK_RE = /^2\.2\.0-(?:bloodf|forgeu1|paxx12)(?:[-._]|$)/i;
const STABLE_RANK = 4;
const PRERELEASE_RANKS = new Map<unknown, number>([["rc", 3], ["beta", 2], ["alpha", 1]]);

// Keep in sync with `docs/functions/_lib/github-releases.js`, `fork-firmware-upgrade.py`,
// `extended-module`, `extended-pkg` and `18_firmware_upgrade.yaml`.
export function parseSemverKey(ver: string): SemverKey | null {
  const stripped = (ver || "").trim().replace(/^v/i, "");
  if (LEGACY_FORK_RE.test(stripped)) return null;
  const m = stripped.match(SEMVER_RE);
  if (!m) return null;
  const core = [Number(m[1]), Number(m[2]), Number(m[3])];
  if (!m[4]) return { core, rank: STABLE_RANK, tokens: [] };
  const tokens = (m[4].toLowerCase().match(/\d+|[a-z]+/g) || []).map((t) =>
    /^\d/.test(t) ? Number(t) : t,
  );
  return { core, rank: PRERELEASE_RANKS.get(tokens[0]) ?? 0, tokens };
}

// Numbers sort by value and before words. A shorter list sorts first when it is a prefix.
function compareTokens(a: SemverToken[], b: SemverToken[]): number {
  for (let i = 0; i < Math.min(a.length, b.length); i++) {
    const x = a[i];
    const y = b[i];
    if (x === y) continue;
    if (typeof x !== typeof y) return typeof x === "number" ? -1 : 1;
    return x < y ? -1 : 1;
  }
  return Math.sign(a.length - b.length);
}

export function compareSemver(a: string, b: string): number | null {
  const ka = parseSemverKey(a);
  const kb = parseSemverKey(b);
  if (!ka || !kb) return null;
  return (
    compareTokens(ka.core, kb.core) ||
    Math.sign(ka.rank - kb.rank) ||
    compareTokens(ka.tokens, kb.tokens)
  );
}

export interface GitHubAsset {
  id: number;
  name: string;
  size: number;
  browser_download_url: string;
}

export interface GitHubRelease {
  id: number;
  tag_name: string;
  name?: string | null;
  body?: string | null;
  draft?: boolean;
  prerelease?: boolean;
  created_at: string;
  published_at?: string | null;
  assets: GitHubAsset[];
}

export interface AssetChecksums {
  md5: string;
  sha256: string;
  size: number;
}

class HttpError extends Error {
  status: number;
  noAsset?: boolean;

  constructor(message: string, status: number, noAsset = false) {
    super(message);
    this.status = status;
    this.noAsset = noAsset;
  }
}

export function getPublicOrigin(request: Request): string {
  const configured = process.env.PUBLIC_ORIGIN?.trim();
  if (configured) {
    return configured.replace(/\/+$/, "");
  }
  try {
    const reqUrl = new URL(request.url);
    if (reqUrl.hostname === "localhost" || reqUrl.hostname === "127.0.0.1") {
      return reqUrl.origin;
    }
  } catch {
    // Fall back to canonical siteUrl below.
  }
  return siteUrl.replace(/\/+$/, "");
}

export function toApiTimestamp(iso: string): string {
  return iso.replace(/\.\d+Z$/, "").replace(/Z$/, "");
}

async function githubApi<T>(path: string): Promise<T> {
  const now = Date.now();
  const cached = apiCache.get(path);
  if (cached && cached.expiresAt > now) {
    if (cached.error) {
      throw new HttpError(cached.error.message, cached.error.status);
    }
    return cached.data as T;
  }

  const headers: Record<string, string> = {
    "User-Agent": "forgeu1-firmware-api",
    Accept: "application/vnd.github+json",
  };
  const token = process.env.GITHUB_TOKEN?.trim();
  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }

  const res = await fetch(`https://api.github.com${path}`, {
    headers,
    cache: "no-store",
  });
  const expiresAt = Date.now() + CACHE_SECONDS * 1000;
  if (!res.ok) {
    const message = `GitHub API ${path} returned ${res.status}`;
    setCacheEntry(path, {
      expiresAt: Date.now() + ERROR_CACHE_SECONDS * 1000,
      error: { message, status: res.status },
    });
    throw new HttpError(message, res.status);
  }
  const data = (await res.json()) as T;
  setCacheEntry(path, { expiresAt, data });
  return data;
}

// Searches the cached responses that `latest` picks releases from. The id comes from the
// caller, so requesting it from GitHub would let anyone use up the API rate limit.
export async function getReleaseByNumericId(id: string): Promise<GitHubRelease> {
  if (!isValidNumericId(id)) {
    throw new HttpError("invalid release id", 400);
  }
  const sources: (() => Promise<GitHubRelease | GitHubRelease[]>)[] = [
    getLatestRelease,
    getRecentReleases,
    () => getReleaseByTag(DEVELOP_RELEASE_TAG),
  ];
  let failure: unknown;
  for (const source of sources) {
    try {
      // A token with write access also sees drafts.
      const release = [await source()].flat().find((r) => !r.draft && String(r.id) === id);
      if (release) return release;
    } catch (err) {
      if (!(err instanceof HttpError && err.status === 404)) failure ??= err;
    }
  }
  throw failure ?? new HttpError(`release '${id}' not found`, 404);
}

export async function getLatestRelease(): Promise<GitHubRelease> {
  const repo = process.env.GITHUB_REPO?.trim() || DEFAULT_REPO;
  return githubApi<GitHubRelease>(`/repos/${repo}/releases/latest`);
}

async function getRecentReleases(): Promise<GitHubRelease[]> {
  const repo = process.env.GITHUB_REPO?.trim() || DEFAULT_REPO;
  return githubApi<GitHubRelease[]>(`/repos/${repo}/releases?per_page=10`);
}

async function getReleaseByTag(tag: string): Promise<GitHubRelease> {
  const repo = process.env.GITHUB_REPO?.trim() || DEFAULT_REPO;
  return githubApi<GitHubRelease>(`/repos/${repo}/releases/tags/${encodeURIComponent(tag)}`);
}

// Returns the channel the release really belongs to: `develop` falls back to `stable`
// when the rolling release does not exist.
export async function findRelease(
  channel: FirmwareChannel,
): Promise<{ release: GitHubRelease; channel: FirmwareChannel }> {
  if (channel === "stable") {
    return { release: await getLatestRelease(), channel };
  }

  if (channel === "develop") {
    try {
      return { release: await getReleaseByTag(DEVELOP_RELEASE_TAG), channel };
    } catch (err) {
      if (err instanceof HttpError && err.status === 404) {
        return { release: await getLatestRelease(), channel: "stable" };
      }
      throw err;
    }
  }

  const releases = await getRecentReleases();
  const release = releases.find(
    (r) => !r.draft && r.tag_name !== DEVELOP_RELEASE_TAG,
  );
  if (!release) {
    throw new HttpError("no releases found", 404);
  }
  return { release, channel };
}

export function findAsset(
  release: GitHubRelease,
  prefix: string,
  suffix: string,
): GitHubAsset | undefined {
  return (release.assets || []).find(
    (asset) => asset.name.startsWith(prefix) && asset.name.endsWith(suffix),
  );
}

export async function findReleaseAsset(
  channel: FirmwareChannel,
  prefix: string,
  suffix: string,
): Promise<{ release: GitHubRelease; asset: GitHubAsset; channel: FirmwareChannel }> {
  const startIdx = CHANNELS.indexOf(channel);
  for (const candidate of CHANNELS.slice(startIdx)) {
    const { release, channel: resolved } = await findRelease(candidate);
    const asset = findAsset(release, prefix, suffix);
    if (asset) {
      return { release, asset, channel: resolved };
    }
  }
  throw new HttpError(
    `no '${prefix}*${suffix}' asset on the '${channel}' channel or any less-stable one`,
    404,
    true,
  );
}

function sectionLines(body: string | null | undefined, heading: string): string[] {
  const lines = (body || "").split(/\r?\n/).map((line) => line.trim());
  const target = `## ${heading}`.toLowerCase();
  const items: string[] = [];
  let active = false;
  for (const line of lines) {
    if (/^##\s/.test(line)) {
      if (active && target !== "## notice") break;
      active = line.toLowerCase() === target;
      if (active && items.length) items.push("");
    } else if (active) {
      items.push(line);
    }
  }
  return items;
}

export function extractSection(body: string | null | undefined, heading: string): string[] {
  const items: string[] = [];
  const notice = heading.toLowerCase() === "notice";
  let continuing = false;
  for (const raw of sectionLines(body, heading)) {
    const line = notice ? raw.replace(/^>\s*/, "") : raw;
    const bullet = line.match(/^-\s+(.*)$/);
    if (bullet) items.push(bullet[1].trim());
    else if (notice && line) {
      if (continuing) items[items.length - 1] += " " + line;
      else items.push(line);
    }
    continuing = Boolean(line);
  }
  return items;
}

export function extractReleaseNotes(body: string | null | undefined): string[] {
  const notice = extractSection(body, "Notice");
  for (const heading of ["New Features and Key Changes", "Changes Since Last Release"]) {
    const legacy = extractSection(body, heading);
    if (legacy.length) return [...new Set([...notice, ...legacy])];
  }

  const combined = [...notice];
  for (const heading of ["Features", "Bug Fixes", "Security & Reliability", "Improvements"]) {
    combined.push(...extractSection(body, heading));
  }
  return [...new Set(combined)];
}

export function extractChecksums(
  body: string | null | undefined,
  assetName: string,
): AssetChecksums | null {
  for (const line of sectionLines(body, "Checksums")) {
    if (!line.startsWith("|") || !line.endsWith("|")) continue;
    const cells = line.slice(1, -1).split("|").map((cell) => cell.trim());
    if (cells.length !== 4 || cells[0] !== assetName) continue;

    const [, md5, sha256, size] = cells;
    if (!/^[0-9a-f]{32}$/i.test(md5) || !/^[0-9a-f]{64}$/i.test(sha256) || !/^\d+$/.test(size)) {
      continue;
    }
    return { md5: md5.toLowerCase(), sha256: sha256.toLowerCase(), size: Number(size) };
  }
  return null;
}

export function getErrorStatus(err: unknown): number {
  if (err instanceof HttpError) return err.status;
  return 502;
}

export function isNoAssetError(err: unknown): boolean {
  return err instanceof HttpError && Boolean(err.noAsset);
}

export function jsonResponse(
  body: unknown,
  status = 200,
  opts?: { noStore?: boolean },
): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: {
      "content-type": "application/json",
      "cache-control":
        status >= 400 || opts?.noStore
          ? "no-store"
          : `public, max-age=${CACHE_SECONDS}, s-maxage=${CACHE_SECONDS}`,
    },
  });
}
