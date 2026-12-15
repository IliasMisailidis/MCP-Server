# 03 — Ollama and the Local Language Model

## Learning goals

After this chapter, you can explain what a language model is, how Ollama
serves it locally, how Open WebUI communicates with Ollama, and how to tell a
synthetic tool-call test from real weather retrieval.

## 1. What is a language model?

A **Large Language Model (LLM)** is software trained to predict and generate
sequences of language. It can answer questions, summarize text or select a
function when it has been given a tool definition.

An LLM is not automatically connected to the internet or a live database. Its
training data has a cutoff, and it may produce incorrect or outdated facts.
Current weather must come from a live provider through a deterministic
**Application Programming Interface (API)**. This kind of web API commonly
uses **Representational State Transfer (REST)**. It is not information that
the model can reliably supply from memory.

## 2. What Ollama does

Ollama runs a model on a computer and provides a local API. A client sends a
request to the service; the model generates a response; Ollama returns it to
the client.
The response body is commonly JavaScript Object Notation (JSON), a text
format for structured data.

Project 001 uses one shared Ollama installation on the Windows host. Do not
install another copy inside the Ubuntu **Virtual Machine (VM)**.
**Hypertext Transfer Protocol (HTTP)** carries requests to the local API.

```mermaid
flowchart LR
    U["Student"] --> B["Browser"]
    B --> W["Open WebUI"]
    W -->|"HTTP API request"| O["Ollama service"]
    O --> M["qwen3:4b"]
    M --> O
    O --> W
    W --> B
```

The Ollama service is restricted to the approved management path. Do not
expose it to the public internet or general local network.

## 3. Model choice and limitations

The project baseline uses `qwen3:4b`. A **Graphics Processing Unit (GPU)**
can accelerate some model operations. The model name identifies a family and
an approximate parameter scale. More parameters do not automatically mean
better answers for every task. Hardware resources, response speed, quality
and tool compatibility all matter.

The model passed English and Greek inference, local GPU inference and a
synthetic native tool-call test. The synthetic function did not call a live
weather source.

One initial model response was incorrect. Later tests passed. The exact cause
of that first response was not established; do not claim a cause without
evidence.

## 4. Install or locate Ollama

### Install (Windows PowerShell; only on a new Windows host)

