# 01 — Project Introduction: From Chatbot to Weather Agent

## Who this guide is for

This project is for students who are new to Artificial Intelligence (AI),
Linux, web services and containers. You do not need to know how a language
model works before starting. Chapters 01–06 build the ideas and system in
order. Use the glossary at the end of each chapter when a term is unfamiliar.

## Learning goals

By the end of this chapter, you can explain:

1. What AI and a Large Language Model (LLM) are.
2. The difference between a model and an external tool.
3. What an AI Agent and Model Context Protocol (MCP) are used for.
4. How Project 001 is divided into small services.
5. Which parts are implemented, tested, deployed or still planned.

## 1. AI, models and agents from first principles

**Artificial Intelligence (AI)** is a broad name for computer systems that
perform tasks associated with human capabilities, such as interpreting text,
recognizing patterns or generating answers.

A **Large Language Model (LLM)** is a program trained on large collections of
text to predict and generate language. It can explain concepts and compose
answers, but it does not automatically know the latest weather. Its answers
can also be incorrect. A model's fluent writing is not proof that its facts
are current or verified.

A **tool** is a normal software function or service that performs a defined
task. A weather **Application Programming Interface (API)** can retrieve
current observations from a provider. An API defines how one program asks
another program for a service or data. Project 001 uses a
**Representational State Transfer (REST)** style API over
**Hypertext Transfer Protocol (HTTP)**. The model can decide that a question
needs the tool, but the tool—not the model—retrieves the external data.

An **AI Agent** is an application that combines a model, instructions,
conversation context and tools. The agent can ask the model what to do, run a
tool when appropriate, and give the tool result back to the model to explain.
An agent is not necessarily a separate intelligent model; it is the software
workflow around the model.

The **Model Context Protocol (MCP)** is a protocol that standardizes how an AI
application discovers and invokes tools. Project 001 plans to expose exactly
one MCP tool:

```text
get_weather(location: str)
```

`str` means the tool accepts a text string such as a city name. MCP does not
provide weather by itself; the tool implementation will call the weather API.

## 2. What the project will do

A student will ask a question such as “What is the current weather in
Athens?” The finished agent should:

1. receive the message through the chat interface;
2. ask the local language model how to respond;
3. recognize that current conditions require a tool;
4. invoke `get_weather(location: str)` through MCP;
5. retrieve current data from Open-Meteo through the REST service;
6. explain the returned data to the student.

The system must not invent a weather value. If a location is ambiguous or a
provider is unavailable, the application should say so.

## 3. Architecture and communication flow

```mermaid
flowchart LR
    U["Student"] --> W["Open WebUI<br/>Browser chat"]
    W --> A["AI Agent<br/>Planned"]
    A --> L["Ollama + qwen3:4b<br/>Local model"]
    A --> C["MCP Client<br/>Planned"]
    C --> M["FastMCP Server<br/>Planned · internal"]
    M --> F["FastAPI Weather API<br/>Port 9001 · local code validated"]
    F --> G["Open-Meteo Geocoding API"]
    F --> O["Open-Meteo Forecast API"]
```

The main weather request flow:

1. The student types a question in the browser.
2. Open WebUI sends the chat request to the agent/model workflow.
3. The agent uses Ollama for local model inference.
4. The future MCP Client invokes the `get_weather` tool.
5. FastMCP will pass the requested location to FastAPI.
6. FastAPI will ask Open-Meteo to resolve the location and return current data.
7. The agent will explain the structured result.

## 4. Component responsibilities and project status

| Component | What it does | Status |
|---|---|---|
| Open WebUI | Authenticated browser chat interface | Deployed baseline reported healthy |
| Ollama | Runs a model and offers a local API | Installed and locally validated |
| `qwen3:4b` | Generates text and can select tools | Local inference and synthetic tool call validated |
| AI Agent | Coordinates model, instructions and tools | Not configured |
| MCP Client | Connects the host to MCP tools | Not configured |
| FastMCP | Publishes `get_weather` through MCP | Implemented and protocol-tested locally; not deployed |
| FastAPI Weather API | Resolves locations and returns current data | Deployed and healthy on the internal network; live checks passed |
| Open-Meteo | Provides geocoding and current weather | Live Athens and London requests validated locally |
| Docker Compose | Describes related containers | WebUI and weather-api deployed; MCP service definition prepared, not deployed |

