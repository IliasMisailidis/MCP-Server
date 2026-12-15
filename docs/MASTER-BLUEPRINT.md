# Master Blueprint

## Mission

Teach AI engineering fundamentals through small, independently understandable
projects. The shared software baseline is validated; Project 001 application
services are not yet implemented or deployed.

## Software baseline

| Component | Version / design | Status |
|---|---|---|
| Virtualization | One Ubuntu Server VM | Installed and validated |
| Operating system | Ubuntu Server 26.04.1 LTS | Validated |
| Containers | Docker Engine 29.10.2 | Enabled; `hello-world` passed |
| Compose | Docker Compose 5.8.1 | Version check passed |
| Shared LLM runtime | Ollama 0.40.22 | CLI and local API validated |
| Local model | `qwen3:4b` | English/Greek inference, GPU inference, and tool-call test passed |
| Project interface | One Open WebUI instance per project | Pending |
| MCP | Python FastMCP over Streamable HTTP | Approved design; pending implementation |

## Project 001

The weather agent has one MCP tool, `get_weather(location: str)`. A FastAPI
service will resolve locations and retrieve current conditions from the
Open-Meteo Geocoding and Weather APIs. No additional business features,
databases, RAG, or multi-agent orchestration are in scope.

## Boundaries

- Keep examples educational, minimal, and reproducible.
- Keep project services isolated and document their ports.
- Store no credentials, personal infrastructure details, or raw assessment
  outputs in this public repository.
- Do not deploy application containers until the implementation is approved.
