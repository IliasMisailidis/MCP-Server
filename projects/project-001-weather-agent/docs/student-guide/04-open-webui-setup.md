# 04 — Open WebUI Setup

## Learning goals

By the end, you can explain Open WebUI's role, prepare a private local
configuration, understand authentication and persistent storage, and verify
the browser-to-Ollama path.

## 1. What Open WebUI is

Open WebUI is a browser application for chatting with language models. It is
the user interface, not the model itself. Ollama runs the model and Open WebUI
sends it requests.

An **Application Programming Interface (API)** is a defined way for programs
to communicate. Open WebUI sends requests to Ollama's API. The browser
address is a **Uniform Resource Locator (URL)**.

Open WebUI is packaged as a Docker container. The Project 001 image is pinned
to the stable version `v0.14.0-slim`, so a deployment does not silently follow
an unrelated latest image.

## 2. Communication and data flow

```mermaid
flowchart LR
    U["Student"] -->|"Browser"| W["Open WebUI<br/>Container port 8080"]
    W -->|"Hypertext Transfer Protocol (HTTP) API request"| O["Ollama<br/>Port 11434"]
    O --> M["qwen3:4b"]
    M --> O
    O --> W
    W --> V[("Named persistent volume")]
```

The student opens Open WebUI in a browser. Open WebUI contacts Ollama. The
volume stores Open WebUI application state separately from the replaceable
container.

## 3. Configuration concepts

The Compose file describes how to run Open WebUI. A `.env` file supplies
private values such as the management-interface bind address, Ollama endpoint
and secret key.

The `.env.example` contains placeholders. Copying it does not create valid
working credentials; students must set correct values privately.

An **Internet Protocol (IP)** address identifies a network interface. In the
example below, the address is intentionally a placeholder.

Example template:

```dotenv
WEBUI_BIND_IP=xxx.xxx.xxx.xxx
OLLAMA_BASE_URL=http://xxx.xxx.xxx.xxx:11434
WEBUI_SECRET_KEY=SECRET_VALUE
ENABLE_SIGNUP=false
```

Do not publish the real `.env`, secret key, login details or actual endpoint.
The `.env` file should have private permissions. `chmod 600 .env` means only
its owner may read and write it.

### Important settings

- `WEBUI_BIND_IP` chooses the interface on which WebUI port 3001 is published.
  `IP` means Internet Protocol.
- `OLLAMA_BASE_URL` tells the container where the approved Ollama API lives.
- `WEBUI_SECRET_KEY` protects signed application session data; keep it stable
  and secret.
- `WEBUI_AUTH=true` requires users to sign in.
- `ENABLE_SIGNUP` controls new account registration.
- `ENABLE_API_KEYS=false` disables user API-key creation.

The Compose configuration keeps authentication enabled and API keys
disabled. New sign-up should only be temporarily allowed for a new empty
instance while creating its first administrator.

## 4. Prepare an instance (Ubuntu Terminal)

These are instructions for a new deployment, not permission to change an
already-running instance.

1. Confirm the instructor has approved the target project directory.
2. Copy the Compose template and environment example into that directory.
3. Create a private local environment file.
4. Set the bind and Ollama endpoint using the approved private values.
5. Generate a unique secret.
6. Validate the Compose file without starting containers.

Commands:

```bash
cd "$PROJECT_PATH"
cp .env.example .env
chmod 600 .env
openssl rand -hex 32
```

- `cp` copies the example to the private file.
- `chmod 600` restricts `.env` access to its owner.
- `openssl rand -hex 32` generates 32 random bytes displayed as hexadecimal.
- Copy the generated value into `.env`; do not paste it in public materials.

Then edit `.env` in a trusted editor, such as VS Code connected to the Ubuntu
filesystem. Do not put a real secret into a Git-tracked file.

Validate:

```bash
docker compose config --quiet
```

Quiet mode avoids printing fully expanded values. If the command reports a
missing required variable, check that `.env` exists and contains each required
variable. Do not solve this by printing secret values.

## 5. Create the first administrator (new empty volume only)

This procedure changes authentication state. Do not repeat it for the
existing Project 001 instance.

1. Verify the named volume is new and empty.
2. Temporarily set `ENABLE_SIGNUP=true` in the VM-local `.env`.
3. Pull the approved pinned image.
4. Start the Open WebUI service.
5. Open the management URL in a browser.
6. Create the first administrator manually.
7. In the administrator settings, disable new-user sign-ups and API-key
   creation.
8. Set `ENABLE_SIGNUP=false` in `.env`.
9. Apply the approved setting and verify login.

Commands for an approved new deployment, where: **Ubuntu Terminal**:

```bash
sudo docker compose pull open-webui
sudo docker compose up -d open-webui
sudo docker compose ps open-webui
```

- `pull open-webui` downloads the selected image.
- `up -d open-webui` starts only this service in the background.
- `ps` displays its state.

Where: **Browser**:

1. Open `http://HOSTNAME:3001` using the approved private management hostname.
2. Create the administrator account manually.
3. Visit the authentication or user settings page.
4. Turn off public sign-up and user API-key creation.
5. Sign out and confirm that login remains required.

