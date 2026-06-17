# MCP Search Server

自包含的 MCP 搜索引擎服务器，支持百度、必应、DuckDuckGo、Google。
无需 Docker，无需外部 MCP 包，零 API Key。

## 使用方法

### 直接启动（测试）
```bash
set PYTHONIOENCODING=utf-8
set SEARCH_ENGINE_DUCKDUCKGO=0
set SEARCH_ENGINE_GOOGLE=0
python search_server.py
```

### 作为 MCP 服务器接入 Codex / Claude Code

在 MCP 配置中添加：

```json
{
  "mcpServers": {
    "search-server": {
      "command": "C:\\Users\\16578\\.cache\\codex-runtimes\\codex-primary-runtime\\dependencies\\python\\python.exe",
      "args": ["D:\\workSpace\\mcp-search-server\\search_server.py"],
      "env": {
        "SEARCH_ENGINE_BING": "1",
        "SEARCH_ENGINE_BAIDU": "1",
        "SEARCH_ENGINE_DUCKDUCKGO": "0",
        "SEARCH_ENGINE_GOOGLE": "0"
      }
    }
  }
}
```

## 环境变量

| 变量 | 默认值 | 说明 |
|------|--------|------|
| SEARCH_ENGINE_BING | 1 | 启用必应搜索 |
| SEARCH_ENGINE_BAIDU | 1 | 启用百度搜索 |
| SEARCH_ENGINE_DUCKDUCKGO | 1 | 启用 DuckDuckGo |
| SEARCH_ENGINE_GOOGLE | 0 | 启用 Google（需代理） |
| SEARCH_PROXY | - | HTTP 代理地址 |
| SEARCH_TIMEOUT | 15 | 请求超时秒数 |

## 支持的 MCP 方法

- `initialize` - 协议初始化
- `tools/list` - 列出工具（`search`）
- `tools/call` - 调用搜索
- `prompts/list` - 列出提示模板
- `prompts/get` - 获取提示模板

## 依赖

- Python 3.10+
- httpx
- beautifulsoup4 + lxml
