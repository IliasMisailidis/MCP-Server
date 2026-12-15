# 04 — Open WebUI Setup

Open WebUI is the authenticated browser interface for the shared local Ollama
service. Project 001 uses a version-pinned container and a dedicated named
volume. Its deployment is validated; FastMCP and the weather API are not
deployed.

## Prepare the project

Copy `compose.yaml` and `.env.example` to `PROJECT_PATH` on Ubuntu:

```bash
cd "$PROJECT_PATH"
cp .env.example .env
chmod 600 .env
```

Edit `.env` using values for your own private lab:

```dotenv
WEBUI_BIND_IP=xxx.xxx.xxx.xxx
OLLAMA_BASE_URL=http://xxx.xxx.xxx.xxx:11434
WEBUI_SECRET_KEY=replace-with-openssl-rand-hex-32-output
ENABLE_SIGNUP=false
```

Generate a unique secret with `openssl rand -hex 32`; put the result only in
the VM-local `.env`. Keep it unchanged when recreating the container. Never
commit `.env`.

- `WEBUI_BIND_IP` is the VM's management-interface address. Docker publishes
  port `3001` only on that interface.
- `OLLAMA_BASE_URL` is the Ollama host's approved management endpoint. Do not
  use `localhost` from inside the container.
- `ENABLE_SIGNUP` defaults to `false` in the Compose configuration.

The Compose file pins `ghcr.io/open-webui/open-webui:v0.14.0-slim`, enables
local authentication, disables API-key creation, and mounts
`project-001-open-webui-data` at `/app/backend/data`.

## Create the first administrator

For a **new, empty** Open WebUI volume only:

1. Temporarily set `ENABLE_SIGNUP=true` in the local `.env`.
2. Validate and start the service:

   ```bash
   docker compose config --quiet
   docker compose pull
   docker compose up -d
   ```

3. Open `http://HOSTNAME:3001` from the management network and create the
   administrator manually.
4. In the admin authentication settings, turn off new-user sign-ups and the
   global API Keys option, then save.
5. Set `ENABLE_SIGNUP=false` in `.env`, then apply the Compose configuration:

   ```bash
   docker compose up -d
   docker compose ps
   ```

The current Project 001 instance has completed these steps: the administrator
was created manually, sign-ups are disabled, and API-key creation is disabled.
Do not create another administrator automatically.

Open WebUI can persist configuration in its data volume. For an existing
volume, confirm the saved values in the admin interface; changing an
environment default alone may not replace a saved setting. Do not inspect or
edit the application database to change these controls.

## Validate service, volume, and Ollama

```bash
docker compose ps
docker compose logs --tail=50 open-webui
docker volume inspect project-001-open-webui-data
docker compose exec open-webui python3 -c \
  "import os, urllib.request; print(urllib.request.urlopen(os.environ['OLLAMA_BASE_URL'] + '/api/version', timeout=5).read().decode())"
```

Use `sudo` before Docker commands if required; do not enable passwordless sudo
or grant Docker-group access just for the project. Expected results are a
healthy/running container, the dedicated volume, and Ollama version JSON from
inside the container.

`docker compose down` stops the service. Do **not** add `-v`: that removes the
named volume and its saved application state.

## Troubleshooting

| Symptom | Check |
|---|---|
| Port `3001` is unavailable | Check for another listener; keep the management-interface bind. |
| Ollama connection fails | Check the host bind, narrow firewall scope, and `OLLAMA_BASE_URL`. |
| Container cannot reach `localhost:11434` | Use the configured host endpoint; container `localhost` means the container itself. |
| Sign-up is available after setup | Turn it off in admin authentication settings and keep `ENABLE_SIGNUP=false`. |
| API-key controls are available | Turn off the global API Keys option and keep `ENABLE_API_KEYS=false`. |
| Data seems missing after recreation | Confirm the named volume is mounted; do not use `docker compose down -v`. |
| Container exits or restarts | Use the checks in [Troubleshooting and Validation](05-troubleshooting-and-validation.md). |

## Validation checkpoint

| Check | Result |
|---|---|
| Pinned `v0.14.0-slim` image runs healthy | PASS / FAIL |
| Port `3001` is restricted to the management interface | PASS / FAIL |
| Authentication is enabled and first administrator was created manually | PASS / FAIL |
| New sign-ups and API-key creation are disabled | PASS / FAIL |
| Dedicated volume is present and mounted | PASS / FAIL |
| Container reaches the existing Ollama API | PASS / FAIL |
| English and Greek inference pass; no cloud provider is configured | PASS / FAIL |

Overall: **PASS only when every row is verified.**

## Official references

- [Open WebUI Docker quick start](https://docs.openwebui.com/getting-started/quick-start/)
- [Open WebUI users and access](https://docs.openwebui.com/features/authentication-access/)
- [Open WebUI API keys](https://docs.openwebui.com/features/authentication-access/api-keys/)
- [Open WebUI environment variables](https://docs.openwebui.com/reference/env-configuration/)
- [Ollama network configuration](https://docs.ollama.com/faq#how-can-i-expose-ollama-on-my-network)
- [Docker Compose volumes](https://docs.docker.com/engine/storage/volumes/)
