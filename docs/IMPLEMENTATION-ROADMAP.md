# Implementation Roadmap

## Shared runtime baseline — complete

- Ubuntu Server 26.04.1 LTS installed and validated.
- Docker Engine 29.10.2 and Docker Compose 5.8.1 installed and tested.
- Docker service enabled; `hello-world` and package-manager checks passed.
- Ollama 0.40.22 and downloaded model `qwen3:4b` validated with English/Greek
  local inference, GPU inference, and a native tool-call test.

## Project 001 application — pending

1. Create a minimal Compose definition for Open WebUI, FastMCP, and FastAPI.
2. Implement the single `get_weather(location: str)` tool in
   `mcp_server.py`.
3. Implement `GET /weather?location=...` in `weather_api.py` using Open-Meteo.
4. Configure the MCP connection in Open WebUI.
5. Test successful, invalid, and ambiguous locations.
6. Document how to start, validate, and stop the project.

Do not treat the shared runtime checks as application deployment. Open WebUI,
FastAPI, FastMCP, and the weather agent remain pending.
