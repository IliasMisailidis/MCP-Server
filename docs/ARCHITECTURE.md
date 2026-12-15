# Project 001 Architecture

## Deployed and implemented components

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

    subgraph deployed_api["Deployed and validated weather service"]
        F["FastAPI Weather Service<br/>port 9001 · internal"]
        X["Open-Meteo<br/>Geocoding + current weather"]
        F -->|HTTPS| X
    end

    subgraph local["Implemented and tested locally — not deployed"]
        A["Open WebUI MCP connection<br/>not configured"]
        C["MCP tool caller<br/>not configured"]
        L["FastMCP server code<br/>Streamable HTTP"]
        A -.-> C
        C -.->|Streamable HTTP| L
        L -.->|GET /weather?location=...| F
    end

    W -.->|Future weather request| A
```

![Project 001 architecture](../projects/project-001-weather-agent/docs/diagrams/project-001-architecture.svg)

The SVG and PNG exports are in the
[Project 001 diagram folder](../projects/project-001-weather-agent/docs/diagrams/).
FastAPI is deployed and validated; MCP code is implemented and tested locally,
but the MCP service and Open WebUI connection remain undeployed.

## Deployed request flow

1. A student opens the authenticated Open WebUI interface.
2. Open WebUI sends chat inference requests to the shared local Ollama service.
3. Ollama runs the `qwen3:4b` model and returns the response.
4. Open WebUI stores application data in the dedicated Project 001 volume.

The Open WebUI container is healthy, its volume is persistent, and
Open-WebUI-to-Ollama connectivity and English/Greek chat tests passed. New
sign-ups and API-key creation are disabled after the administrator was created
manually.

## Weather request flow

1. The eventual agent will select the single MCP tool
   `get_weather(location: str)`. This connection is not configured yet.
2. The MCP Client will call FastMCP using Streamable HTTP on internal port
   `8001`. The server code passed in-process and HTTP transport tests against
   mocked FastAPI responses; its container is not deployed.
3. FastMCP will call `GET /weather?location=...` on the deployed FastAPI
   service at internal port `9001`.
4. FastAPI resolves the location with Open-Meteo Geocoding, requests current
   conditions, and returns validated JSON. Live Athens/London checks and
   location error cases passed.

## Ports and trust boundaries

| Component | Port | State and access |
|---|---:|---|
| Project 001 Open WebUI | 3001 | Deployed; management interface only |
| Shared Ollama | 11434 | Deployed; restricted management connectivity |
| Project 001 FastMCP | 8001 | Implemented and locally tested; deployment pending; internal only |
| Project 001 FastAPI | 9001 | Deployed and validated; internal only, no host port |

Do not publish the MCP, FastAPI, or Ollama ports to the public internet. Keep
actual addresses, firewall configuration, and host-specific details out of
this public repository.
