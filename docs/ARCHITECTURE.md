# Project 001 Architecture

```mermaid
flowchart LR
    U[User]

    subgraph LAB["Project 001 services"]
        direction LR
        OW["Open WebUI<br/>:3001"]
        AG["AI Agent"]
        MC["MCP Client"]
        FM["FastMCP Server<br/>:8001 · internal"]
        FA["FastAPI Weather Service<br/>:9001 · internal"]
        OW -->|Chat| AG
        AG -->|Tool call| MC
        MC -->|MCP Streamable HTTP| FM
        FM -->|GET /weather?location=...| FA
    end

    OL["Shared Ollama<br/>:11434"]
    OM["Open-Meteo APIs<br/>Geocoding + current weather"]

    U -->|Browser| OW
    AG <-->|LLM inference| OL
    FA -->|HTTPS requests| OM
    OM -->|Location and weather data| FA
```

## Request flow

1. The user asks for current weather in Open WebUI.
2. The AI Agent uses the shared Ollama model and selects
   `get_weather(location: str)`.
3. The MCP Client calls FastMCP over Streamable HTTP on internal port `8001`.
4. FastMCP calls `GET /weather?location=...` on the FastAPI service at internal
   port `9001`.
5. FastAPI resolves the location with Open-Meteo Geocoding, then requests
   current conditions from the Open-Meteo Weather API.
6. The result returns through FastAPI, FastMCP, the MCP Client, and the AI
   Agent to the user.

Open WebUI uses port `3001`. Only the intended user interface is user-facing;
the MCP and FastAPI ports stay internal. Ollama uses port `11434` and must not
be exposed publicly.

The SVG and PNG exports of this diagram are embedded in the
[Project 001 guide](../projects/project-001-weather-agent/README.md).
