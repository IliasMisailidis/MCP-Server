# 06 — FastAPI Weather REST Service

## Learning goals

By the end of this chapter, a beginner should be able to:

1. Explain how a browser or application request becomes an HTTP response.
2. Explain what a REST API, JSON, FastAPI, Uvicorn, Pydantic and HTTPX do.
3. Explain geocoding and current-weather coordinates.
4. Create the Python source file, dependency list, Dockerfile and Compose service.
5. Run isolated unit tests and live Open-Meteo tests.
6. Protect an API that is not published to the Windows host or internet.
7. Troubleshoot syntax, dependency, location, network and container errors.

This chapter does not install FastMCP or connect the AI Agent. It ends when
the Weather REST API is implemented and checked.

## 1. What you are building

The completed component is a FastAPI application named `weather-api`. It
accepts a city name and:

1. sends the name to the Open-Meteo Geocoding API;
2. receives geographic coordinates;
3. sends those coordinates to the Open-Meteo Forecast API;
4. receives current observations;
5. validates the observations;
6. returns structured JSON to the caller.

The service runs in Docker on internal container port `9001`. “Internal”
means other containers on the same Docker Compose network may connect to it.
It is not published to Windows, the local network or the internet.

The implementation status is:

| Component | Status in this repository |
|---|---|
| Python source and unit tests | Implemented and verified |
| Athens and London live Open-Meteo tests | Verified locally |
| Docker image and container deployment | Deployed and verified by the project owner |
| Internal-only port, non-root execution, and API error handling | Verified by the project owner |
| FastMCP and AI Agent | FastMCP is implemented and locally tested; deployment and agent connection pending |

## 2. Technology from first principles

### API

An Application Programming Interface (API) is a documented way for software
to request or exchange information. Here, one program sends an HTTP request
and another returns an HTTP response.

### REST

Representational State Transfer (REST) is an architectural style commonly
used with HTTP. This chapter uses:

- `GET /health` to ask whether the application is responding;
- `GET /weather?location=Athens%2C%20Greece` to ask for weather.

`GET` means “read a resource.” It does not create or change a weather value.

### HTTP

Hypertext Transfer Protocol (HTTP) carries requests and responses. Important
parts are:

- a method, for example `GET`;
- a path, for example `/weather`;
- a query parameter, for example `location=Athens`;
- a status code, for example `200`, `404`, `409`, `502` or `504`;
- a response body, commonly JSON.

| Status code | Meaning |
|---:|---|
| `200 OK` | The request succeeded |
| `404 Not Found` | No matching location was found |
| `409 Conflict` | The location is ambiguous |
| `422 Unprocessable Content` | The input was blank or malformed |
| `502 Bad Gateway` | A provider or upstream response is invalid |
| `504 Gateway Timeout` | The upstream provider did not respond in time |

### JSON

JavaScript Object Notation (JSON) is a text format for structured data.
JSON objects use `"name": "value"` pairs. Lists use square brackets.

Example:

```json
{
  "location": "Athens",
  "country": "Greece",
  "temperature_c": 18.2
}
```

Numbers do not use quotation marks. Strings do use quotation marks.

### FastAPI

FastAPI is a Python framework for building APIs. It handles routing, HTTP
status codes, validation and interactive API documentation. It does not create
the weather data itself. Open-Meteo provides the real weather data.

### Uvicorn

Uvicorn is an ASGI server. ASGI is the Asynchronous Server Gateway Interface,
a Python standard that allows an asynchronous web application to communicate
with HTTP. Uvicorn receives network connections and calls FastAPI.

### Pydantic

Pydantic validates Python data structures. This project uses it for:

- Open-Meteo geocoding responses;
- Open-Meteo forecast responses;
- the public API health response;
- the public weather response.

Validation prevents missing or incorrectly typed upstream values from being
silently returned.

### HTTPX

HTTPX is an HTTP client library. It sends FastAPI's outbound HTTPS requests
to Open-Meteo. The service sets an explicit 10-second timeout.

### Docker

Docker packages an application and its dependencies into an image. A container
is a running instance of an image.

The Dockerfile:

- starts with Python;
- installs pinned dependencies;
- copies the application;
- creates a non-root operating-system user;
- starts Uvicorn.

