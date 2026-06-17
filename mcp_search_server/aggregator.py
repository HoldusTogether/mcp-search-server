from __future__ import annotations

from typing import Any

from mcp_search_server.engines import BingSearch, BaiduSearch, DuckDuckGoSearch, GoogleSearch
from mcp_search_server.models import SearchConfig, SearchResult, _SearchCache, detect_language


def score_result(result, query: str) -> float:
    q_low = query.lower()
    t_low = result.title.lower()
    s_low = result.snippet.lower()
    score = min(len(result.snippet) / 100, 2.0)
    keywords = q_low.split()
    if keywords:
        tm = sum(1 for k in keywords if k in t_low)
        score += (tm / len(keywords)) * 3.0
        sm = sum(1 for k in keywords if k in s_low)
        score += (sm / len(keywords)) * 1.5
    if q_low in t_low:
        score += 2.0
    if q_low in s_low:
        score += 1.0
    if result.source == "baidu":
        score += 0.3
    return score


def format_results(results: list[SearchResult]) -> str:
    lines = []
    for i, r in enumerate(results, 1):
        lines.append(f"{i}. {r.title}")
        lines.append(f"   URL: {r.url}")
        lines.append(f"   Snippet: {r.snippet[:300]}")
        lines.append(f"   Source: {r.source}")
        lines.append("")
    return "\n".join(lines)


class SearchAggregator:
    def __init__(self, config: SearchConfig | None = None):
        self.config = config or SearchConfig()
        self.cache = _SearchCache()
        self._failure_counts: dict[str, int] = {}
        self._max_failures = 3
        self.engines: dict[str, Any] = {}
        if self.config.enable_bing:
            self.engines["bing"] = BingSearch(self.config)
        if self.config.enable_baidu:
            self.engines["baidu"] = BaiduSearch(self.config)
        if self.config.enable_duckduckgo:
            self.engines["duckduckgo"] = DuckDuckGoSearch(self.config)
        if self.config.enable_google:
            self.engines["google"] = GoogleSearch(self.config)

    def _smart_route(self, query: str) -> list[str]:
        lang = detect_language(query)
        available = list(self.engines.keys())
        if len(available) <= 1:
            return available
        priority_map = {
            "zh": ["baidu", "bing", "duckduckgo", "google"],
            "en": ["bing", "duckduckgo", "google", "baidu"],
        }
        priority = priority_map.get(lang, priority_map["en"])
        return [e for e in priority if e in available]

    def search(self, query: str, engine: str | None = None, num: int = 10) -> list[SearchResult]:
        cache_key = f"{engine or 'auto'}:{query}:{num}"
        cached = self.cache.get(cache_key)
        if cached:
            return cached

        if engine and engine in self.engines:
            if self._failure_counts.get(engine, 0) >= self._max_failures:
                return []
            try:
                results = self.engines[engine].search(query, num)
                self._failure_counts[engine] = 0
                self.cache.put(cache_key, results)
                return results
            except Exception:
                self._failure_counts[engine] = self._failure_counts.get(engine, 0) + 1
                return []

        engine_order = self._smart_route(query)
        all_results: list[SearchResult] = []
        seen_urls: set[str] = set()

        for eng_name in engine_order:
            if self._failure_counts.get(eng_name, 0) >= self._max_failures:
                continue
            eng = self.engines.get(eng_name)
            if not eng:
                continue
            try:
                results = eng.search(query, num)
                self._failure_counts[eng_name] = 0
                for r in results:
                    if r.url and r.url not in seen_urls:
                        seen_urls.add(r.url)
                        all_results.append(r)
            except Exception:
                self._failure_counts[eng_name] = self._failure_counts.get(eng_name, 0) + 1
                continue
            if len(all_results) >= num:
                break

        scored = [(r, score_result(r, query)) for r in all_results]
        scored.sort(key=lambda x: x[1], reverse=True)
        final = [r for r, _ in scored][:num * 2]
        self.cache.put(cache_key, final)
        return final
