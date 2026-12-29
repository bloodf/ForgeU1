// SPDX-License-Identifier: GPL-3.0-or-later
// SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
// SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12

// Keep the behaviour in sync with `web/src/lib/firmware-releases.ts`.

export const DEFAULT_REPO = "bloodf/ForgeU1";
export const CACHE_SECONDS = 60;
const ERROR_CACHE_SECONDS = 5;

const SEMVER_RE = /^(\d+)\.(\d+)\.(\d+)(?:-([A-Za-z0-9._-]+))?(?:\+[A-Za-z0-9._-]+)?$/;
const LEGACY_FORK_RE = /^2\.2\.0-(?:bloodf|forgeu1|paxx12)(?:[-._]|$)/i;
const STABLE_RANK = 4;
const PRERELEASE_RANKS = new Map([["rc", 3], ["beta", 2], ["alpha", 1]]);

export function parseSemverKey(ver) {
  const stripped = String(ver || "").trim().replace(/^v/i, "");
  if (LEGACY_FORK_RE.test(stripped)) return null;
  const m = stripped.match(SEMVER_RE);
  if (!m) return null;
  const core = [Number(m[1]), Number(m[2]), Number(m[3])];
  if (!m[4]) return { core, rank: STABLE_RANK, tokens: [] };
  const tokens = (m[4].toLowerCase().match(/\d+|[a-z]+/g) || []).map((t) => (/^\d/.test(t) ? Number(t) : t));
  return { core, rank: PRERELEASE_RANKS.get(tokens[0]) ?? 0, tokens };
}

// Numbers sort by value and before words. A shorter list sorts first when it is a prefix.
function compareTokens(a, b) {
  for (let i = 0; i < Math.min(a.length, b.length); i++) {
    const x = a[i];
    const y = b[i];
    if (x === y) continue;
    if (typeof x !== typeof y) return typeof x === "number" ? -1 : 1;
    return x < y ? -1 : 1;
  }
  return Math.sign(a.length - b.length);
}

export function compareSemver(a, b) {
  const ka = parseSemverKey(a);
  const kb = parseSemverKey(b);
  if (!ka || !kb) return null;
  return (
    compareTokens(ka.core, kb.core) ||
    Math.sign(ka.rank - kb.rank) ||
    compareTokens(ka.tokens, kb.tokens)
  );
}

// Tag of the single rolling pre-release that `.github/workflows/develop.yaml`
// overwrites (via `ncipollo/release-action`'s `allowUpdates`) each time it is
// dispatched by hand (`workflow_dispatch`). Its `name` carries the real build
// version; the tag itself stays fixed so CI keeps editing the same release
// instead of creating one per run.
export const DEVELOP_RELEASE_TAG = "rolling";

const PROFILE_RE = /^[A-Za-z0-9-]{1,64}$/;

export function isValidBuildProfile(value) {
  return PROFILE_RE.test(value);
}

// The version comes from the tag. Only the rolling release, whose tag never
// changes, carries it in its name.
export function resolveReleaseVersion(release) {
  const tag = (release.tag_name || "").trim();
  if (tag && tag.toLowerCase() !== DEVELOP_RELEASE_TAG) {
    return tag.replace(/^v/i, "");
  }
  return (release.name || tag).replace(/^(?:Rolling:\s*)?v/i, "");
}

function httpError(message, status) {
  const err = new Error(message);
  err.status = status;
  return err;
}

// Cached on `path` alone (ignoring the `Authorization` header, which affects
// only rate-limiting, not the data returned), separately from the outer
// per-endpoint response cache `cached()` below keys on the incoming device
// request. This is what lets `latest.js` and `upgrade_desc.js` — two
// separate device requests that each resolve the same release — share one
// upstream GitHub API call instead of doubling it. Errors are kept for
// `ERROR_CACHE_SECONDS`, because the responses built from them are `no-store`.
async function githubApi(path, env) {
  const apiUrl = `https://api.github.com${path}`;
  const cacheKey = new Request(apiUrl);
  const cache = caches.default;

  const hit = await cache.match(cacheKey);
  if (hit) {
    const status = Number(hit.headers.get("x-github-error-status"));
    if (status) throw httpError(await hit.text(), status);
    return hit.json();
  }

  const headers = {
    "User-Agent": "snapmakeru1-extended-firmware-worker",
    "Accept": "application/vnd.github+json"
  };
  if (env.GITHUB_TOKEN) headers.authorization = `Bearer ${env.GITHUB_TOKEN}`;

  const res = await fetch(apiUrl, { headers });
  if (!res.ok) {
    const message = `GitHub API ${path} returned ${res.status}`;
    await cache.put(cacheKey, new Response(message, {
      headers: {
        "cache-control": `public, max-age=${ERROR_CACHE_SECONDS}`,
        "x-github-error-status": String(res.status),
      },
    }));
    throw httpError(message, res.status);
  }

  const body = await res.json();
  await cache.put(cacheKey, new Response(JSON.stringify(body), {
    headers: {
      "content-type": "application/json",
      "cache-control": `public, max-age=${CACHE_SECONDS}`,
    },
  }));
  return body;
}