### Docker Compose

Docker Compose reads `compose.yaml` and manages one or more related containers.
Containers in a Compose project can normally use the Compose service name as a
host name. In this project, the future MCP service can use
`http://weather-api:9001`.

### Geocoding

Geocoding converts a place name to latitude and longitude. A name alone may
not identify one place. For example, several cities are named Athens.
The API therefore:

- searches with the full qualifier;
- may return several results;
- returns 409 instead of silently choosing a city;
- uses a fully resolved coordinate pair for the weather request.

## 3. Architecture

```mermaid
flowchart LR
    C["Future FastMCP or test client"] -->|"HTTP GET /weather"| F["FastAPI weather-api<br/>Internal port 9001"]
    F -->|"HTTPS GET /v1/search"| G["Open-Meteo<br/>Geocoding API"]
    G -->|"Candidate location and coordinates"| F
    F -->|"HTTPS GET /v1/forecast"| O["Open-Meteo<br/>Forecast API"]
    O -->|"Current weather JSON"| F
    F -->|"Validated JSON or error"| C
```

The request flow for a qualified city is:

```mermaid
sequenceDiagram
    participant Caller
    participant FastAPI
    participant Geocoding
    participant Forecast

    Caller->>FastAPI: GET /weather?location=Athens,Greece
    FastAPI->>Geocoding: Search location name
    Geocoding-->>FastAPI: Athens coordinates
    FastAPI->>Forecast: Request current weather for coordinates
    Forecast-->>FastAPI: Temperature, humidity, wind and code
    FastAPI-->>Caller: 200 with structured JSON
```

In Docker, a browser or Windows process does **not** connect directly to port
9001. A container on the Compose network is the intended internal caller.

## 4. Prerequisites

### Tools required on Ubuntu

The following must be available on the Ubuntu server:

- Python 3;
- Docker Engine;
- Docker Compose;
- network access to HTTPS endpoints.

This chapter assumes the Docker setup from Chapter 02.

### Windows host prerequisite

Use Windows PowerShell to copy files to or connect to the Ubuntu VM. Do not
use PowerShell to run Linux Python commands.

### Placeholder convention

Replace:

- `PROJECT_PATH` with the actual local project directory you use;
- `USERNAME` with your Linux login name;
- `HOSTNAME` with a local VM name;
- `xxx.xxx.xxx.xxx` with a placeholder or local address only in private notes,
  never in public repository documentation.

Never publish private SSH keys, real IP addresses or credentials.

## 5. Create the project files

All project files belong in the existing Project 001 directory:

```text
project-001-weather-agent/
├── compose.yaml
├── Dockerfile.weather-api
├── .dockerignore
├── requirements.txt
├── weather_api.py
└── tests/
    └── test_weather_api.py
```

### Step 1 — open a terminal

Where: **Ubuntu Terminal**.

Change to the project directory:

```bash
cd "PROJECT_PATH"
```

`cd` means “change directory.” The quoted path may contain spaces.
`PROJECT_PATH` is only a placeholder.

### Step 2 — create a Python virtual environment

Where: **Ubuntu Terminal**.

```bash
python3 -m venv .venv
```

Explanation:

- `python3` starts the Python interpreter.
- `-m venv` runs Python's built-in virtual environment module.
- `.venv` is the directory containing an isolated Python installation.

Activate it:

```bash
source .venv/bin/activate
```

`source` reads a shell script into the current terminal. When activated,
commands should show `(.venv)` in the prompt.

Expected result:

```text
(.venv) USERNAME@HOSTNAME:PROJECT_PATH$
```

This is a prompt example only. Do not publish real names or paths.

Deactivate later with:

```bash
deactivate
```

### Step 3 — install pinned dependencies

Where: **Ubuntu Terminal**, after virtual environment activation.

```bash
python -m pip install -r requirements.txt
```

Explanation:

- `python -m pip` starts pip through the active Python interpreter.
- `install` installs packages.
- `-r requirements.txt` reads package names and versions from the file.

The verified direct dependency versions are:

| Package | Verified version | Purpose |
|---|---:|---|
| FastAPI | 0.168.1 | API framework |
| HTTPX | 0.29.0 | Open-Meteo HTTP client |
| Pydantic | 2.14.4 | Data validation |
| Starlette | 1.10.0 | FastAPI web foundation |
| Uvicorn | 0.57.0 | ASGI server |

