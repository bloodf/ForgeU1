import Link from "next/link";
import { notFound } from "next/navigation";
import { ArrowLeft, ArrowRight, Link2, Pencil } from "lucide-react";
import Markdown, { defaultUrlTransform } from "react-markdown";
import remarkGfm from "remark-gfm";
import rehypeRaw from "rehype-raw";
import rehypeSanitize from "rehype-sanitize";
import rehypeHighlight from "rehype-highlight";
import { CATEGORIES, docs, resolveUrl } from "@/lib/docs";
import { docUrl, repo } from "@/lib/site";
import { CodeBlock, Contents, Sidebar } from "@/components/reader";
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
          <a href={"#" + id} className="permalink" aria-label="Link to this section">
            <Link2 size={17} />
          </a>
        </Tag>
      );
    };
  }

  return (
    <main id="content" className="reader">
      <Sidebar key={doc.slug}>
        {CATEGORIES.map(([key, label]) => (
          <details key={key} open={doc.category === key || key === "start"}>
            <summary>{label}</summary>
            {docs
              .filter((d) => d.category === key)
              .map((d) => (
                <Link
                  href={docUrl(d.slug)}
                  key={d.slug}
                  aria-current={d.slug === doc.slug ? "page" : undefined}
                >
                  {d.title}
                </Link>
              ))}
          </details>
        ))}
      </Sidebar>
      <div className="article-wrap min-w-0">
        <div className="crumb flex items-center flex-wrap justify-between gap-2">
          <span>
            <Link href="/docs">Docs</Link> / {doc.categoryLabel}
          </span>
          <a href={`${repo}/edit/develop/docs/${doc.slug}.md`}>
            <Pencil size={13} /> Edit this page
          </a>
        </div>
        <article>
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
              pre: ({ children }) => <CodeBlock>{children}</CodeBlock>,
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
            <Link href={docUrl(previous.slug)}>
              <span>
                <ArrowLeft size={14} /> Previous
              </span>
              {previous.title}
            </Link>
          )}
          {next && (
            <Link className="next" href={docUrl(next.slug)}>
              <span>
                Next <ArrowRight size={14} />
              </span>
              {next.title}
            </Link>
          )}
        </nav>
      </div>
      <Contents headings={doc.headings.filter((h) => h.level > 1)} />
    </main>
  );
}
