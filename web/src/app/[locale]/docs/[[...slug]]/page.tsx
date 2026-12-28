import { notFound } from "next/navigation";
import { Guide } from "@/components/guide";
import { getDocs } from "@/lib/docs";
import { isLocale } from "@/lib/i18n";
import { docUrl } from "@/lib/site";
import { alternateLanguages, metadata } from "../../../(en)/layout";

type Props = { params: Promise<{ locale: string; slug?: string[] }> };
export const dynamicParams = false;
export function generateStaticParams() {
  return getDocs().map(({ slug }) => ({ slug: slug === "index" ? [] : slug.split("/") }));
}
export async function generateMetadata({ params }: Props) {
  const { locale, slug: parts } = await params;
  if (!isLocale(locale)) notFound();
  const slug = parts?.join("/") || "index";
  const doc = getDocs(locale).find((item) => item.slug === slug) ?? notFound();
  return { title: doc.title, description: doc.excerpt, openGraph: { ...metadata.openGraph, title: doc.title, description: doc.excerpt }, alternates: { languages: alternateLanguages(docUrl(slug)) } };
}
export default async function Page({ params }: Props) {
  const { locale, slug } = await params;
  if (!isLocale(locale)) notFound();
  return <Guide locale={locale} slug={slug?.join("/") || "index"} />;
}