Expected final output includes `Successfully installed ...` and no
`ResolutionImpossible` or version-conflict message.

Check package consistency:

```bash
python -m pip check
```

Verified output:

```text
No broken requirements found.
```

## 6. Read the Python source line by line

Open [weather_api.py](../../weather_api.py) in VS Code or use
`sed -n '1,260p' weather_api.py` from Ubuntu Terminal. That linked file is the
complete, executable implementation. The code blocks in this explanation are
selected excerpts from it; `...` marks lines omitted from an excerpt. Read the
file alongside each explanation rather than treating an excerpt as a complete
replacement for the source.

VS Code is for editing and viewing source. Terminal is for executing commands.

### Imports

```python
from __future__ import annotations

from datetime import datetime
from typing import Annotated, Any, AsyncIterator, Literal

import httpx
from fastapi import Depends, FastAPI, HTTPException, Query
from pydantic import BaseModel, ValidationError
```

- `__future__.annotations` makes return and parameter annotations forward
  compatible.
- `datetime` represents the Open-Meteo observation timestamp.
- `Annotated` adds validation metadata to a parameter.
- `Any` means “a value whose exact type is not restricted.”
- `AsyncIterator` describes an asynchronous resource generator.
- `Literal["ok"]` means a value may only be `"ok"`.
- `httpx` sends outbound HTTPS requests.
- `FastAPI` creates the application.
- `Depends` inserts shared dependencies such as an HTTP client.
- `HTTPException` creates a FastAPI HTTP error response.
- `Query` describes the query parameter rules.
- `BaseModel` creates validated data models.
- `ValidationError` identifies Pydantic validation failure.

### Fixed provider endpoints

```python
GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
UPSTREAM_TIMEOUT_SECONDS = 10.0
```

Fixed official HTTPS endpoints prevent callers from redirecting requests to
another server. The timeout stops a slow provider from waiting forever.

### Weather-code descriptions

The `WEATHER_DESCRIPTIONS` dictionary maps World Meteorological Organization
(WMO) weather codes to text. For example:

- `0` means clear sky;
- `2` means partly cloudy;
- `95` means thunderstorm.

Unknown codes receive `Unknown weather conditions`. The code does not invent
weather values.

### Response models

```python
class HealthResponse(BaseModel):
    status: Literal["ok"] = "ok"
```

This means `/health` can only return the literal status `"ok"`.

```python
class WeatherResponse(BaseModel):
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
    data_source: Literal["Open-Meteo"] = "Open-Meteo"
```

Every line declares a JSON field and its expected Python type:

- `str` is text;
- `float` is a decimal number;
- `int` is a whole number;
- `datetime` is an ISO timestamp.

The public response also includes WMO weather code and description.

### Upstream models

```python
class GeocodingResult(BaseModel):
    name: str
    country: str
    latitude: float
    longitude: float
    admin1: str | None = None
```

`str | None` means the value is text or absent. `admin1` is a region or
first-level administrative area, for example a state or province.

`GeocodingResponse`, `CurrentConditions` and `ForecastResponse` validate only
the upstream fields that this application uses.

### HTTP client resource

```python
async def get_http_client() -> AsyncIterator[httpx.AsyncClient]:
    async with httpx.AsyncClient(timeout=UPSTREAM_TIMEOUT_SECONDS) as client:
        yield client
```

This is a FastAPI dependency:

1. FastAPI calls the function.
2. The function creates one HTTPX client.
3. The route uses the client.
4. After the route finishes, the context closes the client.

### Upstream request function

```python
async def request_json(client, url, params):
    try:
        response = await client.get(url, params=params)
        response.raise_for_status()
        return response.json()
    except httpx.TimeoutException:
        ...
```

Line by line:

- `await` pauses this operation without blocking every other application task.
- `client.get` sends the HTTP request.
- `params` URL-encodes query values safely.
- `raise_for_status` converts HTTP error statuses into HTTP status exceptions.
- `response.json` parses JSON.

Exceptions return:

- `504` for timeout;
- `502` for connection failure or provider status failure;
- `502` for invalid JSON.

### Geocoding parsing

