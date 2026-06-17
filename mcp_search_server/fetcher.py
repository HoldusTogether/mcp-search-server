from __future__ import annotations

import httpx
from bs4 import BeautifulSoup


def fetch_page(url: str, client: httpx.Client | None = None) -> str:
    """Fetch a URL and extract readable text content."""
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/125.0.0.0 Safari/537.36"
        ),
        "Accept": "text/html,application/xhtml+xml",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
    }
    try:
        http = client or httpx.Client(timeout=15.0, follow_redirects=True)
        if client is None:
            with http:
                resp = http.get(url, headers=headers)
                resp.raise_for_status()
        else:
            resp = http.get(url, headers=headers)
            resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "lxml")

        for tag in soup.select("script, style, nav, footer, header, aside, iframe, noscript"):
            tag.decompose()

        main = (
            soup.select_one("article")
            or soup.select_one("main")
            or soup.select_one(".content, .post, .article, .entry")
            or soup.select_one("#content, #main, #article")
        )

        if main:
            text = main.get_text(separator="\n", strip=True)
        else:
            text = soup.get_text(separator="\n", strip=True)

        lines = [line.strip() for line in text.split("\n") if line.strip()]
        text = "\n".join(lines)

        if len(text) > 8000:
            text = text[:8000] + "\n\n[...truncated...]"

        return text
    except Exception as e:
        return f"[Error fetching {url}] {e}"
