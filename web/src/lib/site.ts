export const repo = "https://github.com/bloodf/ForgeU1";
export const releases = repo + "/releases";
export const upstream = "https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware";
export const siteUrl = "https://forgeu1.vercel.app";

export function docUrl(slug: string) {
  return slug === "index" ? "/docs" : `/docs/${slug}`;
}
