# 05 — Troubleshooting and Validation

## Learning goals

This chapter teaches a repeatable way to locate problems without guessing,
exposing secrets or changing unrelated infrastructure. It covers the
Open WebUI/Ollama baseline and the locally validated
Application Programming Interface (API) for weather.

## 1. Troubleshooting method

When something fails:

1. Write down what you expected.
2. Record the exact command or browser action.
3. Note the sanitized error and time.
4. Test one layer at a time, starting with the smallest component.
5. Change only one approved setting at a time.
6. Repeat the same check after the change.
7. Do not claim a cause until evidence identifies it.

This avoids changing several settings and then not knowing which change
helped.

```mermaid
flowchart TD
    F["Observe one failure"] --> L["Identify where command ran"]
    L --> S["Run the smallest local check"]
    S -->|Pass| N["Check the next service boundary"]
    S -->|Fail| D["Inspect sanitized error and relevant logs"]
    D --> R["Change one approved cause"]
    R --> S
    N --> V["Repeat the original test"]
    V -->|Pass| P["Record evidence and status"]
    V -->|Fail| D
```

## 2. Know where each check runs

| Check | Run from |
|---|---|
| `Get-Command ollama` | Windows PowerShell |
| Ollama local version API | Windows PowerShell |
| `free`, `df`, `docker compose` | Ubuntu Terminal |
| Container logs and status | Ubuntu Terminal |
| Open WebUI chat | Browser |
| Python tests | Ubuntu Terminal or VS Code terminal with the correct Python environment |

The host, **Virtual Machine (VM)** and container are separate environments.
The **Domain Name System (DNS)** resolves a service name into a network
address. `localhost` inside a container means that container; `localhost` on
Windows means Windows itself.
The **Hypertext Transfer Protocol (HTTP)** status is a numeric summary of an
API request's result.

## 3. Basic service and resource checks (Ubuntu Terminal)

From `PROJECT_PATH`:

```bash
docker compose ps
docker compose logs --tail=50 open-webui
docker volume inspect project-001-open-webui-data
free -h
df -h
```

- `ps` lists service containers.
- `logs` displays application output.
- `--tail=50` limits log volume.
- `volume inspect` checks the named data volume.
- `free -h` summarizes memory and swap in human-readable units.
- `df -h` summarizes disk use in human-readable units.

If Docker access is denied, ask an authorized administrator to run the
specific check with `sudo`. Do not enable passwordless `sudo` or copy output
containing private values into public documentation.

## 4. Ollama command not found (Windows PowerShell)

Run:

```powershell
Get-Command ollama -ErrorAction SilentlyContinue
```

If nothing is returned, check the per-user location shown in Chapter 03.
Open a new PowerShell window after changing the Windows **PATH** environment
variable, which lists folders searched for programs. Do not replace the whole
`PATH` variable with a guessed value.

## 5. Open WebUI cannot reach Ollama

First, from **Ubuntu Terminal**, test the approved endpoint stored in the
private `.env`:

```bash
cd "$PROJECT_PATH"
set -a
. ./.env
set +a
curl --fail --silent --show-error "$OLLAMA_BASE_URL/api/version"
```

Then test from **inside the Open WebUI container**, if Docker permissions are
available:

```bash
sudo docker compose exec open-webui python3 -c \
  "import os, urllib.request; print(urllib.request.urlopen(os.environ['OLLAMA_BASE_URL'] + '/api/version', timeout=5).read().decode())"
```

Interpret results:

- If the Ubuntu request fails, investigate the approved endpoint and network
  path.
- If Ubuntu succeeds but the container fails, verify the Compose environment
  and container DNS/routing.
- If both requests succeed but chat fails, inspect the application logs
  privately and check the selected model.

Do not expose Ollama to all network interfaces to fix a connectivity problem.

## 6. General Linux memory-pressure investigation

Out Of Memory (OOM) means the Linux kernel or a container limit terminated a
process under memory pressure. Check evidence before changing resources.

Where: **Ubuntu Terminal**.

```bash
free -h
vmstat 1 5
docker stats --no-stream
sudo docker inspect --format '{{.State.OOMKilled}} {{.State.ExitCode}}' project-001-open-webui
sudo journalctl -k --since "1 hour ago" | grep -Ei 'out of memory|oom|killed process'
```

- `vmstat 1 5` samples system memory and process activity once per second,
  five times.
- `docker stats --no-stream` prints a one-time container resource snapshot.
- `inspect --format` selects only the OOM state and exit code.
- `journalctl -k` reads kernel messages.
- `--since` limits the time window.
- `grep -Ei` searches without case sensitivity for common OOM wording.

Kernel logs and process details can be private. Do not publish raw diagnostic
logs.

### Safe remediation method

1. Confirm the event and time from kernel/container evidence.
2. Correlate with memory use and active model workloads.
3. Reduce concurrent work or request context only if evidence supports it.
4. Re-run the same measurements.
5. Observe the system after the change.
6. Record whether new events occurred during the observation window.

