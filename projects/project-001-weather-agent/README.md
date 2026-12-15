# Project 001 — MCP Weather Agent

An educational AI agent that will answer current-weather questions for
supported locations. Its only MCP tool will be
`get_weather(location: str)`.

## Current status

Open WebUI `v0.14.0-slim` is deployed and healthy, connected to the shared
Ollama service, and backed by a dedicated persistent volume. Local
authentication is enabled. The first administrator was created manually;
new-user sign-ups and API-key creation are disabled.

The weather service is the next implementation phase. FastAPI, FastMCP, MCP
connection configuration, and live Open-Meteo requests are not deployed.

## Architecture

![Deployed and planned Project 001 architecture](docs/diagrams/project-001-architecture.svg)

The diagram distinguishes the deployed chat-and-inference path from the
planned weather integration. See the full
[architecture guide](../../docs/ARCHITECTURE.md).

## Request flows

**Validated today**

1. A student opens the authenticated Open WebUI interface.
2. Open WebUI sends a local inference request to Ollama using `qwen3:4b`.
3. Ollama returns the response; Open WebUI stores application state in its
   dedicated volume.

English and Greek chat through Open WebUI passed. A native tool-call test also
passed using synthetic data; it did not call a live weather provider.

**Planned weather flow**

1. The AI Agent selects `get_weather(location: str)` through the MCP Client.
2. FastMCP calls the internal FastAPI endpoint:
   `GET /weather?location=Athens`.
3. FastAPI resolves the location using Open-Meteo Geocoding, requests current
   conditions, and returns the result through the agent.

## Project files

```text
project-001-weather-agent/
├── compose.yaml
├── .env.example
├── README.md
└── docs/
    ├── diagrams/
    │   ├── project-001-architecture.svg
    │   └── project-001-architecture.png
    └── student-guide/
        ├── 01-project-introduction.md
        ├── 02-ubuntu-docker-setup.md
        ├── 03-ollama-local-llm-setup.md
        ├── 04-open-webui-setup.md
        └── 05-troubleshooting-and-validation.md
```

The future weather implementation will add `mcp_server.py` and
`weather_api.py`. They are intentionally not present yet.

## Ports and security

- Open WebUI: `3001`, bound to the management interface.
- Shared Ollama: `11434`, restricted management connectivity.
- Future FastMCP: `8001`, internal only.
- Future FastAPI: `9001`, internal only.

After creating the first administrator, keep sign-ups disabled and API-key
creation disabled in Open WebUI's authentication settings. The Compose
configuration uses secure defaults for new deployments. Never commit a real
`.env` file or actual network values.

## Student guides

- [Project introduction](docs/student-guide/01-project-introduction.md)
- [Ubuntu and Docker setup](docs/student-guide/02-ubuntu-docker-setup.md)
- [Ollama local LLM setup](docs/student-guide/03-ollama-local-llm-setup.md)
- [Open WebUI setup](docs/student-guide/04-open-webui-setup.md)
- [Troubleshooting and validation](docs/student-guide/05-troubleshooting-and-validation.md)
