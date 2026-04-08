# basecamp-mcp

MCP (Model Context Protocol) server for [Basecamp CLI](https://github.com/basecamp/basecamp-cli).

Exposes Basecamp commands as MCP tools over HTTP or stdio. Shells out to the
`basecamp` CLI binary, so all auth, config, and output formatting is handled
by the CLI.

## Prerequisites

- [Basecamp CLI](https://github.com/basecamp/basecamp-cli) installed and authenticated (`basecamp auth login`)
- Python 3.11+

## Install & Run

```bash
# With uv (recommended)
uvx basecamp-mcp

# Or install from source
uv pip install -e .
basecamp-mcp
```

## Usage

```bash
basecamp-mcp                      # HTTP (Streamable HTTP) on :8818
basecamp-mcp --port 9000          # HTTP on custom port
basecamp-mcp --stdio              # stdio transport (for local Claude Code)
```

## Configure in Claude Code

**HTTP mode** (persistent server):
```json
{
  "mcpServers": {
    "basecamp": {
      "url": "http://localhost:8818/mcp"
    }
  }
}
```

**Stdio mode** (Claude Code spawns the process):
```json
{
  "mcpServers": {
    "basecamp": {
      "command": "uvx",
      "args": ["basecamp-mcp", "--stdio"]
    }
  }
}
```

## Environment Variables

| Variable | Default | Description |
|---|---|---|
| `BASECAMP_BINARY` | `basecamp` | Path to the basecamp CLI binary |

## Available Tools

All tools shell out to `basecamp --agent <command> [args]`. Key tools:

| Tool | CLI Equivalent |
|---|---|
| `basecamp_projects_list` | `basecamp projects list` |
| `basecamp_todos_list` | `basecamp todos list` |
| `basecamp_todos_create` | `basecamp todos create` |
| `basecamp_todos_complete` | `basecamp todos complete` |
| `basecamp_messages_list` | `basecamp messages list` |
| `basecamp_messages_create` | `basecamp messages create` |
| `basecamp_search` | `basecamp search` |
| `basecamp_chat_post` | `basecamp chat post` |
| `basecamp_cards_list` | `basecamp cards list` |
| `basecamp_people_list` | `basecamp people list` |
| `basecamp_me` | `basecamp me` |
| `basecamp_api` | `basecamp api` |
| ... and ~40 more | |

## License

MIT
