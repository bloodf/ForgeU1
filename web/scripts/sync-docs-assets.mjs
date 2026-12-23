import { cp, mkdir, rm } from "node:fs/promises";
import { fileURLToPath } from "node:url";

const output = new URL("../public/docs-assets/", import.meta.url);
await mkdir(output, { recursive: true });
for (const folder of ["screenshots", "images"]) {
  const source = new URL(`../../docs/${folder}`, import.meta.url);
  const target = new URL(folder, output);
  await rm(target, { recursive: true, force: true });
  await cp(fileURLToPath(source), fileURLToPath(target), {
    recursive: true,
    filter: (file) => !file.endsWith("/.DS_Store"),
  });
}
