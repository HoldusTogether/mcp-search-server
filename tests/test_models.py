from mcp_search_server.models import SearchConfig, SearchResult, _SearchCache, detect_language


class TestSearchResult:
    def test_create_result(self):
        r = SearchResult(title="Test", url="https://example.com", snippet="Snippet", source="test")
        assert r.title == "Test"
        assert r.url == "https://example.com"
        assert r.source == "test"


class TestDetectLanguage:
    def test_chinese(self):
        assert detect_language("今天天气怎么样") == "zh"

    def test_english(self):
        assert detect_language("hello world") == "en"

    def test_empty(self):
        assert detect_language("") == "en"

    def test_mixed_mostly_chinese(self):
        assert detect_language("AI 技术的最新发展") == "zh"

    def test_mixed_mostly_english(self):
        assert detect_language("hello 世界") == "en"


class TestSearchCache:
    def test_get_put(self):
        cache = _SearchCache(maxsize=4, ttl=300)
        cache.put("key1", [1, 2, 3])
        assert cache.get("key1") == [1, 2, 3]

    def test_missing_key(self):
        cache = _SearchCache(maxsize=4, ttl=300)
        assert cache.get("nonexistent") is None

    def test_lru_eviction(self):
        cache = _SearchCache(maxsize=2, ttl=300)
        cache.put("a", 1)
        cache.put("b", 2)
        cache.put("c", 3)
        assert cache.get("a") is None
        assert cache.get("b") == 2
        assert cache.get("c") == 3

    def test_lru_reorder(self):
        cache = _SearchCache(maxsize=2, ttl=300)
        cache.put("a", 1)
        cache.put("b", 2)
        cache.get("a")  # access a, making b the LRU
        cache.put("c", 3)
        assert cache.get("b") is None
        assert cache.get("a") == 1
        assert cache.get("c") == 3

    def test_ttl_expiry(self):
        cache = _SearchCache(maxsize=10, ttl=-1)  # negative TTL = expired immediately
        cache.put("key", "value")
        assert cache.get("key") is None
