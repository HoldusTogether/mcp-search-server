from __future__ import annotations

import re
import time
from collections import OrderedDict
from dataclasses import dataclass


@dataclass
class SearchConfig:
    user_agent: str = (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/125.0.0.0 Safari/537.36"
    )
    timeout: float = 15.0
    max_results: int = 10
    enable_bing: bool = True
    enable_baidu: bool = False
    enable_duckduckgo: bool = False
    enable_google: bool = False
    proxy: str | None = None


@dataclass
class SearchResult:
    title: str
    url: str
    snippet: str
    source: str = ""


@dataclass
class _SearchCache:
    maxsize: int = 64
    ttl: float = 300.0
    _data: OrderedDict = None
    _timestamps: OrderedDict = None

    def __post_init__(self):
        self._data = OrderedDict()
        self._timestamps = OrderedDict()

    def get(self, key: str):
        if key in self._data:
            ts = self._timestamps[key]
            if time.time() - ts < self.ttl:
                self._data.move_to_end(key)
                self._timestamps.move_to_end(key)
                return self._data[key]
            else:
                del self._data[key]
                del self._timestamps[key]
        return None

    def put(self, key: str, results):
        self._data[key] = results
        self._timestamps[key] = time.time()
        self._data.move_to_end(key)
        self._timestamps.move_to_end(key)
        if len(self._data) > self.maxsize:
            self._data.popitem(last=False)
            self._timestamps.popitem(last=False)


def detect_language(query: str) -> str:
    chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', query))
    total = len(query.strip())
    if total == 0:
        return "en"
    return "zh" if (chinese_chars / total) > 0.3 else "en"
