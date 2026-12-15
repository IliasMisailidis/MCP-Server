# 02 — Ubuntu Server and Docker Foundations

## Learning goals

After this chapter, you can describe Ubuntu Server, a terminal, Docker images,
containers and Compose; connect the terms to the project; and verify a Docker
installation without starting Project 001 services.

## 1. The operating system and terminal

An operating system manages a computer's processor, memory, storage and
devices. Project 001 uses Ubuntu Server, a Linux operating system. Linux is
commonly managed by typing commands into a **terminal**.

A command-line interface (CLI) accepts text commands. The shell reads each
command and asks the operating system to perform it. The terminal is a window;
the shell is the program inside that window.

Ubuntu Server is used as the application's host. The Windows host and its
**Virtual Machine (VM)** networking are separate infrastructure. This chapter
does not change either.

The **Advanced Package Tool (APT)** downloads and installs Ubuntu packages.
**YAML Ain't Markup Language (YAML)** is the readable configuration format
used by Compose.
**Hypertext Transfer Protocol (HTTP)** carries web requests; **Hypertext
Transfer Protocol Secure (HTTPS)** is HTTP protected by **Transport Layer
Security (TLS)**.

### Places you may run commands

| Label in this chapter | What it means |
|---|---|
| Windows PowerShell | Windows command shell; use it for SSH or Windows checks |
| Ubuntu Terminal | Terminal session on the Ubuntu server, locally or through SSH |
| VS Code | Editor or integrated terminal; commands still run on the selected terminal host |
| Browser | Web page, not a shell; use it to open the user interface |

Always check the label before copying a command. A Linux command pasted into
PowerShell will usually fail because the shells use different syntax.

### Connect from Windows (Windows PowerShell; if SSH access is configured)

```powershell
ssh USERNAME@HOSTNAME
```

Replace `USERNAME` and `HOSTNAME` with values supplied for your own lab.
`ssh` starts an encrypted remote terminal session. Do not put a password,
private key or real endpoint in this public guide. If the command asks for
interactive authentication and you do not have the approved method, stop and
ask the administrator rather than changing authentication settings.

After connecting, the prompt is on Ubuntu; subsequent Linux commands run
there.

## 2. Docker from first principles

An application needs source code, a runtime and libraries. Installing all
parts by hand on every server is error-prone.

- A **Docker image** is a packaged template containing an application and
  required files.
- A **container** is an isolated running instance created from an image.
- A **Docker Engine** is the background service that builds and runs images.
- The Docker **Command-Line Interface (CLI)** sends instructions to the
  Engine.
- **Docker Compose** reads a YAML configuration to describe related services,
  networks, storage and settings.
- A **volume** stores data separately from a container's replaceable
  filesystem.

Compose is used so Project 001's Open WebUI and weather API can share an
internal Docker network while keeping their own responsibilities separate.

```mermaid
flowchart LR
    S["Student"] --> T["Ubuntu Terminal"]
    T --> CLI["Docker Command-Line Interface"]
    CLI --> E["Docker Engine"]
    E --> I["Image"]
    I --> C["Running container"]
    C --> V[("Persistent volume, when declared")]
```

The command line asks the Engine to create a container from an image. A
volume is attached only when declared in Compose; it is not automatically
created for every container.

## 3. Installation concepts

The full generic commands are in the repository's
[Docker Setup for Ubuntu](../../../../docs/DOCKER-SETUP.md). The procedure
uses the official Docker APT repository.

A repository signing key allows APT to verify that package metadata comes
from Docker. The official repository provides Docker Engine and the Compose
plugin.

**Secure Shell (SSH)** is an encrypted way to open a terminal session on
another computer. It is optional if you are already using Ubuntu's terminal
directly. **Visual Studio Code (VS Code)** is the editor used to read and
change the project files.

Installation changes the operating system and requires administrator
privileges. Do not run these installation commands on a VM that is already
configured unless an instructor has approved it.

