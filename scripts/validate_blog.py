#!/usr/bin/env python3
"""Validate generated public blog discovery documents without network access."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse, unquote
from xml.etree import ElementTree as ET
import unittest
import build_blog as blog

ROOT = Path(__file__).resolve().parent.parent


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.alternates = []
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "link" and a.get("rel") == "alternate" and a.get("hreflang") and a.get("href"):
            self.alternates.append(a["href"])


def check_local_url(url):
    parsed = urlparse(url)
    if parsed.hostname != "tonforce.app":
        return
    relative = unquote(parsed.path).lstrip("/")
    path = ROOT / relative
    if parsed.path.endswith("/"):
        path = path / "index.html"
    if not path.is_file():
        raise AssertionError(f"Missing local discovery URL: {url}")


class BlogChecks(unittest.TestCase):
    def test_dates_use_utc(self):
        value = blog.parse_date("2026-05-29T20:43:00.000+03:00")
        self.assertEqual(blog.iso_date(value), "2026-05-29T17:43:00Z")
        self.assertIn("17:43:00 +0000", blog.rss_date(value))

    def test_safe_sitemap_path(self):
        url = blog.post_url_for("ru", "тест & test")
        self.assertIn("%26", url)
        xml = blog.build_sitemap({"ru": [{"slug": "тест & test", "date": blog.parse_date("2027-01-01")} ]})
        self.assertIn(url, xml)
        ET.fromstring(xml)

    def test_generated_xml_and_real_urls(self):
        root = ET.parse(ROOT / "sitemap.xml").getroot()
        for loc in root.findall("{http://www.sitemaps.org/schemas/sitemap/0.9}url/{http://www.sitemaps.org/schemas/sitemap/0.9}loc"):
            check_local_url(loc.text)
        for cfg in blog.LANGUAGES.values():
            folder = ROOT / cfg["path"]
            feed = ET.parse(folder / "rss.xml")
            for link in feed.findall("./channel/item/link"):
                check_local_url(link.text)
            for file in folder.glob("*.html"):
                # Only published index and generated articles; legacy/orphan checks are separate.
                published = {p["slug"] for p in blog.load_posts_for_lang(next(code for code, c in blog.LANGUAGES.items() if c is cfg))}
                if file.stem != "index" and file.stem not in published:
                    continue
                parser = Links()
                parser.feed(file.read_text(encoding="utf-8"))
                for href in parser.alternates:
                    check_local_url(href)


if __name__ == "__main__":
    unittest.main()
