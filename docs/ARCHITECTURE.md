# Project 001 Architecture

## Current and planned components

```mermaid
flowchart LR
    U[Student] -->|Browser chat| W

    subgraph deployed["Deployed and validated"]
        W["Open WebUI<br/>v0.14.0-slim · port 3001<br/>Authentication on<br/>Sign-ups and API keys off"]
        O["Shared Ollama<br/>0.40.22 · port 11434<br/>qwen3:4b"]
        V[("Project 001<br/>persistent volume")]
        W <-->|Local inference| O
        W -->|Chat and settings| V
    end

    subgraph planned["Weather integration — not deployed"]
        A[AI Agent]
        C[MCP Client]
        M["FastMCP Server<br/>port 8001 · internal"]
        F["FastAPI Weather Service<br/>port 9001 · internal"]
        X["Open-Meteo<br/>Geocoding + current weather"]
        A --> C
        C -->|Streamable HTTP| M
        M -->|GET /weather?location=...| F
        F -->|HTTPS| X
    end

    W -.->|Future weather request| A
```

![Project 001 architecture](../projects/project-001-weather-agent/docs/diagrams/project-001-architecture.svg)

The SVG and PNG exports are in the
[Project 001 diagram folder](../projects/project-001-weather-agent/docs/diagrams/).
The diagram distinguishes the deployed local-chat baseline from the planned
weather path.

## Deployed request flow

1. A student opens the authenticated Open WebUI interface.
2. Open WebUI sends chat inference requests to the shared local Ollama service.
3. Ollama runs the `qwen3:4b` model and returns the response.
4. Open WebUI stores application data in the dedicated Project 001 volume.

The Open WebUI container is healthy, its volume is persistent, and
Open-WebUI-to-Ollama connectivity and English/Greek chat tests passed. New
sign-ups and API-key creation are disabled after the administrator was created
manually.

## Planned weather request flow

1. The AI Agent will select the single MCP tool
   `get_weather(location: str)`.
2. The MCP Client will call FastMCP using Streamable HTTP on internal port
   `8001`.
3. FastMCP will call `GET /weather?location=...` on the FastAPI service at
   internal port `9001`.
4. FastAPI will resolve the location with Open-Meteo Geocoding, request current
   conditions, and return the result through the agent.

FastAPI, FastMCP, the MCP Client configuration, and live Open-Meteo requests
are not implemented or deployed yet.

## Ports and trust boundaries

| Component | Port | State and access |
|---|---:|---|
| Project 001 Open WebUI | 3001 | Deployed; management interface only |
| Shared Ollama | 11434 | Deployed; restricted management connectivity |
| Project 001 FastMCP | 8001 | Planned; internal only |
| Project 001 FastAPI | 9001 | Planned; internal only |

Do not publish the MCP, FastAPI, or Ollama ports to the public internet. Keep
actual addresses, firewall configuration, and host-specific details out of
this public repository.
