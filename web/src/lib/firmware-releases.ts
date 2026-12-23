// SPDX-License-Identifier: GPL-3.0-or-later
// SPDX-PackageHomePage: https://github.com/bloodf/ForgeU1
// SPDX-FileCopyrightText: Copyright (c) 2026 Heitor Ramon Ribeiro

export const DEFAULT_REPO = "bloodf/ForgeU1";
export const CACHE_SECONDS = 60;
export const DEVELOP_RELEASE_TAG = "rolling";
export const CHANNELS = ["stable", "testing", "develop"] as const;
export type FirmwareChannel = (typeof CHANNELS)[number];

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
  const fwdHost = request.headers.get("x-forwarded-host")?.split(",")[0]?.trim();
  const host = fwdHost || request.headers.get("host")?.trim();
  if (host) {
    const fwdProto = request.headers.get("x-forwarded-proto")?.split(",")[0]?.trim();
    const proto = fwdProto || (host.startsWith("localhost") || host.startsWith("127.0.0.1") ? "http" : "https");
    return `${proto}://${host}`;
  }
  return new URL(request.url).origin;
}

export function toApiTimestamp(iso: string): string {
  return iso.replace(/\.\d+Z$/, "").replace(/Z$/, "");
}

async function githubApi<T>(path: string): Promise<T> {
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
    next: { revalidate: CACHE_SECONDS },
  });
  if (!res.ok) {
    throw new HttpError(`GitHub API ${path} returned ${res.status}`, res.status);
  }
  return (await res.json()) as T;
}

export async function getReleaseById(id: string): Promise<GitHubRelease> {
  const repo = process.env.GITHUB_REPO?.trim() || DEFAULT_REPO;
  return githubApi<GitHubRelease>(`/repos/${repo}/releases/${id}`);
}

export async function findRelease(channel: FirmwareChannel): Promise<GitHubRelease> {
  const repo = process.env.GITHUB_REPO?.trim() || DEFAULT_REPO;

  if (channel === "stable") {
    return getReleaseById("latest");
  }

  if (channel === "develop") {
    try {
      return await getReleaseById(`tags/${DEVELOP_RELEASE_TAG}`);
    } catch (err) {
      if (err instanceof HttpError && err.status === 404) {
        return getReleaseById("latest");
      }
      throw err;
    }
  }

  const releases = await githubApi<GitHubRelease[]>(`/repos/${repo}/releases?per_page=10`);
  const release = releases.find(
    (r) => !r.draft && r.tag_name !== DEVELOP_RELEASE_TAG,
  );
  if (!release) {
    throw new HttpError("no releases found", 404);
  }
  return release;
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
    const release = await findRelease(candidate);
    const asset = findAsset(release, prefix, suffix);
    if (asset) {
      return { release, asset, channel: candidate };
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
  const startIndex = lines.findIndex((line) => line.toLowerCase() === target);
  if (startIndex === -1) return [];

  const items: string[] = [];
  for (let i = startIndex + 1; i < lines.length; i++) {
    const line = lines[i];
    if (/^##\s/.test(line)) break;
    items.push(line);
  }
  return items;
}

export function extractSection(body: string | null | undefined, heading: string): string[] {
  const items: string[] = [];
  for (const line of sectionLines(body, heading)) {
    const bullet = line.match(/^-\s+(.*)$/);
    if (bullet) items.push(bullet[1].trim());
  }
  return items;
}

export function extractReleaseNotes(body: string | null | undefined): string[] {
  const legacy = extractSection(body, "New Features and Key Changes");
  if (legacy.length > 0) return legacy;

  const combined: string[] = [];
  for (const heading of ["Features", "Bug Fixes", "Improvements"]) {
    combined.push(...extractSection(body, heading));
  }
  return combined;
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

export function jsonResponse(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: {
      "content-type": "application/json",
      "cache-control": `public, max-age=${CACHE_SECONDS}`,
    },
  });
}
