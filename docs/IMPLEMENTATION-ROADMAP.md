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

## Project 001 FastAPI Weather API — deployed and validated

1. Implemented `GET /health` and `GET /weather?location=...` with pinned
   FastAPI, Pydantic, HTTPX, Starlette, and Uvicorn dependencies.
2. Validated input, no-match and ambiguous locations, upstream timeouts and
   failures, and invalid upstream responses.
3. Passed real Open-Meteo current-weather requests for qualified Athens and
   London locations, plus response-schema checks.
4. Deployed the non-root service on the internal network; health, live
   Athens/London responses, HTTP `404`/`409`/`422` behavior, and no host port
   exposure were verified. Open WebUI remained unchanged and no new OOM events
   were detected during post-remediation tests.

## Project 001 FastMCP server — implementation and local tests complete

1. Selected FastMCP `4.2.9` and MCP Python SDK `2.3.0`.
2. Implemented exactly one tool, `get_weather(location: str)`, which calls
   `http://weather-api:9001` through the `WEATHER_API_URL` setting.
3. Added Streamable HTTP at `/mcp`, internal port `8001`, with host/origin
   validation, non-root container configuration, and a health route.
4. Verified MCP initialization, one-tool discovery, schema, structured tool
   calls, and error mapping. Both in-process and local Streamable HTTP tests
   use isolated mocked REST responses.
5. Docker image build and MCP deployment have not been run.

## Remaining Project 001 weather integration

1. Deploy FastMCP on the existing internal Compose network; do not publish
   either MCP or FastAPI ports.
2. Configure Open WebUI's native Streamable HTTP connector after deployment.
3. Validate a real MCP call through the deployed FastAPI service and the
   complete agent-to-weather request path.

Do not treat synthetic tool-calling tests as live weather integration. The
LLM synthetic test is separate from the deployed live weather API. FastMCP
tests currently mock the API backend, and the Open WebUI MCP connection is not
configured.
