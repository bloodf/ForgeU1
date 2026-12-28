import Link from "next/link";
import { notFound } from "next/navigation";
import { ArrowLeft, ArrowRight, Link2 } from "lucide-react";
import Markdown, { defaultUrlTransform } from "react-markdown";
import remarkGfm from "remark-gfm";
import rehypeRaw from "rehype-raw";
import rehypeSanitize from "rehype-sanitize";
import rehypeHighlight from "rehype-highlight";
import { getGuideGroups, getDocs, resolveUrl } from "@/lib/docs";
import { getMessages } from "@/lib/messages";
import { defaultLocale, type Locale } from "@/lib/i18n";
import { docUrl } from "@/lib/site";
import { CodeBlock, Contents, Sidebar } from "@/components/reader";
import { DocsBanner, Hub } from "@/components/docs-overview";
import { Callout } from "@/components/callout";


export function Guide({ slug, locale = defaultLocale }: { slug: string; locale?: Locale }) {
  const m = getMessages(locale);
  const docs = getDocs(locale);
  const guideGroups = getGuideGroups(docs);
  const doc = docs.find((d) => d.slug === slug) ?? notFound();
  const position = docs.indexOf(doc);
  const previous = docs[position - 1];
  const next = docs[position + 1];

  // Assign IDs in document order after sanitizing user-authored HTML.
  function anchorHeadings() {
    type Node = { tagName?: string; properties?: Record<string, unknown>; children?: Node[] };
    return (root: Node) => {
      let i = 0;
      function walk(node: Node) {
        if (node.tagName && /^h[1-4]$/.test(node.tagName) && node.properties) {
          const heading = doc.headings[i++];
          if (heading) node.properties.id = heading.id;
        }
        node.children?.forEach(walk);
      }
      walk(root);
    };
  }

  function heading(Tag: "h1" | "h2" | "h3" | "h4") {
    return function Section({ id, children }: { id?: string; children?: React.ReactNode }) {
      return (
        <Tag id={id}>
          {children}
          {id && (
            <a href={"#" + id} className="permalink" aria-label={m.sectionLink}>
              <Link2 size={17} />
            </a>
          )}
        </Tag>
      );
    };
  }

  return (
    <main id="content" className="reader">
      <DocsBanner doc={doc} locale={locale} />
      {doc.slug === "index" && <Hub docs={docs} guideGroups={guideGroups} locale={locale} />}
      <div className="reading-grid" id="guide-reader">
        <Sidebar key={doc.slug} slug={doc.slug} groups={guideGroups} locale={locale} />
        <div className="article-wrap min-w-0">
          <article className="panel">
            {doc.fallback && <p role="status">{m.fallback}</p>}
            <div lang={doc.fallback ? "en-GB" : locale} dir={doc.fallback ? "ltr" : undefined}>
            <Markdown
              remarkPlugins={[remarkGfm]}
              rehypePlugins={[
                rehypeRaw,
                rehypeSanitize,
                [rehypeHighlight, { aliases: { ini: ["cfg"] } }],
                anchorHeadings,
              ]}
              urlTransform={(url) => defaultUrlTransform(resolveUrl(url, doc.slug, locale))}
              components={{
                h1: heading("h1"),
                h2: heading("h2"),
                h3: heading("h3"),
                h4: heading("h4"),
                blockquote: ({ children }) => <Callout messages={m}>{children}</Callout>,
                pre: ({ node, children }) => {
                  const code = node?.children[0];
                  const classes = code?.type === "element" ? code.properties.className : null;
                  const language =
                    String(classes || "").match(/(?:^|[,\s])language-([^,\s]+)/)?.[1] || "text";
                  return <CodeBlock language={language}>{children}</CodeBlock>;
                },
                table: ({ children }) => (
                  <div className="table-scroll" tabIndex={0}>
                    <table>{children}</table>
                  </div>
                ),
                a: ({ href, children }) =>
                  href?.startsWith("/docs/") || href === "/docs" ? (
                    <Link href={href}>{children}</Link>
                  ) : (
                    <a href={href}>{children}</a>
                  ),
              }}
            >
              {doc.markdown}
            </Markdown>
            </div>
          </article>
          <nav className="page-turn" aria-label={m.adjacentGuides}>
            {previous && (
              <Link className="panel" href={docUrl(previous.slug, locale)}>
                <span>
                  <ArrowLeft size={14} /> {m.previous}
                </span>
                {previous.title}
              </Link>
            )}
            {next && (
              <Link className="panel next" href={docUrl(next.slug, locale)}>
                <span>
                  {m.next} <ArrowRight size={14} />
                </span>
                {next.title}
              </Link>
            )}
          </nav>
        </div>
        <Contents headings={doc.headings.filter((h) => h.level > 1)} />
      </div>
    </main>
  );
}
