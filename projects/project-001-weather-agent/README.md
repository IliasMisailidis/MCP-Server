# Project 001 — MCP Weather Agent

An educational AI agent that answers current-weather questions for supported
locations. The MCP server will expose exactly one tool:
`get_weather(location: str)`.

## Architecture

![Project 001 architecture](docs/diagrams/project-001-architecture.svg)

The agent uses shared Ollama for inference. The user interface, MCP server, and
weather API are separate project services. Ports and request flow are described
in the [architecture guide](../../docs/ARCHITECTURE.md).

## Request flow

1. Open WebUI receives a weather question.
2. The AI Agent selects `get_weather(location: str)` through the MCP Client.
3. FastMCP calls the internal FastAPI endpoint:
   `GET /weather?location=Athens`.
4. FastAPI uses Open-Meteo Geocoding and Weather APIs and returns current
   conditions through the agent.

## Planned project structure

```text
project-001-weather-agent/
├── mcp_server.py   # FastMCP tool: get_weather(location: str)
├── weather_api.py  # FastAPI route: GET /weather?location=...
├── README.md
└── docs/diagrams/
    ├── project-001-architecture.svg
    └── project-001-architecture.png
```

The shared runtime has been tested: Ubuntu Server `26.04.1`, Docker Engine
`29.10.2`, Docker Compose `5.8.1`, Ollama `0.40.22`, and downloaded model
`qwen3:4b`. The model passed English/Greek inference, GPU inference, and a
native tool-call test. The test function returned synthetic data, not live
weather.

Open WebUI, FastMCP, FastAPI, and weather-agent implementation and deployment
remain pending. See the [generic Docker setup](../../docs/DOCKER-SETUP.md).
