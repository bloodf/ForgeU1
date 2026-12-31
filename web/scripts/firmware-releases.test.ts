// SPDX-License-Identifier: GPL-3.0-or-later
// Run from web/ with `bun test scripts/firmware-releases.test.ts`.
import assert from "node:assert/strict";
import { test } from "node:test";
import { extractReleaseNotes } from "../src/lib/firmware-releases";
import { extractReleaseNotes as cloudflareNotes } from "../../docs/functions/_lib/github-releases.js";

for (const extract of [extractReleaseNotes, cloudflareNotes]) {
  test("release notes include quoted warnings, paragraphs and bullets before changes", () => {
    const body = `## Notice

> **ForgeU1 notice**: ForgeU1 \`v1.1.0\`

> **Warning**: Use at your own risk.
>
> Reproduce problems on stock firmware.

**This release has not been tested on a physical Snapmaker U1.**
See the hardware checklist.

- Install the matching Base.
- Split modular updates

## Features
- Split modular updates

## Bug Fixes
- Fix a race

## Install
- Ignored`;
    assert.deepEqual(extract(body), [
      "**ForgeU1 notice**: ForgeU1 `v1.1.0`",
      "**Warning**: Use at your own risk.",
      "Reproduce problems on stock firmware.",
      "**This release has not been tested on a physical Snapmaker U1.** See the hardware checklist.",
      "Install the matching Base.",
      "Split modular updates",
      "Fix a race",
    ]);
  });

  test("repeated notices keep paragraphs and tab-separated bullets distinct", () => {
    const body = "## Notice\nFirst\n## Features\n-\tChange\n## Notice\nSecond\n> -\tThird\n-\tFourth";
    assert.deepEqual(extract(body), ["First", "Second", "Third", "Fourth", "Change"]);
  });

  test("notices precede legacy changes", () => {
    for (const heading of ["New Features and Key Changes", "Changes Since Last Release"]) {
      const body = `## ${heading}\n- Change\n## Notice\n- Warning\n## Features\n- Ignored`;
      assert.deepEqual(extract(body), ["Warning", "Change"]);
    }
  });
}
