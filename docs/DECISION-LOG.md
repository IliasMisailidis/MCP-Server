# Decision Log

## Approved and verified

| ID | Decision | Status |
|---|---|---|
| D-001 | Use Ubuntu Server 26.04.1 LTS | Installed and validated |
| D-002 | Use Docker Engine and Docker Compose | Versions 29.10.2 and 5.8.1 tested |
| D-003 | Use shared Ollama on port 11434 | Version 0.40.22 validated |
| D-004 | Use an independent Open WebUI per project | Approved; implementation pending |
| D-005 | Use Python FastMCP with Streamable HTTP | Approved for design |
| D-006 | Expose only `get_weather(location: str)` | Approved |
| D-007 | Use Open-Meteo Geocoding and Weather APIs | Approved for design |
| D-008 | Assign Project 001 ports 3001, 8001, and 9001 | Approved |
| D-009 | Validate `qwen3:4b` tool calling locally | Passed; application integration pending |

## Pending

- Select and pin Python, FastMCP, FastAPI, and Open WebUI versions.
- Define minimal Compose service and network configuration.
- Decide how the application handles ambiguous locations.
- Configure and validate the Open WebUI-to-MCP connection.
- Test live Open-Meteo requests from the implemented service.

## Assumptions

- Open-Meteo can be reached from the weather service at runtime.
- The local tool-call test validates model capability only; it is not a live
  weather integration test.
- Project 001 remains independent from future projects.
