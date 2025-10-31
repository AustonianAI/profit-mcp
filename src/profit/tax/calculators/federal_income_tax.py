"""
Federal Income Tax Calculator.
Implements IRS Line 16 tax computation using progressive tax brackets.
"""

from typing import Dict, Any, Tuple, TYPE_CHECKING
from profit.tax.data.federal_brackets import get_tax_brackets, get_standard_deduction, get_current_tax_year
import logging

if TYPE_CHECKING:
    from profit.models.taxpayer import Taxpayer

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')


def calculate_taxable_income(
    gross_income: float,
    taxpayer: 'Taxpayer',
    year: int = None
) -> float:
    """
    Calculate taxable income by subtracting standard deduction from gross income.

    Args:
        gross_income: Annual gross income
        taxpayer: Taxpayer object containing filing status and characteristics
        year: Tax year (default: auto-detect based on current date)

    Returns:
        Taxable income (0 if below standard deduction)
    """
    if year is None:
        year = get_current_tax_year()

    logger.info(
        f"Calculating Taxable Income: gross_income=${gross_income:,.2f}, filing_status='{taxpayer.filing_status}', year={year}")
    standard_deduction = get_standard_deduction(taxpayer, year)
    logger.debug(f"Retrieved standard deduction: ${standard_deduction:,.2f}")
    taxable_income = gross_income - standard_deduction
    logger.info(
        f"Taxable Income Calculation: ${gross_income:,.2f} - ${standard_deduction:,.2f} = ${taxable_income:,.2f}")

    final_taxable = max(0, taxable_income)
    if final_taxable == 0 and taxable_income < 0:
        logger.info(f"Taxable income was negative (${taxable_income:,.2f}), setting to $0.00")

    return final_taxable


def calculate_federal_tax(
    taxable_income: float,
    taxpayer: 'Taxpayer',
    year: int = None
) -> Dict[str, Any]:
    """
    Calculate federal income tax using IRS Line 16 worksheet method.

    Uses the progressive tax bracket formula:
    Tax = (Taxable Income × Rate) - Subtraction Amount

    Args:
        taxable_income: Income after deductions
        taxpayer: Taxpayer object containing filing status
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
        logger.info("Taxable income is zero or negative, no tax owed")
        return {
            "tax_owed": 0.0,
            "bracket_used": "Below taxable threshold",
            "marginal_rate": 0.0,
        }

    filing_status = taxpayer.filing_status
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
    taxpayer: 'Taxpayer',
    year: int = None
) -> Dict[str, Any]:
    """
    Calculate complete tax projection including refund or amount owed.

    Args:
        annual_gross: Annualized gross income
        annual_withheld: Annualized federal tax withheld
        taxpayer: Taxpayer object containing filing status and characteristics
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

    logger.info(
        f"Starting tax projection: annual_gross=${annual_gross:,.2f}, annual_withheld=${annual_withheld:,.2f}, filing_status={taxpayer.filing_status}, year={year}")

    # Get taxpayer characteristics for logging
    primary_count, spouse_count = taxpayer.get_additional_deduction_count()
    if primary_count > 0 or spouse_count > 0:
        logger.info(
            f"Taxpayer characteristics: primary_qualifications={primary_count}, spouse_qualifications={spouse_count}")

    # Log dependents if any
    if taxpayer.qualifying_children > 0 or taxpayer.other_dependents > 0:
        logger.info(
            f"Dependents: qualifying_children={taxpayer.qualifying_children}, other_dependents={taxpayer.other_dependents}")

    # Calculate taxable income
    standard_deduction = get_standard_deduction(taxpayer, year)
    taxable_income = calculate_taxable_income(annual_gross, taxpayer, year)

    # Calculate federal tax before credits
    tax_result = calculate_federal_tax(taxable_income, taxpayer, year)
    tax_before_credits = tax_result["tax_owed"]

    # Apply tax credits
    from profit.tax.data.federal_brackets import TAX_DATA
    tax_data = TAX_DATA.get(year, {})
    credits = tax_data.get("tax_credits", {})

    child_tax_credit_per_child = credits.get("child_tax_credit", 0)
    other_dependent_credit_per_dependent = credits.get("other_dependent_credit", 0)

    total_child_tax_credit = taxpayer.qualifying_children * child_tax_credit_per_child
    total_other_dependent_credit = taxpayer.other_dependents * other_dependent_credit_per_dependent
    total_credits = total_child_tax_credit + total_other_dependent_credit

    if total_credits > 0:
        logger.info(
            f"Tax credits: child_tax_credit=${total_child_tax_credit:,.2f}, other_dependent_credit=${total_other_dependent_credit:,.2f}, total=${total_credits:,.2f}")

    # Tax owed after credits (cannot go below zero for non-refundable portion)
    tax_owed = max(0, tax_before_credits - total_credits)

    # Calculate refund or amount owed
    # Positive = refund, Negative = owed
    refund_or_owed = annual_withheld - tax_owed

    # Calculate effective tax rate (actual tax / gross income)
    effective_rate = (tax_owed / annual_gross * 100) if annual_gross > 0 else 0

    logger.info(
        f"Tax projection complete: tax_before_credits=${tax_before_credits:,.2f}, tax_after_credits=${tax_owed:,.2f}, refund_or_owed=${refund_or_owed:,.2f}")

    return {
        "annual_gross_income": round(annual_gross, 2),
        "standard_deduction": round(standard_deduction, 2),
        "taxable_income": round(taxable_income, 2),
        "tax_before_credits": round(tax_before_credits, 2),
        "tax_credits": {
            "child_tax_credit": round(total_child_tax_credit, 2),
            "other_dependent_credit": round(total_other_dependent_credit, 2),
            "total_credits": round(total_credits, 2),
        },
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