1. Open the official [Ollama download page](https://ollama.com/download).
2. Download and run the Windows installer.
3. Complete the installer prompts.
4. Start Ollama and open a **new Windows PowerShell** window.
5. Verify the executable with `ollama --version`.

The actual project Ollama installation was manually verified earlier. Do not
reinstall it for routine use.

### Check the command path (Windows PowerShell)

```powershell
Get-Command ollama -ErrorAction SilentlyContinue
```

- `Get-Command` asks PowerShell to find a command.
- `-ErrorAction SilentlyContinue` suppresses the expected error if it is not
  on `PATH`.
- `PATH` is an environment variable listing directories searched for
  executable programs.

If not found, check the normal per-user location without hardcoding a personal
filesystem path:

```powershell
$ollamaExe = Join-Path $env:LOCALAPPDATA 'Programs\Ollama\ollama.exe'
if (Test-Path $ollamaExe) {
    & $ollamaExe --version
} else {
    Write-Error 'Ollama was not found there; check its official installer location.'
}
```

`$env:LOCALAPPDATA` is a Windows environment variable. `Join-Path` combines it
with a relative path. `Test-Path` checks for the executable. `&` runs the
executable stored in a variable.

If Ollama is installed elsewhere, use its actual local location only in your
private terminal. Do not record that personal path in public documentation.

## 5. Download and test a model (Windows PowerShell)

Only if the model has not already been downloaded:

```powershell
ollama pull qwen3:4b
```

`pull` downloads the named model to the local Ollama installation. It can
take time and requires disk space and network access.

Check installed models:

```powershell
ollama list
```

Start an interactive session:

```powershell
ollama run qwen3:4b
```

Type a simple English question, then a Greek question. Leave the interactive
session with:

```text
/bye
```

These commands use the locally installed Ollama CLI. They do not prove
network reachability from the Ubuntu container.

## 6. Test the local API

Ollama exposes an HTTP API. The host can check its own local API with:

Where: **Windows PowerShell**.

```powershell
Invoke-RestMethod 'http://127.0.0.1:11434/api/version'
Invoke-RestMethod 'http://127.0.0.1:11434/api/tags'
```

- `Invoke-RestMethod` sends an HTTP request and converts JSON to PowerShell
  objects.
- `127.0.0.1` means “this same computer.”
- `11434` is Ollama's usual API port.
- `/api/version` returns the server version.
- `/api/tags` lists local models.

Do not substitute a public or unrestricted bind address. From Ubuntu, test
only the already-approved Ollama URL stored in the VM's private `.env`:

Where: **Ubuntu Terminal**.

```bash
cd "$PROJECT_PATH"
set -a
. ./.env
set +a
curl --fail --silent --show-error "$OLLAMA_BASE_URL/api/version"
```

- `set -a` exports subsequently defined shell variables to child processes.
- `. ./.env` reads the local environment file into the shell.
- `set +a` stops automatically exporting later variables.
- `curl` sends the HTTP request.
- The URL is read from `.env`, so the command does not print the value itself.

Never paste `.env` contents into a public chat, issue or screenshot.

## 7. Tool calling is not weather data

Some models can return a structured request to call a function. This is
**tool calling**. A tool-call test can show that the model recognized a
function and produced suitable arguments.

### Reproduce a synthetic tool-call request (Windows PowerShell)

This demonstration asks Ollama to select the function. It does **not** run
the function and does not retrieve weather.

```powershell
$tool = @{
    type = 'function'
    function = @{
        name = 'get_weather'
        description = 'Synthetic demonstration only; no live weather lookup'
        parameters = @{
            type = 'object'
            required = @('location')
            properties = @{
                location = @{
                    type = 'string'
                    description = 'A city name for the demonstration'
                }
            }
        }
    }
}

$requestBody = @{
    model = 'qwen3:4b'
    stream = $false
    messages = @(
        @{
            role = 'user'
            content = 'Use get_weather for Athens. This is a synthetic test.'
        }
    )
    tools = @($tool)
}

$response = Invoke-RestMethod `
    -Uri 'http://127.0.0.1:11434/api/chat' `
    -Method Post `
    -ContentType 'application/json' `
    -Body ($requestBody | ConvertTo-Json -Depth 12)

$response.message.tool_calls | ConvertTo-Json -Depth 8
```

Explanation:

- The hashtable `$tool` describes a function name, purpose and required text
  argument.
- `$requestBody` names the model, requests one complete response with
  `stream = $false`, includes the user message and gives Ollama the tool
  schema.
- `Invoke-RestMethod` sends the HTTP `POST` request to the local chat API.
- `ConvertTo-Json -Depth 12` serializes nested PowerShell hashtables as JSON.
- `tool_calls` shows the model's proposed call when it chooses to call the
  function.

Illustrative result: an array containing a function name and an argument such
as `{"location":"Athens"}`. Model output may vary. A real application must
validate arguments, execute an implemented function and return the result to
the model. This demonstration does none of those steps.

It does not prove that:

- the function called a real provider;
- the provider returned current data;
- the application handled errors correctly;
- the complete AI Agent workflow works.

The recorded Ollama tool-call test used synthetic data. The live weather API
checks in Chapter 06 are separate tests.

## 8. Expected outputs and evidence

### Previously verified project baseline

- Ollama `0.40.22` was reported installed and its local REST API operational.
- `qwen3:4b` passed English and Greek inference.
- GPU inference and a synthetic tool call passed.

These are recorded baseline results, not newly executed checks in this
chapter.

### Illustrative shapes

The version endpoint normally returns JSON with a version field. The model
list contains model names. Exact output can differ after a software update.

No sanitized screenshots are available. If you capture screenshots yourself,
remove private account details, addresses and endpoint values.

## 9. Common errors

| Symptom | Possible cause | What to do |
|---|---|---|
| `ollama` not recognized | Not installed or not on `PATH` | Use `Get-Command`; check official installation folder |
| Model list is empty | Model not downloaded or service unavailable | Verify Ollama is running, then inspect `ollama list` |
| Pull fails | Network or registry issue | Check connectivity and retry; do not install another model without approval |
| Local API connection refused | Ollama application/service not running | Start the existing Ollama application; do not change firewall |
| Ubuntu cannot reach Ollama | URL, host bind or approved network path issue | Check the private `.env` value and existing approved network |
| Model answers incorrectly | LLM output can be wrong | Repeat a simple test and verify facts with the proper tool |
| Tool call looks correct but weather is wrong | Synthetic function or mock was used | Confirm the function reaches the real weather service |

## 10. Exercises

1. Ask the model for today's temperature without tools. Explain why the answer
   must be verified.
2. Run `ollama list` and identify the model tag.
3. Explain the difference between a tool-call request and a tool's result.
4. Draw the network path from Open WebUI to the Windows-hosted Ollama service.

## 11. Knowledge assessment

1. Expand LLM and API.
2. What does `127.0.0.1` mean?
3. Why does the Ubuntu VM use an approved URL rather than its own localhost?
4. Does downloading a model mean it can retrieve current weather?
5. What did the synthetic tool-call test prove, and what did it not prove?
6. Why should the exact cause of the earlier incorrect answer not be guessed?

## 12. PASS/FAIL checkpoint

| Check | PASS evidence |
|---|---|
| Ollama executable | Version can be read locally |
| Model | `qwen3:4b` is listed and responds |
| Language test | English and Greek prompts return responses |
| API | Local version endpoint responds |
| Privacy | No Ollama bind settings, credentials or private paths published |
| Reasoning | Synthetic tool call is not described as live weather retrieval |

Overall: **PASS** only when checks have been executed. Mark unexecuted tests
Pending rather than inferring success.

## Beginner glossary

| Term | Meaning |
|---|---|
| API | Application Programming Interface; a structured way to exchange data |
| GPU | Graphics Processing Unit; processor that can accelerate some model operations |
| HTTP | Hypertext Transfer Protocol; format for web requests and responses |
| LLM | Large Language Model; software that generates and interprets language |
| Localhost | Name for the current computer; often the loopback address `127.0.0.1` |
| Model tag | Name and version label used to select a model, such as `qwen3:4b` |
| PATH | Environment variable listing executable search directories |
| Tool calling | Model output that requests an application function be run |
| VM | Virtual Machine; software-defined computer |
| JSON | JavaScript Object Notation; structured text used in API messages |
