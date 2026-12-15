# Personal AI Lab

A classroom-friendly environment for learning AI engineering through small,
independent projects. Project 001 is a weather assistant using Open WebUI,
Ollama, MCP, FastAPI, and Open-Meteo.

## Project 001 — MCP Weather Agent

The planned agent retrieves current conditions for a supported location. Its
only MCP tool is `get_weather(location: str)`.

The request path is:

**User → Open WebUI → AI Agent → MCP Client → FastMCP → FastAPI → Open-Meteo**

See the [architecture](docs/ARCHITECTURE.md) and
[Project 001 guide](projects/project-001-weather-agent/README.md).

## Verified software baseline

| Component | Verified version | Result |
|---|---|---|
| Ubuntu Server | 26.04.1 LTS | Installed and validated |
| Docker Engine | 29.10.2 | Service enabled; `hello-world` passed |
| Docker Compose | 5.8.1 | Version check passed |
| Ollama | 0.40.22 | CLI and local REST API passed |
| Local model | `qwen3:4b` | Downloaded; English and Greek inference, GPU inference, and native tool-call test passed |

The tool-call test used a local synthetic function; it did not query live
weather. Open WebUI, FastMCP, FastAPI, and the weather-agent implementation
remain pending.

## Repository layout

```text
.
├── PROJECT_ANALYSIS.md
├── docs/
│   ├── ARCHITECTURE.md
│   ├── DOCKER-SETUP.md
│   ├── IMPLEMENTATION-ROADMAP.md
│   ├── MASTER-BLUEPRINT.md
│   ├── PORT-REGISTRY.md
│   ├── DECISION-LOG.md
│   ├── SECURITY-BASELINE.md
│   └── VALIDATION-CHECKLIST.md
└── projects/
    └── project-001-weather-agent/
        ├── README.md
        └── docs/diagrams/
            ├── project-001-architecture.svg
            └── project-001-architecture.png
```

## Guides

- [Master blueprint](docs/MASTER-BLUEPRINT.md)
- [Project analysis](PROJECT_ANALYSIS.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Docker setup](docs/DOCKER-SETUP.md)
- [Implementation roadmap](docs/IMPLEMENTATION-ROADMAP.md)
- [Port registry](docs/PORT-REGISTRY.md)
- [Decision log](docs/DECISION-LOG.md)
- [Security baseline](docs/SECURITY-BASELINE.md)
- [Validation checklist](docs/VALIDATION-CHECKLIST.md)
