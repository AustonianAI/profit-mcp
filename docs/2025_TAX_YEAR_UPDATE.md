# 2025 Tax Year Implementation - Summary

## Overview

Successfully added 2025 IRS tax brackets to the Profit tax calculation system with automatic year detection. The system now intelligently selects the appropriate tax year based on the current date.

## What Was Added

### 1. 2025 Tax Data in `tax_tables.py`

**New Standard Deductions (2025):**

- Single: **$15,000** (up from $14,600 in 2024, +$400)
- Married Filing Jointly: **$30,000** (up from $29,200 in 2024, +$800)
- Married Filing Separately: **$15,000** (up from $14,600 in 2024, +$400)
- Head of Household: **$22,500** (up from $21,900 in 2024, +$600)

**2025 Tax Brackets (from provided IRS table):**

| Rate | Single              | Married Joint       | Married Separate    | Head of Household   |
| ---- | ------------------- | ------------------- | ------------------- | ------------------- |
| 10%  | $0 - $11,925        | $0 - $23,850        | $0 - $11,925        | $0 - $17,000        |
| 12%  | $11,926 - $48,475   | $23,851 - $96,950   | $11,926 - $48,475   | $17,001 - $64,850   |
| 22%  | $48,476 - $103,350  | $96,951 - $206,700  | $48,476 - $103,350  | $64,851 - $103,350  |
| 24%  | $103,351 - $197,300 | $206,701 - $394,600 | $103,351 - $197,300 | $103,351 - $197,300 |
| 32%  | $197,301 - $250,525 | $394,601 - $501,050 | $197,301 - $250,525 | $197,301 - $250,500 |
| 35%  | $250,526 - $626,350 | $501,051 - $751,600 | $250,526 - $375,800 | $250,501 - $626,350 |
| 37%  | Over $626,350       | Over $751,600       | Over $375,800       | Over $626,350       |

### 2. Automatic Tax Year Detection

**New Function: `get_current_tax_year()`**

Intelligently determines the appropriate tax year based on the current date:

- **January 1 - April 15**: Uses **previous year** (people are filing for last year)
- **April 16 - December 31**: Uses **current year** (people are planning for current year)

**Example:**

- Date: March 1, 2025 → Tax Year: **2024** (still filing 2024 taxes)
- Date: May 1, 2025 → Tax Year: **2025** (planning for 2025 taxes)
- Date: October 31, 2025 → Tax Year: **2025** (your current date)

### 3. Updated Functions

All calculation functions now auto-detect the tax year:

- `get_tax_brackets(filing_status, year=None)` - auto-detects if year not provided
- `get_standard_deduction(filing_status, year=None)` - auto-detects if year not provided
- `calculate_taxable_income(...)` - uses auto-detection
- `calculate_federal_tax(...)` - uses auto-detection
- `calculate_tax_projection(...)` - uses auto-detection

Users can still override by explicitly passing `year=2024` or `year=2025`.

### 4. Helper Function for Subtraction Amounts

**New: `calculate_bracket_subtraction()`**

Automatically calculates the subtraction amounts for the IRS Line 16 formula from just the bracket ranges and rates. This makes adding future years even easier - you just need to provide the bracket thresholds and rates!

## Real-World Impact Example

**Scenario:** $78,000 annual income, Single filer, $11,700 withheld

### 2024 Calculation:

- Standard Deduction: $14,600
- Taxable Income: $63,400
- Federal Tax: $9,001
- **Refund: $2,699**

### 2025 Calculation:

- Standard Deduction: $15,000
- Taxable Income: $63,000
- Federal Tax: $8,774
- **Refund: $2,926**

**Benefit:** $227 more refund in 2025 due to higher standard deduction!

## Testing

### 2024 Tests (`test_tax_calculations.py`)

✅ All 6 tests passing with 2024 brackets

- Basic calculation
- All filing statuses
- High income, low income
- Edge cases

### 2025 Tests (`test_2025_tax_year.py`)

✅ All 4 new tests passing

- Auto-detection verification
- 2024 vs 2025 comparison
- All 2025 filing statuses
- High income in 2025 brackets

## Usage

### Automatic (Recommended)

```python
# System auto-detects appropriate tax year
from models import PaystubData
from finance import calculate_tax_refund_projection

paystub = PaystubData(
    gross_pay=3000.00,
    federal_tax_withheld=450.00,
    pay_period_start="2024-10-01",
    pay_period_end="2024-10-15",
    pay_frequency="biweekly",
    filing_status="single"
)

result = calculate_tax_refund_projection(paystub)
# Uses 2025 brackets (current date is Oct 31, 2025)
```

### Manual Override

```python
from tax_calculator import calculate_tax_projection

# Force 2024 brackets
result = calculate_tax_projection(
    annual_gross=78000,
    annual_withheld=11700,
    filing_status="single",
    year=2024  # Explicit year
)

# Force 2025 brackets
result = calculate_tax_projection(
    annual_gross=78000,
    annual_withheld=11700,
    filing_status="single",
    year=2025  # Explicit year
)
```

### MCP/API Usage

Both interfaces automatically use the correct tax year:

**MCP (Claude Desktop):**

```
User: "I got my paystub: $3000 gross, $450 withheld, biweekly, single"
→ Uses 2025 brackets automatically
→ Shows "Tax Year: 2025" in assumptions
```

**HTTP API:**

```bash
curl -X POST http://localhost:8000/api/project-tax-refund \
  -H "Content-Type: application/json" \
  -d '{"gross_pay": 3000, "federal_tax_withheld": 450, ...}'
# Returns projection using 2025 brackets
```

## Future Years

To add 2026 (or any future year):

1. Open `tax_tables.py`
2. Copy the 2025 structure
3. Update the year key to `2026:`
4. Update the standard deductions
5. Update the bracket thresholds and rates
6. That's it! The system handles the rest automatically

**Example snippet:**

```python
TAX_DATA = {
    2024: { ... },
    2025: { ... },
    2026: {  # Just add here!
        "standard_deductions": {
            "single": 15_400,  # Update values
            "married_joint": 30_800,
            # ...
        },
        "brackets": {
            "single": calculate_bracket_subtraction([
                {"min": 0, "max": 12_200, "rate": 0.10},
                # ... more brackets
            ]),
            # ... other filing statuses
        }
    }
}
```

## Technical Details

### Bracket Subtraction Calculation

The `calculate_bracket_subtraction()` function uses the cumulative tax method:

```
For each bracket:
  subtraction = (bracket_min × rate) - cumulative_tax_at_previous_bracket_end
```

This ensures the IRS Line 16 formula `(income × rate) - subtraction` produces the correct progressive tax amount.

### Fallback Behavior

If a future year is requested but not available:

- Falls back to the most recent year available
- Logs a warning
- Continues calculation (better than crashing!)

## Files Modified

1. **`tax_tables.py`** - Added 2025 data, auto-detection, helper function
2. **`tax_calculator.py`** - Updated to use auto-detection
3. **`finance.py`** - Uses dynamic tax year in assumptions
4. **`profit.py`** - Shows dynamic tax year in output
5. **`test_tax_calculations.py`** - Updated to explicitly test 2024
6. **`test_2025_tax_year.py`** - NEW: Comprehensive 2025 tests

## Summary

✅ 2025 tax brackets fully implemented  
✅ Automatic year detection working  
✅ All tests passing (2024 and 2025)  
✅ Year-based structure makes future updates easy  
✅ Both MCP and HTTP API use correct year automatically  
✅ Users can override year if needed

The system is production-ready and will automatically use 2025 brackets for tax projections!
