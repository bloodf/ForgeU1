# Cloudflare Pages Functions

Cloudflare Pages version of the firmware upgrade API. ForgeU1 serves the same
endpoints from the Next.js site at `https://forgeu1.vercel.app`, in
`web/src/app/api/device/firmware/` and `web/src/lib/firmware-releases.ts`. Keep
both versions in sync.

`.github/workflows/cloudflare_pages.yaml` deploys this directory, but its job
only runs in the upstream repository. Wrangler looks for `functions/` next to its
own working directory, not inside the deployed static output, so the deploy step
runs with `workingDirectory: docs` and deploys `../_site`.

## `GET /api/device/firmware/latest`

Consumed by the `firmware-imposter` `LD_PRELOAD` shim
(`overlays/firmware-extended/40-feature-upgrade-firmware/`), which rewrites
`unisrv`'s real `.../api/device/firmware/latest` check to this same path on
our own host when `components.fork_upgrade` in `extended2.cfg` is `auto`,
`stable`, `testing`, or `rolling` (sent as `develop`). `none` blocks the check. `?channel=stable` resolves
the latest GitHub release; `?channel=testing` resolves the latest of either
a release or pre-release, whichever is newer; `?channel=develop` resolves
the rolling `rolling`-tagged pre-release that
`.github/workflows/develop.yaml` overwrites (via `ncipollo/release-action`'s
`allowUpdates`) each time it is dispatched by hand (`workflow_dispatch`), so it
holds the last rolling build of that branch. When there is no rolling release, `develop`
resolves the latest stable release and reports the `stable` channel. See [`firmware_upgrade.md`](../firmware_upgrade.md)
for the user-facing description of the channels.

`develop`'s release keeps a fixed tag (`rolling`, named distinctly from the
`develop` branch to avoid the ambiguous-ref footgun of a tag and branch
sharing a name) so CI can keep editing the same release, so its `name`
carries the real build version. Every other release takes its version from
`tag_name`, see `resolveReleaseVersion()` in `_lib/github-releases.js`. The
rolling `name` is prefixed `Rolling: ` (e.g. `Rolling: v1.0.4-develop-abcdef1`) to
distinguish it from `stable`/`testing` release names in the GitHub UI, so
an optional leading `Rolling: ` is removed along with the `v`. `findRelease()` in `_lib/github-releases.js`
also excludes that tag from the `testing` lookup, otherwise the
rolling release would look like the newest release-or-pre-release overall
after each rolling build. Each run also force-moves the `rolling`
git tag itself to the new build's commit before the release step runs,
since GitHub only positions a release's target from a tag's current
commit — updating just the release (not the tag) would leave the tag,
and therefore the release, anchored to a stale commit.
Its body is generated on each run from [`RELEASE.dev.md`](../../RELEASE.dev.md)
(the rolling-build notice, plus a `## New Features and Key Changes` section
the workflow fills in with every PR merged into `develop` that isn't in
`main` yet), before `.github/scripts/append_checksums.js` appends the
`## Checksums` section `upgrade_desc.js` reads from, described below.

`?build_profile=` (`extended`, `extended-afc`, or `extended-multiace`,
defaulting to `extended`)
picks which release asset to offer — `findAsset()` in
`_lib/github-releases.js` matches on the `U1_<profile>_` filename prefix CI
gives each profile and the shared `_upgrade.bin` suffix. When the requested
channel's release has no asset for that profile, `findReleaseAsset()` tries each
less-stable channel in turn (`stable` → `testing` → `develop`) and offers the
first match. It never switches to a different profile, because that would
remove the image's features on install. A fallback response carries an extra
top-level `notice` string, which the "Check for Firmware Upgrade" quick action
prints; `msg` stays exactly `success` for `unisrv`. If no channel has the
profile (a fork's or a local build's, e.g. `extended-<user>`), the endpoint
answers `200` and says the device is already up to date: its `note`
points to `current?fullversion=<fullversion>` (`current.js`), which echoes the device's own
`?fullversion=` back. `unisrv` retries a failed check every 60 seconds for as
long as it is connected to the cloud, but after a check that finds its own
version it waits a day. Without `?fullversion=` it responds with `404`. A
`build_profile` with characters outside `A-Za-z0-9-` gets a `400`.

`?fullversion=` is the device's own `/etc/FULLVERSION`. `compareSemver()`
compares it with the version of the resolved release, and the same "already up
to date" answer is sent when the release is not newer. For one `x.y.z`, a
version without a suffix is newest, then `rc`, `beta`, `alpha`, and any other
suffix such as `develop`. A `fullversion` that is not a semantic version, such
as the stock `2.2.0.262`, is always offered the release. So is every device when
the release is the rolling one, because rolling builds differ only by commit
hash.

Mirrors Snapmaker's `ApiDeviceFirmwareLatest` shape (minus `authDevices`,
which is unrelated to this flow):

