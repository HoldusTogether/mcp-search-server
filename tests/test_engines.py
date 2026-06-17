from mcp_search_server.models import SearchResult, SearchConfig
from mcp_search_server.engines.bing import BingSearch
from mcp_search_server.engines.baidu import BaiduSearch
from mcp_search_server.engines.duckduckgo import DuckDuckGoSearch
from mcp_search_server.engines.google import GoogleSearch


class TestBingParse:
    def test_parse_basic_html(self):
        html = """
        <html><body>
        <li class="b_algo">
            <h2><a href="https://example.com">Test Title</a></h2>
            <div class="b_caption"><p>Test snippet text</p></div>
        </li>
        </body></html>
        """
        config = SearchConfig(timeout=5)
        bing = BingSearch(config)
        results = bing._parse(html, 10)
        assert len(results) == 1
        assert results[0].title == "Test Title"
        assert results[0].url == "https://example.com"
        assert "Test snippet" in results[0].snippet
        assert results[0].source == "bing"

    def test_parse_empty(self):
        config = SearchConfig(timeout=5)
        bing = BingSearch(config)
        results = bing._parse("<html></html>", 10)
        assert len(results) == 0

    def test_parse_num_limit(self):
        html = """
        <html><body>
        <li class="b_algo"><h2><a href="https://a.com">A</a></h2><div class="b_caption"><p>a</p></div></li>
        <li class="b_algo"><h2><a href="https://b.com">B</a></h2><div class="b_caption"><p>b</p></div></li>
        <li class="b_algo"><h2><a href="https://c.com">C</a></h2><div class="b_caption"><p>c</p></div></li>
        </body></html>
        """
        config = SearchConfig(timeout=5)
        bing = BingSearch(config)
        results = bing._parse(html, 2)
        assert len(results) == 2


class TestBaiduParse:
    def test_parse_basic_html(self):
        html = """
        <html><body>
        <div class="result">
            <h3><a href="https://example.com">百度标题</a></h3>
            <div class="c-abstract">百度摘要内容</div>
        </div>
        </body></html>
        """
        config = SearchConfig(timeout=5)
        baidu = BaiduSearch(config)
        results = baidu._parse(html, 10)
        assert len(results) == 1
        assert results[0].title == "百度标题"
        assert "百度摘要" in results[0].snippet
        assert results[0].source == "baidu"

    def test_parse_empty(self):
        config = SearchConfig(timeout=5)
        baidu = BaiduSearch(config)
        results = baidu._parse("<html></html>", 10)
        assert len(results) == 0


class TestDuckDuckGoParse:
    def test_parse_basic_html(self):
        html = """
        <html><body>
        <div class="result">
            <div class="result__title"><a href="https://example.com">DDG Title</a></div>
            <div class="result__snippet">DDG snippet</div>
        </div>
        </body></html>
        """
        config = SearchConfig(timeout=5)
        ddg = DuckDuckGoSearch(config)
        results = ddg._parse(html, 10)
        assert len(results) == 1
        assert results[0].title == "DDG Title"
        assert results[0].source == "duckduckgo"

    def test_parse_relative_url(self):
        html = """
        <html><body>
        <div class="result">
            <div class="result__title"><a href="//example.com/path">Relative</a></div>
            <div class="result__snippet">test</div>
        </div>
        </body></html>
        """
        config = SearchConfig(timeout=5)
        ddg = DuckDuckGoSearch(config)
        results = ddg._parse(html, 10)
        assert results[0].url == "https://example.com/path"


class TestGoogleParse:
    def test_parse_basic_html(self):
        html = """
        <html><body>
        <div class="g">
            <h3><a href="https://example.com">Google Title</a></h3>
            <div class="VwiC3b">Google snippet</div>
        </div>
        </body></html>
        """
        config = SearchConfig(timeout=5)
        google = GoogleSearch(config)
        results = google._parse(html, 10)
        assert len(results) == 1
        assert results[0].title == "Google Title"
        assert results[0].source == "google"
