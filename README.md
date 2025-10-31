# Profit - Financial Analysis & Tax Projection

A hybrid Python application that provides financial analysis and tax projection tools through both **HTTP API** and **Model Context Protocol (MCP)** interfaces.

---

## 🎯 Features

- **Tax Refund Projections** - Calculate federal income tax projections from paystub data
- **Multi-Year Support** - 2024, 2025, and 2026 IRS tax brackets
- **Automatic Tax Year Detection** - Uses the appropriate tax year based on filing season
- **Dual Interface** - Access via HTTP API or Claude Desktop (MCP)
- **Comprehensive Logging** - Detailed logs for debugging and monitoring

---

## 🚀 Quick Start

### Prerequisites

- Python 3.13+
- [uv](https://docs.astral.sh/uv/) package manager

### Installation

```bash
# Clone the repository
cd /path/to/profit

# Install dependencies
uv pip install -e .
```

---

## 💻 HTTP API

### Starting the Development Server

```bash
# Recommended: Using make
make dev

# Alternative: Using shell script
./dev.sh

# Manual
uv run python -m profit.servers.http_server
```

**Access:**

- API: http://localhost:8000
- Interactive Docs: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Hot Reload

The development server automatically reloads when you make changes to any file in `src/profit/`. No manual restarts needed!

### Example API Call

```bash
curl -X POST http://localhost:8000/api/project-tax-refund \
  -H "Content-Type: application/json" \
  -d '{
    "gross_pay": 3000.00,
    "federal_tax_withheld": 450.00,
    "pay_period_start": "2024-10-01",
    "pay_period_end": "2024-10-15",
    "pay_frequency": "biweekly",
    "filing_status": "single"
  }'
```

---

## 🔌 MCP Server (Claude Desktop)

### Setup

1. **Update Claude Desktop Config**

   Open: `~/Library/Application Support/Claude/claude_desktop_config.json`

   Add:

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

   ⚠️ **Important:** Update the path to match your actual project location!

2. **Restart Claude Desktop**

   - Quit completely (Cmd+Q)
   - Reopen
   - Look for 🔌 icon - "profit" should be connected

3. **Test It**

   Ask Claude:

   > "I have a paystub with gross pay of $3000, federal tax withheld $450, pay period Oct 1-15, biweekly. I'm single. Project my tax refund."

### Available Tools

#### `project_tax_refund`

Calculate federal tax refund projections from paystub data.

**Parameters:**

- `gross_pay` - Gross income for pay period
- `federal_tax_withheld` - Federal tax withheld
- `pay_period_start` - Start date (YYYY-MM-DD)
- `pay_period_end` - End date (YYYY-MM-DD)
- `pay_frequency` - weekly, biweekly, semi-monthly, monthly
- `filing_status` - single, married_joint, married_separate, head_of_household

See [MCP_SETUP.md](./MCP_SETUP.md) for detailed setup instructions.

---

## 📂 Project Structure

```
profit/
├── src/profit/              # Main application package
│   ├── models/              # Data models (Pydantic)
│   │   └── paystub.py
│   ├── finance/             # Financial calculations
│   │   └── projections.py
│   ├── tax/                 # Tax calculations
│   │   ├── calculators/     # Tax calculation logic
│   │   │   └── federal_income_tax.py
│   │   └── data/            # Tax tables and brackets
│   │       └── federal_brackets.py
│   └── servers/             # Server implementations
│       ├── http_server.py   # FastAPI HTTP server
│       └── mcp_server.py    # MCP server for Claude Desktop
├── tests/                   # Test suite
├── Makefile                 # Development commands
├── dev.sh                   # Dev server script
└── pyproject.toml           # Project configuration
```

---

## 🛠️ Development

### Commands

```bash
make dev          # Start HTTP API with hot reload
make clean        # Clean Python cache
make kill-server  # Free port 8000
make test         # Run tests
make install      # Install dependencies
```

### Development Workflow

1. **Start server:** `make dev`
2. **Edit code:** Make changes to files in `src/profit/`
3. **Auto-reload:** Server detects changes and reloads automatically
4. **Test:** Changes are live immediately

### Common Issues

#### "Address already in use"

```bash
make kill-server
make dev
```

#### Caching Issues

```bash
make clean
make dev
```

#### MCP Connection Failed

See [QUICK_FIX_MCP.md](./QUICK_FIX_MCP.md)

---

## 🧪 Tax Calculation Details

### Supported Tax Years

- **2024** - IRS tax brackets and standard deductions
- **2025** - Updated brackets with inflation adjustments
- **2026** - Projected brackets (subject to change)

### Automatic Tax Year Selection

The system automatically selects the appropriate tax year:

- **Before April 15**: Uses previous year (filing season)
- **After April 15**: Uses current year (planning season)

### Calculation Method

- Uses IRS Publication 17, Line 16 worksheet
- Progressive tax brackets (7 brackets per filing status)
- Standard deduction (no itemized deductions)
- Annualizes income based on pay frequency

### Filing Statuses Supported

- Single
- Married Filing Jointly
- Married Filing Separately
- Head of Household

---

## 📊 Example Output

```
Tax Refund Projection Analysis (2025)
============================================================

PAYSTUB DATA:
- Gross Pay: $3,000.00
- Federal Tax Withheld: $450.00
- Pay Period: 2024-10-01 to 2024-10-15 (15 days)
- Pay Frequency: Biweekly
- Filing Status: Single

ANNUALIZED PROJECTIONS:
- Pay Periods Per Year: 26
- Annualized Gross Income: $78,000.00
- Annualized Federal Withholding: $11,700.00
- Current Withholding Rate: 15.00%

TAX CALCULATION (2025 IRS):
- Standard Deduction: $15,000.00
- Taxable Income: $63,000.00
- Federal Tax Owed: $8,774.00
- Tax Bracket: $48,475 - $103,350
- Marginal Tax Rate: 22.0%
- Effective Tax Rate: 11.25%

============================================================
PROJECTED REFUND: $2,926.00
============================================================
```

---

## 📚 Documentation

- **[QUICK_FIX_MCP.md](./QUICK_FIX_MCP.md)** - Fix MCP connection issues
- **[MCP_SETUP.md](./MCP_SETUP.md)** - Complete MCP setup guide
- **[TEST_HOT_RELOAD.md](./TEST_HOT_RELOAD.md)** - Verify hot reload works

---

## 🔐 Security & Privacy

- No data persistence - calculations are stateless
- No external API calls - all calculations done locally
- No logging of sensitive financial data
- Suitable for local/private deployment only

---

## 🤝 Contributing

This project uses:

- **FastAPI** for HTTP API
- **FastMCP** for Model Context Protocol
- **Pydantic** for data validation
- **uvicorn** for ASGI server
- **uv** for package management

---

## 📝 License

[Add your license here]

---

## 🆘 Support

Having issues?

1. **HTTP API Issues**: See development troubleshooting in README
2. **MCP Issues**: See [QUICK_FIX_MCP.md](./QUICK_FIX_MCP.md)
3. **Caching Issues**: Run `make clean`
4. **Port Issues**: Run `make kill-server`

---

## 🎯 Roadmap

- [ ] State tax calculations
- [ ] Additional tax credits (EITC, CTC, etc.)
- [ ] Self-employment tax
- [ ] Quarterly estimated tax calculator
- [ ] PDF paystub parsing
- [ ] Multi-job scenarios
- [ ] Historical tax year comparisons

---

**Built with ❤️ using FastAPI, FastMCP, and Python**
