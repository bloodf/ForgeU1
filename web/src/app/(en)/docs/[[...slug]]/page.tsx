import { notFound } from "next/navigation";
import { Guide } from "@/components/guide";
import { docs } from "@/lib/docs";
import { alternateLanguages, metadata } from "../../layout";
import { docUrl } from "@/lib/site";

type Props = { params: Promise<{ slug?: string[] }> };
export const dynamicParams = false;
export function generateStaticParams() {
  return docs.map(({ slug }) => ({ slug: slug === "index" ? [] : slug.split("/") }));
}
export async function generateMetadata({ params }: Props) {
  const slug = (await params).slug?.join("/") || "index";
  const doc = docs.find((item) => item.slug === slug) ?? notFound();
  return { title: doc.title, description: doc.excerpt, openGraph: { ...metadata.openGraph, title: doc.title, description: doc.excerpt }, alternates: { languages: alternateLanguages(docUrl(slug)) } };
}
export default async function Page({ params }: Props) {
  return <Guide slug={(await params).slug?.join("/") || "index"} />;
}
