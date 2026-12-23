"""Compare the built HTML with the printer's offline documentation."""

import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

WEB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WEB.parent / "scripts"))
import build_docs_bundle as bundle


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.article = False
        self.headings = []
        self.ids = set()
        self.links = set()
        self.feed(path.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "article":
            self.article = True
        if self.article and tag in ("h1", "h2", "h3", "h4"):
            self.headings.append(attrs.get("id"))
        if "id" in attrs:
            self.ids.add(attrs["id"])
        if tag in ("a", "img"):
            self.links.add(attrs.get("href") or attrs.get("src") or "")

    def handle_endtag(self, tag):
        if tag == "article":
            self.article = False


def main():
    output = WEB / ".next/server/app"
    pages = {"/": Page(output / "index.html")}
    errors = []
    count = 0
    for category, _ in bundle.CATEGORIES:
        for slug in bundle.TAXONOMY[category]:
            route = "/docs" if slug == "index" else f"/docs/{slug}"
            page = pages[route] = Page(output / f"{route[1:]}.html")
            source = WEB.parent / "docs" / f"{slug}.md"
            _, body = bundle.parse_frontmatter(source.read_text(encoding="utf-8-sig"), slug)
            expected = [h["id"] for h in bundle.extract_headings(body)]
            count += len(expected)
            if page.headings != expected:
                errors.append(f"Heading IDs differ from the offline bundle on {route}")

    for route, page in pages.items():
        for link in sorted(page.links):
            url = urlsplit(link)
            if url.scheme or url.netloc:
                continue
            target = unquote(url.path) or route
            if target in pages and link:
                if not url.fragment or unquote(url.fragment) in pages[target].ids:
                    continue
            elif target.startswith("/") and (WEB / "public" / target[1:]).is_file():
                continue
            errors.append(f"Broken link on {route}: {link!r}")

    if errors:
        sys.exit("\n".join(errors))
    print(f"Checked the homepage, {len(pages) - 1} docs, {count} heading IDs and local links.")


if __name__ == "__main__":
    main()
