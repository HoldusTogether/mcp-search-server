from mcp_search_server.models import SearchConfig
from mcp_search_server.session import USER_AGENTS


class TestUserAgents:
    def test_has_multiple_agents(self):
        assert len(USER_AGENTS) >= 3

    def test_agents_contain_chrome(self):
        assert all("Chrome" in ua for ua in USER_AGENTS)