### Install steps (Ubuntu Terminal; new lab setup only)

1. Read the official Docker Ubuntu installation instructions and confirm the
   installed Ubuntu release is supported.
2. Update package metadata and install the download prerequisites:

   ```bash
   sudo apt update
   sudo apt install ca-certificates curl
   ```

   `apt update` downloads the current package index. `apt install` installs
   the TLS certificate bundle and `curl`, which downloads HTTPS content.
3. Create the directory for APT's repository keys and download Docker's
   signing key:

   ```bash
   sudo install -m 0755 -d /etc/apt/keyrings
   sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg \
     -o /etc/apt/keyrings/docker.asc
   sudo chmod a+r /etc/apt/keyrings/docker.asc
   ```

   `install -d` creates a directory; `-m 0755` sets its access mode.
   `curl -f` fails on HTTP errors, `-s` hides progress, `-S` still shows
   errors, and `-L` follows redirects. `-o` chooses the destination file.
   `chmod a+r` lets APT read the public verification key.
4. Add the official package source:

   ```bash
   sudo tee /etc/apt/sources.list.d/docker.sources <<EOF
   Types: deb
   URIs: https://download.docker.com/linux/ubuntu
   Suites: $(. /etc/os-release && echo "${UBUNTU_CODENAME:-$VERSION_CODENAME}")
   Components: stable
   Architectures: $(dpkg --print-architecture)
   Signed-By: /etc/apt/keyrings/docker.asc
   EOF
   ```

   `tee` writes the supplied text to the source file with administrator
   permission. The shell reads Ubuntu's release file to choose its package
   codename. `dpkg --print-architecture` selects the package architecture.
   `Signed-By` associates the repository with its downloaded signing key.
5. Refresh package metadata and install Docker:

   ```bash
   sudo apt update
   sudo apt install docker-ce docker-ce-cli containerd.io \
     docker-buildx-plugin docker-compose-plugin
   sudo systemctl enable --now docker
   ```

   These packages provide Docker Engine, command-line client, container
   runtime, image builder and Compose. `systemctl enable` configures automatic
   startup; `--now` also starts the service immediately.

Do not paste only part of the repository command. A wrong Ubuntu codename,
architecture or signing-key path can make package verification fail.

`sudo` means “run one command as the system administrator.” It may ask for the
user's password. Do not configure passwordless `sudo`, and do not share the
password with anyone.

## 4. Verify Docker (Ubuntu Terminal)

These are verification commands, not installation:

```bash
systemctl is-active docker
docker --version
docker compose version
sudo docker run --rm hello-world
```

Explanation:

- `systemctl` communicates with the Linux service manager.
- `is-active docker` asks whether the Docker background service is active.
- `docker --version` prints the installed client version.
- `docker compose version` checks the Compose plugin.
- `sudo docker run` asks the Engine to run a test image.
- `--rm` removes the test container after it exits.
- `hello-world` prints a success message if the Engine can run a container.

Illustrative successful output:

```text
active
Docker version ...
Docker Compose version ...
Hello from Docker!
```

The ellipses stand for version-specific output. The validated platform
baseline recorded for this project is Docker Engine 29.10.2 and Docker
Compose 5.8.1. A future package update may show different versions.

The `hello-world` check does not prove that the Weather API has been built or
deployed.

## 5. Project directory and Compose

A project directory groups the Compose file, source code and local settings.
The private `.env` file contains environment values and must not be published.

Where: **Ubuntu Terminal**.

```bash
cd "$PROJECT_PATH"
pwd
ls -la
```

- `cd` changes the current directory.
- `PROJECT_PATH` is a placeholder for your project directory.
- `pwd` prints the current directory.
- `ls` lists directory entries.
- `-l` shows details; `-a` includes hidden files such as `.env`.

Do not paste output containing personal paths or hidden secret values into a
public repository or issue.

To validate Compose without starting containers:

```bash
docker compose config --quiet
```

