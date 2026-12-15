# Validation Checklist

## Shared runtime

| Check | Result |
|---|---|
| Ubuntu Server 26.04.1 LTS installed and validated | PASS |
| Docker Engine 29.10.2 enabled and running | PASS |
| Docker `hello-world` test | PASS |
| Docker Compose 5.8.1 version check | PASS |
| Package-manager health check | PASS |
| Ollama 0.40.22 CLI and local REST API | PASS |
| `qwen3:4b` local English and Greek inference | PASS |
| Native tool call through the local Ollama API | PASS |
| GPU inference verified | PASS |

The tool-call test used a synthetic local function and did not query live
weather. No personal infrastructure or hardware inventory is recorded here.

## Project 001 application — pending

| Check | Result |
|---|---|
| Open WebUI deployed and connected to Ollama | Pending |
| FastMCP server implemented with one weather tool | Pending |
| FastAPI weather endpoint implemented | Pending |
| Open-Meteo geocoding and current-weather integration | Pending |
| Invalid and ambiguous location behavior tested | Pending |
| Compose deployment and end-to-end request tested | Pending |

## Official references

- [Docker Engine on Ubuntu](https://docs.docker.com/engine/install/ubuntu/)
- [Docker Compose plugin on Linux](https://docs.docker.com/compose/install/linux/)
- [Open WebUI documentation](https://docs.openwebui.com/)
- [Open WebUI MCP servers](https://docs.openwebui.com/features/tools/mcp/)
- [MCP Streamable HTTP transport](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/streamable-http)
- [FastMCP documentation](https://gofastmcp.com/docs/getting-started/welcome)
- [Ollama tool calling](https://ollama.com/blog/tool-support)
- [Open-Meteo Geocoding API](https://open-meteo.com/en/docs/geocoding-api)
- [Open-Meteo Weather API](https://open-meteo.com/en/docs)
