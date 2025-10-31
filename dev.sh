#!/bin/bash

# Profit Development Server Startup Script
# This script ensures a clean development environment with hot reload

set -e

echo "🧹 Cleaning Python cache..."
find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
find . -type f -name "*.pyc" -delete 2>/dev/null || true
find . -type f -name "*.pyo" -delete 2>/dev/null || true

echo "🔪 Killing any existing processes on port 8000..."
lsof -ti:8000 | xargs kill -9 2>/dev/null || echo "✅ Port 8000 is free"

echo "🚀 Starting Profit API with hot reload..."
echo "📝 API docs will be at: http://localhost:8000/docs"
echo "🔄 Changes will auto-reload"
echo ""

# Start the server using Python module
uv run python -m profit.servers.http_server

