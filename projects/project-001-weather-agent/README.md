# Project 001 — MCP Weather Agent

An educational AI agent that will answer current-weather questions for
supported locations. Its only MCP tool is
`get_weather(location: str)`.

## Current status

Open WebUI `v0.14.0-slim` is deployed and healthy, connected to the shared
Ollama service, and backed by a dedicated persistent volume. Local
authentication is enabled. The first administrator was created manually;
new-user sign-ups and API-key creation are disabled.

The FastAPI weather service is deployed and healthy on the internal network.
Live Athens and London lookups, error handling, non-root execution and the
absence of a published API port were verified. Open WebUI remained unchanged,
and no new post-remediation out-of-memory events were detected.

The FastMCP `4.2.9` server, using MCP Python SDK `2.3.0`, is implemented and
locally tested, including Streamable HTTP. Tests use an isolated mocked REST
backend. The MCP container has not been built or deployed, and the Open WebUI
MCP connector and AI Agent are not configured.

## Architecture

![Deployed and planned Project 001 architecture](docs/diagrams/project-001-architecture.svg)

The diagram distinguishes deployed components from the locally tested MCP
code and the not-yet-configured Open WebUI connector. See the full
[architecture guide](../../docs/ARCHITECTURE.md).

## Request flows

**Validated today**

1. A student opens the authenticated Open WebUI interface.
2. Open WebUI sends a local inference request to Ollama using `qwen3:4b`.
3. Ollama returns the response; Open WebUI stores application state in its
   dedicated volume.

English and Greek chat through Open WebUI passed. A native tool-call test also
passed using synthetic data; it did not call a live weather provider.

**Deployed weather API; MCP integration pending**

1. The deployed FastAPI service resolves a location using Open-Meteo
   Geocoding, requests current conditions, and returns structured JSON.
2. Deployed live requests for Athens and London and the documented error
   cases were verified by the project owner.
3. The implemented MCP tool will call the internal FastAPI endpoint:
   `GET /weather?location=...`.
4. The eventual Open WebUI MCP Client and Agent connection are not configured.
   Local MCP protocol tests used mocked FastAPI responses.

## Project files

```text
project-001-weather-agent/
├── compose.yaml
├── .env.example
├── README.md
├── weather_api.py
├── requirements.txt
├── Dockerfile.weather-api
├── mcp_server.py
├── requirements-mcp.txt
├── Dockerfile.mcp-server
├── .dockerignore
├── tests/
│   ├── test_weather_api.py
│   └── test_mcp_server.py
└── docs/
    ├── diagrams/
    │   ├── project-001-architecture.svg
    │   └── project-001-architecture.png
    └── student-guide/
        ├── 01-project-introduction.md
        ├── 02-ubuntu-docker-setup.md
        ├── 03-ollama-local-llm-setup.md
        ├── 04-open-webui-setup.md
        ├── 05-troubleshooting-and-validation.md
        ├── 06-fastapi-weather-development.md
        └── 07-fastmcp-server-development.md
```

## Ports and security

- Open WebUI: `3001`, bound to the management interface.
- Shared Ollama: `11434`, restricted management connectivity.
- FastMCP: `8001`, internal only; implemented and tested locally, deployment
  pending.
- FastAPI: `9001`, internal only; deployed and healthy with no host port.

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
- [FastAPI weather development](docs/student-guide/06-fastapi-weather-development.md)
- [FastMCP server development](docs/student-guide/07-fastmcp-server-development.md)