`parse_geocoding_response` verifies that the payload is an object. Open-Meteo
normally omits `results` when a valid search has no matches. That shape is
converted to an empty list and later becomes `404`.

An unexpected object shape becomes `502`. It is not treated as a successful
no-match result.

### Location ambiguity

`select_location`:

1. returns `404` for an empty result list;
2. compares the city name before commas with exact Geocoding result names;
3. uses exact matches when available;
4. returns `409` when several plausible matches remain;
5. returns a single candidate only when it is unique.

For `Athens, Greece`, the first comma-separated name is used for exact
matching. The full qualifier is still sent to Open-Meteo. This design avoids
silently selecting Athens in another country.

The `409` response contains human-readable choices such as country and region.

### Route registration

```python
app = FastAPI(
    title="Project 001 Weather API",
    description="Current weather from the Open-Meteo Geocoding and Forecast APIs.",
    version="1.0.0",
)
```

This creates the application object. Uvicorn receives this object in
`weather_api:app`.

### Health route

```python
@app.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    return HealthResponse()
```

- `@app.get` registers an HTTP GET route.
- `/health` is the path.
- `response_model` validates and filters the response.
- `/health` does not call Open-Meteo.

### Weather route

```python
@app.get("/weather", response_model=WeatherResponse)
async def weather(location: ..., client: ...):
```

The route:

1. validates 1–100 characters;
2. rejects control characters;
3. rejects empty comma-separated values;
4. normalizes spaces and commas;
5. requests geocoding;
6. resolves ambiguity;
7. requests current weather for latitude and longitude;
8. validates forecast data;
9. converts a WMO code to text;
10. returns `WeatherResponse`.

The location is passed through HTTPX's `params` dictionary, not inserted into
the URL by string concatenation. HTTPX safely URL-encodes spaces and symbols.

## 7. Docker configuration line by line

### `Dockerfile.weather-api`

```dockerfile
FROM python:3.13.14-slim
```

Starts from an official Python image.

```dockerfile
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1
```

- `PYTHONDONTWRITEBYTECODE` avoids `.pyc` cache files.
- `PYTHONUNBUFFERED` makes logs appear immediately.

```dockerfile
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir --disable-pip-version-check -r requirements.txt
```

- `WORKDIR` sets `/app` as the working directory.
- `COPY` adds the dependency list.
- `pip install` installs dependencies during image build.
- `--no-cache-dir` avoids retaining package downloads in the image.

```dockerfile
RUN addgroup --system app && adduser --system --ingroup app app
```

Creates a small system account named `app`. The Docker container should not run
as operating-system root.

```dockerfile
COPY weather_api.py .
USER app
EXPOSE 9001
CMD ["uvicorn", "weather_api:app", "--host", "0.0.0.0", "--port", "9001"]
```

- `COPY` adds source code.
- `USER` changes process identity.
- `EXPOSE` documents container port 9001.
- `CMD` starts Uvicorn and directs it to `weather_api.app`.

`EXPOSE` does not publish port 9001 to a host interface.

### `.dockerignore`

The file ignores everything except source and dependencies:

```text
*
!weather_api.py
!requirements.txt
```

This excludes local virtual environments, cache files, secrets and tests from
the Docker build context. Tests remain in the repository for local execution.

### Compose service

The `weather-api` service is added after `open-webui`:

```yaml
  weather-api:
    build:
      context: .
      dockerfile: Dockerfile.weather-api
    container_name: project-001-weather-api
    restart: unless-stopped
    expose:
      - "9001"
```

Line-by-line:

- `build.context` means build relative to the current Compose file.
- `dockerfile` selects the weather API Dockerfile.
- `container_name` gives the container a predictable local name.
- `restart: unless-stopped` restarts it after an error or Docker daemon restart.
- `expose` documents internal container port 9001.

There is intentionally no `ports:` key. This means no Windows host, LAN or
internet port is published.

The health check calls `/health` with a 3-second timeout:

```yaml
    healthcheck:
      test:
        - CMD
        - python
        - -c
        - "import urllib.request; urllib.request.urlopen('http://127.0.0.1:9001/health', timeout=3)"
```

The health check uses loopback address `127.0.0.1`, meaning the container
itself. Docker checks every 30 seconds and retries failed checks.

