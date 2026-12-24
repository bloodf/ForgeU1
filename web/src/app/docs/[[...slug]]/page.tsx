import Link from "next/link";
import { notFound } from "next/navigation";
import { ArrowLeft, ArrowRight, Link2 } from "lucide-react";
import Markdown, { defaultUrlTransform } from "react-markdown";
import remarkGfm from "remark-gfm";
import rehypeRaw from "rehype-raw";
import rehypeSanitize from "rehype-sanitize";
import rehypeHighlight from "rehype-highlight";
import { guideGroups, docs, resolveUrl } from "@/lib/docs";
import { docUrl } from "@/lib/site";
import { CodeBlock, Contents, Sidebar } from "@/components/reader";
import { DocsBanner, Hub } from "./overview";
import { Callout } from "./callout";
import "./reader.css";

type Props = { params: Promise<{ slug?: string[] }> };

export const dynamicParams = false;

export function generateStaticParams() {
  return docs.map(({ slug }) => ({ slug: slug === "index" ? [] : slug.split("/") }));
}

async function getDoc({ params }: Props) {
  const slug = (await params).slug?.join("/") || "index";
  return docs.find((d) => d.slug === slug) ?? notFound();
}

export async function generateMetadata(props: Props) {
  const doc = await getDoc(props);
  return { title: doc.title, description: doc.excerpt };
}

export default async function Guide(props: Props) {
  const doc = await getDoc(props);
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
            <a href={"#" + id} className="permalink" aria-label="Link to this section">
              <Link2 size={17} />
            </a>
          )}
        </Tag>
      );
    };
  }

  return (
    <main id="content" className="reader">
      <DocsBanner doc={doc} />
      {doc.slug === "index" && <Hub />}
      <div className="reading-grid" id="guide-reader">
        <Sidebar key={doc.slug} slug={doc.slug} groups={guideGroups} />
        <div className="article-wrap min-w-0">
          <article className="panel">
            <Markdown
              remarkPlugins={[remarkGfm]}
              rehypePlugins={[
                rehypeRaw,
                rehypeSanitize,
                [rehypeHighlight, { aliases: { ini: ["cfg"] } }],
                anchorHeadings,
              ]}
              urlTransform={(url) => defaultUrlTransform(resolveUrl(url, doc.slug))}
              components={{
                h1: heading("h1"),
                h2: heading("h2"),
                h3: heading("h3"),
                h4: heading("h4"),
                blockquote: Callout,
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
          </article>
          <nav className="page-turn" aria-label="Adjacent guides">
            {previous && (
              <Link className="panel" href={docUrl(previous.slug)}>
                <span>
                  <ArrowLeft size={14} /> Previous
                </span>
                {previous.title}
              </Link>
            )}
            {next && (
              <Link className="panel next" href={docUrl(next.slug)}>
                <span>
                  Next <ArrowRight size={14} />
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
