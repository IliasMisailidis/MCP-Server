# Security Baseline

## Public repository

- Never commit credentials, SSH keys, `.env` files, connection data, or raw
  terminal logs.
- Do not store actual addresses, hostnames, MAC addresses, VM configuration,
  host inventory, Netplan configuration, or infrastructure assessments.
- Use generic placeholders in examples. Ignore local secret and SSH files with
  `.gitignore`.
- Review the complete staged diff and reachable Git history before publishing.

## Services

- Keep FastMCP and FastAPI internal; expose only the intended Open WebUI port.
- Keep the shared Ollama endpoint private and never publish it publicly.
- Bind Open WebUI to the management interface and keep authentication enabled.
- After manual creation of the first administrator, disable new user sign-ups
  and API-key creation. Verify the saved values in Open WebUI's admin
  authentication settings.
- Use a unique `WEBUI_SECRET_KEY` from a local `.env` file; persist it across
  container recreation and never commit it.
- Use least-privilege service identities and avoid logging credentials or full
  prompts.
- Pin container images and Python dependencies before deployment.

## Weather API and MCP

- Expose only `get_weather(location: str)` through MCP.
- Validate location input, use request timeouts, and bound provider results.
- Return clear errors without leaking internal details.
- Review Open-Meteo terms and attribution requirements before release.
