# 07 — Building the FastMCP Weather Server

## Learning goals

By the end of this chapter, a beginner should be able to:

1. Explain what a protocol is and why two programs need shared communication
   rules.
2. Describe the Model Context Protocol (MCP) Host, Client and Server.
3. Explain how an MCP tool differs from a REST endpoint.
4. Describe JSON-RPC, initialization, `tools/list`, `tools/call` and
   Streamable HTTP.
5. Explain how this server calls the existing FastAPI Weather API without
   contacting Open-Meteo itself.
6. Reproduce the local tests and understand which results are mocked.
7. Read the Python source, Dockerfile and Docker Compose service.

This chapter builds the MCP server only. It does not build or start a
container, configure the Open WebUI MCP connection, or create the final AI
Agent.

## 1. Starting point and evidence

The project owner reports that Open WebUI, Ollama and the FastAPI
`weather-api` service are deployed and healthy. Live Athens and London
weather, HTTP `404`/`409`/`422` handling, non-root execution and internal-only
API access were verified. Open WebUI stayed unchanged during the API
deployment, and no new post-remediation out-of-memory events were detected.
Those are project-owner-reported deployment results; they were not repeated
from this Windows development workspace.

This chapter's MCP dependency installation and 13 automated tests were run
locally. The tests use fake FastAPI responses, including an actual local
Streamable HTTP MCP exchange. They do not prove that the MCP container is
deployed or that this MCP tool has called the running weather-api container.
No weather values shown in test fixtures below are live observations.

## 2. What is a protocol?

A protocol is an agreed set of rules for exchanging messages. Two people
could agree that a green card means “I am ready.” Computers also need shared
rules: what a message contains, what a reply looks like, and how an error is
reported.

Imagine a restaurant:

- The **customer** is the person asking for help.
- The **waiter** receives the request and carries messages.
- The **kitchen** performs the work and returns a result.
- The **menu** describes what can be requested and what information is
  required.

An application protocol plays the role of the waiter and menu at once. If
both programs follow the same protocol, they can communicate even when
different people wrote them.

## 3. MCP, its roles, and tools

The **Model Context Protocol (MCP)** is an open protocol for connecting an
Artificial Intelligence (AI) application to capabilities such as tools,
resources and reusable prompts. MCP describes how a client discovers what a
server can do and how it asks that server to do it.

| MCP role | Meaning in this project |
|---|---|
| **Host** | The AI application that manages the conversation, model and user experience. Open WebUI will be the host. |
| **Client** | The MCP connection managed by the host. It speaks MCP to a server. Open WebUI's native MCP connector will be the client after configuration. |
| **Server** | A program that offers MCP capabilities. This project’s FastMCP service will expose one weather tool. |
| **Tool** | A named operation the model may ask the host to call. The only tool here is `get_weather(location: str)`. |

The Model Context Protocol does not itself make the Large Language Model (LLM)
more knowledgeable. The model can ask the host to use a tool; the server
retrieves current data and returns it. The model then explains that result.
The host should show tool use and keep the user in control.

### Why use MCP if FastAPI already exists?

FastAPI is a **Representational State Transfer (REST)** web API. Its
`GET /weather` route is designed for ordinary HTTP clients and returns a
weather JSON response. MCP is an additional adapter for AI hosts. It describes
the tool and its input schema in a standard way, then routes a tool call to
FastAPI.

| REST endpoint | MCP tool |
|---|---|
| A fixed HTTP route such as `GET /weather` | A named capability such as `get_weather` |
| The caller must know the URL, HTTP method and query parameter | The caller discovers the tool name, description and input schema |
| Returns an HTTP response, usually JSON | Returns MCP content and structured data over JSON-RPC |
| Used here by FastMCP to call the weather backend | Used by an AI host to discover and call the weather operation |

The MCP service does not call Open-Meteo. The FastAPI service remains the one
component responsible for geocoding, upstream calls and weather validation.

## 4. JSON-RPC and the MCP conversation

