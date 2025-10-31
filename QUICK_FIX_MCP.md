# 🔧 Quick Fix for MCP Connection

## Problem

Your Claude Desktop MCP configuration is pointing to the old `profit.py` file which no longer exists.

## Solution

### Step 1: Update Claude Desktop Config

**Open this file:**

```
~/Library/Application Support/Claude/claude_desktop_config.json
```

**Replace the `profit` server configuration with:**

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

### Step 2: Restart Claude Desktop

1. Quit Claude Desktop completely (Cmd+Q)
2. Reopen Claude Desktop
3. Look for the 🔌 icon in the bottom right
4. The "profit" server should now show as connected (green)

---

## What Changed

### Old Configuration (Broken)

```json
{
  "command": "/Users/austin/.local/bin/uv",
  "args": [
    "--directory",
    "/Users/austin/Desktop/Projects/profit-mcp/profit",
    "run",
    "profit.py"  ❌ This file was deleted
  ]
}
```

### New Configuration (Working)

```json
{
  "command": "uv",
  "args": [
    "--directory",
    "/Users/austin/Desktop/Projects/profit-mcp/profit",
    "run",
    "profit-mcp"  ✅ Uses the entry point from pyproject.toml
  ]
}
```

---

## Why This Works

1. **`profit-mcp`** is a command defined in `pyproject.toml`:

   ```toml
   [project.scripts]
   profit-mcp = "profit.servers.mcp_server:main"
   ```

2. This points to the new location: `src/profit/servers/mcp_server.py`

3. All imports have been fixed to use the new package structure

---

## Verify It's Working

After restarting Claude Desktop:

1. Click the 🔌 icon
2. You should see "profit" with a green indicator
3. Try asking Claude:

   > "I have a paystub with gross pay of $3000, federal tax withheld $450, pay period Oct 1-15, biweekly. I'm single. Project my tax refund."

4. Claude should use the `project_tax_refund` tool and show you a detailed analysis!

---

## Still Not Working?

### Check the Path

Make sure the directory path matches your actual project location:

```bash
# Find your actual path
cd ~/Desktop/Projects/profit-mcp/profit
pwd
```

Use that full path in the `--directory` argument.

### Test Locally

```bash
cd /Users/austin/Desktop/Projects/profit-mcp/profit
uv run profit-mcp
```

Should start without Python import errors (it will wait for input, which is normal - press Ctrl+C to exit).

### View Logs

In Claude Desktop:

1. Click the 🔌 icon
2. Click "Open Logs Folder"
3. Look for `mcp-server-profit.log`
4. Check for error messages

---

## Summary

✅ **Fixed**: Updated MCP server imports to use new package structure  
✅ **Fixed**: Created proper entry point in `pyproject.toml`  
✅ **Todo**: Update your Claude Desktop config to use `profit-mcp` instead of `profit.py`  
✅ **Todo**: Restart Claude Desktop

That's it! 🎉
