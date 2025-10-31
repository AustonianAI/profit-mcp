#!/bin/bash

# Run both HTTP and MCP servers simultaneously
# This ensures both servers are active for testing synchronization

echo "🚀 Starting Profit Servers (HTTP + MCP)"
echo "========================================"
echo ""

# Kill any existing servers on port 8000
echo "🧹 Cleaning up existing HTTP server..."
lsof -ti:8000 | xargs kill -9 2>/dev/null || true

# Clean Python cache
echo "🗑️  Clearing Python cache..."
find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true

echo ""
echo "📡 HTTP API Server: http://localhost:8000"
echo "📚 API Docs: http://localhost:8000/docs"
echo "🔌 MCP Server: Running via stdio (for Claude Desktop)"
echo ""
echo "Press Ctrl+C to stop both servers"
echo "========================================"
echo ""

# Start HTTP server in background
uv run python -m profit.servers.http_server &
HTTP_PID=$!

# Give HTTP server time to start
sleep 2

echo ""
echo "✅ HTTP Server started (PID: $HTTP_PID)"
echo ""
echo "📝 To test MCP server, restart Claude Desktop"
echo "   MCP server runs via Claude Desktop integration"
echo ""
echo "Press Ctrl+C to stop the HTTP server"

# Wait for HTTP server or Ctrl+C
wait $HTTP_PID

