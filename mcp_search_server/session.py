from __future__ import annotations

import random
import time

import httpx

from mcp_search_server.models import SearchConfig


USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.6367.118 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36",
]


class _SessionMixin:
    """Persistent httpx client with cookie support and polite delays."""

    def __init__(self, config: SearchConfig):
        self.config = config
        self._client = httpx.Client(
            timeout=config.timeout,
            proxy=config.proxy,
            follow_redirects=True,
            cookies={},
        )

    def _polite_delay(self):
        base = random.uniform(0.5, 1.5)
        if random.random() < 0.15:
            base += random.uniform(1.0, 3.0)
        time.sleep(base)

    def _request(self, url: str, **kwargs) -> httpx.Response:
        headers = kwargs.pop("headers", {})
        headers.setdefault("User-Agent", random.choice(USER_AGENTS))
        headers.setdefault("Accept-Language", "zh-CN,zh;q=0.9,en;q=0.8")
        self._polite_delay()
        return self._client.get(url, headers=headers, **kwargs)

    def _post(self, url: str, **kwargs) -> httpx.Response:
        headers = kwargs.pop("headers", {})
        headers.setdefault("User-Agent", random.choice(USER_AGENTS))
        self._polite_delay()
        return self._client.post(url, headers=headers, **kwargs)
