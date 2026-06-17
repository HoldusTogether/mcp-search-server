from mcp_search_server.aggregator import format_results, score_result
from mcp_search_server.models import SearchResult


class TestFormatResults:
    def test_no_literal_newline(self):
        r = SearchResult(title="Test", url="https://example.com", snippet="Snippet", source="test")
        text = format_results([r])
        assert "\\\\n" not in text
        assert text.count("\n") >= 3

    def test_multiple_results(self):
        results = [
            SearchResult(title="A", url="https://a.com", snippet="a", source="test"),
            SearchResult(title="B", url="https://b.com", snippet="b", source="test"),
        ]
        text = format_results(results)
        assert text.startswith("1. A")
        assert "2. B" in text

    def test_snippet_truncation(self):
        long_snippet = "x" * 500
        r = SearchResult(title="T", url="https://x.com", snippet=long_snippet, source="test")
        text = format_results([r])
        assert "Snippet: " in text
        assert len(text) < 1000


class TestScoreResult:
    def test_keyword_match_in_title(self):
        r = SearchResult(title="Python programming guide", url="", snippet="", source="test")
        score = score_result(r, "python")
        assert score > 0

    def test_baidu_boost(self):
        baidu = SearchResult(title="test", url="", snippet="", source="baidu")
        other = SearchResult(title="test", url="", snippet="", source="bing")
        assert score_result(baidu, "test") > score_result(other, "test")