Do not disable the OOM killer or increase memory blindly. Do not attribute
the project's initial incorrect model response to OOM; its cause was not
established.

## 7. Weather API diagnostics

The Weather API code and unit tests passed locally. The container has not
been built or deployed in the recorded baseline. Therefore, container
commands below are instructions for a later approved deployment—not evidence
of current container health.

After deployment, from **Ubuntu Terminal**:

```bash
sudo docker compose ps weather-api
sudo docker compose logs --tail=50 weather-api
sudo docker stats --no-stream project-001-weather-api
```

From another container on the same Compose network, call:

```bash
sudo docker compose exec -T open-webui python3 -c \
  "import urllib.request; print(urllib.request.urlopen('http://weather-api:9001/health', timeout=5).read().decode())"
```

Do not publish port 9001 to Windows or the internet as a workaround. For live
weather checks, use an approved internal caller and the locations described in
Chapter 06.

## 8. Interpret Weather API errors

| HTTP status | Meaning | Student action |
|---:|---|---|
| 200 | Health or current weather returned | Check response fields and observation time |
| 404 | No location found | Correct spelling or search terms |
| 409 | Multiple plausible locations | Add region or country |
| 422 | Empty or invalid input | Supply a valid location string |
| 502 | Provider unavailable or response invalid | Check outbound HTTPS/DNS and provider status |
| 504 | Upstream timeout | Retry after checking network access |

Never substitute a made-up weather result when the provider is unavailable.

## 9. Recorded verification status

### Existing platform baseline (previously verified)

| Check | Recorded result |
|---|---|
| Ubuntu Server and Docker Engine/Compose | Operational |
| Docker `hello-world` | Passed |
| Ollama API and local `qwen3:4b` | Passed |
| English and Greek inference | Passed |
| Synthetic native tool call | Passed; not live weather |
| Open WebUI health and persistent storage | Previously reported passed |
| Open WebUI-to-Ollama inference | Previously reported passed |
| Sign-ups and user API-key creation | Disabled after initial manual account setup |
| Memory remediation | No new OOM events reported during the follow-up check |

These results came from earlier project verification. They are not freshly
retested by reading this guide.

### Weather API code (locally verified)

| Check | Recorded result |
|---|---|
| Python compilation and dependency consistency | Passed |
| Unit tests for response, input and provider errors | Passed |
| Live qualified Athens and London data | Passed |
| Ambiguous Athens and unknown location | Correctly returned 409 and 404 |
| Compose syntax validation | Passed without starting services |
| Docker image build and container deployment | Pending |
| FastMCP and complete agent workflow | Pending |

## 10. Expected output versus example output

Command output can expose paths, account names, addresses or logs. Keep raw
output on the private machine. Share only the minimum sanitized result.

Illustrative health response:

```json
{"status":"ok"}
```

This is an example of expected shape. A student's own PASS evidence must come
from an actual request to the running service.

Weather values change. Never state that an example temperature is today's
verified result.

No sanitized screenshots of private admin pages or infrastructure terminals
are supplied in this chapter.

## 11. Exercises

1. A command works on Ubuntu but fails inside a container. Explain three
   differences between those execution environments.
2. Given a 409 response, write a better location query.
3. Create a five-step diagnostic sequence for an unreachable Ollama API.
4. Describe what evidence is required before claiming that an OOM event
   occurred.
5. Identify which weather tests use mocks and which contact Open-Meteo.

## 12. Knowledge assessment

1. Expand OOM.
2. What does `docker stats --no-stream` show?
3. Why should logs be redacted?
4. What is the difference between 404 and 409 in this API?
5. Why must no result not be replaced with invented data?
6. Which recorded checks are pending even though local tests passed?
7. Why is `localhost` different between a host and a container?

## 13. PASS/FAIL checkpoint

Mark each result based on evidence, not expectation:

| Check | PASS criteria |
|---|---|
| Platform baseline | Required Docker and Ollama checks succeed |
| Open WebUI | Service, volume, authentication and Ollama path verified |
| OOM assessment | Evidence-based; no unsupported causal claim |
| Weather unit tests | All focused unit tests pass |
| Weather live checks | Qualified locations return actual provider data |
| Privacy | No raw credentials, addresses, account data or logs published |
| Deployment status | Build and deployment remain Pending until actually performed |
| MCP status | Remains Pending until implemented and tested |

Overall: **PASS** when completed checks are evidence-backed and all incomplete
deployment/MCP work remains clearly labelled Pending.

## Beginner glossary

| Term | Meaning |
|---|---|
| Container log | Text output written by a container process |
| DNS | Domain Name System; converts a service name into a network address |
| API | Application Programming Interface; software communication contract |
| HTTP status | Number describing the outcome of an HTTP request |
| Kernel | Core of an operating system that manages hardware and processes |
| OOM | Out Of Memory; a process was stopped due to memory pressure |
| `sudo` | Runs an individual command with administrator permissions |
| Timeout | Maximum time a program waits for a response |
| VM | Virtual Machine; a computer simulated by a hypervisor |