- `docker compose` invokes Compose.
- `config` parses and validates the YAML and environment substitutions.
- `--quiet` avoids printing the rendered configuration, which may contain
  sensitive values.

If Docker permissions are denied, an authorized administrator may run the
command with `sudo`. Do not change permissions or add broad privileges as a
shortcut.

To list containers after deployment:

```bash
sudo docker compose ps
```

Do not run `docker compose up` in this chapter; service deployment is covered
in later chapters and requires explicit approval.

## 6. Expected results: verified versus illustrative

### Previously recorded project baseline

- Ubuntu Server 26.04.1 Long-Term Support (LTS).
- Docker Engine 29.10.2.
- Docker Compose 5.8.1.
- Docker `hello-world` passed.

These are recorded project results, not output freshly generated by every
student.

### Illustrative

The version lines above are examples of shape. Your installed versions may
differ if packages have been updated.

No screenshots of a sanitized terminal session are included. Do not use a
screenshot containing a private path, IP address, username, access token or
password as public evidence.

## 7. Common errors

| Error | Possible reason | What to check |
|---|---|---|
| `docker: command not found` | CLI not installed or shell PATH is stale | Confirm package installation; open a new terminal |
| `docker: permission denied` | User cannot access Docker socket | Ask the administrator to run the approved command; do not broaden access |
| `docker compose: 'compose' is not a docker command` | Compose plugin missing | Verify the Compose plugin package |
| Docker service is inactive | Daemon not started | Ask the administrator to inspect `systemctl status docker` |
| `hello-world` cannot be pulled | Network or registry access unavailable | Check connectivity and retry later |
| Compose reports missing variable | `.env` absent or variable not defined | Inspect `.env.example`; do not print secret values |
| Compose reports invalid YAML | Indentation or punctuation error | YAML uses spaces; compare with the supplied file |

## 8. Exercises

1. Explain the difference between an image and a container.
2. Draw how `docker compose` relates to Docker Engine and two services.
3. Run only the version checks and record versions in a private class
   worksheet.
4. Run `docker compose config --quiet` and explain why quiet mode is useful
   when configuration contains secrets.

## 9. Knowledge assessment

1. Expand CLI and APT.
2. What does `sudo` do?
3. Why is the Docker group powerful?
4. What does `--rm` do in the test-container command?
5. Does `hello-world` deploy Project 001?
6. What is a Compose file?
7. Why is `.env` excluded from Git?

## 10. PASS/FAIL checkpoint

| Check | PASS evidence |
|---|---|
| Explain image versus container | Correct explanation in your own words |
| Docker service check | `systemctl is-active docker` returns `active` |
| Version checks | Engine and Compose print versions |
| Test container | `Hello from Docker!` appears |
| Compose validation | Quiet validation succeeds without starting services |
| Security | No passwordless `sudo`, private `.env` or private output published |

Overall: **PASS** only when all checks are verified on the intended Ubuntu
server. Mark a check **Pending**, not PASS, if you have not run it.

## Beginner glossary

| Term | Meaning |
|---|---|
| APT | Advanced Package Tool; Ubuntu package manager |
| CLI | Command-Line Interface; text commands for a program |
| Container | Isolated running instance of an image |
| Docker Engine | Background service that runs containers |
| Docker Compose | Tool that manages services from a Compose YAML file |
| Image | Packaged template used to create containers |
| Linux | Family of operating systems; Ubuntu is one distribution |
| Repository | Package source that APT can verify and use |
| SSH | Secure Shell; encrypted remote terminal connection |
| `sudo` | Run an individual command with administrator privileges |
| TLS | Transport Layer Security; protects network communications |
| Volume | Storage that can persist independently of a container |
| VM | Virtual Machine; software-defined computer with its own operating system |
| VS Code | Visual Studio Code; source-code editor |
| HTTPS | Hypertext Transfer Protocol Secure; HTTP protected by TLS |
| YAML | Human-readable configuration format used by Compose |
