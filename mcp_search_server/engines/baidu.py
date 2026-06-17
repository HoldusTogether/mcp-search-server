from __future__ import annotations

import random
import urllib.parse

from bs4 import BeautifulSoup

from mcp_search_server.models import SearchConfig, SearchResult
from mcp_search_server.session import _SessionMixin, USER_AGENTS


class BaiduSearch(_SessionMixin):
    def __init__(self, config: SearchConfig):
        super().__init__(config)
        try:
            self._client.get("https://www.baidu.com/")
        except Exception:
            pass

    def search(self, query: str, num: int = 10) -> list[SearchResult]:
        headers = {
            "User-Agent": random.choice(USER_AGENTS),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
            "Accept-Encoding": "gzip, deflate, br",
            "Connection": "keep-alive",
            "Upgrade-Insecure-Requests": "1",
            "Referer": "https://www.baidu.com/",
            "Sec-Fetch-Dest": "document",
            "Sec-Fetch-Mode": "navigate",
            "Sec-Fetch-Site": "same-origin",
            "Sec-Fetch-User": "?1",
        }
        resp = self._request(
            "https://www.baidu.com/s",
            params={"wd": query, "rn": num, "ie": "utf-8", "oe": "utf-8"},
            headers=headers,
        )
        resp.raise_for_status()
        return self._parse(resp.text, num)

    def _parse(self, html: str, num: int) -> list[SearchResult]:
        soup = BeautifulSoup(html, "lxml")
        results = []
        for item in soup.select(".result, .c-container, .result-op"):
            if len(results) >= num:
                break
            title_el = item.select_one("h3 a, .t a")
            if not title_el:
                continue
            title = title_el.get_text(strip=True)
            if not title:
                continue
            url = title_el.get("href", "")
            snippet_el = (
                item.select_one(".c-abstract")
                or item.select_one(".content-right_8Zs40")
                or item.select_one(".c-span-last")
                or item.select_one(".c-color-gray")
                or item.select_one("[class*='abstract']")
            )
            snippet = snippet_el.get_text(strip=True) if snippet_el else ""
            if "baidu.com/link?" in url:
                parsed = urllib.parse.urlparse(url)
                qs = urllib.parse.parse_qs(parsed.query)
                real_url = qs.get("url", [None])[0]
                if real_url:
                    url = real_url
            results.append(SearchResult(title=title, url=url, snippet=snippet, source="baidu"))
        return results