// `stable` uses GitHub's dedicated "latest release" endpoint, which already
// excludes drafts and pre-releases. `testing` takes whatever GitHub says is
// newest overall — release or pre-release, whichever was published last —
// skipping the rolling `develop` release, which would otherwise be the newest
// after each manually dispatched rolling build. `develop` fetches that
// rolling release directly by its fixed tag, or the latest stable release
// when there is no rolling one. Returns `{ release, channel }` with the channel
// that the release really belongs to.
export async function findRelease(channel, env) {
  if (channel === "stable") {
    return { release: await getLatestRelease(env), channel };
  }

  if (channel === "develop") {
    try {
      return { release: await getReleaseByTag(DEVELOP_RELEASE_TAG, env), channel };
    } catch (err) {
      if (err.status !== 404) throw err;
      return { release: await getLatestRelease(env), channel: "stable" };
    }
  }

  const releases = await getRecentReleases(env);
  const release = releases.find((r) => !r.draft && r.tag_name !== DEVELOP_RELEASE_TAG);
  if (!release) throw httpError("no releases found", 404);
  return { release, channel };
}

export async function getLatestRelease(env) {
  const repo = env.GITHUB_REPO || DEFAULT_REPO;
  return githubApi(`/repos/${repo}/releases/latest`, env);
}

async function getRecentReleases(env) {
  const repo = env.GITHUB_REPO || DEFAULT_REPO;
  return githubApi(`/repos/${repo}/releases?per_page=10`, env);
}

async function getReleaseByTag(tag, env) {
  const repo = env.GITHUB_REPO || DEFAULT_REPO;
  return githubApi(`/repos/${repo}/releases/tags/${encodeURIComponent(tag)}`, env);
}

export function isValidNumericId(value) {
  return /^[1-9]\d{0,14}$/.test(value);
}

// Searches the cached responses that `latest.js` picks releases from. The id
// comes from the caller, so requesting it from GitHub would let anyone use up
// the API rate limit.
export async function getReleaseByNumericId(id, env) {
  if (!isValidNumericId(id)) throw httpError("invalid release id", 400);
  const sources = [
    getLatestRelease,
    getRecentReleases,
    (e) => getReleaseByTag(DEVELOP_RELEASE_TAG, e),
  ];
  let failure;
  for (const source of sources) {
    try {
      // A token with write access also sees drafts.
      const release = [await source(env)].flat().find((r) => !r.draft && String(r.id) === String(id));
      if (release) return release;
    } catch (err) {
      if (err.status !== 404) failure ??= err;
    }
  }
  throw failure ?? httpError(`release '${id}' not found`, 404);
}

export function findAsset(release, prefix, suffix) {
  return (release.assets || []).find((asset) => asset.name.startsWith(prefix) && asset.name.endsWith(suffix));
}

// Ordered most to least stable; `findReleaseAsset()` falls back along it.
export const CHANNELS = ["stable", "testing", "develop"];

// Resolves `channel`'s release and its asset matching `prefix`/`suffix`.
// If that release has no such asset (e.g. a profile that only rolling builds
// include), falls through to
// each less-stable channel in `CHANNELS` order — never to a different
// asset, which for a build profile would silently strip that image's
// features on install. Once the asset ships on `channel`, it's picked there
// first. Returns `{ release, asset, channel }` with the channel it was
// actually found on; throws a 404 if no channel has it.
export async function findReleaseAsset(channel, prefix, suffix, env) {
  for (const candidate of CHANNELS.slice(CHANNELS.indexOf(channel))) {
    const { release, channel: resolved } = await findRelease(candidate, env);
    const asset = findAsset(release, prefix, suffix);
    if (asset) return { release, asset, channel: resolved };
  }

  const err = httpError(`no '${prefix}*${suffix}' asset on the '${channel}' channel or any less-stable one`, 404);
  err.noAsset = true;
  throw err;
}

// Raw (trimmed, unfiltered) lines of a named `## <heading>` section of a
// release body, stopping at the next `##` heading.
function sectionLines(body, heading) {
  const lines = (body || "").split(/\r?\n/).map((line) => line.trim());
  const target = `## ${heading}`.toLowerCase();
  const items = [];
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

// Pulls the bullet list out of a named `## <heading>` section of a release
// body, stopping at the next `##` heading.
export function extractSection(body, heading) {
  const items = [];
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

export function extractReleaseNotes(body) {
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

// Reads back the `md5`/`sha256`/`size` row `.github/scripts/append_checksums.js`
// fills into the `## Checksums` table at build time (once — hashing the
// ~300MB `.bin` itself on every device request would be far too slow). One
// row per asset (`| <file> | <md5> | <sha256> | <size> |`), so `assetName`
// (the exact release-asset filename) picks the right one out.
export function extractChecksums(body, assetName) {
  for (const line of sectionLines(body, "Checksums")) {
    if (!line.startsWith("|") || !line.endsWith("|")) continue;

    const cells = line.slice(1, -1).split("|").map((cell) => cell.trim());
    if (cells.length !== 4 || cells[0] !== assetName) continue;

    const [, md5, sha256, size] = cells;
    if (!/^[0-9a-f]{32}$/i.test(md5) || !/^[0-9a-f]{64}$/i.test(sha256) || !/^\d+$/.test(size)) continue;

    return { md5: md5.toLowerCase(), sha256: sha256.toLowerCase(), size: Number(size) };
  }
  return null;
}

export function jsonResponse(body, status = 200, { noStore = false } = {}) {
  return new Response(JSON.stringify(body), {
    status,
    headers: {
      "content-type": "application/json",
      "cache-control": status >= 400 || noStore ? "no-store" : `public, max-age=${CACHE_SECONDS}`,
    },
  });
}

// Caches a response in the edge cache unless it is `no-store`, as errors are.
export function cached(cache, waitUntil, request, response) {
  if (response.headers.get("cache-control") !== "no-store") {
    waitUntil(cache.put(request, response.clone()));
  }
  return response;
}
