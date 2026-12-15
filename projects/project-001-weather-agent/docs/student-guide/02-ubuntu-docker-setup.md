# 02 — Ubuntu and Docker Setup

This guide covers the Ubuntu lab guest and Docker. It does not configure a
Windows hypervisor or change host networking.

## Why these components?

- Ubuntu Server provides a small Linux environment for the project services.
- Docker packages an application with its runtime dependencies.
- Docker Compose describes related containers and volumes in one readable
  YAML file.

The validated lab baseline is Ubuntu Server `26.04.1 LTS`, Docker Engine
`29.10.2`, and Docker Compose `5.8.1`.

## Install Docker

Use the [generic Docker setup guide](../../../../docs/DOCKER-SETUP.md) for the
complete, official-repository commands. In summary, the steps are:

1. Update APT and install `ca-certificates` and `curl`.
2. Add Docker's signing key and official Ubuntu APT source.
3. Install Docker Engine, its CLI, containerd, Buildx, and the Compose plugin.
4. Enable and start the Docker service.

The signing key lets APT verify packages; the official repository supplies
the Engine and Compose plugin. Use `sudo` for privileged operations. Do not
enable passwordless sudo or add a user to the Docker group just for this lab.

## Verify the installation

```bash
sudo systemctl enable --now docker
systemctl is-active docker
docker --version
docker compose version
sudo docker run --rm hello-world
```

Expected results include `active`, Docker and Compose version lines, and
`Hello from Docker!`. The validated baseline versions are listed above; a
newer official package may report a different version.

`sudo docker run --rm hello-world` downloads and runs a small verification
image, then removes its stopped container. It confirms the daemon can run a
container; it does not deploy Project 001.

## Compose basics

Compose reads `compose.yaml` and the local `.env`, then creates the declared
service and named volume. For Project 001:

```bash
cd "$PROJECT_PATH"
docker compose config --quiet
docker compose ps
```

Use `sudo` before `docker compose` if the account requires it. `config
--quiet` checks the Compose file without starting services.

## Checkpoint

| Check | Result |
|---|---|
| Docker service reports `active` | PASS / FAIL |
| Docker and Compose versions print | PASS / FAIL |
| `hello-world` prints its success message | PASS / FAIL |
| Compose configuration validates without starting containers | PASS / FAIL |

Overall: **PASS only when every required command succeeds.**

Official reference: [Install Docker Engine on Ubuntu](https://docs.docker.com/engine/install/ubuntu/).
