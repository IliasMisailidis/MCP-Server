# Validation Checklist

## Platform and model baseline

| Check | Result |
|---|---|
| Ubuntu Server 26.04.1 LTS | PASS |
| Docker Engine 29.10.2 and Compose 5.8.1 | PASS |
| Docker service and `hello-world` test | PASS |
| Ollama 0.40.22 local API | PASS |
| Restricted VM-to-Ollama connectivity | PASS |
| `qwen3:4b` English/Greek inference and GPU inference | PASS |
| Native tool call with synthetic data | PASS |

The synthetic function did not call Open-Meteo. One initial model response was
incorrect; subsequent English/Greek, tool-call, and Open WebUI tests passed.
The exact cause of that initial response was not established.

## Project 001 Open WebUI

| Check | Result |
|---|---|
| Official Open WebUI `v0.14.0-slim` container healthy | PASS |
| Dedicated persistent volume created and verified | PASS |
| Open WebUI-to-Ollama connectivity | PASS |
| English and Greek inference through Open WebUI | PASS |
| Initial administrator created manually | PASS |
| New user sign-ups disabled after registration | PASS |
| API-key creation disabled | PASS |
| Memory remediation completed; no new post-remediation OOM events | PASS |

## FastAPI Weather API

| Check | Result |
|---|---|
| Python source, pinned dependencies, and unit tests | PASS |
| Deployed container health and non-root execution | PASS (user-reported) |
| Live Athens and London weather via Open-Meteo | PASS (user-reported) |
| `404`, `409`, and `422` behavior | PASS (user-reported) |
| Port 9001 not published externally | PASS (user-reported) |
| Open WebUI container unchanged during deployment | PASS (user-reported) |
| No new post-remediation OOM events | PASS (user-reported) |

## FastMCP weather server — local implementation

| Check | Result |
|---|---|
| FastMCP `4.2.9` / MCP SDK `2.3.0` dependencies install | PASS |
| Python compilation and MCP initialization | PASS |
| `tools/list` exposes exactly one required string tool | PASS |
| Structured `tools/call` response preserves fields and timestamp | PASS |
| Error mapping for invalid, ambiguous, missing, timeout, and backend failure | PASS |
| Streamable HTTP `/mcp` local test | PASS; test REST backend was mocked |
| Compose YAML parse and internal-port/security assertions | PASS |
| Docker Compose CLI `config --quiet` | Not run; Docker CLI unavailable on this workspace |
| Docker image build or MCP deployment | Not run by design |
| Open WebUI-to-MCP configuration | Pending |
| Live MCP call through deployed FastAPI | Pending |

## Official references

- [Docker Engine on Ubuntu](https://docs.docker.com/engine/install/ubuntu/)
- [Docker Compose plugin on Linux](https://docs.docker.com/compose/install/linux/)
- [Open WebUI documentation](https://docs.openwebui.com/)
- [Open WebUI environment variables](https://docs.openwebui.com/reference/env-configuration/)
- [Open WebUI users and access](https://docs.openwebui.com/features/authentication-access/)
- [Open WebUI API keys](https://docs.openwebui.com/features/authentication-access/api-keys/)
- [MCP tools specification](https://modelcontextprotocol.io/specification/2025-11-25/server/tools)
- [MCP Streamable HTTP transport](https://modelcontextprotocol.io/specification/2025-11-25/basic/transports/streamable-http)
- [FastMCP HTTP deployment](https://gofastmcp.com/docs/deployment/http)
- [FastMCP tools](https://gofastmcp.com/docs/servers/tools)
- [Open WebUI MCP servers](https://docs.openwebui.com/features/tools/mcp)
- [Ollama tool calling](https://ollama.com/blog/tool-support)
- [Open-Meteo Geocoding API](https://open-meteo.com/en/docs/geocoding-api)
- [Open-Meteo Weather API](https://open-meteo.com/en/docs)
