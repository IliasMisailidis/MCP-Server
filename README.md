# Personal AI Lab

A classroom-friendly environment for learning AI engineering through small,
independent projects. Project 001 is a local weather-agent project. Its
Open WebUI and shared Ollama baseline are deployed; the weather API and MCP
integration remain to be implemented.

## Validated platform baseline

| Component | Version or configuration | Status |
|---|---|---|
| Ubuntu Server | 26.04.1 LTS | Operational |
| Docker Engine | 29.10.2 | Operational; `hello-world` passed |
| Docker Compose | 5.8.1 | Operational |
| Ollama | 0.40.22 | Local API and management-only VM connectivity passed |
| Local model | `qwen3:4b` | English and Greek inference, GPU inference, and a synthetic native tool call passed |
| Open WebUI | `v0.14.0-slim` | Deployed and healthy; persistent volume verified |
| Open WebUI access | Local authentication | Administrator created manually; sign-ups and API-key creation disabled |

Memory remediation was completed. Post-remediation checks detected no new
out-of-memory (OOM) events. No personal hardware inventory, addresses, or
host-specific configuration is published here.

The native tool-call test used synthetic data; it did not call a live weather
service. FastAPI, FastMCP, and the weather tool are not implemented yet.

## Project 001 — MCP Weather Agent

The planned weather agent has exactly one MCP tool:
`get_weather(location: str)`. The deployed baseline currently provides browser
chat through Open WebUI and local inference through Ollama. The remaining
weather request path is shown as planned in the
[architecture](docs/ARCHITECTURE.md).

## Student learning path

1. [Project introduction](projects/project-001-weather-agent/docs/student-guide/01-project-introduction.md)
2. [Ubuntu and Docker setup](projects/project-001-weather-agent/docs/student-guide/02-ubuntu-docker-setup.md)
3. [Ollama and the local model](projects/project-001-weather-agent/docs/student-guide/03-ollama-local-llm-setup.md)
4. [Open WebUI setup](projects/project-001-weather-agent/docs/student-guide/04-open-webui-setup.md)
5. [Troubleshooting and validation](projects/project-001-weather-agent/docs/student-guide/05-troubleshooting-and-validation.md)

## Repository guide

- [Project analysis](PROJECT_ANALYSIS.md)
- [Master blueprint](docs/MASTER-BLUEPRINT.md)
- [Architecture and diagrams](docs/ARCHITECTURE.md)
- [Generic Docker setup](docs/DOCKER-SETUP.md)
- [Implementation roadmap](docs/IMPLEMENTATION-ROADMAP.md)
- [Port registry](docs/PORT-REGISTRY.md)
- [Decision log](docs/DECISION-LOG.md)
- [Security baseline](docs/SECURITY-BASELINE.md)
- [Validation checklist](docs/VALIDATION-CHECKLIST.md)
- [Project 001 README](projects/project-001-weather-agent/README.md)
