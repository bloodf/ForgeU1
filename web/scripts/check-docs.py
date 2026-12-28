"""Check built pages against canonical documentation and message catalogs."""

import argparse
import json
import re
import sys
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

WEB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WEB.parent / "scripts"))
import build_docs_bundle as bundle

LOCALES = ("en-GB", "pt-BR", "pt-PT", "es-ES", "fr-FR", "de-DE", "it-IT", "pl-PL", "tr-TR", "ja-JP", "ko-KR", "zh-CN", "zh-TW", "ru-RU", "he-IL")


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.article = False
        self.headings = []
        self.ids = set()
        self.links = set()
        self.external_links = Counter()
        self.in_code = False
        self.raw_emphasis = False
        self.html = {}
        self.feed(path.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "html":
            self.html = attrs
        if tag == "article":
            self.article = True
        if tag == "code":
            self.in_code = True
        if self.article and tag in ("h1", "h2", "h3", "h4"):
            self.headings.append(attrs.get("id"))
        if "id" in attrs:
            self.ids.add(attrs["id"])
        if tag in ("a", "img"):
            link = attrs.get("href") or attrs.get("src") or ""
            self.links.add(link)
            url = urlsplit(link)
            if self.article and (url.scheme or url.netloc):
                self.external_links[link] += 1

    def handle_data(self, data):
        if self.article and not self.in_code and "**" in data:
            self.raw_emphasis = True

    def handle_endtag(self, tag):
        if tag == "article":
            self.article = False
        if tag == "code":
            self.in_code = False


def explicit_ids(body):
    ids = []
    fence = None
    for line in body.splitlines():
        marker = re.match(r"^[ \t]{0,3}(`{3,}|~{3,})(.*)$", line)
        if marker:
            if fence is None:
                fence = marker[1]
            elif marker[1].startswith(fence) and not marker[2].strip():
                fence = None
            continue
        heading = re.match(r"^[ \t]{0,3}(#{1,4})[ \t]+", line) if fence is None else None
        if heading:
            match = re.search(r"\{#([^}]+)\}\s*$", line)
            ids.append((len(heading.group(1)), match.group(1) if match else None))
    return ids


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--allow-missing", action="store_true", help="Allow untranslated documents to use English fallback")
    args = parser.parse_args()
    output = WEB / ".next/server/app"
    errors = []
    catalogs = {locale: json.loads((WEB / "content/messages" / f"{locale}.json").read_text()) for locale in LOCALES}
    base = catalogs["en-GB"]
    for locale, messages in catalogs.items():
        if messages.keys() != base.keys():
            errors.append(f"Message keys differ for {locale}")
        for key in base.keys() & messages.keys():
            placeholders = lambda value: sorted(re.findall(r"\{[A-Za-z][\w]*\}", value))
            if placeholders(base[key]) != placeholders(messages[key]):
                errors.append(f"Message placeholders differ for {locale}: {key}")

    slugs = [slug for category, _ in bundle.CATEGORIES for slug in bundle.TAXONOMY[category]]
    expected = {}
    for slug in slugs:
        source = WEB.parent / "docs" / f"{slug}.md"
        _, body = bundle.parse_frontmatter(source.read_text(encoding="utf-8-sig"), slug)
        expected[slug] = [(h["level"], h["id"]) for h in bundle.extract_headings(body)]

    pages = {}
    missing = 0
    for locale in LOCALES:
        prefix = "" if locale == "en-GB" else f"/{locale}"
        routes = [(prefix or "/", None)] + [(prefix + ("/docs" if slug == "index" else f"/docs/{slug}"), slug) for slug in slugs]
        for route, slug in routes:
            filename = "index.html" if route == "/" else route[1:] + ".html"
            try:
                page = pages[route] = Page(output / filename)
            except FileNotFoundError:
                errors.append(f"Missing built page: {route}")
                continue
            direction = "rtl" if locale == "he-IL" else "ltr"
            if page.html.get("lang") != locale or page.html.get("dir") != direction:
                errors.append(f"Wrong html language or direction on {route}")
            if slug is None:
                continue
            if page.headings != [heading_id for _, heading_id in expected[slug]]:
                errors.append(f"Heading IDs differ from the offline bundle on {route}")
            if page.raw_emphasis:
                errors.append(f"Unrendered bold Markdown on {route}")
            if locale != "en-GB":
                english = pages.get(route.removeprefix(prefix))
                if english and page.external_links != english.external_links:
                    errors.append(f"External article links differ from English on {route}")
                translated = WEB / "content/docs" / locale / f"{slug}.md"
                if translated.is_file():
                    _, body = bundle.parse_frontmatter(translated.read_text(encoding="utf-8-sig"), slug)
                    if explicit_ids(body) != expected[slug]:
                        errors.append(f"Explicit heading IDs differ from English in {translated.relative_to(WEB)}")
                else:
                    missing += 1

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

    try:
        primary, reference, stats = bundle.build_bundles(str(WEB.parent))
        if any(not doc["source_path"].startswith("docs/") for doc in json.loads(primary)["docs"]):
            errors.append("Offline bundle includes a non-English source path")
        json.loads(reference)
    except bundle.DocsBundleError as exc:
        errors.append(f"Offline bundle validation failed: {exc}")
    if missing and not args.allow_missing:
        errors.append(f"{missing} documents use English fallback; complete translations before release")
    if errors:
        sys.exit("\n".join(errors))
    print(f"Checked {len(pages)} pages, {len(LOCALES)} catalogs, links and canonical headings. {missing} documents use English fallback.")
    print(f"Offline bundles: {stats['primary_bytes']} B ({stats['primary_gzip_bytes']} B gzip), {stats['reference_bytes']} B ({stats['reference_gzip_bytes']} B gzip).")


if __name__ == "__main__":
    main()
