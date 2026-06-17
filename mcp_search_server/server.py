from __future__ import annotations

import io
import json
import os
import re
import sys

import httpx

from mcp_search_server.aggregator import SearchAggregator, format_results
from mcp_search_server.fetcher import fetch_page
from mcp_search_server.models import SearchConfig


class MCPServer:
    def __init__(self, aggregator: SearchAggregator):
        self.aggregator = aggregator
        self._http_client = httpx.Client(timeout=15.0, follow_redirects=True)

    def _send(self, msg: dict) -> None:
        body = json.dumps(msg, ensure_ascii=False)
        header = f"Content-Length: {len(body.encode('utf-8'))}\r\n\r\n"
        sys.stdout.buffer.write(header.encode('utf-8') + body.encode('utf-8'))
        sys.stdout.buffer.flush()

    def _send_error(self, id, code, message):
        self._send({"jsonrpc": "2.0", "id": id, "error": {"code": code, "message": message}})

    def _send_result(self, id, result):
        self._send({"jsonrpc": "2.0", "id": id, "result": result})

    def _handle_initialize(self, id, params):
        self._send_result(id, {
            "protocolVersion": "2024-11-05",
            "capabilities": {"tools": {}, "prompts": {}},
            "serverInfo": {"name": "search-server", "version": "2.1.0"},
        })

    def _handle_list_tools(self, id):
        self._send_result(id, {
            "tools": [
                {
                    "name": "search",
                    "description": "Search the internet using Bing or Baidu. Returns title, URL, snippet, and source for each result.",
                    "inputSchema": {
                        "type": "object",
                        "properties": {
                            "query": {"type": "string", "description": "Search query"},
                            "engine": {
                                "type": "string",
                                "description": "Search engine: bing, baidu, or empty for all enabled",
                                "enum": ["bing", "baidu", ""],
                            },
                            "num": {
                                "type": "integer",
                                "description": "Results per engine (1-20)",
                                "minimum": 1, "maximum": 20, "default": 10,
                            },
                        },
                        "required": ["query"],
                    },
                },
                {
                    "name": "fetch_page",
                    "description": "Fetch a URL and extract its readable text content. Use this after search to read full page content.",
                    "inputSchema": {
                        "type": "object",
                        "properties": {
                            "url": {"type": "string", "description": "URL to fetch"},
                        },
                        "required": ["url"],
                    },
                },
            ],
        })

    def _handle_call_tool(self, id, params):
        name = params.get("name", "")
        arguments = params.get("arguments", {})

        try:
            if name == "search":
                query = arguments.get("query", "")
                engine = arguments.get("engine", "") or None
                num = min(int(arguments.get("num", 10)), 20)
                if not query.strip():
                    self._send_result(id, {"content": [{"type": "text", "text": "Please enter a search query"}]})
                    return
                results = self.aggregator.search(query, engine=engine, num=num)
                if not results:
                    self._send_result(id, {"content": [{"type": "text", "text": f"No results found for '{query}'"}]})
                    return
                self._send_result(id, {"content": [{"type": "text", "text": format_results(results)}]})

            elif name == "fetch_page":
                url = arguments.get("url", "")
                if not url:
                    self._send_result(id, {"content": [{"type": "text", "text": "Please provide a URL"}]})
                    return
                text = fetch_page(url, client=self._http_client)
                self._send_result(id, {"content": [{"type": "text", "text": text}]})
        except Exception as e:
            self._send_error(id, -32603, f"Tool execution failed: {e}")

        else:
            self._send_error(id, -32601, f"Unknown tool: {name}")

    def _handle_list_prompts(self, id):
        self._send_result(id, {"prompts": []})

    def handle_message(self, msg):
        method = msg.get("method", "")
        id = msg.get("id")
        params = msg.get("params", {})

        if method == "initialize":
            self._handle_initialize(id, params)
        elif method == "tools/list":
            self._handle_list_tools(id)
        elif method == "tools/call":
            self._handle_call_tool(id, params)
        elif method == "prompts/list":
            self._handle_list_prompts(id)
        elif method == "notifications/initialized":
            pass
        else:
            self._send_error(id, -32601, f"Method not found: {method}")

    def run(self):
        stdin = io.BufferedReader(sys.stdin.buffer)
        buffer = ""
        while True:
            try:
                chunk = stdin.read(4096)
                if not chunk:
                    break
                buffer += chunk.decode('utf-8', errors='replace')
                m = re.search(r'Content-Length:\s*(\d+)', buffer)
                if m:
                    length = int(m.group(1))
                    header_end = buffer.find('\r\n\r\n')
                    if header_end != -1:
                        body_start = header_end + 4
                        if len(buffer) - body_start >= length:
                            body = buffer[body_start:body_start + length]
                            buffer = buffer[body_start + length:]
                            try:
                                self.handle_message(json.loads(body))
                            except json.JSONDecodeError:
                                pass
            except (EOFError, BrokenPipeError, OSError):
                break
            except Exception:
                break


def main():
    if sys.platform == "win32":
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        if hasattr(sys.stderr, "reconfigure"):
            sys.stderr.reconfigure(encoding="utf-8", errors="replace")

    config = SearchConfig()

    if os.environ.get("SEARCH_ENGINE_BING", "1") == "0":
        config.enable_bing = False
    if os.environ.get("SEARCH_ENGINE_BAIDU", "1") == "0":
        config.enable_baidu = False
    if os.environ.get("SEARCH_ENGINE_DUCKDUCKGO", "1") == "0":
        config.enable_duckduckgo = False
    if os.environ.get("SEARCH_ENGINE_GOOGLE", "0") == "1":
        config.enable_google = True
    if os.environ.get("SEARCH_PROXY"):
        config.proxy = os.environ["SEARCH_PROXY"]
    if os.environ.get("SEARCH_TIMEOUT"):
        config.timeout = float(os.environ["SEARCH_TIMEOUT"])

    aggregator = SearchAggregator(config)
    server = MCPServer(aggregator)
    server.run()


if __name__ == "__main__":
    main()
