# Profit - Financial Analysis MCP + API Server

A hybrid MCP (Model Context Protocol) server and REST API for financial analysis, tax projections, and accounting tools.

## Features

- **Hybrid Architecture**: Works as both an MCP server (for Claude Desktop) and HTTP REST API
- **Tax Refund Projection**: Analyze paystub data to project potential tax refunds
- **Shared Business Logic**: Core calculations used by both MCP and HTTP interfaces
- **Type-Safe**: Built with Pydantic for robust data validation

## Architecture

```
┌─────────────────┐
│  Claude Desktop │
│   (MCP Client)  │
└────────┬────────┘
         │ stdio
         ▼
    ┌─────────┐
    │profit.py│──┐
    └─────────┘  │
                 │    ┌──────────┐
                 ├───▶│finance.py│ (Shared Logic)
                 │    └──────────┘
    ┌─────────┐  │
    │  api.py │──┘
    └────┬────┘
         │ HTTP
         ▼
┌─────────────────┐
│   HTTP Clients  │
│ (curl, browser) │
└─────────────────┘
```

## Installation

### Prerequisites

- Python 3.13 or higher
- `uv` package manager ([installation instructions](https://github.com/astral-sh/uv))

### Setup

1. Clone or navigate to the repository:
```bash
cd /path/to/profit
```

2. Install dependencies:
```bash
uv sync
```

## Usage

### Option 1: MCP Server (Claude Desktop Integration)

#### Configure Claude Desktop

1. Open your Claude Desktop configuration file:
   - macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`
   - Windows: `%APPDATA%\Claude\claude_desktop_config.json`

2. Add the Profit server to `mcpServers`:

```json
{
  "mcpServers": {
    "profit": {
      "command": "uv",
      "args": [
        "--directory",
        "/ABSOLUTE/PATH/TO/profit",
        "run",
        "profit.py"
      ]
    }
  }
}
```

**Important**: Replace `/ABSOLUTE/PATH/TO/profit` with the actual absolute path to this directory.

3. Restart Claude Desktop completely (Cmd+Q on macOS, Quit from system tray on Windows)

#### Using in Claude Desktop

Once configured, you can interact with Profit through Claude:

**Example conversation:**
```
You: I got my paystub. Can you help me project my tax refund?

Claude: I'd be happy to help! I'll need some information from your paystub...

You: My gross pay is $3,000, federal tax withheld is $450, 
     pay period is October 1-15, 2024, and I'm paid biweekly.

Claude: [Uses project_tax_refund tool and provides analysis]
```

### Option 2: HTTP REST API

#### Start the API Server

```bash
# Run with uvicorn directly
uv run api.py

# Or use uvicorn command
uv run uvicorn api:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`

#### Interactive API Documentation

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

#### Example API Requests

**Health Check:**
```bash
curl http://localhost:8000/health
```

**Tax Refund Projection:**
```bash
curl -X POST http://localhost:8000/api/project-tax-refund \
  -H "Content-Type: application/json" \
  -d '{
    "gross_pay": 3000.00,
    "federal_tax_withheld": 450.00,
    "pay_period_start": "2024-10-01",
    "pay_period_end": "2024-10-15",
    "pay_frequency": "biweekly"
  }'
```

**Response:**
```json
{
  "status": "success",
  "message": "Paystub data received and processed (scaffolded)",
  "received_data": {
    "gross_pay": 3000.0,
    "federal_tax_withheld": 450.0,
    "pay_period_start": "2024-10-01",
    "pay_period_end": "2024-10-15",
    "pay_frequency": "biweekly"
  },
  "calculated_values": {
    "pay_period_days": 15,
    "periods_per_year": 26,
    "annualized_gross_income": 78000.0,
    "annualized_federal_withholding": 11700.0,
    "effective_tax_rate_percent": 15.0
  },
  "note": "This is a scaffolded response. Tax refund calculation logic will be implemented in future iterations."
}
```

## Project Structure

```
profit/
├── README.md                 # This file
├── pyproject.toml           # Project dependencies
├── profit.py                # MCP server (stdio transport)
├── api.py                   # FastAPI HTTP server
├── models.py                # Pydantic data models
├── finance.py               # Shared business logic
└── main.py                  # (legacy, can be removed)
```

## API Reference

### PaystubData Model

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `gross_pay` | float | Gross income for pay period | `3000.00` |
| `federal_tax_withheld` | float | Federal tax withheld | `450.00` |
| `pay_period_start` | string | Start date (YYYY-MM-DD) | `"2024-10-01"` |
| `pay_period_end` | string | End date (YYYY-MM-DD) | `"2024-10-15"` |
| `pay_frequency` | string | Payment frequency | `"biweekly"` |

**Valid pay_frequency values:** `"weekly"`, `"biweekly"`, `"semi-monthly"`, `"monthly"`

## Development

### Testing the MCP Server

```bash
# Test using MCP inspector (if installed)
npx @modelcontextprotocol/inspector uv --directory . run profit.py

# Or run directly to test it starts without errors
uv run profit.py
```

### Testing the HTTP API

```bash
# Start the server
uv run api.py

# In another terminal, test with curl
curl http://localhost:8000/health
```

## Troubleshooting

### MCP Server Issues

**Server not showing up in Claude Desktop:**
1. Check your `claude_desktop_config.json` syntax
2. Ensure the path is absolute, not relative
3. Verify `uv` is in your PATH (run `which uv` or `where uv`)
4. Check Claude Desktop logs: `tail -f ~/Library/Logs/Claude/mcp*.log` (macOS)

**Tool calls failing:**
1. Check Claude Desktop logs for errors
2. Test the server independently: `uv run profit.py`
3. Verify all dependencies are installed: `uv sync`

### HTTP API Issues

**Port already in use:**
```bash
# Change the port in api.py or specify when running:
uv run uvicorn api:app --port 8001
```

**Module import errors:**
```bash
# Ensure you're running from the project directory
cd /path/to/profit
uv sync
uv run api.py
```

## Roadmap

- [x] Basic paystub data model
- [x] Scaffolded tax refund projection
- [ ] Actual tax calculation logic (tax brackets, deductions)
- [ ] Support for state taxes
- [ ] YTD (Year-to-Date) analysis
- [ ] Multiple paystub comparison
- [ ] Quarterly estimated tax calculations
- [ ] Additional financial tools (retirement, investment analysis)

## Contributing

This is a work in progress. The current implementation is scaffolded and returns the input parameters with basic calculations. Full tax calculation logic will be implemented in future iterations.

## License

[Add your license here]

## Support

For issues or questions, please [add your support contact information].

