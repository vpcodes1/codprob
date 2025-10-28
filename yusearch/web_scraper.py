"""Generic HTML scraper that extracts high-signal snippets from a page."""

from __future__ import annotations

from html.parser import HTMLParser
from typing import List, Optional
from urllib import request
from urllib.parse import urlparse

from .models import WebPageInsights


class _ContentExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.tag_stack: List[str] = []
        self.title_parts: List[str] = []
        self.headings: List[str] = []
        self.paragraphs: List[str] = []

    def handle_starttag(self, tag: str, attrs):  # type: ignore[override]
        self.tag_stack.append(tag.lower())

    def handle_endtag(self, tag: str):  # type: ignore[override]
        tag = tag.lower()
        if self.tag_stack and self.tag_stack[-1] == tag:
            self.tag_stack.pop()
        else:
            try:
                self.tag_stack.remove(tag)
            except ValueError:
                pass

    def handle_data(self, data: str):  # type: ignore[override]
        text = " ".join(data.split())
        if not text:
            return

        if self.tag_stack and self.tag_stack[-1] == "title":
            self.title_parts.append(text)
            return

        if not self.tag_stack:
            return

        tag = self.tag_stack[-1]
        if tag in {"h1", "h2", "h3"}:
            self.headings.append(text)
        elif tag == "p":
            self.paragraphs.append(text)


class WebPageScraper:
    """Fetch and parse a public web page for high value talking points."""

    def __init__(self, opener: Optional[request.OpenerDirector] = None) -> None:
        self._opener = opener or request.build_opener()

    def scrape(self, url: str) -> WebPageInsights:
        if not url.lower().startswith(("http://", "https://")):
            parsed = urlparse(url, scheme="https")
            url = parsed.geturl()

        req = request.Request(url, headers={"User-Agent": "Yusearch/1.0"})
        with self._opener.open(req, timeout=10) as resp:
            html = resp.read().decode("utf-8", errors="ignore")

        parser = _ContentExtractor()
        parser.feed(html)

        title = " ".join(parser.title_parts) or None
        paragraphs = parser.paragraphs[:20]
        summary = " ".join(paragraphs[:2]) if paragraphs else None

        return WebPageInsights(
            url=url,
            title=title,
            headings=parser.headings[:10],
            summary=summary,
            paragraphs=paragraphs,
        )


__all__ = ["WebPageScraper"]
