from __future__ import annotations

from bs4 import BeautifulSoup

from mcp_search_server.models import SearchResult, detect_language
from mcp_search_server.session import _SessionMixin


class BingSearch(_SessionMixin):
    def search(self, query: str, num: int = 10) -> list[SearchResult]:
        is_zh = detect_language(query) == "zh"
        params = {"q": query, "count": num}
        if is_zh:
            params["mkt"] = "zh-CN"
            params["setlang"] = "zh-Hans"
            params["cc"] = "cn"
        base_url = "https://cn.bing.com/search" if is_zh else "https://www.bing.com/search"
        resp = self._request(base_url, params=params)
        resp.raise_for_status()
        return self._parse(resp.text, num)

    def _parse(self, html: str, num: int) -> list[SearchResult]:
        soup = BeautifulSoup(html, "lxml")
        results = []
        for item in soup.select("li.b_algo"):
            if len(results) >= num:
                break
            title_el = (
                item.select_one("h2 a")
                or item.select_one(".b_algo h2 a")
                or item.select_one("[data-bm] h2 a")
            )
            snippet_el = (
                item.select_one(".b_caption p, .b_lineclamp2")
                or item.select_one(".b_caption span")
                or item.select_one(".b_paractl")
                or item.select_one("[class*='caption'] p")
                or item.select_one("p")
            )
            if title_el:
                results.append(SearchResult(
                    title=title_el.get_text(strip=True),
                    url=title_el.get("href", ""),
                    snippet=snippet_el.get_text(strip=True) if snippet_el else "",
                    source="bing",
                ))
        return results