## 8. Unit test the implementation

Where: **Ubuntu Terminal** or **VS Code integrated terminal**.

Activate the virtual environment, then run:

```bash
python -m compileall -q weather_api.py tests
```

- `compileall` compiles Python files.
- `-q` suppresses normal success output.
- `weather_api.py tests` means compile both the source and test directory.

Run tests:

```bash
python -m unittest discover -s tests -v
```

Explanation:

- `discover` searches for test files.
- `-s tests` starts searching in `tests`.
- `-v` prints one test result per test.

Verified final result: 11 tests passed. No Docker container is required for
these tests.

The tests use `httpx.MockTransport`. This isolated mock replaces upstream
network responses. It is only for tests; deployed code calls real Open-Meteo.

Mocked tests cover:

- `/health`;
- successful weather response schema;
- blank location;
- empty qualifier;
- location not found;
- ambiguous location;
- upstream timeout;
- upstream non-2xx status;
- invalid geocoding JSON shape;
- invalid forecast fields;
- invalid forecast timestamp.

## 9. Run locally for a development check

Where: **Ubuntu Terminal**.

Activate the virtual environment and run:

```bash
python -m uvicorn weather_api:app --host 127.0.0.1 --port 9001
```

Explanation:

- `python -m uvicorn` executes Uvicorn as a Python module.
- `weather_api:app` means file `weather_api.py`, object `app`.
- `--host 127.0.0.1` listens on loopback only.
- `--port 9001` listens on port 9001.

Leave this terminal running. Open a second Ubuntu Terminal for requests.

### Health request

```bash
curl --fail --silent --show-error http://127.0.0.1:9001/health
```

- `curl` sends an HTTP request.
- `--fail` makes HTTP errors return failure.
- `--silent` suppresses progress text.
- `--show-error` still prints actual errors.

Verified response:

```json
{"status":"ok"}
```

### Qualified Athens live request

```bash
curl --fail --silent --show-error \
  "http://127.0.0.1:9001/weather?location=Athens%2C%20Greece"
```

The backslash continues the command on the next line. `%2C` is an encoded
comma and `%20` is an encoded space.

Verified behavior: live Open-Meteo returned HTTP 200 and a schema containing
the temperature, humidity, wind, weather code and timezone.

The exact temperature and observation time vary. Do not copy a prior value
and call it “verified live data.”

### Qualified London live request

```bash
curl --fail --silent --show-error \
  "http://127.0.0.1:9001/weather?location=London%2C%20United%20Kingdom"
```

Verified behavior: live Open-Meteo returned HTTP 200.

### Ambiguous location

```bash
curl --silent --show-error \
  "http://127.0.0.1:9001/weather?location=Athens"
```

Verified behavior: HTTP 409 and a list of choices. The API must not choose a
country automatically.

### Invalid location

```bash
curl --silent --show-error \
  "http://127.0.0.1:9001/weather?location=NoSuchWeatherTownxyz"
```

Verified behavior: HTTP 404.

Stop the server with `Ctrl+C`.

## 10. Validate Docker Compose without starting services

Where: **Ubuntu Terminal**.

```bash
sudo docker compose config --quiet
```

- `sudo` may be required for Docker access.
- `docker compose` invokes the Compose plugin.
- `config` validates and renders Compose configuration.
- `--quiet` prints little or no output on success.

This command does not build or start containers. Verified behavior:
configuration validation passed.

Before a deployment, inspect VM memory and disk:

```bash
free -h
df -h
docker stats --no-stream
```

Do not continue if resources are unexpectedly low.

## 11. Prepare deployment without executing it

Where: **Ubuntu Terminal**.

Only execute these after the instructor or project owner approves deployment:

```bash
sudo docker compose build weather-api
sudo docker compose up -d --no-deps weather-api
sudo docker compose ps weather-api
sudo docker compose logs --tail=50 weather-api
```

Parameters:

- `build weather-api` builds only the weather API image.
- `up -d` starts in detached mode.
- `--no-deps` prevents automatic recreation or startup of dependencies.
- `ps weather-api` lists the target container.
- `logs --tail=50` prints the latest 50 log lines.

`--no-deps` is important because it limits this phase to `weather-api` and
does not recreate or restart Open WebUI.