```json
{
  "code": 200,
  "msg": "success",
  "data": {
    "id": 342972029,
    "name": "v1.0.3",
    "note": "https://forgeu1.vercel.app/api/device/firmware/upgrade_desc?id=342972029&asset_id=298541203",
    "url": "https://github.com/.../U1_extended_1.0.3_upgrade.bin",
    "status": 200,
    "version": "1.0.3",
    "createDate": "2026-06-21T20:57:51",
    "modifiedDate": "2026-06-23T15:21:32"
  }
}
```

`url` points straight at the `.bin` GitHub release asset — `findAsset()` in
`_lib/github-releases.js` matches it on the `U1_<profile>_` filename prefix
CI gives each profile plus the `_upgrade.bin` suffix. `note`
points back at this same host's `GET /api/device/firmware/upgrade_desc`
(below), carrying `?id=`/`?asset_id=` (`release.id`/`binAsset.id` — not
`channel`/`build_profile` again) so it's pinned to the exact release and
asset just resolved here, rather than re-running channel resolution and
risking it land on something else if a new release publishes in between.
`unisrv` fetches both with its own `curl` handle (not intercepted by the
shim), so it still attaches its Snapmaker `Authorization: Bearer` header;
we just ignore it.

On failure, the status mirrors whatever GitHub returned (e.g. `403` on
rate-limit), falling back to `502` for network errors.

## `GET /api/device/firmware/upgrade_desc`

The `note` URL above. Takes `?id=`/`?asset_id=` (the release and asset ids
`latest.js` already resolved). `getReleaseByNumericId()` searches the cached
latest, recent (10) and `rolling` release responses for the id, and answers
`404` when none has it. It never requests a caller's id from GitHub, so unknown
ids do not use up the rate limit. The endpoint then builds the descriptor
`unisrv` downloads on demand — dynamically, from that release's live state,
rather than a static asset baked in at build time:

```json
{
  "name": "v1.0.3",
  "version": "1.0.3",
  "fullversion": "1.0.3",
  "size": 290327624,
  "md5": "8f14e45fceea167a5a36dedd4bea2543",
  "sha256": "8ddb1d6dc889f8c11d6ac708dd4858439b13e830d3bf93064e857433a70ff3c3",
  "release_notes": { "en-GB": ["Quick Actions panel...", "..."] }
}
```

`unisrv` verifies the downloaded firmware's MD5 against `md5`, failing the
update on a mismatch, so it must be real — but hashing the ~300MB `.bin` on
every device request would be far too slow. Instead, each CI workflow that
publishes a release (`.github/workflows/develop.yaml`, `release.yaml`)
hashes every `.bin` it just built, once, and passes them all in one call to
`.github/scripts/append_checksums.js`, which fills the
`<!-- CHECKSUMS_PLACEHOLDER -->` in that workflow's release-notes file
(`RELEASE.dev.md` for `develop`, `RELEASE.md` for `stable`/`testing`) with a
table — one row per built asset, keyed by its exact filename:

```markdown
## Checksums

| File | MD5 | SHA256 | Size |
| --- | --- | --- | --- |
| U1_extended_1.0.3_upgrade.bin | 8f14e45fceea167a5a36dedd4bea2543 | 8ddb1d6dc889f8c11d6ac708dd4858439b13e830d3bf93064e857433a70ff3c3 | 290327624 |
```

`extractChecksums()` in `_lib/github-releases.js` reads a row back out of
`release.body` at request time. `release_notes.en-GB`, by contrast, is
scraped straight from the *live* `## New Features and Key Changes` section
of `release.body` on every request, via `extractSection()` — so unlike the
static `upgrade_desc.json` release asset this replaced, hand-editing release
notes in the GitHub UI after publishing (normal for `stable`/`testing`,
which start out as a draft with `- TBD` placeholder notes) is reflected
immediately, with nothing needing to re-run or re-sync anything.

## Caching & config

Two independent cache layers, both on Cloudflare's edge Cache API:

- `current.js` and `upgrade_desc.js` cache their successful JSON responses
  keyed on the incoming request URL (see `cached()` in
  `_lib/github-releases.js`) for `CACHE_SECONDS` (1 min). Error responses and
  every `latest.js` response are `no-store`.
- `githubApi()` in `_lib/github-releases.js` separately caches each raw
  GitHub API call it makes, keyed on the GitHub API path alone
  (`CACHE_SECONDS`, or 5 seconds for a failed call, so a burst of devices during
  a GitHub outage or rate limit does not repeat it). This is what lets
  `latest.js` and `upgrade_desc.js` — two separate device requests that
  both resolve the same release — share one upstream GitHub API call
  instead of doubling it.

| Env var        | Required | Purpose                                                                    |
|----------------|----------|-------------------------------------------------------------------------------|
| `GITHUB_REPO`  | No       | `owner/repo`; defaults to `bloodf/ForgeU1`  |
| `GITHUB_TOKEN` | No       | Lifts GitHub's 60 req/hour unauthenticated rate limit                         |

Set them in the Cloudflare Pages dashboard (Settings → Environment
variables), not in this repo. Production and Preview (`develop.`) have their
own values, and a change applies from the next deployment.
