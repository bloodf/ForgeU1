import { notFound } from "next/navigation";
import { getMessages } from "@/lib/messages";
import { alternateLanguages, metadata, SiteLayout } from "../(en)/layout";
import { defaultLocale, isLocale, locales } from "@/lib/i18n";

export const dynamicParams = false;
export function generateStaticParams() {
  return locales.filter((locale) => locale !== defaultLocale).map((locale) => ({ locale }));
}
export async function generateMetadata({ params }: { params: Promise<{ locale: string }> }) {
  const { locale } = await params;
  if (!isLocale(locale)) notFound();
  const m = getMessages(locale);
  return { ...metadata, title: { default: `ForgeU1 — ${m.landing074}`, template: "%s · ForgeU1" }, description: m.footerTagline, openGraph: { ...metadata.openGraph, title: `ForgeU1 — ${m.landing074}`, description: m.footerTagline }, alternates: { languages: alternateLanguages("/") } };
}
export default async function LocaleLayout({ children, params }: { children: React.ReactNode; params: Promise<{ locale: string }> }) {
  const { locale } = await params;
  if (!isLocale(locale) || locale === defaultLocale) notFound();
  return <SiteLayout locale={locale}>{children}</SiteLayout>;
}