Do not run deployment if the environment has not approved port or resource
changes.

## 12. Test the deployed container

After approved deployment, where: **Ubuntu Terminal**.

```bash
sudo docker compose ps weather-api
```

Expected: one container named `project-001-weather-api`, status `Up`, and
healthy only after Docker completes the health check.

Test health from another container on the same Compose network:

```bash
sudo docker compose exec -T open-webui python3 -c \
  "import urllib.request; print(urllib.request.urlopen('http://weather-api:9001/health', timeout=5).read().decode())"
```

- `exec -T` runs a command in a container.
- `open-webui` identifies the existing container.
- `python3 -c` executes a short Python program.
- `urllib.request.urlopen` sends an HTTP request.
- `weather-api` is the internal Docker DNS service name.

Expected JSON:

```json
{"status":"ok"}
```

To test live weather from an internal container, use a container that has
Python and HTTP client support, or add an approved temporary student test
container. Do not publish port 9001 for this purpose.

## 13. Verified output versus illustrative output

### Verified locally

- Dependency installation produced all pinned packages.
- `pip check` returned `No broken requirements found`.
- 11 isolated unit tests passed.
- Qualified Athens and London live calls returned HTTP 200.
- Unqualified ambiguous Athens returned HTTP 409.
- An invented location returned HTTP 404.
- Compose configuration validation passed.

### Verified deployment milestone

The project owner reports that the FastAPI image was deployed and that the
container was healthy. The deployment checks covered live Athens and London
weather, `404`, `409`, and `422` responses, non-root execution, and the lack
of a published port 9001. Open WebUI remained unchanged and no new post-
remediation out-of-memory events were detected. These deployment checks were
not repeated from this Windows development environment.

### Illustrative

Temperature values, observation timestamps and weather descriptions shown in
documentation can change. They demonstrate the response shape. Do not use
them as evidence that a service is live.

Never reproduce a real `.env`, private address, MAC address, private log,
SSH key or personal account output in a public chapter.

## 14. Common errors and troubleshooting

| Symptom | Likely cause | Beginner procedure |
|---|---|---|
| `python3: command not found` | Python not installed or PATH problem | Verify package installation in Ubuntu and reopen the terminal |
| `No module named fastapi` | Virtual environment is missing or inactive | Run `source .venv/bin/activate` and install requirements |
| `ResolutionImpossible` | Package version constraints conflict | Use the exact `requirements.txt`; do not mix unplanned upgrades |
| `422` | Blank or malformed location | Send a city name and use commas only between qualifiers |
| `404` | Unknown location | Check spelling or use a more recognized name |
| `409` | Multiple cities | Add country or region, for example `Athens, Greece` |
| `502` | Open-Meteo outage, invalid upstream or network/DNS failure | Check DNS/HTTPS reachability; do not add sample weather |
| `504` | Provider exceeded 10-second timeout | Retry and inspect outbound network connectivity |
| `docker compose config` permission error | Docker access requires elevation | Use manual `sudo docker compose ...`; do not enable passwordless sudo |
| Container is unhealthy | `/health` failed or process did not start | Inspect `sudo docker compose logs weather-api` and resource availability |
| `weather-api` cannot be resolved | Wrong Compose project/network or service name misspelled | Confirm service name and network; do not replace with a real host IP |
| Host cannot reach port 9001 | The port is intentionally not published | Test from a container on the Compose network |

When debugging, use the smallest test that separates the problem:

1. Test Python syntax.
2. Test unit tests.
3. Test `/health`.
4. Test geocoding by location.
5. Test forecast after coordinates are known.
6. Test the Docker health check.

Never expose port 9001 publicly merely to simplify troubleshooting.

## 15. Student exercises

### Exercise 1 — health check

Start Uvicorn locally and run `/health`.

Write:

1. the command;
2. the result;
3. why `/health` can pass without contacting Open-Meteo.

### Exercise 2 — ambiguous location

Request `Athens` and qualified `Athens, Greece`.

Explain why the first request returns choices and the second does not.

### Exercise 3 — JSON fields

Print a live response and identify:

- location;
- country;
- latitude;
- longitude;
- temperature;
- apparent temperature;
- humidity;
- wind speed;
- weather code;
- description;
- timestamp;
- timezone;
- source.

