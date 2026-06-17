from __future__ import annotations

from bs4 import BeautifulSoup

from mcp_search_server.models import SearchResult
from mcp_search_server.session import _SessionMixin


class GoogleSearch(_SessionMixin):
    def search(self, query: str, num: int = 10) -> list[SearchResult]:
        resp = self._request(
            "https://www.google.com/search",
            params={"q": query, "num": num, "hl": "zh-CN"},
        )
        resp.raise_for_status()
        return self._parse(resp.text, num)

    def _parse(self, html: str, num: int) -> list[SearchResult]:
        soup = BeautifulSoup(html, "lxml")
        results = []
        for item in soup.select("div.g"):
            if len(results) >= num:
                break
            title_el = item.select_one("h3 a")
            snippet_el = item.select_one(".VwiC3b, [data-sncf]")
            if title_el:
                results.append(SearchResult(
                    title=title_el.get_text(strip=True),
                    url=title_el.get("href", ""),
                    snippet=snippet_el.get_text(strip=True) if snippet_el else "",
                    source="google",
                ))
        return results
