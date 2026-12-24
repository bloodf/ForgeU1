// SPDX-License-Identifier: GPL-3.0-or-later
// SPDX-PackageHomePage: https://github.com/bloodf/ForgeU1
// SPDX-FileCopyrightText: Copyright (c) 2026 Heitor Ramon Ribeiro

import {
  CHANNELS,
  DEVELOP_RELEASE_TAG,
  type FirmwareChannel,
  compareSemver,
  findReleaseAsset,
  getErrorStatus,
  getPublicOrigin,
  isNoAssetError,
  isValidBuildProfile,
  jsonResponse,
  resolveReleaseVersion,
  toApiTimestamp,
} from "@/lib/firmware-releases";

export const dynamic = "force-dynamic";

const BIN_ASSET_PREFIX = "U1_";
const BIN_ASSET_SUFFIX = "_upgrade.bin";

function upToDate(origin: string, fullversion: string, notice?: string) {
  const noteUrl = new URL("/api/device/firmware/current", origin);
  noteUrl.searchParams.set("fullversion", fullversion);
  const now = toApiTimestamp(new Date().toISOString());

  const body: Record<string, unknown> = {
    code: 200,
    msg: "success",
    data: {
      id: 0,
      name: fullversion,
      note: noteUrl.toString(),
      url: new URL("/docs/firmware_upgrade", origin).toString(),
      status: 200,
      version: fullversion,
      createDate: now,
      modifiedDate: now,
    },
  };
  if (notice) {
    body.notice = notice;
  }
  return body;
}

export async function GET(request: Request): Promise<Response> {
  const url = new URL(request.url);
  const origin = getPublicOrigin(request);
  const channel = (url.searchParams.get("channel") || "stable").toLowerCase();
  const fullversion = url.searchParams.get("fullversion") || "";
  const buildProfile = url.searchParams.get("build_profile") || "extended";

  if (!CHANNELS.includes(channel as FirmwareChannel)) {
    return jsonResponse(
      {
        code: 400,
        msg: `invalid channel '${channel}', expected one of: ${CHANNELS.join(", ")}`,
        data: null,
      },
      400,
    );
  }
  if (!isValidBuildProfile(buildProfile)) {
    return jsonResponse(
      {
        code: 400,
        msg: `invalid build_profile '${buildProfile}'`,
        data: null,
      },
      400,
    );
  }

  let release;
  let binAsset;
  let resolvedChannel: FirmwareChannel;
  try {
    ({ release, asset: binAsset, channel: resolvedChannel } = await findReleaseAsset(
      channel as FirmwareChannel,
      `${BIN_ASSET_PREFIX}${buildProfile}_`,
      BIN_ASSET_SUFFIX,
    ));
  } catch (err) {
    if (isNoAssetError(err) && fullversion) {
      return jsonResponse(
        upToDate(
          origin,
          fullversion,
          `No '${buildProfile}' build is published by this project, so no upgrade is offered for it.`,
        ),
        200,
        { noStore: true },
      );
    }
    const status = getErrorStatus(err);
    return jsonResponse(
      {
        code: status,
        msg: String(err instanceof Error ? err.message : err),
        data: null,
      },
      status,
    );
  }

  const newVersion = resolveReleaseVersion(release);
  if (fullversion) {
    // Rolling builds differ only by commit hash, which has no order.
    const isRolling = release.tag_name.toLowerCase() === DEVELOP_RELEASE_TAG;
    const cmp = isRolling ? null : compareSemver(newVersion, fullversion);
    if (newVersion === fullversion || (cmp !== null && cmp <= 0)) {
      return jsonResponse(upToDate(origin, fullversion), 200, { noStore: true });
    }
  }
  const noteUrl = new URL("/api/device/firmware/upgrade_desc", origin);
  noteUrl.searchParams.set("id", String(release.id));
  noteUrl.searchParams.set("asset_id", String(binAsset.id));

  const body: Record<string, unknown> = {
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

  if (resolvedChannel !== channel) {
    body.notice = `No '${buildProfile}' build is published on the '${channel}' channel; offering the '${resolvedChannel}' build instead.`;
  }

  return jsonResponse(body, 200, { noStore: true });
}
