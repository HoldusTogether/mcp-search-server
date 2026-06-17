# MCP Search Server Complete Optimization Implementation Plan

> **For agentic workers:** Tasks are tightly coupled (modify same file), execute sequentially.

**Goal:** Fix results formatting bug, improve search quality, solve Baidu anti-crawl, refactor single-file to package

**Architecture:** Keep MCP protocol unchanged. Fix critical bugs first, then optimize engines, then restructure into Python package

**Tech Stack:** Python 3.10+, httpx, beautifulsoup4 + lxml

## Task List

1. Fix `"\\n"` literal newline bug (root cause of garbled output)
2. Clean up unused imports (asdict, urljoin)
3. Fix `_score_result` dynamic attribute pollution
4. Optimize MCP stdin read efficiency (byte-by-byte → buffered)
5. `fetch_page` share httpx client
6. Add cache TTL
7. Fix error handling (remove `[Error]` fake results)
8. Optimize `_smart_route` order for non-Chinese queries
9. Bing Chinese search quality improvements
10. Baidu anti-crawl optimization
11. Engine health check
12. Restructure into Python package
13. Add tests

## Key Decisions
- Keep `search_server.py` as backward-compat entry point after refactoring
- Engines throw exceptions; aggregator catches silently
- Use npx-based Tavily MCP for Codex, remote URL for Claude
