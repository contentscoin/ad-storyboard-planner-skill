# Ad Storyboard Planner - MCP Power

A Model Context Protocol (MCP) server that exposes the ad-storyboard-planner tools
via JSON-RPC 2.0 over stdio. Designed for integration with Kiro and Claude Desktop.

## Setup

### Prerequisites

- Python 3.9+
- This repository cloned locally

### Running the server

```bash
# From the repository root:
python -m mcp_server
```

The server reads JSON-RPC 2.0 messages (one per line) from stdin and writes
responses to stdout. Logs go to stderr.

### Kiro Configuration

Add the following to your Kiro power configuration:

```json
{
  "mcpServers": {
    "ad-storyboard-planner": {
      "command": "python",
      "args": ["-m", "mcp_server"],
      "cwd": "/path/to/ad-storyboard-planner-skill"
    }
  }
}
```

### Claude Desktop Configuration

Add to `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "ad-storyboard-planner": {
      "command": "python",
      "args": ["-m", "mcp_server"],
      "cwd": "/path/to/ad-storyboard-planner-skill"
    }
  }
}
```

## Available Tools

### normalize_contract

Normalize a storyboard contract JSON, enforcing 6-beat structure and required fields.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| contract | object | Yes | Raw storyboard contract to normalize |
| agent_routing | object | No | Optional agent routing decision to attach |

**Returns:** Normalized contract object.

---

### build_task

Render a task prompt from a brief JSON, suitable for LLM submission.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| brief | object | Yes | Brief JSON to render as a task prompt |

**Returns:** Task prompt string.

---

### validate_contract

Validate a contract for production readiness.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| contract | object | Yes | Contract to validate for production readiness |

**Returns:** Object with `ready` (boolean), `issues` (string array), and `beats` (array).

---

### run_harness

Run the full validation harness on a brief/contract.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| brief | object | Yes | Brief or contract to run through the harness |
| options | object | No | Optional harness configuration options |

**Returns:** Object with `stages`, `all_passed`, and `summary`.

---

### production_plan

Generate a production plan from a normalized storyboard contract.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| contract | object | Yes | Normalized contract for production planning |

**Returns:** Array of production stage objects.

---

### route_agent

Derive routing requirements from a brief and select the best agent.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| brief | object | Yes | Brief to derive routing requirements from |

**Returns:** Object with `requirements` and `decision`.

---

### plan_series

Plan a multi-episode series from a base brief.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| brief | object | Yes | Base brief for the series |
| episode_count | integer | Yes | Number of episodes to plan (minimum: 1) |

**Returns:** Array of per-episode brief variants.

## Protocol Details

The server implements the Model Context Protocol using JSON-RPC 2.0 over stdio:

- **Transport:** stdin/stdout (one JSON message per line)
- **Protocol version:** 2024-11-05
- **Methods:** `initialize`, `tools/list`, `tools/call`
- **Notifications:** `notifications/initialized` (acknowledged, no response)

### Example Session

```
-> {"jsonrpc":"2.0","id":1,"method":"initialize","params":{"clientInfo":{"name":"test"}}}
<- {"jsonrpc":"2.0","id":1,"result":{"protocolVersion":"2024-11-05","capabilities":{"tools":{}},"serverInfo":{"name":"ad-storyboard-planner-mcp","version":"0.2.0"}}}

-> {"jsonrpc":"2.0","method":"notifications/initialized","params":{}}

-> {"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}
<- {"jsonrpc":"2.0","id":2,"result":{"tools":[...]}}

-> {"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"build_task","arguments":{"brief":{"brand":"TestBrand","product":"Widget","goal":"awareness"}}}}
<- {"jsonrpc":"2.0","id":3,"result":{"content":[{"type":"text","text":"..."}],"isError":false}}
```
