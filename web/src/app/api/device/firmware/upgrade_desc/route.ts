// SPDX-License-Identifier: GPL-3.0-or-later
// SPDX-PackageHomePage: https://github.com/bloodf/ForgeU1
// SPDX-FileCopyrightText: Copyright (c) 2026 Heitor Ramon Ribeiro

import {
  extractChecksums,
  extractReleaseNotes,
  getErrorStatus,
  getReleaseByNumericId,
  isValidNumericId,
  jsonResponse,
  resolveReleaseVersion,
} from "@/lib/firmware-releases";

export const dynamic = "force-dynamic";

export async function GET(request: Request): Promise<Response> {
  const url = new URL(request.url);
  const releaseId = url.searchParams.get("id") || "";
  const assetId = url.searchParams.get("asset_id") || "";

  if (!isValidNumericId(releaseId) || !isValidNumericId(assetId)) {
    return jsonResponse(
      { error: "invalid or missing numeric 'id'/'asset_id' query params" },
      400,
    );
  }

  let release;
  try {
    release = await getReleaseByNumericId(releaseId);
  } catch (err) {
    return jsonResponse(
      { error: String(err instanceof Error ? err.message : err) },
      getErrorStatus(err),
    );
  }

  const binAsset = (release.assets || []).find(
    (asset) => String(asset.id) === assetId,
  );
  if (!binAsset) {
    return jsonResponse(
      { error: `release '${release.tag_name}' has no asset '${assetId}'` },
      404,
    );
  }

  const checksums = extractChecksums(release.body, binAsset.name);
  if (!checksums) {
    return jsonResponse(
      { error: `release '${release.tag_name}' has no checksums for '${binAsset.name}'` },
      404,
    );
  }

  const version = resolveReleaseVersion(release);
  return jsonResponse({
    name: release.name || release.tag_name,
    version,
    fullversion: version,
    size: checksums.size,
    md5: checksums.md5,
    sha256: checksums.sha256,
    release_notes: {
      "en-GB": extractReleaseNotes(release.body),
    },
  });
}
