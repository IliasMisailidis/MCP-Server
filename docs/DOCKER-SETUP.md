# Docker Setup for Ubuntu

These generic commands use Docker's official APT repository and install Docker
Engine with the Compose plugin. Review the
[official Ubuntu instructions](https://docs.docker.com/engine/install/ubuntu/)
for current requirements and package versions.

## Install

```bash
sudo apt update
sudo apt install ca-certificates curl

sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg \
  -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc

sudo tee /etc/apt/sources.list.d/docker.sources <<EOF
Types: deb
URIs: https://download.docker.com/linux/ubuntu
Suites: $(. /etc/os-release && echo "${UBUNTU_CODENAME:-$VERSION_CODENAME}")
Components: stable
Architectures: $(dpkg --print-architecture)
Signed-By: /etc/apt/keyrings/docker.asc
EOF

sudo apt update
sudo apt install docker-ce docker-ce-cli containerd.io \
  docker-buildx-plugin docker-compose-plugin
sudo systemctl enable --now docker
```

## Verify

```bash
docker --version
docker compose version
sudo docker run hello-world
```

The validated baseline for this lab is Docker Engine `29.10.2` and Docker
Compose `5.8.1`. The installation command above selects the current repository
packages; check the official guide when exact version pinning is required.
Docker commands use `sudo` here rather than granting broad access through the
Docker group.
