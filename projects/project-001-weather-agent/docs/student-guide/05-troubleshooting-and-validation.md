# 05 — Troubleshooting and Validation

Use the smallest check that can confirm a failure. Keep credentials, actual
addresses, account data, and raw diagnostic output out of public issues and
repository files.

## Basic checks

From `PROJECT_PATH` on Ubuntu:

```bash
docker compose ps
docker compose logs --tail=50 open-webui
docker volume inspect project-001-open-webui-data
free -h
df -h
```

Use `sudo` before Docker commands if needed. Logs and resource output can
contain private details; inspect them locally and redact before sharing.

## Ollama is not found in PowerShell

Check `Get-Command ollama`. If it returns no command, use the per-user path
check shown in [Ollama Local LLM Setup](03-ollama-local-llm-setup.md). Open a
new terminal after changing Windows `PATH`.

## Open WebUI cannot reach Ollama

Check the endpoint from the VM:

```bash
cd "$PROJECT_PATH"
set -a
. ./.env
set +a
curl --fail --silent --show-error "$OLLAMA_BASE_URL/api/version"
```

Then check the same endpoint from the container:

```bash
docker compose exec open-webui python3 -c \
  "import os, urllib.request; print(urllib.request.urlopen(os.environ['OLLAMA_BASE_URL'] + '/api/version', timeout=5).read().decode())"
```

If the VM check fails, verify the approved Ollama bind and narrowly scoped
host firewall rule. If only the container check fails, check `.env` and
remember that `localhost` inside a container is not the Ollama host.

## General Linux OOM investigation

An out-of-memory event means the Linux kernel or a container limit terminated
a process under memory pressure. Confirm the event before changing resources:

```bash
free -h
vmstat 1 5
docker stats --no-stream
docker inspect --format '{{.State.OOMKilled}} {{.State.ExitCode}}' project-001-open-webui
sudo journalctl -k --since "1 hour ago" | grep -Ei 'out of memory|oom|killed process'
```

Use a timeframe appropriate to the incident. Correlate timestamps from kernel
messages, container state, and resource monitoring. Do not copy raw logs into
public documentation.

Remediate one cause at a time: reduce concurrent work, unload unused models,
lower model context or request concurrency, or reassess the VM's available
memory before increasing allocations. Re-run the same checks and monitor
afterward. Do not disable the OOM killer or assume a root cause without
evidence.

For this platform, memory remediation is complete and no new OOM events were
detected during post-remediation checks. The exact cause of the one initially
incorrect model response was not established; do not attribute it to an OOM
event.

## Functional tests

| Test | Expected result |
|---|---|
| Open WebUI container status | Healthy/running |
| Named volume inspection | Project 001 volume exists |
| Ollama version API from VM and container | Returns Ollama version JSON |
| English and Greek chat in Open WebUI | Both return model responses |
| Local synthetic tool-call test | Function selection/call succeeds; no live weather claim |
| Sign-up and API-key controls | Disabled after initial manual administrator creation |
| OOM check after remediation | No new event observed during the validation period |

The weather service is not implemented. Do not mark live geocoding, current
weather, ambiguous-location handling, or end-to-end weather tests as passed.

## Checkpoint

Mark **PASS** when the deployed baseline checks pass and all pending weather
tests remain clearly identified as pending. Otherwise mark **FAIL** and record
only sanitized symptoms and steps taken.

Overall: **PASS / FAIL**
