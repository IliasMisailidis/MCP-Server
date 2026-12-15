# Personal AI Lab

A classroom-friendly environment for learning AI engineering through small,
independent projects. Project 001 is a local weather-agent project. Its
Open WebUI, shared Ollama, and FastAPI weather service are deployed and
validated. The FastMCP server is implemented and protocol-tested locally; its
container deployment and Open WebUI connection remain pending.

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
| FastAPI Weather API | FastAPI `0.168.1` | Deployed and healthy; Athens/London and error handling validated |
| FastMCP Weather Server | FastMCP `4.2.9`, MCP SDK `2.3.0` | Implemented; in-process and Streamable HTTP tests passed with a mocked REST backend; not deployed |

Memory remediation was completed. Post-remediation checks detected no new
out-of-memory (OOM) events. No personal hardware inventory, addresses, or
host-specific configuration is published here.

The native model tool-call test used synthetic data. The deployed FastAPI
service has separately returned live Open-Meteo data for Athens and London.
FastMCP protocol tests used isolated mocked REST responses; the MCP container
and Open WebUI connector have not been deployed or configured.

## Project 001 — MCP Weather Agent

The MCP server exposes exactly one tool:
`get_weather(location: str)`. The deployed baseline provides browser chat
through Open WebUI, local inference through Ollama, and the internal FastAPI
weather service. The remaining weather request path is shown as planned in the
[architecture](docs/ARCHITECTURE.md).

## Student learning path

1. [Project introduction](projects/project-001-weather-agent/docs/student-guide/01-project-introduction.md)
2. [Ubuntu and Docker setup](projects/project-001-weather-agent/docs/student-guide/02-ubuntu-docker-setup.md)
3. [Ollama and the local model](projects/project-001-weather-agent/docs/student-guide/03-ollama-local-llm-setup.md)
4. [Open WebUI setup](projects/project-001-weather-agent/docs/student-guide/04-open-webui-setup.md)
5. [Troubleshooting and validation](projects/project-001-weather-agent/docs/student-guide/05-troubleshooting-and-validation.md)
6. [FastAPI weather development](projects/project-001-weather-agent/docs/student-guide/06-fastapi-weather-development.md)
7. [FastMCP server development](projects/project-001-weather-agent/docs/student-guide/07-fastmcp-server-development.md)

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