“Validated locally” means tested from the development environment. It does
not mean the code is already running on the Ubuntu server. “Deployed” means
the service was actually started in the lab environment.

## 5. Scope and safety boundaries

Included:

- current weather only;
- one future tool, `get_weather(location: str)`;
- local model inference through Ollama;
- FastAPI and Open-Meteo;
- internal-only API and MCP services.

Not included:

- weather forecasts;
- a business database;
- Retrieval-Augmented Generation (RAG);
- multiple agents;
- cloud model inference;
- publicly publishing internal API ports.

The repository is public. Examples must use placeholders and must not contain
personal addresses, user names, private network details, keys or credentials.

## 6. How to work through the chapters

| Chapter | Topic | Where you mainly work |
|---|---|---|
| 01 | Project concepts and architecture | VS Code or Browser |
| 02 | Ubuntu Server and Docker foundations | Ubuntu Terminal; sometimes Windows PowerShell |
| 03 | Ollama and local LLM | Windows PowerShell and Ubuntu Terminal |
| 04 | Open WebUI | Ubuntu Terminal and Browser |
| 05 | Troubleshooting and validation | Ubuntu Terminal and Windows PowerShell |
| 06 | FastAPI weather REST service | VS Code and Ubuntu Terminal |

Read each chapter before running commands. Do not copy a command containing a
placeholder until you understand what value belongs there.

## 7. Expected output and evidence

No verified student screenshots are included in this chapter. The Mermaid
diagram is the project's architecture illustration, not a screenshot of a
running system. When making your own evidence, hide private addresses,
usernames, browser account details, tokens and keys before sharing it.

The status table above reflects the documented project baseline. It is not a
claim that every student has independently reproduced each check.

## 8. Exercises

1. Explain in your own words why an LLM should not guess current weather.
2. Explain the difference between the model and `get_weather`.
3. Draw the weather request flow without looking at the diagram.
4. Mark each component in the status table as model, user interface,
   protocol, application service or external data provider.

## 9. Knowledge assessment

1. Expand AI, LLM and MCP.
2. What information does geocoding produce?
3. Does MCP itself retrieve weather? Explain.
4. What is the difference between “locally validated” and “deployed”?
5. Why does this project use an external weather provider?
6. Name one feature that is explicitly out of scope.

## 10. PASS/FAIL checkpoint

| Check | PASS evidence |
|---|---|
| Explain model versus tool | Can explain that the model generates text and the tool retrieves external data |
| Explain the architecture | Can describe the request flow in order |
| Identify implementation status | Does not call planned MCP components deployed |
| Explain privacy rule | Knows not to publish real infrastructure values |

Overall: **PASS** when you can answer each point without relying on an AI
assistant; otherwise revisit the sections and try again.

## Beginner glossary

| Term | Meaning |
|---|---|
| Agent | Software workflow combining a model, instructions, context and tools |
| AI | Artificial Intelligence; computer systems performing tasks associated with human capabilities |
| API | Application Programming Interface; a defined way for programs to exchange requests and data |
| HTTP | Hypertext Transfer Protocol; the common protocol used to send web requests and responses |
| LLM | Large Language Model; a model that generates or interprets language |
| MCP | Model Context Protocol; a standard for exposing and calling tools |
| Model | A program that learned patterns from training data |
| RAG | Retrieval-Augmented Generation; a method for supplying retrieved documents to a model |
| REST | Representational State Transfer; a common resource-oriented style for HTTP APIs |
| Tool | A function or service that performs a specific task outside the model |
