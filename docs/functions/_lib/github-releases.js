export const DEFAULT_REPO = "bloodf/ForgeU1";
export const CACHE_SECONDS = 60;

function parseSemverKey(ver) {
  const text = String(ver || "").trim().replace(/^v/i, "");
  const m = text.match(/^(\d+)\.(\d+)\.(\d+)(?:-(alpha|beta|rc)(?:[._-]?(\d+))?)?$/i);
  if (!m) return null;
  const tag = (m[4] || "").toLowerCase();
  const rank = !tag ? 3 : { alpha: 0, beta: 1, rc: 2 }[tag] ?? 0;
  const num = m[5] !== undefined ? Number(m[5]) : 0;
  return [Number(m[1]), Number(m[2]), Number(m[3]), rank, num];
}

export function compareSemver(a, b) {
  const ka = parseSemverKey(a);
  const kb = parseSemverKey(b);
  if (!ka || !kb) return null;
  for (let i = 0; i < ka.length; i++) {
    if (ka[i] < kb[i]) return -1;
    if (ka[i] > kb[i]) return 1;
  }
  return 0;
}

// Tag of the single rolling pre-release that `.github/workflows/develop.yaml`
// overwrites (via `ncipollo/release-action`'s `allowUpdates`) on every push
// to `develop`. Its `name` carries the real build version; the tag itself
// stays fixed so CI keeps editing the same release instead of creating one
// per push.
export const DEVELOP_RELEASE_TAG = "rolling";

// Cached on `path` alone (ignoring the `Authorization` header, which affects
// only rate-limiting, not the data returned), separately from the outer
// per-endpoint response cache `cached()` below keys on the incoming device
// request. This is what lets `latest.js` and `upgrade_desc.js` — two
// separate device requests that each resolve the same release — share one
// upstream GitHub API call instead of doubling it.
async function githubApi(path, env) {
  const apiUrl = `https://api.github.com${path}`;
  const cacheKey = new Request(apiUrl);
  const cache = caches.default;

  const hit = await cache.match(cacheKey);
  if (hit) return hit.json();

  const headers = {
    "User-Agent": "snapmakeru1-extended-firmware-worker",
    "Accept": "application/vnd.github+json"
  };
  if (env.GITHUB_TOKEN) headers.authorization = `Bearer ${env.GITHUB_TOKEN}`;

  const res = await fetch(apiUrl, { headers });
  if (!res.ok) {
    const err = new Error(`GitHub API ${path} returned ${res.status}`);
    err.status = res.status;
    throw err;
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
// skipping the rolling `develop` release, which is otherwise always the
// newest since CI overwrites it on every push. `develop` fetches that
// rolling release directly by its fixed tag.
export async function findRelease(channel, env) {
  const repo = env.GITHUB_REPO || DEFAULT_REPO;

  if (channel === "stable") {
    return getLatestRelease(env);
  }

  if (channel === "develop") {
    return getReleaseByTag(DEVELOP_RELEASE_TAG, env);
  }

  const releases = await githubApi(`/repos/${repo}/releases?per_page=5`, env);
  const release = releases.find((r) => r.tag_name !== DEVELOP_RELEASE_TAG);
  if (!release) {
    const err = new Error("no releases found");
    err.status = 404;
    throw err;
  }
  return release;
}

export async function getLatestRelease(env) {
  const repo = env.GITHUB_REPO || DEFAULT_REPO;
  return githubApi(`/repos/${repo}/releases/latest`, env);
}

async function getReleaseByTag(tag, env) {
  const repo = env.GITHUB_REPO || DEFAULT_REPO;
  return githubApi(`/repos/${repo}/releases/tags/${encodeURIComponent(tag)}`, env);
}

export async function getReleaseByNumericId(id, env) {
  if (!/^\d+$/.test(String(id))) {
    const err = new Error("invalid release id");
    err.status = 400;
    throw err;
  }
  const repo = env.GITHUB_REPO || DEFAULT_REPO;
  return githubApi(`/repos/${repo}/releases/${id}`, env);
}

export function findAsset(release, prefix, suffix) {
  return release.assets.find((asset) => asset.name.startsWith(prefix) && asset.name.endsWith(suffix));
}

// Ordered most to least stable; `findReleaseAsset()` falls back along it.
export const CHANNELS = ["stable", "testing", "develop"];

// Resolves `channel`'s release and its asset matching `prefix`/`suffix`.
// If that release has no such asset (e.g. the rolling-only
// `extended-multiace`/`extended-afc` images on `stable`), falls through to
// each less-stable channel in `CHANNELS` order — never to a different
// asset, which for a build profile would silently strip that image's
// features on install. Once the asset ships on `channel`, it's picked there
// first. Returns `{ release, asset, channel }` with the channel it was
// actually found on; throws a 404 if no channel has it.
export async function findReleaseAsset(channel, prefix, suffix, env) {
  for (const candidate of CHANNELS.slice(CHANNELS.indexOf(channel))) {
    const release = await findRelease(candidate, env);
    const asset = findAsset(release, prefix, suffix);
    if (asset) return { release, asset, channel: candidate };
  }

  const err = new Error(`no '${prefix}*${suffix}' asset on the '${channel}' channel or any less-stable one`);
  err.status = 404;
  err.noAsset = true;
  throw err;
}

// Raw (trimmed, unfiltered) lines of a named `## <heading>` section of a
// release body, stopping at the next `##` heading.
function sectionLines(body, heading) {
  const lines = (body || "").split(/\r?\n/).map((line) => line.trim());
  const target = `## ${heading}`.toLowerCase();
  const startIndex = lines.findIndex((line) => line.toLowerCase() === target);
  if (startIndex === -1) return [];

  const items = [];
  for (let i = startIndex + 1; i < lines.length; i++) {
    const line = lines[i];
    if (/^##\s/.test(line)) break;
    items.push(line);
  }
  return items;
}

// Pulls the bullet list out of a named `## <heading>` section of a release
// body, stopping at the next `##` heading.
export function extractSection(body, heading) {
  const items = [];
  for (const line of sectionLines(body, heading)) {
    const bullet = line.match(/^-\s+(.*)$/);
    if (bullet) items.push(bullet[1].trim());
  }
  return items;
}

export function extractReleaseNotes(body) {
  const legacy = extractSection(body, "New Features and Key Changes");
  if (legacy.length > 0) return legacy;

  const combined = [];
  for (const heading of ["Features", "Bug Fixes", "Improvements"]) {
    combined.push(...extractSection(body, heading));
  }
  return combined;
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
    if (!/^[0-9a-f]{32}$/.test(md5) || !/^[0-9a-f]{64}$/.test(sha256) || !/^\d+$/.test(size)) continue;

    return { md5, sha256, size: Number(size) };
  }
  return null;
}

export function jsonResponse(body, status = 200) {
  return new Response(JSON.stringify(body), {
    status,
    headers: {
      "content-type": "application/json",
      "cache-control": `public, max-age=${CACHE_SECONDS}`,
    },
  });
}

// Caches every response — success or error alike — so a burst of identical
// requests (e.g. many printers on the same channel) only hits the GitHub API
// once per TTL, whichever TTL `jsonResponse()` picked for that status.
export function cached(cache, waitUntil, request, response) {
  waitUntil(cache.put(request, response.clone()));
  return response;
}
