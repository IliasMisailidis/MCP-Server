# Project Analysis: Project 001 MCP Weather Agent

## Purpose

Project 001 is a classroom-friendly AI agent that answers current-weather
questions for a supported location. It demonstrates how an LLM uses an MCP tool
and a small API service to retrieve live data instead of guessing.

The only MCP tool is:

```text
get_weather(location: str)
```

## Approved architecture

```mermaid
flowchart LR
    U[User] --> OW[Open WebUI]
    OW --> AG[AI Agent]
    AG --> MC[MCP Client]
    MC --> FM[FastMCP Server]
    FM --> FA[FastAPI Weather Service]
    FA --> OM[Open-Meteo Geocoding and Weather APIs]
    AG <--> OL[Shared Ollama]
```

The request begins in Open WebUI. The agent uses shared Ollama for reasoning,
then asks its MCP client to call FastMCP. FastMCP delegates the weather lookup
to FastAPI, which resolves the location and fetches current conditions from
Open-Meteo. The result returns to the user through the agent.

See the detailed [architecture](docs/ARCHITECTURE.md) and
[diagram](projects/project-001-weather-agent/docs/diagrams/project-001-architecture.svg).

## Component responsibilities

| Component | Responsibility |
|---|---|
| Open WebUI | User-facing chat interface |
| AI Agent and MCP Client | Interpret the question and call the weather tool |
| Ollama | Provide shared local LLM inference |
| FastMCP Server | Expose only `get_weather(location: str)` over MCP |
| FastAPI Weather Service | Resolve input and request current weather |
| Open-Meteo | Provide geocoding results and current weather data |

Project 001 uses ports `3001` (Open WebUI), `8001` (internal FastMCP), `9001`
(internal FastAPI), and `11434` (shared Ollama). See the
[port registry](docs/PORT-REGISTRY.md).

## Scope and behavior

- Retrieve current conditions only; forecasts and unrelated features are out
  of scope.
- Reject empty or invalid locations clearly.
- Do not silently select among ambiguous locations; return a clear outcome for
  the agent to present.
- Preserve provider units and the time context available with the response.
- Report upstream failures honestly instead of inventing weather.

## Verified software baseline

- Ubuntu Server `26.04.1` LTS.
- Docker Engine `29.10.2` and Docker Compose `5.8.1`; `hello-world` passed.
- Ollama `0.40.22` and downloaded local model `qwen3:4b`.
- English and Greek inference, GPU inference, and native tool calling passed.

The tool-call test used a local synthetic function, not the Open-Meteo service.
Generic Docker installation commands are in the
[Docker setup guide](docs/DOCKER-SETUP.md).

## Current status

The operating-system, container-runtime, and local-model baseline is validated.
Open WebUI, FastMCP, FastAPI, the weather-agent implementation, and live
Open-Meteo integration have not yet been deployed or tested end to end.

## Next steps

1. Implement the FastAPI route `GET /weather?location=...`.
2. Implement the sole MCP tool in `mcp_server.py`.
3. Configure Open WebUI to use the MCP server and shared Ollama.
4. Test valid, invalid, and ambiguous locations plus upstream failures.
5. Add a minimal Compose setup and verify an end-to-end live weather request.
