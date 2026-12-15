# 03 — Ollama and the Local LLM

## What Ollama does

Ollama runs a model and offers a local API. Open WebUI sends chat requests to
that API. In this lab, Ollama is a shared service; do not install a second
copy inside the Ubuntu VM.

The validated model is `qwen3:4b`. It passed local GPU inference, English and
Greek tests, and a native tool-call test using a synthetic function. The
synthetic function did not call a live weather service.

## Install and verify

Install Ollama using the official instructions at
[ollama.com/download](https://ollama.com/download). Then open a new PowerShell
terminal and run:

```powershell
ollama --version
ollama pull qwen3:4b
ollama run qwen3:4b
```

`pull` downloads the model once. `run` starts an interactive local chat.
Verify that ordinary English and Greek prompts receive responses. Exit the
interactive chat with `/bye`.

## If `ollama` is not on PATH

First check whether PowerShell can find the command:

```powershell
Get-Command ollama -ErrorAction SilentlyContinue
```

If it returns no command, try the default per-user installation location
without writing a personal path into project files:

```powershell
$ollamaExe = Join-Path $env:LOCALAPPDATA 'Programs\Ollama\ollama.exe'
if (Test-Path $ollamaExe) {
    & $ollamaExe --version
} else {
    Write-Error 'Ollama was not found there; check its official installer location.'
}
```

If the executable is elsewhere, use its local installation directory or add
that directory to the Windows user `PATH` using Environment Variables, then
open a new terminal. Avoid replacing the whole `PATH` with `setx`. Start the
Ollama application before running `ollama list`; listing models requires a
running local Ollama service.

## Verify the API and model

Use the host name configured for your own restricted lab network:

```powershell
$ollamaBaseUrl = 'http://HOSTNAME:11434'
Invoke-RestMethod "$ollamaBaseUrl/api/version"
Invoke-RestMethod "$ollamaBaseUrl/api/tags"
```

The version response should identify Ollama; the tags response should include
`qwen3:4b`. From the Ubuntu VM, test the same endpoint with:

```bash
cd "$PROJECT_PATH"
set -a
. ./.env
set +a
curl --fail --silent --show-error "$OLLAMA_BASE_URL/api/version"
```

Do not bind Ollama to every interface or permit general LAN/public access.
Use only a management-interface bind and a narrowly scoped firewall rule
approved for the lab.

## Tool calling and an early test

The local Ollama API successfully selected and called a synthetic test
function. This validates model tool-calling capability only; it is not the
Project 001 weather tool.

One initial model response was incorrect. Subsequent English and Greek
inference, synthetic tool calling, and Open WebUI chat tests passed. The exact
cause of the initial incorrect response was not established, so do not
attribute it to a particular model, setting, or resource issue.

## Checkpoint

| Check | Result |
|---|---|
| Ollama version is visible | PASS / FAIL |
| `qwen3:4b` is listed and responds locally | PASS / FAIL |
| English and Greek prompts return responses | PASS / FAIL |
| Local API responds from the approved lab path | PASS / FAIL |
| Synthetic tool call is distinguished from live weather integration | PASS / FAIL |

Overall: **PASS only when the local model and API checks succeed.**

Official references: [Ollama downloads](https://ollama.com/download) ·
[Ollama tool calling](https://ollama.com/blog/tool-support).
