# Project Analysis: Project 001 MCP Weather Agent

## Purpose

Project 001 teaches how an LLM can use a small MCP tool and API service to
retrieve current weather rather than guess. The only MCP tool is:

```text
get_weather(location: str)
```

## Current deployment

Open WebUI `v0.14.0-slim` is deployed, healthy, connected to shared Ollama
`0.40.22`, and backed by a dedicated persistent volume. The local model
`qwen3:4b` passed English and Greek inference through Open WebUI. The first
administrator was created manually; new sign-ups and API-key creation are
disabled.

The native tool-call test used synthetic data. It did not query Open-Meteo.
One early model response was incorrect; subsequent tests passed, and the exact
cause of that initial response was not established.

The FastAPI weather service is now reported deployed and healthy on the
internal Docker network. Live Athens and London requests, HTTP `404`, `409`,
and `422` handling, non-root execution, and the absence of a published API
port were verified. The unchanged Open WebUI container and post-remediation
OOM status were also verified.

FastMCP `4.2.9` with MCP Python SDK `2.3.0` is implemented locally. Its
initialization, tool discovery, structured output, failure mapping, and
Streamable HTTP transport have passed tests using a mocked REST backend. The
FastMCP container has not been built or deployed, and Open WebUI has not been
connected to it.

## Architecture and responsibilities

See the deployed-versus-planned
[architecture diagram](projects/project-001-weather-agent/docs/diagrams/project-001-architecture.svg).

| Component | Responsibility | State |
|---|---|---|
| Open WebUI | Authenticated browser chat and persistent application state | Deployed |
| Ollama and `qwen3:4b` | Shared local LLM inference | Validated |
| AI Agent and MCP Client | Select and call the weather tool | Not configured |
| FastMCP Server | Expose only `get_weather(location: str)` | Implemented and locally tested; not deployed |
| FastAPI Weather Service | Resolve location and return current conditions | Deployed and healthy; live checks passed |
| Open-Meteo | Geocoding and current weather data | Live Athens/London requests passed through FastAPI |

## Request paths

The validated chat path is browser → Open WebUI → Ollama → Open WebUI. The
deployed internal weather API path is FastAPI → Open-Meteo. The still-pending
agent path adds an Open WebUI MCP connection to FastMCP on internal port
`8001`, followed by FastAPI on internal port `9001`.

Project 001 uses port `3001` for the management-only WebUI and shared port
`11434` for restricted Ollama access. See the
[port registry](docs/PORT-REGISTRY.md).

## Scope and next work

- Implement current conditions only; forecasts and unrelated features are
  out of scope.
- Return clear outcomes for invalid or ambiguous locations; do not silently
  select a city or invent weather.
- The FastAPI `/weather` API is deployed only on the internal project network.
- The single MCP tool is implemented locally; deploy it only on the internal
  project network and then configure Open WebUI's native MCP connector.
- Keep FastMCP and FastAPI internal; add no RAG, business database, or
  multi-agent orchestration.
- Validate live Open-Meteo calls and the complete request path after
  implementation.

The operating system, container runtime, local model, Open WebUI baseline, and
FastAPI deployment are validated. FastMCP implementation tests are complete;
its container deployment and the full agent flow remain pending.
