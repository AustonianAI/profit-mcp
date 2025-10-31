"""
Federal Income Tax Calculator.
Implements IRS Line 16 tax computation using progressive tax brackets.
"""

from typing import Dict, Any, Tuple
from profit.tax.data.federal_brackets import get_tax_brackets, get_standard_deduction, get_current_tax_year


def calculate_taxable_income(
    gross_income: float,
    filing_status: str,
    year: int = None
) -> float:
    """
    Calculate taxable income by subtracting standard deduction from gross income.

    Args:
        gross_income: Annual gross income
        filing_status: Filing status for standard deduction lookup
        year: Tax year (default: auto-detect based on current date)

    Returns:
        Taxable income (0 if below standard deduction)
    """
    if year is None:
        year = get_current_tax_year()

    standard_deduction = get_standard_deduction(filing_status, year)
    taxable_income = gross_income - standard_deduction

    # Taxable income cannot be negative
    return max(0, taxable_income)


def calculate_federal_tax(
    taxable_income: float,
    filing_status: str,
    year: int = None
) -> Dict[str, Any]:
    """
    Calculate federal income tax using IRS Line 16 worksheet method.

    Uses the progressive tax bracket formula:
    Tax = (Taxable Income × Rate) - Subtraction Amount

    Args:
        taxable_income: Income after deductions
        filing_status: Filing status for bracket lookup
        year: Tax year (default: auto-detect based on current date)

    Returns:
        Dictionary containing:
        - tax_owed: Calculated federal tax
        - bracket_used: The tax bracket applied
        - marginal_rate: The marginal tax rate (as percentage)
    """
    if year is None:
        year = get_current_tax_year()

    if taxable_income <= 0:
        return {
            "tax_owed": 0.0,
            "bracket_used": "Below taxable threshold",
            "marginal_rate": 0.0,
        }

    brackets = get_tax_brackets(filing_status, year)

    # Find the appropriate bracket
    for bracket in brackets:
        if bracket["min"] <= taxable_income <= bracket["max"]:
            # Apply the Line 16 formula: (income × rate) - subtraction
            tax_owed = (taxable_income * bracket["rate"]) - bracket["subtraction"]

            return {
                "tax_owed": max(0, round(tax_owed, 2)),
                "bracket_used": f"${bracket['min']:,} - ${bracket['max']:,}" if bracket['max'] != float('inf') else f"Over ${bracket['min']:,}",
                "marginal_rate": round(bracket["rate"] * 100, 1),
            }

    # If no bracket found, use the highest bracket (shouldn't happen with inf max)
    highest_bracket = brackets[-1]
    tax_owed = (taxable_income * highest_bracket["rate"]) - highest_bracket["subtraction"]

    return {
        "tax_owed": max(0, round(tax_owed, 2)),
        "bracket_used": f"Over ${highest_bracket['min']:,}",
        "marginal_rate": round(highest_bracket["rate"] * 100, 1),
    }


def calculate_tax_projection(
    annual_gross: float,
    annual_withheld: float,
    filing_status: str,
    year: int = None
) -> Dict[str, Any]:
    """
    Calculate complete tax projection including refund or amount owed.

    Args:
        annual_gross: Annualized gross income
        annual_withheld: Annualized federal tax withheld
        filing_status: Filing status
        year: Tax year (default: auto-detect based on current date)

    Returns:
        Dictionary containing complete tax analysis:
        - annual_gross_income
        - standard_deduction
        - taxable_income
        - federal_tax_owed
        - total_withheld
        - refund_or_owed (positive = refund, negative = owed)
        - effective_tax_rate
        - marginal_tax_rate
        - tax_bracket
        - tax_year (the year used for calculations)
    """
    if year is None:
        year = get_current_tax_year()

    # Calculate taxable income
    standard_deduction = get_standard_deduction(filing_status, year)
    taxable_income = calculate_taxable_income(annual_gross, filing_status, year)

    # Calculate federal tax
    tax_result = calculate_federal_tax(taxable_income, filing_status, year)
    tax_owed = tax_result["tax_owed"]

    # Calculate refund or amount owed
    # Positive = refund, Negative = owed
    refund_or_owed = annual_withheld - tax_owed

    # Calculate effective tax rate (actual tax / gross income)
    effective_rate = (tax_owed / annual_gross * 100) if annual_gross > 0 else 0

    return {
        "annual_gross_income": round(annual_gross, 2),
        "standard_deduction": round(standard_deduction, 2),
        "taxable_income": round(taxable_income, 2),
        "federal_tax_owed": round(tax_owed, 2),
        "total_withheld": round(annual_withheld, 2),
        "refund_or_owed": round(refund_or_owed, 2),
        "effective_tax_rate": round(effective_rate, 2),
        "marginal_tax_rate": tax_result["marginal_rate"],
        "tax_bracket": tax_result["bracket_used"],
        "tax_year": year,
    }


def format_refund_status(refund_or_owed: float) -> Tuple[str, str]:
    """
    Format the refund/owed status for display.

    Args:
        refund_or_owed: Amount (positive = refund, negative = owed)

    Returns:
        Tuple of (status_text, amount_text)
    """
    if refund_or_owed > 0:
        return ("PROJECTED REFUND", f"${refund_or_owed:,.2f}")
    elif refund_or_owed < 0:
        return ("PROJECTED AMOUNT OWED", f"${abs(refund_or_owed):,.2f}")
    else:
        return ("BREAK EVEN", "$0.00")
