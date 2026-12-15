# Master Blueprint

## Mission

Teach AI engineering fundamentals through small, independently understandable
projects. Project 001 has deployed Open WebUI, shared Ollama and FastAPI
weather services. Its FastMCP server is implemented and tested locally; MCP
deployment and host configuration remain future work.

## Validated platform

| Component | Version or design | Status |
|---|---|---|
| Operating system | Ubuntu Server 26.04.1 LTS | Operational |
| Containers | Docker Engine 29.10.2 | Operational; `hello-world` passed |
| Compose | Docker Compose 5.8.1 | Operational |
| Shared LLM runtime | Ollama 0.40.22 | Local API and restricted VM connectivity passed |
| Local model | `qwen3:4b` | English/Greek and GPU inference; synthetic native tool call passed |
| Project 001 interface | Open WebUI `v0.14.0-slim` | Healthy; dedicated persistent volume |
| Authentication | Local accounts | First administrator created manually; sign-ups and API keys disabled |
| Project 001 weather API | FastAPI | Deployed and healthy on the internal network; live Athens/London checks passed |
| Project 001 MCP | FastMCP `4.2.9`, MCP SDK `2.3.0`, Streamable HTTP | Implemented and locally tested with mocked API responses; not deployed |

Memory remediation is complete; post-remediation checks detected no new OOM
events. No personal hardware or infrastructure inventory is part of this
blueprint.

## Project 001

The deployed baseline connects Open WebUI to shared local Ollama and includes
an internal FastAPI service using the Open-Meteo Geocoding and Weather APIs.
The local FastMCP implementation exposes exactly one tool,
`get_weather(location: str)`. The MCP container and Open WebUI connector are
not deployed or configured.

Do not add RAG, databases for business data, multi-agent orchestration, or
unnecessary frameworks. The Open WebUI persistent volume is application state,
not a project data platform.

## Boundaries

- Keep examples educational, minimal, and reproducible.
- Keep the WebUI management-only, and keep Ollama access restricted.
- Keep FastMCP and FastAPI internal when implemented.
- Store no credentials, personal infrastructure details, or raw diagnostic
  outputs in this public repository.
- See the [roadmap](IMPLEMENTATION-ROADMAP.md) before deploying FastMCP or
  configuring Open WebUI's MCP connector.
