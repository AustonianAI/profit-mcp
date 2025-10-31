.PHONY: dev clean kill-server api mcp test install both sync-test help

# Development server with auto-reload
dev: clean kill-server
	@echo "🚀 Starting Profit API in development mode..."
	@echo "📚 API docs will be at: http://localhost:8000/docs"
	@echo "🔄 Changes will auto-reload\n"
	@uv run python -m profit.servers.http_server

# Clean Python cache files
clean:
	@echo "🧹 Cleaning Python cache..."
	@find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	@find . -type f -name "*.pyc" -delete 2>/dev/null || true
	@find . -type f -name "*.pyo" -delete 2>/dev/null || true
	@find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	@echo "✅ Cache cleaned"

# Kill any process on port 8000
kill-server:
	@echo "🔪 Killing any processes on port 8000..."
	@lsof -ti:8000 | xargs kill -9 2>/dev/null || echo "✅ Port 8000 is free"

# Run API server (production-style)
api: clean kill-server
	@echo "🚀 Starting Profit API..."
	@uv run python -m profit.servers.http_server

# Run MCP server
mcp: clean
	@echo "🚀 Starting Profit MCP server..."
	@uv run python -m profit.servers.mcp_server

# Run both HTTP and MCP servers
both: clean kill-server
	@chmod +x run_both.sh
	@./run_both.sh

# Test server synchronization
sync-test: clean
	@echo "🔄 Testing HTTP and MCP server synchronization..."
	@uv run python test_server_sync.py

# Run tests
test: clean
	@echo "🧪 Running tests..."
	@uv run pytest tests/ -v

# Install dependencies
install:
	@echo "📦 Installing dependencies..."
	@uv pip install -e .

# Show help
help:
	@echo "Profit Development Commands:"
	@echo "  make dev          - Start API in development mode with hot reload"
	@echo "  make api          - Start API in production mode"
	@echo "  make mcp          - Start MCP server"
	@echo "  make both         - Run both HTTP and MCP servers"
	@echo "  make sync-test    - Test that HTTP and MCP servers are synchronized"
	@echo "  make clean        - Clean Python cache files"
	@echo "  make kill-server  - Kill any process on port 8000"
	@echo "  make test         - Run tests"
	@echo "  make install      - Install dependencies"