Open WebUI may save settings in its data volume. For an existing installation,
check settings through the supported admin interface; an environment default
may not overwrite a saved setting. Never edit or export the internal user
database for this lesson.

## 6. Persistent storage

A container can be replaced during an update. A named Docker volume stores
important application data outside the container's writable layer.

Project 001 uses the named volume `project-001-open-webui-data` at
`/app/backend/data`.

Inspect it, where: **Ubuntu Terminal**:

```bash
sudo docker volume inspect project-001-open-webui-data
```

The output includes Docker-managed storage details. Keep raw output private.
Never use `docker compose down -v` casually: `-v` requests removal of named
volumes and may delete application data.

## 7. Verify the service (Ubuntu Terminal and Browser)

Where: **Ubuntu Terminal**:

```bash
sudo docker compose ps open-webui
sudo docker compose logs --tail=50 open-webui
```

- `ps` reports container status.
- `logs` prints application output.
- `--tail=50` limits output to the last 50 lines.

Logs can contain account names or addresses. Inspect locally; redact before
sharing.

Test WebUI-to-Ollama from inside the container:

```bash
sudo docker compose exec open-webui python3 -c \
  "import os, urllib.request; print(urllib.request.urlopen(os.environ['OLLAMA_BASE_URL'] + '/api/version', timeout=5).read().decode())"
```

- `exec` runs a command inside an already running container.
- `open-webui` selects the Compose service.
- `python3 -c` executes the quoted Python expression.
- `os.environ` reads the container's configured endpoint.
- `urlopen(..., timeout=5)` sends a request and stops waiting after five
  seconds.

Expected: Ollama version JSON. Exact version may change.

Where: **Browser**:

1. Open the local management URL.
2. Sign in.
3. Select the local Ollama model.
4. Test a simple English prompt and then a Greek prompt.
5. Confirm responses appear.

## 8. Verified status versus example steps

### Previously reported project verification

- Open WebUI `v0.14.0-slim` was deployed and healthy.
- Dedicated persistent storage was created.
- The administrator account was created manually.
- New sign-ups and user API-key creation were disabled.
- Open-WebUI-to-Ollama connectivity and English/Greek chat were validated.

These are recorded deployment results. The setup procedure above is for
students reproducing a new instance and must not be run against the existing
deployment without authorization.

### Illustrative

`HOSTNAME`, `xxx.xxx.xxx.xxx` and `SECRET_VALUE` are placeholders. They are
not operational connection details. No sanitized screenshots of the admin
interface are available in this repository.

## 9. Common errors

| Symptom | Cause to investigate | Safe next check |
|---|---|---|
| Port 3001 unavailable | Another service uses the selected interface/port | Ask administrator to inspect the listener |
| `localhost:11434` fails inside WebUI | Container loopback is not the Windows host | Use the approved Ollama endpoint |
| Ollama API unreachable | URL or management connectivity issue | Check the private `.env` locally and approved network |
| `WEBUI_SECRET_KEY` missing | `.env` incomplete | Add a locally generated secret; do not share it |
| First administrator cannot register | Signup was not enabled for first-use setup | Check the new-instance steps; do not re-enable signup on an existing instance |
| Settings appear to ignore environment | Saved application configuration may take precedence | Check the supported admin interface |
| Data disappears after recreation | Volume was not mounted or was removed | Inspect the named volume; never use `down -v` without a recovery plan |

## 10. Exercises

1. Explain why the model and the browser UI are separate services.
2. Draw the container-to-host distinction for `localhost`.
3. Find the volume name and mount point in Compose.
4. Explain the steps that turn sign-up on briefly and then off.
5. Describe why a secret key belongs in `.env`, not in a screenshot.

## 11. Knowledge assessment

1. What does a persistent volume preserve?
2. What is the purpose of `WEBUI_SECRET_KEY`?
3. Why should the first administrator be created manually?
4. Why is the `-v` flag risky with `docker compose down`?
5. Expand URL and API.
6. What does the health of Open WebUI prove, and what does it not prove?

## 12. PASS/FAIL checkpoint

| Check | PASS evidence |
|---|---|
| Compose validation | Configuration validates without showing secrets |
| Version pin | Compose uses the approved version-tagged image |
| Authentication | Login is required |
| Registration and API keys | Disabled after manual administrator setup |
| Persistence | Named volume is mounted and remains present |
| Ollama path | Request from inside WebUI reaches the approved local API |
| Privacy | `.env`, secret, account data and private endpoint are not published |

Overall: **PASS** when each item is verified for the target instance. The
existing deployment checks above are recorded project results; students must
not assume their own setup has passed automatically.

## Beginner glossary

| Term | Meaning |
|---|---|
| API key | Secret credential used by a program to authenticate to an API |
| Container | Isolated running application created from an image |
| Environment variable | Named configuration value supplied to a process |
| Host | Computer or virtual machine running Docker |
| Image | Packaged template from which a container is created |
| IP | Internet Protocol; the addressing system used by a network |
| Localhost | Address meaning the current computer or container |
| Open WebUI | Browser-based interface for chatting with local models |
| Persistent volume | Docker-managed storage that survives container replacement |
| URL | Uniform Resource Locator; web resource address |
