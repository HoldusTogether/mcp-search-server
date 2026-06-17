from __future__ import annotations

from bs4 import BeautifulSoup

from mcp_search_server.models import SearchResult
from mcp_search_server.session import _SessionMixin


class DuckDuckGoSearch(_SessionMixin):
    def search(self, query: str, num: int = 10) -> list[SearchResult]:
        resp = self._post(
            "https://html.duckduckgo.com/html/",
            data={"q": query},
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
        resp.raise_for_status()
        return self._parse(resp.text, num)

    def _parse(self, html: str, num: int) -> list[SearchResult]:
        soup = BeautifulSoup(html, "lxml")
        results = []
        for item in soup.select(".result"):
            if len(results) >= num:
                break
            title_el = item.select_one(".result__title a")
            snippet_el = item.select_one(".result__snippet")
            if title_el:
                url = title_el.get("href", "")
                if url.startswith("//"):
                    url = "https:" + url
                results.append(SearchResult(
                    title=title_el.get_text(strip=True),
                    url=url,
                    snippet=snippet_el.get_text(strip=True) if snippet_el else "",
                    source="duckduckgo",
                ))
        return results
