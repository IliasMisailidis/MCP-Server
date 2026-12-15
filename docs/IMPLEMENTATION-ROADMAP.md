# Implementation Roadmap

## Platform and Open WebUI baseline — complete

- Ubuntu Server 26.04.1 LTS, Docker Engine 29.10.2, and Docker Compose 5.8.1
  validated.
- Ollama 0.40.22 and `qwen3:4b` validated with local English/Greek inference,
  GPU inference, and a synthetic native tool call.
- Ollama connectivity from the VM is restricted to the management path.
- Open WebUI `v0.14.0-slim` is healthy and connected to Ollama.
- The dedicated Project 001 volume is present and persistent.
- The first administrator was created manually. New sign-ups and API-key
  creation are disabled.
- English and Greek Open WebUI-to-Ollama inference passed.
- Memory remediation completed; no new OOM events were detected in
  post-remediation checks.

## Project 001 weather integration — next

1. Implement a minimal FastAPI route, `GET /weather?location=...`.
2. Use Open-Meteo Geocoding to resolve a location and the Weather API to
   retrieve current conditions.
3. Implement one FastMCP tool in `mcp_server.py`:
   `get_weather(location: str)`.
4. Keep the FastMCP and FastAPI services on internal project networks.
5. Connect Open WebUI to the MCP server using the approved architecture.
6. Test valid, invalid, and ambiguous locations, provider failures, and the
   complete request path.
7. Update the validation checklist after the live weather tests pass.

FastAPI and FastMCP are not installed or deployed. Do not treat synthetic
tool-calling tests as live weather integration.