Do not reuse observed values as expected hardcoded data.

### Exercise 4 — error handling

Trigger or test each of these cases:

1. blank location;
2. unknown location;
3. ambiguous location;
4. malformed upstream forecast;
5. upstream timeout.

Document only the status code and sanitized symptom.

### Exercise 5 — Compose security

Review `compose.yaml` and answer:

1. Why is there no `ports:` key?
2. What does `expose` mean?
3. How can another container reach `weather-api`?
4. How does the health check reach the application?

## 16. Knowledge assessment

Answer the questions without looking at the source:

1. What is the difference between an API and a REST API?
2. What is the purpose of geocoding?
3. Why should a client send an HTTP timeout?
4. Why does Pydantic validation matter?
5. What does `GET` communicate?
6. Why does this API return 409 for ambiguous locations?
7. Why does a Dockerfile use `USER app`?
8. What is the difference between `EXPOSE` and Compose `ports`?
9. Why must live weather values not be hardcoded?
10. Why are unit-test mocks not used by the deployed service?
11. Which two official Open-Meteo endpoints are used?
12. Why does `--no-deps` matter during deployment?

## 17. PASS/FAIL validation checkpoint

| Check | Required evidence | Result |
|---|---|---|
| Python 3 virtual environment | `.venv` activates and dependencies install | PASS |
| Dependency consistency | `pip check` returns no broken requirements | PASS |
| Python syntax | `compileall` completes | PASS |
| Unit tests | 11 tests pass | PASS |
| Live Athens qualified lookup | HTTP 200 and valid JSON schema | PASS |
| Live London qualified lookup | HTTP 200 and valid JSON schema | PASS |
| Ambiguous Athens | HTTP 409 with choices | PASS |
| Unknown location | HTTP 404 | PASS |
| Compose syntax | `docker compose config --quiet` passes | PASS |
| Docker image build | Build completed | Pending |
| Container health | Container running and health check passing | Pending |
| Internal container connectivity | Another container reaches `/health` | Pending |
| FastMCP integration | Future MCP tool calls `/weather` | Pending |

Overall Chapter 06 status: **PASS for implementation and local validation;
FAIL or Pending for deployment and MCP integration until separately executed**

Do not mark Docker, container or end-to-end MCP checks passed without actual
command output.

## 18. Technical glossary

| Abbreviation or term | Full meaning and beginner explanation |
|---|---|
| API | Application Programming Interface; a formal way for software to communicate |
| ASGI | Asynchronous Server Gateway Interface; Python interface for asynchronous web servers |
| Container | A running packaged application environment |
| Compose | Docker Compose; tool for managing connected containers from one YAML file |
| curl | Command-line HTTP client |
| DNS | Domain Name System; translates names to network addresses |
| Dockerfile | Text instructions for building a Docker image |
| FastAPI | Python web framework for HTTP APIs |
| GET | HTTP method for reading data |
| HTTP | Hypertext Transfer Protocol; transport protocol for web requests |
| HTTPX | Python HTTP client used to call upstream services |
| HTTPS | HTTP protected by Transport Layer Security |
| ISO | International Organization for Standardization; here it describes timestamp/text standards |
| JSON | JavaScript Object Notation; structured text for data exchange |
| Pydantic | Python library for validating and type-checking data |
| REST | Representational State Transfer; a resource-oriented HTTP architecture style |
| SSL/TLS | Security protocols that encrypt HTTPS traffic |
| Uvicorn | ASGI web server that executes FastAPI |
| URL | Uniform Resource Locator; address of a resource |
| Venv | Virtual environment; isolated Python packages |
| WMO | World Meteorological Organization; source of standard weather-code values |

## 19. Official references

- [FastAPI documentation](https://fastapi.tiangolo.com/)
- [HTTPX documentation](https://www.python-httpx.org/)
- [Pydantic documentation](https://docs.pydantic.dev/)
- [Uvicorn documentation](https://www.uvicorn.org/)
- [Open-Meteo Geocoding API](https://open-meteo.com/en/docs/geocoding-api)
- [Open-Meteo Forecast API](https://open-meteo.com/en/docs)
- [Docker Compose documentation](https://docs.docker.com/compose/)