**JavaScript Object Notation Remote Procedure Call (JSON-RPC)** is a
message format for asking another program to perform a named operation.
Despite the word “JavaScript,” JSON-RPC is used by programs written in many
languages. A request has a method name, an identifier and optional
parameters. The identifier lets the client match a reply to its request.

An illustrative MCP tool-list request looks like:

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "tools/list",
  "params": {}
}
```

The response contains a `tools` array. The server in this project must list
exactly one item called `get_weather`, with a required string property named
`location`.

An illustrative call request looks like:

```json
{
  "jsonrpc": "2.0",
  "id": 2,
  "method": "tools/call",
  "params": {
    "name": "get_weather",
    "arguments": {
      "location": "Athens, Greece"
    }
  }
}
```

These are protocol examples, not packet captures from a deployed instance.

### Initialization

Before normal work, the MCP Client and Server initialize a connection. They
negotiate a protocol version and advertise capabilities. The client then
sends the initialized notification. The client can proceed to
`tools/list`, and later `tools/call`.

### Streamable HTTP

**Hypertext Transfer Protocol (HTTP)** carries requests and responses across
a network. **Streamable HTTP** is MCP's transport for communicating over an
HTTP endpoint. It supports the MCP message flow and streaming response
behavior; it is not the older Server-Sent Events-only transport.

The chosen MCP endpoint is `http://mcp-server:8001/mcp` from a container on
the same Compose network. Only the service name is used inside Docker; the
MCP port is not published on the host. The `/health` HTTP route is for a
container health check and is not an MCP tool.

## 5. Architecture and message flow

```mermaid
flowchart LR
    U[Student] --> W[Open WebUI host]
    W -. "MCP connector not configured yet" .-> C[MCP Client]
    C -. "Streamable HTTP · /mcp · internal 8001" .-> M[FastMCP Server]
    M -. "GET /weather?location=..." .-> A[FastAPI weather-api · internal 9001]
    A -->|HTTPS geocoding and forecast| O[Open-Meteo]
    O --> A
    A -. "Structured weather JSON" .-> M
    M -. "MCP tool result" .-> C
    C -. "Tool result for the model" .-> W
```

The solid FastAPI-to-Open-Meteo arrow describes the deployed API architecture.
Dashed MCP arrows represent the path that becomes active only after FastMCP
deployment and Open WebUI configuration. The local automated test used a
mocked backend in place of `weather-api`.

```mermaid
sequenceDiagram
    participant H as Open WebUI Host
    participant C as MCP Client
    participant M as FastMCP Server
    participant A as FastAPI weather-api
    participant O as Open-Meteo

    Note over H,M: Future deployed connection; not configured yet
    C->>M: initialize (protocol version and capabilities)
    M-->>C: initialization result
    C->>M: notifications/initialized
    C->>M: tools/list
    M-->>C: get_weather(location: string)
    H->>C: Model selects get_weather
    C->>M: tools/call(location = "Athens, Greece")
    M->>A: GET /weather?location=Athens%2C%20Greece
    A->>O: Geocode city, then request current weather
    O-->>A: Real weather data
    A-->>M: Validated weather JSON
    M-->>C: Structured MCP result
    C-->>H: Tool result for the model to explain
```

The first four and last five arrows describe the intended deployed flow.
Automated tests verified the MCP handshake, discovery and call locally; test
weather JSON came from a mock, not from Open-Meteo.

## 6. Version compatibility decision

The implementation pins:

| Package | Version | Purpose |
|---|---:|---|
| `fastmcp` | `4.2.9` | Python framework used to register the tool and serve Streamable HTTP |
| `mcp` | `2.3.0` | MCP Python SDK and protocol types used by the FastMCP release |
| `httpx` | `0.29.0` | Asynchronous HTTP client for the internal FastAPI request |
| `pydantic` | `2.14.4` | Validation and structured weather result |

FastMCP `4.2.9` declares Python `>=3.11` and depends on
`fastmcp-slim[client,server]==4.2.9`. Its slim package's client/server extras
accept MCP SDK versions `>=2.3.0,<3.0.0`. MCP SDK `2.3.0` requires Python
`>=3.10`, so the project's pinned Python `3.13.14` image meets both
requirements. FastMCP 4.x examples are used consistently; do not copy code
from FastMCP 2.x/3.x without checking its migration guide.

