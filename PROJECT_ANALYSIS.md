# Project Analysis: Project 001 MCP Weather Agent

## Purpose

Project 001 teaches how an LLM can use a small MCP tool and API service to
retrieve current weather rather than guess. The only planned MCP tool is:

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

## Architecture and responsibilities

See the deployed-versus-planned
[architecture diagram](projects/project-001-weather-agent/docs/diagrams/project-001-architecture.svg).

| Component | Responsibility | State |
|---|---|---|
| Open WebUI | Authenticated browser chat and persistent application state | Deployed |
| Ollama and `qwen3:4b` | Shared local LLM inference | Validated |
| AI Agent and MCP Client | Select and call the weather tool | Planned |
| FastMCP Server | Expose only `get_weather(location: str)` | Planned |
| FastAPI Weather Service | Resolve location and return current conditions | Planned |
| Open-Meteo | Geocoding and current weather data | Planned integration |

## Request paths

The validated path is browser → Open WebUI → Ollama → Open WebUI. The planned
weather path adds an agent and MCP Client, then FastMCP on internal port `8001`,
FastAPI on internal port `9001`, and the Open-Meteo Geocoding and Weather APIs.

Project 001 uses port `3001` for the management-only WebUI and shared port
`11434` for restricted Ollama access. See the
[port registry](docs/PORT-REGISTRY.md).

## Scope and next work

- Implement current conditions only; forecasts and unrelated features are
  out of scope.
- Return clear outcomes for invalid or ambiguous locations; do not silently
  select a city or invent weather.
- Implement `GET /weather?location=...` and exactly one MCP tool.
- Keep FastMCP and FastAPI internal; add no RAG, business database, or
  multi-agent orchestration.
- Validate live Open-Meteo calls and the complete request path after
  implementation.

The operating system, container runtime, local model, and Open WebUI baseline
are validated. FastAPI, FastMCP, and live weather integration remain pending.
