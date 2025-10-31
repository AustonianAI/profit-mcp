"""
Core financial analysis and calculation functions.
Shared business logic used by both MCP and HTTP interfaces.
"""

from profit.models.paystub import PaystubData
from datetime import datetime
from profit.tax.calculators.federal_income_tax import calculate_tax_projection, format_refund_status
from profit.tax.data.federal_brackets import get_standard_deduction
import logging

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')


def calculate_tax_refund_projection(paystub_data: PaystubData) -> dict:
    """
    Calculate a tax refund projection based on paystub data.

    Uses 2024 IRS tax brackets and standard deductions to calculate:
    - Federal income tax liability
    - Projected annual withholding
    - Expected refund or amount owed

    Args:
        paystub_data: PaystubData model containing paystub information

    Returns:
        Dictionary containing the complete tax analysis
    """

    # Calculate some basic derived values
    pay_period_days = _calculate_days_between(
        paystub_data.pay_period_start,
        paystub_data.pay_period_end
    )

    # Calculate annualized values based on pay frequency
    periods_per_year = {
        "weekly": 52,
        "biweekly": 26,
        "semi-monthly": 24,
        "monthly": 12
    }

    periods = periods_per_year[paystub_data.pay_frequency]
    annual_gross = paystub_data.gross_pay * periods
    annual_federal_withheld = paystub_data.federal_tax_withheld * periods

    # Calculate effective withholding rate
    effective_withholding_rate = (
        paystub_data.federal_tax_withheld / paystub_data.gross_pay * 100
    ) if paystub_data.gross_pay > 0 else 0

    # Log the input data
    logger.info(
        f"Starting tax refund projection for paystub: gross_pay=${paystub_data.gross_pay}, "
        f"frequency={paystub_data.pay_frequency}, filing_status={paystub_data.filing_status}"
    )
    logger.info(f"Annualized values: gross=${annual_gross:,.2f}, withheld=${annual_federal_withheld:,.2f}")

    # Use the tax calculator to get actual projections (auto-detects tax year)
    tax_projection = calculate_tax_projection(
        annual_gross=annual_gross,
        annual_withheld=annual_federal_withheld,
        filing_status=paystub_data.filing_status
    )

    # Get the tax year that was used
    tax_year = tax_projection["tax_year"]
    logger.info(f"Tax projection completed using year: {tax_year}")

    # Format the refund/owed status
    status_label, status_amount = format_refund_status(tax_projection["refund_or_owed"])

    # Get standard deduction for reference
    standard_deduction = get_standard_deduction(paystub_data.filing_status, tax_year)

    # Build comprehensive response
    return {
        "status": "success",
        "message": f"Tax refund projection calculated using {tax_year} IRS tax brackets",

        "received_data": {
            "gross_pay": paystub_data.gross_pay,
            "federal_tax_withheld": paystub_data.federal_tax_withheld,
            "pay_period_start": paystub_data.pay_period_start,
            "pay_period_end": paystub_data.pay_period_end,
            "pay_frequency": paystub_data.pay_frequency,
            "filing_status": paystub_data.filing_status,
        },

        "annualization": {
            "pay_period_days": pay_period_days,
            "periods_per_year": periods,
            "annualized_gross_income": tax_projection["annual_gross_income"],
            "annualized_federal_withholding": tax_projection["total_withheld"],
            "effective_withholding_rate_percent": round(effective_withholding_rate, 2),
        },

        "tax_calculation": {
            "standard_deduction": tax_projection["standard_deduction"],
            "taxable_income": tax_projection["taxable_income"],
            "federal_tax_owed": tax_projection["federal_tax_owed"],
            "marginal_tax_bracket": f"{tax_projection['marginal_tax_rate']}%",
            "tax_bracket_range": tax_projection["tax_bracket"],
            "effective_tax_rate_percent": tax_projection["effective_tax_rate"],
        },

        "projection": {
            "status": status_label,
            "amount": status_amount,
            "refund_or_owed_numeric": tax_projection["refund_or_owed"],
        },

        "assumptions": [
            f"Tax Year: {tax_year}",
            f"Filing Status: {_format_filing_status(paystub_data.filing_status)}",
            f"Standard Deduction: ${standard_deduction:,.2f}",
            f"Income Annualization: Based on {paystub_data.pay_frequency} pay frequency ({periods} periods/year)",
            "Tax Calculation: IRS Publication 17, Line 16 worksheet",
            "Deductions: Standard deduction only (no itemized deductions)",
            "Credits: Not included in this basic projection",
            "State/Local Taxes: Not included",
            "Additional Income: Not included (only W-2 wage income)",
        ],

        "disclaimer": "This is a projection based on current paystub data. Actual tax liability may differ based on additional income, deductions, credits, and life changes throughout the year. Consult a tax professional for personalized advice."
    }


def _calculate_days_between(start_date: str, end_date: str) -> int:
    """
    Calculate the number of days between two dates.

    Args:
        start_date: Date string in YYYY-MM-DD format
        end_date: Date string in YYYY-MM-DD format

    Returns:
        Number of days between the dates (inclusive)
    """
    start = datetime.strptime(start_date, "%Y-%m-%d")
    end = datetime.strptime(end_date, "%Y-%m-%d")
    return (end - start).days + 1


def _format_filing_status(filing_status: str) -> str:
    """
    Format filing status for display.

    Args:
        filing_status: Filing status code

    Returns:
        Human-readable filing status
    """
    status_map = {
        "single": "Single",
        "married_joint": "Married Filing Jointly",
        "married_separate": "Married Filing Separately",
        "head_of_household": "Head of Household",
    }
    return status_map.get(filing_status, filing_status)
