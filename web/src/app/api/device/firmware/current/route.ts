// SPDX-License-Identifier: GPL-3.0-or-later
// SPDX-PackageHomePage: https://github.com/bloodf/ForgeU1
// SPDX-FileCopyrightText: Copyright (c) 2026 Heitor Ramon Ribeiro

import { jsonResponse } from "@/lib/firmware-releases";

export const dynamic = "force-dynamic";

export async function GET(request: Request): Promise<Response> {
  const fullversion = new URL(request.url).searchParams.get("fullversion") || "";
  if (!fullversion) {
    return jsonResponse(
      { error: "missing required 'fullversion' query param" },
      400,
    );
  }

  return jsonResponse({
    name: fullversion,
    version: fullversion,
    fullversion,
    size: 0,
    md5: "d41d8cd98f00b204e9800998ecf8427e",
    sha256: "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
    release_notes: { "en-GB": [] },
  });
}
