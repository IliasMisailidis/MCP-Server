# Decision Log

## Approved and verified

| ID | Decision | Status |
|---|---|---|
| D-001 | Use Ubuntu Server 26.04.1 LTS | Operational |
| D-002 | Use Docker Engine and Docker Compose | 29.10.2 and 5.8.1 operational |
| D-003 | Use shared Ollama on port 11434 | 0.40.22; restricted VM connectivity validated |
| D-004 | Use an independent Open WebUI instance per project | Project 001 `v0.14.0-slim` deployed and healthy |
| D-005 | Use FastMCP `4.2.9` and MCP Python SDK `2.3.0` over Streamable HTTP | Selected from official docs and package metadata; locally tested |
| D-006 | Expose only `get_weather(location: str)` through MCP | Implemented and tested locally; not deployed |
| D-007 | Use Open-Meteo Geocoding and Weather APIs | Live Athens/London requests passed through deployed FastAPI |
| D-008 | Use ports 3001, 8001, and 9001 for Project 001 | Open WebUI and FastAPI deployed; MCP remains internal and not deployed |
| D-009 | Validate local `qwen3:4b` native tool calling | Passed with synthetic data; not a weather test |
| D-010 | Pin Open WebUI to the official `v0.14.0-slim` image | Deployed and healthy |
| D-011 | Persist Project 001 Open WebUI state in its own named volume | Created and verified |
| D-012 | Create the first local administrator manually | Completed |
| D-013 | Disable new user sign-ups after initial administrator registration | Disabled and verified |
| D-014 | Disable user API-key creation | Disabled and verified |
| D-015 | Keep local credentials and infrastructure values outside Git | Required for all examples and deployment files |
| D-016 | Implement the weather REST service with pinned FastAPI, HTTPX, Pydantic, Starlette, and Uvicorn dependencies | Deployed and healthy; live checks passed |
| D-017 | Return `404` for no match and `409` for unresolved location ambiguity | Deployed behavior verified; never guess a location |
| D-018 | Run MCP over Streamable HTTP at `/mcp` on internal port 8001 | Implemented and locally tested; no host port mapping |
| D-019 | Keep weather-api and mcp-server on the existing Compose network | Compose definition prepared; MCP not deployed |

## Pending

- Deploy the FastMCP container on the existing internal Compose network.
- Configure and validate the Open WebUI-to-MCP connection.
- Validate a deployed MCP tool call through the live FastAPI service.

## Assumptions

- Open-Meteo will be reachable from the weather service at runtime.
- The synthetic tool-call test validates model capability only; it is not a
  live weather integration test.
- Project 001 remains independent from future projects.
- Open WebUI's saved authentication settings are checked in its admin
  interface after startup; environment defaults alone are not assumed to
  override previously saved settings.
