# Server Synchronization Guide

This guide ensures the HTTP API and MCP servers stay synchronized as the codebase evolves.

## 🎯 Core Principle

**Both servers must use identical data models and business logic.**

- HTTP Server (`http_server.py`) accepts JSON via REST API
- MCP Server (`mcp_server.py`) accepts dictionaries via MCP protocol
- Both convert inputs → Pydantic models → shared business logic

## 📋 Synchronization Checklist

When making changes, follow this checklist:

### ✅ Adding New Models

- [ ] Create model in `src/profit/models/`
- [ ] Export from `src/profit/models/__init__.py`
- [ ] Update both `http_server.py` and `mcp_server.py` to use the new model
- [ ] Run `make sync-test` to verify consistency

### ✅ Adding New Fields to Existing Models

- [ ] Add field to the Pydantic model
- [ ] Update HTTP endpoint to use the new field
- [ ] Update MCP tool to accept the new field in its dictionary parameter
- [ ] Update docstrings in both servers
- [ ] Update example payloads in both servers
- [ ] Run `make sync-test` to verify

### ✅ Adding New Business Logic

- [ ] Implement logic in `src/profit/finance/` or `src/profit/tax/`
- [ ] Both servers should call the same function
- [ ] Never duplicate calculation logic between servers
- [ ] Run `make sync-test` to verify results are identical

### ✅ Modifying Tax Calculations

- [ ] Update tax data in `src/profit/tax/data/`
- [ ] Update calculators in `src/profit/tax/calculators/`
- [ ] Verify both servers produce identical output
- [ ] Run `make sync-test`

## 🧪 Testing Synchronization

### Quick Test

```bash
make sync-test
```

This runs `test_server_sync.py` which validates:

1. ✅ **Model Consistency** - Both servers use identical Pydantic models
2. ✅ **Calculation Consistency** - Both produce identical results
3. ✅ **Parameter Validation** - Both reject invalid data identically
4. ✅ **Business Logic** - Spouse fields, deductions, etc. work the same

### Expected Output

```
🎉 ALL TESTS PASSED - Servers are synchronized!
```

If you see failures, the servers are out of sync and need fixing!

## 🚀 Running Both Servers

### Development Mode (HTTP Only)

```bash
make dev
```

### Run Both Servers

```bash
make both
```

This starts:

- HTTP API at `http://localhost:8000`
- MCP server logs (for Claude Desktop integration)

## 📝 Parameter Structure

Both servers must accept the same parameter structure:

### HTTP API (JSON)

```bash
curl -X POST http://localhost:8000/api/project-tax-refund \
  -H "Content-Type: application/json" \
  -d '{
    "taxpayer": {
      "filing_status": "married_joint",
      "primary_age_65_or_older": true,
      "primary_blind": false,
      "spouse_age_65_or_older": true,
      "spouse_blind": true
    },
    "paystub": {
      "gross_pay": 5000.00,
      "federal_tax_withheld": 750.00,
      "pay_period_start": "2024-10-01",
      "pay_period_end": "2024-10-15",
      "pay_frequency": "biweekly"
    }
  }'
```

### MCP Tool (Dictionary)

