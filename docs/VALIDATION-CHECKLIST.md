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

## Weather integration — pending

| Check | Result |
|---|---|
| FastMCP server exposes only `get_weather(location: str)` | Pending |
| FastAPI `GET /weather?location=...` implemented | Pending |
| Open-Meteo geocoding and current weather tested | Pending |
| Invalid and ambiguous location behavior tested | Pending |
| Full Open WebUI-to-weather request tested | Pending |

## Official references

- [Docker Engine on Ubuntu](https://docs.docker.com/engine/install/ubuntu/)
- [Docker Compose plugin on Linux](https://docs.docker.com/compose/install/linux/)
- [Open WebUI documentation](https://docs.openwebui.com/)
- [Open WebUI environment variables](https://docs.openwebui.com/reference/env-configuration/)
- [Open WebUI users and access](https://docs.openwebui.com/features/authentication-access/)
- [Open WebUI API keys](https://docs.openwebui.com/features/authentication-access/api-keys/)
- [MCP Streamable HTTP transport](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/streamable-http)
- [FastMCP documentation](https://gofastmcp.com/docs/getting-started/welcome)
- [Ollama tool calling](https://ollama.com/blog/tool-support)
- [Open-Meteo Geocoding API](https://open-meteo.com/en/docs/geocoding-api)
- [Open-Meteo Weather API](https://open-meteo.com/en/docs)
