# Weather Agent with MCP

This project is intended to let you ask a conversational agent about the
weather in a location. The agent uses a weather tool provided by an MCP
(Model Context Protocol) server to retrieve weather information and explain it
in a natural-language answer.

## How it is intended to work

1. You ask a question, such as "What's the weather in Athens?"
2. The agent identifies the location and the weather information you want.
3. The agent calls the weather tool exposed by the MCP server.
4. The MCP server retrieves data from a weather provider and returns it to the
   agent.
5. The agent summarizes the result, including units and time context when
   available.

The agent handles conversation; the MCP server provides the weather capability;
and a weather provider supplies the data.

## Project status

This repository currently contains project documentation only. The agent, MCP
server, weather-provider integration, and runnable setup have not been
implemented yet. The programming language, frameworks, provider, and deployment
platform are still to be selected.

## Planned first version

The suggested initial scope is:

- Look up current conditions for a named location.
- Provide a short forecast if the selected provider supports it.
- Clarify ambiguous locations and report unavailable data honestly.
- Present measurements with units and relevant time context.

These are proposed features, not features available in the repository today.

## Next steps

1. Choose the agent and MCP server technology.
2. Select a weather data provider and review its access requirements.
3. Define the weather tool's inputs, outputs, and error handling.
4. Implement and test the agent-to-server integration.
5. Add setup and deployment instructions once the technology choices are made.

See [PROJECT_ANALYSIS.md](PROJECT_ANALYSIS.md) for the architecture, component
responsibilities, requirements, and validation scenarios in more detail.
