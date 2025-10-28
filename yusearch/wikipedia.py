"""Small client for querying the Wikipedia REST API without external deps."""

from __future__ import annotations

import json
from typing import Optional
from urllib import error, request
from urllib.parse import quote

from .models import WikipediaSummary


class WikipediaClientError(RuntimeError):
    """Raised when the Wikipedia REST API cannot satisfy a request."""


class WikipediaClient:
    """Fetch and normalize structured data from Wikipedia."""

    SUMMARY_ENDPOINT = "https://en.wikipedia.org/api/rest_v1/page/summary/{title}"

    def __init__(self, opener: Optional[request.OpenerDirector] = None) -> None:
        self._opener = opener or request.build_opener()

    def _http_get(self, url: str) -> tuple[int, str]:
        req = request.Request(url, headers={"User-Agent": "Yusearch/1.0"})
        try:
            with self._opener.open(req, timeout=10) as resp:
                status = resp.getcode() or 200
                body = resp.read().decode("utf-8")
                return status, body
        except error.HTTPError as exc:
            return exc.code, exc.read().decode("utf-8", errors="ignore")
        except error.URLError as exc:  # pragma: no cover - exercised via integration
            raise WikipediaClientError(str(exc.reason) if hasattr(exc, "reason") else str(exc))

    def fetch_summary(self, topic: str) -> WikipediaSummary:
        """Retrieve a summary for ``topic`` via the REST API."""

        if not topic.strip():
            raise ValueError("topic must be a non-empty string")

        url = self.SUMMARY_ENDPOINT.format(title=quote(topic.replace(" ", "_")))
        status, body = self._http_get(url)

        if status != 200:
            raise WikipediaClientError(
                f"Wikipedia summary request for '{topic}' failed with status {status}"
            )

        payload = json.loads(body or "{}")
        extract = payload.get("extract") or ""
        description = payload.get("description")
        title = payload.get("title") or topic
        canonical_url = payload.get("content_urls", {}).get("desktop", {}).get("page") or payload.get("url")

        sentences = extract.split(". ")
        key_facts = [sentence.strip() for sentence in sentences if sentence.strip()][:3]

        return WikipediaSummary(
            title=title,
            description=description,
            summary=extract.strip(),
            url=canonical_url or url,
            key_facts=key_facts,
        )


__all__ = ["WikipediaClient", "WikipediaClientError"]