Official references:

- [FastMCP HTTP deployment](https://gofastmcp.com/docs/deployment/http)
- [FastMCP tools](https://gofastmcp.com/docs/servers/tools)
- [FastMCP server](https://gofastmcp.com/docs/servers/server)
- [FastMCP 4.2.9 package metadata](https://pypi.org/project/fastmcp/4.2.9/)
- [MCP Python SDK](https://py.sdk.modelcontextprotocol.io/)
- [MCP SDK 2.3.0 package metadata](https://pypi.org/project/mcp/2.3.0/)
- [MCP tool specification](https://modelcontextprotocol.io/specification/2025-11-25/server/tools)
- [MCP Streamable HTTP specification](https://modelcontextprotocol.io/specification/2025-11-25/basic/transports/streamable-http)
- [Open WebUI MCP server guide](https://docs.openwebui.com/features/tools/mcp)
- [Open WebUI v0.14.0 release](https://github.com/open-webui/open-webui/releases/tag/v0.14.0)

The official Open WebUI guide describes native MCP connections using
Streamable HTTP. Its `v0.14.0` release notes also list an MCP server API. The
connector is not configured in this project yet.

## 7. Files and setup steps

The project directory is:

```text
PROJECT_PATH/projects/project-001-weather-agent
```

`PROJECT_PATH` is a placeholder for the student's own checkout location. Do
not copy a real computer path into public documentation.

### Step 1 — Open the project

**Where:** VS Code.

1. Open the repository folder in VS Code.
2. Open `projects/project-001-weather-agent`.
3. Confirm these files exist: `mcp_server.py`, `requirements-mcp.txt`,
   `Dockerfile.mcp-server`, `compose.yaml`, `.dockerignore`, and
   `tests/test_mcp_server.py`.
4. Read `compose.yaml` before making any change. It also contains the existing
   Open WebUI and weather-api services.

### Step 2 — Create an isolated development environment

**Where:** VS Code Terminal, with the working directory set to
`PROJECT_PATH/projects/project-001-weather-agent`.

Windows PowerShell:

```powershell
py -3.13 -m venv .venv-mcp
.\.venv-mcp\Scripts\Activate.ps1
python -m pip install --disable-pip-version-check -r requirements-mcp.txt
python -m pip check
```

Ubuntu Terminal:

```bash
python3.13 -m venv .venv-mcp
source .venv-mcp/bin/activate
python -m pip install --disable-pip-version-check -r requirements-mcp.txt
python -m pip check
```

`-m venv .venv-mcp` creates an isolated Python environment. Activation makes
the terminal use that environment. `pip install -r` reads the exact direct
package versions in the file. `pip check` reports incompatible installed
requirements. This environment is separate from the FastAPI dependency set.

### Step 3 — Compile and run tests

**Where:** the same VS Code Terminal, from the project directory.

```powershell
python -m py_compile mcp_server.py tests/test_mcp_server.py
python -m unittest discover -s tests -p "test_mcp_server.py" -v
```

On Ubuntu, the same commands work in the activated environment. `py_compile`
checks Python syntax without starting a service. `unittest discover` finds
and runs tests whose file name matches the pattern.

The current local result was **13 tests passed**. It includes a real local
Streamable HTTP exchange with an isolated fake FastAPI response. It does not
include a Docker image, a running project MCP container, a connection to the
deployed weather-api, or a live Open-Meteo request.

## 8. Complete MCP server source

The following is the complete `mcp_server.py` implementation:

```python
"""MCP weather tool backed by the internal Weather REST API."""

from __future__ import annotations

import os
from datetime import datetime
from typing import Literal
from urllib.parse import urlsplit

import httpx
from fastmcp import FastMCP
from mcp.server.mcpserver.exceptions import ToolError
from pydantic import BaseModel, ValidationError
from starlette.requests import Request
from starlette.responses import JSONResponse

BACKEND_TIMEOUT_SECONDS = 25.0
TOOL_TIMEOUT_SECONDS = 30.0
MAX_LOCATION_LENGTH = 100


class WeatherResult(BaseModel):
    location: str
    country: str
    latitude: float
    longitude: float
    temperature_c: float
    apparent_temperature_c: float
    relative_humidity_percent: int
    wind_speed_kmh: float
    weather_code: int
    weather_description: str
    weather_data_time: datetime
    timezone: str
    data_source: Literal["Open-Meteo"]


mcp = FastMCP(
    name="Weather MCP Server",
    instructions=(
        "Use get_weather for current weather. Ask for a country or region "
        "when a location is ambiguous."
    ),
)


def _weather_api_url() -> str:
    value = os.environ.get("WEATHER_API_URL", "").strip()
    parsed = urlsplit(value)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ToolError("WEATHER_API_URL must be an HTTP or HTTPS service URL.")
    return value.rstrip("/")


def _validate_location(location: str) -> str:
    if not isinstance(location, str):
        raise ToolError("Location must be provided as text.")

    normalized = location.strip()
    if (
        not normalized
        or len(normalized) > MAX_LOCATION_LENGTH
        or any(
            ord(character) < 32 or ord(character) == 127
            for character in normalized
        )
    ):
        raise ToolError(
            "Enter a location with 1 to 100 printable characters."
        )

    parts = [part.strip() for part in normalized.split(",")]
    if any(not part for part in parts):
        raise ToolError(
            "Use a city name, optionally followed by "
            "non-empty region or country names."
        )
    return ", ".join(parts)


def _ambiguity_message(response: httpx.Response) -> str:
    try:
        detail = response.json().get("detail")
    except (ValueError, AttributeError):
        detail = None

    if isinstance(detail, dict):
        choices = detail.get("choices")
        if isinstance(choices, list):
            labels = []
            for choice in choices:
                if not isinstance(choice, dict):
                    continue
                name = choice.get("name")
                country = choice.get("country")
                if isinstance(name, str) and isinstance(country, str):
                    region = choice.get("admin1")
                    label = (
                        f"{name}, {region}, {country}"
                        if region
                        else f"{name}, {country}"
                    )
                    labels.append(label)
            if labels:
                return (
                    "Location is ambiguous. Add a region or country. "
                    f"Possible matches: {'; '.join(labels)}."
                )

    return "Location is ambiguous. Add a region or country."


@mcp.tool(timeout=TOOL_TIMEOUT_SECONDS)
async def get_weather(location: str) -> WeatherResult:
    """Get current weather for a city or city-and-country string.

    Args:
        location: A city name, optionally followed by a region or country.
    """
    normalized_location = _validate_location(location)
    backend_url = _weather_api_url()

    try:
        async with httpx.AsyncClient(
            timeout=httpx.Timeout(BACKEND_TIMEOUT_SECONDS, connect=5.0)
        ) as client:
            response = await client.get(
                f"{backend_url}/weather",
                params={"location": normalized_location},
            )
    except httpx.TimeoutException as exc:
        raise ToolError("The Weather API request timed out.") from exc
    except httpx.RequestError as exc:
        raise ToolError("The Weather API is unavailable.") from exc

    if response.status_code == 404:
        raise ToolError(
            "The Weather API could not find that location. Add a country or region."
        )
    if response.status_code == 409:
        raise ToolError(_ambiguity_message(response))
    if response.status_code == 422:
        raise ToolError(
            "The Weather API rejected the location. Use a valid city name "
            "and qualifiers."
        )
    if response.status_code >= 500:
        raise ToolError(
            f"The Weather API failed with HTTP {response.status_code}."
        )

    try:
        response.raise_for_status()
        return WeatherResult.model_validate(response.json())
    except httpx.HTTPStatusError as exc:
        raise ToolError(
            f"The Weather API rejected the request with HTTP {response.status_code}."
        ) from exc
    except (ValueError, ValidationError) as exc:
        raise ToolError("The Weather API returned invalid weather data.") from exc


@mcp.custom_route("/health", methods=["GET"])
async def health(_request: Request) -> JSONResponse:
    return JSONResponse({"status": "ok"})


if __name__ == "__main__":
    mcp.run(
        transport="http",
        host="0.0.0.0",
        port=8001,
        path="/mcp",
        host_origin_protection=True,
        allowed_hosts=[
            "mcp-server:8001",
            "localhost:8001",
            "127.0.0.1:8001",
        ],
    )
```

### Line-by-line walkthrough

The line numbers below refer to the source file above; blank lines are omitted
from the explanation.

| Source lines | What each line does |
|---|---|
| 1 | The module docstring states this is an MCP adapter over the REST API. |
| 3 | Enables postponed evaluation of type annotations. |
| 5 | Imports environment-variable access for configuration. |
| 6 | Imports Python's date/time type for the observation timestamp. |
| 7 | Imports `Literal`, which restricts the data source value. |
| 8 | Imports a URL parser so the configured backend address can be checked. |
| 10 | Imports HTTPX, which sends the server-to-server HTTP request. |
| 11 | Imports FastMCP, the framework that registers tools and serves MCP. |
| 12 | Imports MCP's expected tool-error type so known failures reach the client clearly. |
| 13 | Imports Pydantic's base model and validation exception. |
| 14–15 | Import the request and JSON response types used by the separate health route. |
| 17–19 | Set the backend timeout, overall tool timeout and maximum input length. |
| 22 | Declares the Pydantic model that describes a successful structured tool result. |
| 23–35 | Declare location, coordinates, weather measurements, timestamp, timezone and source. Units are present in field names such as `_c` and `_kmh`. |
| 38–44 | Create one named MCP server and give the client short guidance for ambiguous places. |
| 47 | Defines the helper that reads and validates the backend URL. |
| 48 | Reads `WEATHER_API_URL`; an unset value becomes an empty string so validation can return an explicit error. |
| 49 | Parses the URL into its components. |
| 50–51 | Rejects missing or non-HTTP(S) URLs instead of silently contacting a different service. |
| 52 | Removes trailing slashes so the fixed `/weather` path is joined correctly. |
| 55 | Defines the location-input validation helper. |
| 56–57 | Reject values that are not text, even if a direct caller bypasses the MCP schema. |
| 59 | Removes surrounding whitespace. |
| 60–70 | Reject blank, overlong or control-character input with a clear MCP tool error. |
| 72 | Splits city/region/country text at commas and trims each piece. |
| 73–78 | Reject empty qualifiers and return a normalized string for HTTPX to encode. |
| 81 | Defines a helper to translate FastAPI's structured ambiguity response into readable text. |
| 82–85 | Parses the response body safely; invalid or unexpected JSON falls back to a general message. |
| 87–89 | Checks that the error detail and candidate choices have the expected container shapes. |
| 90 | Creates the list that will hold readable location labels. |
| 91–93 | Iterates through candidates and ignores entries that are not objects. |
| 94–96 | Reads name and country and includes only valid text values. |
| 97–102 | Includes the region when available, otherwise formats city and country. |
| 103 | Saves the formatted candidate. |
| 104–108 | If candidates were usable, return a helpful message listing them. |
| 110 | Provides a safe general ambiguity message when the backend sent no usable choices. |
| 113 | Registers the async Python function as the MCP tool `get_weather`. |
| 114 | The function signature makes `location` one required string input. |
| 115–119 | The docstring becomes client-visible tool guidance and describes the argument. |
| 120–121 | Validate and normalize the location; validate the backend URL before networking. |
| 123 | Begins handling network failures from the API request. |
| 124–126 | Creates an asynchronous HTTP client with a 25-second overall timeout and 5-second connect timeout. |
| 127–130 | Sends `GET /weather` with `location` as an HTTP query parameter, allowing HTTPX to encode punctuation safely. |
| 131–132 | Converts an HTTP timeout into a clear MCP tool error. |
| 133–134 | Converts connection and other request failures into an unavailable-service error. |
| 136–139 | Maps no-match HTTP `404` to a clear message without inventing weather. |
| 140–141 | Maps ambiguous-location HTTP `409` and includes candidate cities when supplied. |
| 142–146 | Maps invalid-input HTTP `422` to a readable correction. |
| 147–150 | Reports backend HTTP server errors rather than treating an error body as weather. |
| 152 | Begins validating successful backend responses. |
| 153 | Raises for any other non-success HTTP status. |
| 154 | Parses JSON and validates every field against `WeatherResult`. |
| 155–160 | Convert unexpected HTTP status or invalid JSON/schema to an MCP error; no fallback weather is created. |
| 163 | Registers a normal HTTP health route, not a second MCP tool. |
| 164 | Declares the request parameter and the JSON response return type. |
| 165 | Returns JSON with status `ok` for Docker health checking. |
| 168 | Starts the server only when this file runs as a program, not when imported in tests. |
| 169 | Calls FastMCP's server runner. |
| 170 | Selects FastMCP's Streamable HTTP transport. |
| 171 | Binds inside the container so other containers can reach the service. Compose does not publish this port on the host. |
| 172 | Selects the required internal port. |
| 173 | Selects the MCP endpoint path. |
| 174 | Enables FastMCP Host and Origin request validation. |
| 175–180 | Allow the internal Compose service name and the local health-check hostnames. |

## 9. Dockerfile and Compose walkthrough

### `Dockerfile.mcp-server`

```dockerfile
FROM python:3.13.14-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements-mcp.txt .
RUN pip install --no-cache-dir --disable-pip-version-check -r requirements-mcp.txt

RUN addgroup --system app && adduser --system --ingroup app app

COPY mcp_server.py .

USER app

EXPOSE 8001

CMD ["python", "mcp_server.py"]
```

- `FROM` selects an exact Python patch-version image rather than a floating
  `latest` tag.
- `ENV` avoids `.pyc` files and makes application logs appear immediately.
- `WORKDIR` establishes the application directory inside the image.
- `COPY` and `RUN pip install` put only the MCP requirements in this service.
- `addgroup` and `adduser` create a non-root identity; `USER app` applies it.
- The source file is copied into the image after dependency installation.
- `EXPOSE` documents the internal port. It does **not** publish the port.
- `CMD` starts the server using Python.

### Compose service

The added service in `compose.yaml` is:

```yaml
mcp-server:
  build:
    context: .
    dockerfile: Dockerfile.mcp-server
  container_name: project-001-mcp-server
  restart: unless-stopped
  expose:
    - "8001"
  environment:
    WEATHER_API_URL: "http://weather-api:9001"
  healthcheck:
    test:
      - CMD
      - python
      - -c
      - "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8001/health', timeout=3)"
    interval: 30s
    timeout: 5s
    retries: 3
    start_period: 10s
```

`mcp-server` and `weather-api` join the default network created by Compose.
Compose DNS lets the MCP container find the backend by the service name
`weather-api`. `expose` documents an internal container port; unlike
`ports`, it creates no host port mapping. The health check requests the
separate `/health` route. There is no Docker socket mount, privileged mode,
credential or database.

The existing Open WebUI and FastAPI service definitions are preserved. The
MCP deployment has not been run, so do not mark the container healthy until a
separately approved deployment and check actually pass.

## 10. Request and response shapes

The input schema discovered by the client has this essential shape:

```json
{
  "type": "object",
  "properties": {
    "location": {
      "type": "string"
    }
  },
  "required": ["location"]
}
```

An illustrative structured result looks like this:

```json
{
  "location": "Athens",
  "country": "Greece",
  "latitude": 37.9838,
  "longitude": 23.7275,
  "temperature_c": 18.2,
  "apparent_temperature_c": 17.6,
  "relative_humidity_percent": 55,
  "wind_speed_kmh": 8.4,
  "weather_code": 2,
  "weather_description": "Partly cloudy",
  "weather_data_time": "2026-12-15T17:00:00",
  "timezone": "Europe/Athens",
  "data_source": "Open-Meteo"
}
```

The values above are a **test fixture**, not a current observation. The
project owner separately reports successful live Athens and London lookups
through FastAPI, but no actual weather values are reproduced here.

## 11. Error behavior

| Condition | MCP tool result |
|---|---|
| Blank, too long, control characters or empty comma section | Clear invalid-input tool error; backend is not called |
| Weather API `404` | No location found; ask for a country or region |
| Weather API `409` | Ambiguous location; show choices when returned |
| Weather API `422` | Backend rejected the input |
| Timeout | “The Weather API request timed out.” |
| Connection failure | “The Weather API is unavailable.” |
| Backend `5xx` | Reports the HTTP status as an API failure |
| Invalid JSON or response fields | Invalid weather data; no fabricated result |

In MCP, a tool-level problem is returned as an error result that the host can
show to the model or user. A failure is not a successful weather object with
made-up defaults.

## 12. Testing commands and evidence

From the activated `.venv-mcp`, run:

```powershell
python -m py_compile mcp_server.py tests/test_mcp_server.py
python -m unittest discover -s tests -p "test_mcp_server.py" -v
python -m pip check
```

Expected checks:

- Python compilation completes without output.
- The automated test summary ends with `Ran 13 tests` and `OK`.
- `pip check` prints `No broken requirements found`.

The tests cover initialization, the server identity, exactly one tool, the
required string input schema, structured tool calls, time preservation,
invalid input, `404`, ambiguous `409`, `422`, timeout, unavailable backend,
backend `5xx`, invalid JSON fields and the health endpoint.

The Streamable HTTP test starts a temporary server bound to the local
loopback interface and uses a mocked HTTP response for the weather API. This
proves the local MCP protocol exchange and endpoint handling, not the Docker
network or deployed `weather-api` connectivity.

Docker Compose syntax can be checked without building or starting containers
when Docker Compose is installed:

```powershell
docker compose config --quiet
```

Run this in the project directory. It validates Compose configuration and
does not build images or start services. If Docker Compose is unavailable,
record that check as **not run**; parsing YAML alone is not equivalent to
Compose validation.

## 13. Troubleshooting

| Symptom | Likely reason | Safe next check |
|---|---|---|
| `No module named fastmcp` | Wrong Python environment is active | Activate `.venv-mcp` and check `python -m pip show fastmcp`. |
| `ImportError` under `mcp.server...` | MCP SDK version differs from the tested line | Reinstall the exact `requirements-mcp.txt`; do not mix SDK majors. |
| `WEATHER_API_URL must be an HTTP or HTTPS service URL` | The environment value is missing or malformed | In a local shell, set it to `http://weather-api:9001` only when that host is reachable. |
| `Weather API is unavailable` locally | `weather-api` is a Compose DNS name and the local host is outside that network | Do not publish port 9001; run through the approved Docker network after deployment. |
| `Location is ambiguous` | Several places share the city name | Ask for a country or region, such as `Athens, Greece`. |
| HTTP `404` from the backend | No location matched | Check spelling and add a country. |
| HTTP `422` from the backend | Blank or malformed city qualifiers | Use a city and optional non-empty region/country parts. |
| Invalid weather data | Backend response fields or types changed | Compare the response schema with `WeatherResult`; never invent missing fields. |
| MCP server rejects Host header | Host is not in the strict allow-list | Confirm the caller uses the Compose service name `mcp-server:8001` or the local health-check address. |
| Container health check fails | Server is not ready or `/health` is unavailable | Check the service logs and request `http://127.0.0.1:8001/health` inside the container after an approved deployment. |

## 14. Security and privacy

- The MCP tool only calls the configured FastAPI base URL and appends the
  fixed `/weather` route.
- User input is sent as an HTTP query parameter; HTTPX encodes it.
- Timeouts bound the wait for the backend.
- The returned data is schema-validated before it becomes structured MCP
  content.
- FastMCP Host/Origin checks are enabled and limited to internal service and
  health-check hostnames.
- Compose uses `expose`, not `ports`; the MCP port is not published to the
  Windows host, local network or internet.
- The Docker image runs as a non-root user and has no privileged mode or
  Docker socket mount.
- Do not publish actual `.env` files, local paths, IP addresses, hostnames,
  usernames, hardware inventories, secrets, SSH keys, personal account data
  or private logs.

## 15. Student exercises

1. Write, in your own words, what a protocol does and why a model cannot
   directly call a Python function inside another container.
2. Draw the four roles—Host, Client, Server and tool—and label the message
   used for discovery and the message used for execution.
3. Change the mocked success test fixture's wind speed. Which structured MCP
   field changes? Does this alter the production service?
4. Add a focused test showing that a location longer than 100 characters is
   rejected before HTTPX is called.
5. Explain why `expose: 8001` does not publish port 8001 to the host.
6. Inspect the error tests. Explain why a mocked `503` is useful, and why it
   is not evidence that the deployed weather service is unavailable.
7. After a separate deployment approval, test the internal health route and
   MCP discovery without changing Open WebUI or publishing port 8001.

## 16. Knowledge assessment

1. What does `tools/list` return?
2. Which program is the MCP Host in this project?
3. Which component calls Open-Meteo directly?
4. Why is `weather-api:9001` used instead of `localhost:9001` inside the MCP
   container?
5. What does an MCP tool call return when the city is ambiguous?
6. Does the health route count as a second MCP tool?
7. Did the 13 automated tests query live weather?
8. Does `EXPOSE 8001` or Compose `expose` publish port 8001 on the host?
9. Which component is responsible for preserving the weather timestamp and
   units?
10. Is Open WebUI already connected to the MCP server?

**Answer key for self-check:** (1) The available tools and their schemas.
(2) Open WebUI. (3) FastAPI. (4) `localhost` means the current container;
Compose service DNS reaches the other container. (5) A clear error with
choices where available, not guessed weather. (6) No. (7) No, the tests use
mocked backend responses. (8) No. (9) The FastAPI response contract and the
MCP `WeatherResult` schema preserve them. (10) No.

## 17. Beginner glossary

| Term | Plain-language meaning |
|---|---|
| AI | Computer software that performs tasks often associated with human reasoning or perception |
| API | A documented way for programs to request information or actions |
| Client | The program that sends protocol requests |
| Container | An isolated process packaged with its application and dependencies |
| Docker Compose | A tool that describes and runs multiple connected containers |
| FastAPI | A Python framework for HTTP APIs |
| FastMCP | A Python framework for implementing MCP servers and clients |
| Geocoding | Converting a place name into geographic coordinates |
| Host | The AI application that manages the model, client connections and user interaction |
| HTTP | The request-and-response protocol used by web services |
| JSON | A text format for structured data |
| JSON-RPC | A JSON message format for named remote operations |
| LLM | Large Language Model: software trained to generate and interpret language |
| MCP | Model Context Protocol: shared rules for AI applications and tool servers |
| MCP Server | A program that advertises and performs MCP capabilities |
| Pydantic | A Python library that checks and describes data structures |
| REST | A common style for designing HTTP APIs around resources and methods |
| Schema | A formal description of the fields and types in data |
| Streamable HTTP | MCP transport that exchanges protocol messages using HTTP |
| Tool | A named operation an AI host may let a model request |
| Uvicorn | A server that receives HTTP requests for Python web applications |

## 18. PASS/FAIL checkpoint

Mark **PASS** only when all statements are true:

- [ ] `requirements-mcp.txt` contains the approved exact direct dependency
      pins.
- [ ] `mcp_server.py` registers exactly one tool named `get_weather`.
- [ ] `tools/list` shows one required string argument named `location`.
- [ ] `tools/call` returns validated structured data on success.
- [ ] Errors are clear for invalid, missing, ambiguous, timed-out, unavailable
      and malformed backend responses.
- [ ] The actual implementation uses Streamable HTTP at `/mcp` on internal
      port 8001 and includes a separate health route.
- [ ] The Compose service has no host port mapping and runs as non-root.
- [ ] Local tests pass and mocked results are not described as live weather.
- [ ] No Docker build, container startup, Open WebUI MCP configuration or
      agent creation was performed during this chapter.

**Current checkpoint:** Local dependency installation and the 13 automated
MCP tests passed. Compose validation, image build, container deployment,
Open WebUI configuration and live MCP-to-FastAPI calls remain pending. The
project is therefore **PASS for local MCP implementation tests; NOT YET PASS
for deployment or end-to-end agent integration**.
