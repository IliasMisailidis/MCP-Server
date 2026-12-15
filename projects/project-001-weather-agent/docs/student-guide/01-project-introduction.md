# 01 — Project Introduction

## What you will learn

Project 001 introduces local LLM inference and the role of tools in an AI
application. The finished weather agent will use one MCP tool,
`get_weather(location: str)`, to retrieve current conditions instead of asking
the model to guess.

## Components

| Component | Purpose | Status |
|---|---|---|
| Open WebUI | Authenticated browser chat | Deployed |
| Ollama and `qwen3:4b` | Local model inference | Validated |
| AI Agent and MCP Client | Select and call the weather tool | Planned |
| FastMCP | Publish the weather function over MCP | Planned |
| FastAPI | Resolve locations and return current weather | Planned |
| Open-Meteo | Provide geocoding and weather data | Planned |

Open WebUI uses Ollama for chat today. The weather service and MCP connection
are the next implementation phase.

## Architecture

The [architecture guide](../../../../docs/ARCHITECTURE.md) includes the Mermaid
source and exported diagram. Solid links show the deployed path; dashed links
show the planned weather integration.

**Validated path:** browser → Open WebUI → Ollama → Open WebUI.

**Planned weather path:** Open WebUI → AI Agent → MCP Client → FastMCP →
FastAPI → Open-Meteo.

## Project boundaries

- Current conditions only; no forecast features.
- One tool only: `get_weather(location: str)`.
- FastMCP and FastAPI will remain internal services.
- No RAG, business database, or multi-agent orchestration.
- A synthetic tool-call test is not a live weather test.

## Checkpoint

| Check | Result |
|---|---|
| Can explain the difference between a model and an external tool | PASS / FAIL |
| Can identify which parts are deployed and which remain planned | PASS / FAIL |
| Can name the one planned MCP tool | PASS / FAIL |

Overall: **PASS only when each item can be explained in your own words.**
