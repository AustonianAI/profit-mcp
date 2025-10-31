# 🔌 MCP Server Setup for Claude Desktop

## Configuration

Add this to your Claude Desktop config file:

### Location of Config File

**macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`

**Windows**: `%APPDATA%\Claude\claude_desktop_config.json`

**Linux**: `~/.config/Claude/claude_desktop_config.json`

---

## Configuration JSON

Open the config file and add the `profit` server:

```json
{
  "mcpServers": {
    "profit": {
      "command": "uv",
      "args": [
        "--directory",
        "/Users/austin/Desktop/Projects/profit-mcp/profit",
        "run",
        "profit-mcp"
      ]
    }
  }
}
```

**Important:** Replace `/Users/austin/Desktop/Projects/profit-mcp/profit` with your actual project path if different.

---

## Alternative Configuration (Direct Python Module)

If the above doesn't work, try this alternative:

```json
{
  "mcpServers": {
    "profit": {
      "command": "uv",
      "args": [
        "--directory",
        "/Users/austin/Desktop/Projects/profit-mcp/profit",
        "run",
        "python",
        "-m",
        "profit.servers.mcp_server"
      ]
    }
  }
}
```

---

## Verify Setup

### 1. Test MCP Server Locally

From your project root, test that the MCP server can start:

```bash
cd /Users/austin/Desktop/Projects/profit-mcp/profit
uv run profit-mcp
```

You should see the server start without errors. Press `Ctrl+C` to stop.

### 2. Alternative Test

```bash
cd /Users/austin/Desktop/Projects/profit-mcp/profit
uv run python -m profit.servers.mcp_server
```

### 3. Restart Claude Desktop

After updating the config:

1. Quit Claude Desktop completely (Cmd+Q on Mac)
2. Reopen Claude Desktop
3. Look for the 🔌 icon in the bottom right
4. Click it to see if "profit" appears in the list

---

## What the Configuration Does

- **`command: "uv"`** - Uses the `uv` Python package runner
- **`--directory`** - Sets the working directory to your project
- **`run`** - Tells `uv` to run a command
- **`profit-mcp`** - The entry point defined in `pyproject.toml` that starts the MCP server

---

## Available Tools

Once connected, Claude will have access to:

### `project_tax_refund`

Calculate tax refund projections from paystub data.

**Parameters:**

- `gross_pay` (required) - Gross income for pay period
- `federal_tax_withheld` (required) - Federal tax withheld
- `pay_period_start` (required) - Start date (YYYY-MM-DD)
- `pay_period_end` (required) - End date (YYYY-MM-DD)
- `pay_frequency` (required) - weekly, biweekly, semi-monthly, or monthly
- `filing_status` (optional) - single, married_joint, married_separate, head_of_household (default: single)

**Example usage in Claude:**

> "I got my paystub. Gross pay is $3000, federal tax withheld is $450, pay period is Oct 1-15, 2024, and I'm paid biweekly. I'm single. Can you project my tax refund?"

---

## Troubleshooting

### Server Shows "failed" or "disconnected"

1. **Check the path** - Make sure the `--directory` path is correct
2. **Test locally first** - Run `uv run profit-mcp` to see actual error
3. **Check dependencies** - Run `uv sync` to ensure all packages installed
4. **View logs** - Click "Open Logs Folder" in Claude Desktop MCP settings

### Common Errors

**"Module not found"**

```bash
# Solution: Install the package in development mode
cd /Users/austin/Desktop/Projects/profit-mcp/profit
uv pip install -e .
```

**"profit-mcp: command not found"**

```bash
# Solution: Verify entry point is configured
grep "profit-mcp" pyproject.toml

# Should show:
# profit-mcp = "profit.servers.mcp_server:main"
```

**Import errors**

```bash
# Solution: Clear cache and reinstall
make clean
uv pip install -e .
```

### Viewing MCP Server Logs

Claude Desktop logs MCP server output. To view:

1. Open Claude Desktop
2. Go to Settings → Developer
3. Click "Open Logs Folder"
4. Look for `mcp-server-profit.log`

---

## Testing the Tool

Once connected, try this in Claude Desktop:

> "I have a paystub with gross pay of $5000, federal tax withheld of $750, pay period November 1-15, 2024, biweekly pay, and I'm married filing jointly. What's my projected tax refund?"

Claude should use the `project_tax_refund` tool and return a detailed analysis.

---

## Development Workflow

### Making Changes to MCP Server

1. Edit `src/profit/servers/mcp_server.py`
2. Save changes
3. Restart Claude Desktop (Cmd+Q then reopen)
4. Changes take effect immediately

### Testing Changes Locally

```bash
# Test the MCP server in stdio mode
uv run profit-mcp

# Or use the direct Python command
uv run python -m profit.servers.mcp_server
```

---

## What's Different from HTTP API

| Feature           | HTTP API         | MCP Server                     |
| ----------------- | ---------------- | ------------------------------ |
| **Purpose**       | Direct API calls | Claude Desktop integration     |
| **Transport**     | HTTP/REST        | stdio (standard input/output)  |
| **Start Command** | `make dev`       | Auto-started by Claude Desktop |
| **Port**          | 8000             | N/A (no network)               |
| **Hot Reload**    | Yes              | No (restart Claude Desktop)    |
| **Access**        | `curl`, browsers | Claude Desktop only            |

---

## Next Steps

1. Update your Claude Desktop config with the correct path
2. Restart Claude Desktop
3. Check that the 🔌 icon shows "profit" connected
4. Try asking Claude to calculate a tax refund!

---

## Need Help?

If you're still having issues:

1. Check that `uv` is installed: `which uv`
2. Verify project installs: `cd /path/to/profit && uv pip install -e .`
3. Test MCP server runs: `uv run profit-mcp`
4. Check Claude Desktop logs for specific errors

**Happy calculating! 🧮**