```python
project_tax_refund(
    taxpayer={
        "filing_status": "married_joint",
        "primary_age_65_or_older": true,
        "primary_blind": false,
        "spouse_age_65_or_older": true,
        "spouse_blind": true
    },
    paystub={
        "gross_pay": 5000.00,
        "federal_tax_withheld": 750.00,
        "pay_period_start": "2024-10-01",
        "pay_period_end": "2024-10-15",
        "pay_frequency": "biweekly"
    }
)
```

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      CLIENT LAYER                           │
├─────────────────────────┬───────────────────────────────────┤
│   HTTP API              │   MCP Protocol                    │
│   (JSON via REST)       │   (Dict via stdio)                │
├─────────────────────────┴───────────────────────────────────┤
│                  VALIDATION LAYER                           │
│   TaxRefundRequest(Taxpayer + PaystubData)                 │
│   - Pydantic models ensure type safety                     │
│   - Same validation rules for both servers                 │
├─────────────────────────────────────────────────────────────┤
│                  BUSINESS LOGIC LAYER                       │
│   src/profit/finance/projections.py                        │
│   src/profit/tax/calculators/federal_income_tax.py         │
│   - Shared by both servers                                 │
│   - Single source of truth for calculations                │
├─────────────────────────────────────────────────────────────┤
│                     DATA LAYER                              │
│   src/profit/tax/data/federal_brackets.py                  │
│   - Tax tables, brackets, deductions                       │
│   - Year-based data structure                              │
└─────────────────────────────────────────────────────────────┘
```

## 🔄 Workflow Example

When adding a new tax calculation:

1. **Create shared business logic**

   ```python
   # src/profit/tax/calculators/state_tax.py
   def calculate_state_tax(income, state, filing_status):
       # Implementation
   ```

2. **Update HTTP server**

   ```python
   # src/profit/servers/http_server.py
   @app.post("/api/project-state-tax")
   async def project_state_tax(request: StateTaxRequest):
       result = calculate_state_tax(
           request.income,
           request.state,
           request.taxpayer.filing_status
       )
       return result
   ```

3. **Update MCP server (identical logic)**

   ```python
   # src/profit/servers/mcp_server.py
   @mcp.tool()
   async def project_state_tax(
       income: float,
       state: str,
       taxpayer: Dict[str, Any]
   ):
       taxpayer_obj = Taxpayer(**taxpayer)
       result = calculate_state_tax(
           income,
           state,
           taxpayer_obj.filing_status
       )
       return format_result(result)
   ```

4. **Test synchronization**
   ```bash
   make sync-test
   ```

## ⚠️ Common Pitfalls

### ❌ DON'T: Duplicate business logic

```python
# BAD - Logic in both servers
# http_server.py
def calculate_refund():
    return income - deduction  # Duplicated logic

# mcp_server.py
def calculate_refund():
    return income - deduction  # Duplicated logic
```

### ✅ DO: Share business logic

```python
# GOOD - Logic in shared module
# finance/projections.py
def calculate_refund(income, deduction):
    return income - deduction

# Both servers import and use this function
```

### ❌ DON'T: Different parameter structures

```python
# BAD - HTTP uses nested, MCP uses flat
# http_server.py: accepts {"taxpayer": {...}, "paystub": {...}}
# mcp_server.py: accepts (gross_pay, filing_status, ...)
```

### ✅ DO: Same parameter structures

```python
# GOOD - Both use nested dictionaries
# http_server.py: TaxRefundRequest(taxpayer, paystub)
# mcp_server.py: Dict[taxpayer], Dict[paystub] → same models
```

## 📊 Verification Commands

| Command          | Purpose                             |
| ---------------- | ----------------------------------- |
| `make sync-test` | Run full synchronization test suite |
| `make dev`       | Start HTTP server for testing       |
| `make both`      | Run both servers simultaneously     |
| `make clean`     | Clear cache before testing          |

## 🎓 Best Practices

1. **Always use Pydantic models** for data validation
2. **Keep business logic in shared modules** (`finance/`, `tax/`)
3. **Run `make sync-test` before committing changes**
4. **Update both server docstrings** when changing parameters
5. **Use the same variable names** in both servers
6. **Test edge cases** in both servers

## 🔍 Debugging Sync Issues

If `make sync-test` fails:

1. Check the error message for which test failed
2. Compare the two server implementations
3. Ensure both import from the same shared modules
4. Verify Pydantic model definitions are unchanged
5. Run logging to see where results diverge

## 📚 Related Files

- `src/profit/servers/http_server.py` - HTTP/REST API server
- `src/profit/servers/mcp_server.py` - MCP protocol server
- `src/profit/models/` - Shared Pydantic models
- `src/profit/finance/projections.py` - Shared business logic
- `test_server_sync.py` - Synchronization test suite
- `run_both.sh` - Script to run both servers

---

**Remember**: Any time you modify one server, update the other to match! 🔄
