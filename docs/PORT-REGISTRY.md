# Port Registry

| Service | Port | Intended access |
|---|---:|---|
| Project 001 Open WebUI | 3001 | Deployed; management interface only |
| Project 001 FastMCP Server | 8001 | Implemented and locally tested; deployment pending; internal service only |
| Project 001 FastAPI Weather Service | 9001 | Deployed and validated; internal service only, no host port |
| Shared Ollama | 11434 | Deployed; restricted management connectivity, never public |

## Future project ranges

| Project | Open WebUI | MCP Server |
|---|---:|---:|
| Project 002 | 3002 | 8002 |
| Project 003 | 3003 | 8003 |
| Project 004 | 3004 | 8004 |

Check for port conflicts before deployment. Do not publish MCP or FastAPI
ports, and restrict access to the shared Ollama endpoint.
