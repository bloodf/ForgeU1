export const locales = [
  "en-GB", "pt-BR", "pt-PT", "es-ES", "fr-FR", "de-DE", "it-IT", "pl-PL",
  "tr-TR", "ja-JP", "ko-KR", "zh-CN", "zh-TW", "ru-RU", "he-IL",
] as const;
export type Locale = (typeof locales)[number];
export const defaultLocale: Locale = "en-GB";
export const localeNames: Record<Locale, string> = {
  "en-GB": "English", "pt-BR": "Português (Brasil)", "pt-PT": "Português (Portugal)",
  "es-ES": "Español", "fr-FR": "Français", "de-DE": "Deutsch", "it-IT": "Italiano",
  "pl-PL": "Polski", "tr-TR": "Türkçe", "ja-JP": "日本語", "ko-KR": "한국어",
  "zh-CN": "简体中文", "zh-TW": "繁體中文", "ru-RU": "Русский", "he-IL": "עברית",
};
export function isLocale(value: string): value is Locale {
  return locales.includes(value as Locale);
}
export function localizedPath(path: string, locale: Locale) {
  return locale === defaultLocale ? path : `/${locale}${path === "/" ? "" : path}`;
}
