// SPDX-License-Identifier: GPL-3.0-or-later
// SPDX-PackageHomePage: https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware
// SPDX-FileCopyrightText: Copyright (c) 2026 @paxx12
// 
import {
  CHANNELS,
  DEVELOP_RELEASE_TAG,
  compareSemver,
  findReleaseAsset,
  isValidBuildProfile,
  jsonResponse,
  resolveReleaseVersion,
} from "../../../_lib/github-releases.js";

const BIN_ASSET_PREFIX = "U1_";
const BIN_ASSET_SUFFIX = "_upgrade.bin";

// Trims the fractional-seconds/`Z` suffix GitHub timestamps carry, to match
// the plain `YYYY-MM-DDTHH:MM:SS` shape of Snapmaker's own API responses.
function toApiTimestamp(iso) {
  return iso.replace(/\.\d+Z$/, "").replace(/Z$/, "");
}

// Descriptor whose `note` resolves (see `current.js`) to
// the device's own `fullversion`, so `unisrv` sees no newer version and
// never follows `url`.
function upToDate(url, fullversion, notice) {
  const noteUrl = new URL("/api/device/firmware/current", url.origin);
  noteUrl.searchParams.set("fullversion", fullversion);

  const body = {
    code: 200,
    msg: "success",
    data: {
      id: 0,
      name: fullversion,
      note: noteUrl.toString(),
      url: new URL("/docs/firmware_upgrade", url.origin).toString(),
      status: 200,
      version: fullversion,
      createDate: toApiTimestamp(new Date().toISOString()),
      modifiedDate: toApiTimestamp(new Date().toISOString()),
    },
  };
  if (notice) body.notice = notice;
  return body;
}

export async function onRequestGet(context) {
  const { request, env } = context;
  const url = new URL(request.url);
  const channel = (url.searchParams.get("channel") || "stable").toLowerCase();
  const fullversion = url.searchParams.get("fullversion") || "";
  const buildProfile = url.searchParams.get("build_profile") || "extended";

  if (!CHANNELS.includes(channel)) {
    return jsonResponse(
      { code: 400, msg: `invalid channel '${channel}', expected one of: ${CHANNELS.join(", ")}`, data: null },
      400,
    );
  }
  if (!isValidBuildProfile(buildProfile)) {
    return jsonResponse({ code: 400, msg: `invalid build_profile '${buildProfile}'`, data: null }, 400);
  }

  let release;
  let binAsset;
  let resolvedChannel;
  try {
    ({ release, asset: binAsset, channel: resolvedChannel } = await findReleaseAsset(
      channel, `${BIN_ASSET_PREFIX}${buildProfile}_`, BIN_ASSET_SUFFIX, env,
    ));
  } catch (err) {
    // A profile this project never publishes (a fork's or a local build's,
    // e.g. `extended-<user>`) is answered as "already up to date" rather
    // than with an error: `unisrv` retries a failed check every 60 seconds for as
    // long as it is connected to the cloud, but rechecks only once a day
    // after its own fullversion comes back as the latest one.
    if (err.noAsset && fullversion) {
      return jsonResponse(
        upToDate(
          url,
          fullversion,
          `No '${buildProfile}' build is published by this project, so no upgrade is offered for it.`,
        ),
        200,
        { noStore: true },
      );
    }
    const status = err.status || 502;
    return jsonResponse({ code: status, msg: String(err.message || err), data: null }, status);
  }

  const newVersion = resolveReleaseVersion(release);
  if (fullversion) {
    // Rolling builds differ only by commit hash, which has no order.
    const isRolling = release.tag_name.toLowerCase() === DEVELOP_RELEASE_TAG;
    const cmp = isRolling ? null : compareSemver(newVersion, fullversion);
    if (newVersion === fullversion || (cmp !== null && cmp <= 0)) {
      return jsonResponse(upToDate(url, fullversion), 200, { noStore: true });
    }
  }

  // `upgrade_desc.js` builds this descriptor dynamically from the same
  // release, rather than us pointing at a static `_upgrade_desc.json`
  // release asset — see that endpoint for why. Pinned to the exact
  // `release`/`binAsset` we just resolved (by id, not `channel`/
  // `build_profile` again) so it can't drift onto a different release if
  // a new one gets published between this request and the device following
  // `note` — a plain re-run of channel resolution could otherwise pick
  // something newer for `testing`/`stable`.
  const noteUrl = new URL("/api/device/firmware/upgrade_desc", url.origin);
  noteUrl.searchParams.set("id", release.id);
  noteUrl.searchParams.set("asset_id", binAsset.id);

  const body = {
    code: 200,
    msg: "success",
    data: {
      id: release.id,
      name: release.name || release.tag_name,
      note: noteUrl.toString(),
      url: binAsset.browser_download_url,
      status: 200,
      version: newVersion,
      createDate: toApiTimestamp(release.created_at),
      modifiedDate: toApiTimestamp(release.published_at || release.created_at),
    },
  };

  // Kept out of `msg` (left exactly `success`, as stock `unisrv` gets it
  // from Snapmaker's own API) so only our own quick action surfaces it.
  if (resolvedChannel !== channel) {
    body.notice = `No '${buildProfile}' build is published on the '${channel}' channel; offering the '${resolvedChannel}' build instead.`;
  }

  return jsonResponse(body, 200, { noStore: true });
}
