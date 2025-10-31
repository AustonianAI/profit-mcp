"""
Core financial analysis and calculation functions.
Shared business logic used by both MCP and HTTP interfaces.
"""

from typing import List
from profit.models.document import Document
from profit.models.paystub import PaystubDocument
from profit.models.taxpayer import Taxpayer
from profit.finance.document_processor import process_documents
from datetime import datetime
from profit.tax.calculators.federal_income_tax import calculate_tax_projection, format_refund_status
from profit.tax.data.federal_brackets import get_standard_deduction
import logging

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')


def calculate_tax_refund_projection(documents: List[Document], taxpayer: Taxpayer) -> dict:
    """
    Calculate a tax refund projection based on financial documents and taxpayer information.

    Uses current year IRS tax brackets and standard deductions to calculate:
    - Federal income tax liability (including additional deductions for age/blindness)
    - Projected annual withholding
    - Expected refund or amount owed

    Supports multiple documents with intelligent aggregation:
    - Multiple paystubs from different sources are summed
    - Multiple paystubs from same employer/employee use only the most recent

    Args:
        documents: List of Document objects (paystubs, W-2s, etc.)
        taxpayer: Taxpayer model containing filing status and characteristics

    Returns:
        Dictionary containing the complete tax analysis
    """

    # Process all documents to extract income and withholding
    document_result = process_documents(documents)
    annual_gross = document_result["total_annual_gross"]
    annual_federal_withheld = document_result["total_annual_withheld"]

    # Log the input data
    logger.info(
        f"Starting tax refund projection: {document_result['document_summary']['total_documents']} document(s), "
        f"filing_status={taxpayer.filing_status}"
    )

    # Log taxpayer characteristics
    primary_count, spouse_count = taxpayer.get_additional_deduction_count()
    if primary_count > 0 or spouse_count > 0:
        logger.info(f"Taxpayer qualifications: primary={primary_count}, spouse={spouse_count}")

    logger.info(f"Aggregated annual values: gross=${annual_gross:,.2f}, withheld=${annual_federal_withheld:,.2f}")

    # Use the tax calculator to get actual projections (auto-detects tax year)
    tax_projection = calculate_tax_projection(
        annual_gross=annual_gross,
        annual_withheld=annual_federal_withheld,
        taxpayer=taxpayer
    )

    # Get the tax year that was used
    tax_year = tax_projection["tax_year"]
    logger.info(f"Tax projection completed using year: {tax_year}")

    # Format the refund/owed status
    status_label, status_amount = format_refund_status(tax_projection["refund_or_owed"])

    # Get standard deduction for reference (already calculated in tax_projection but useful for clarity)
    standard_deduction = tax_projection["standard_deduction"]

    # Build comprehensive response
    return {
        "status": "success",
        "message": f"Tax refund projection calculated using {tax_year} IRS tax brackets",

        "document_processing": {
            "total_documents_submitted": document_result["document_summary"]["total_documents"],
            "paystubs_submitted": document_result["document_summary"]["paystubs"],
            "paystubs_processed": document_result["paystub_details"]["paystubs_processed"] if document_result["paystub_details"] else 0,
            "paystubs_discarded": document_result["paystub_details"]["paystubs_discarded"] if document_result["paystub_details"] else 0,
            "paystub_details": document_result["paystub_details"]["details"] if document_result["paystub_details"] else []
        },

        "taxpayer_info": {
            "filing_status": taxpayer.filing_status,
            "primary_age_65_or_older": taxpayer.primary_age_65_or_older,
            "primary_blind": taxpayer.primary_blind,
            "spouse_age_65_or_older": taxpayer.spouse_age_65_or_older,
            "spouse_blind": taxpayer.spouse_blind,
        },

        "income_summary": {
            "total_annualized_gross": tax_projection["annual_gross_income"],
            "total_annualized_withholding": tax_projection["total_withheld"],
        },

        "tax_calculation": {
            "standard_deduction": tax_projection["standard_deduction"],
            "taxable_income": tax_projection["taxable_income"],
            "tax_before_credits": tax_projection.get("tax_before_credits", tax_projection["federal_tax_owed"]),
            "tax_credits": tax_projection.get("tax_credits", {
                "child_tax_credit": 0,
                "other_dependent_credit": 0,
                "total_credits": 0
            }),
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
            f"Filing Status: {_format_filing_status(taxpayer.filing_status)}",
            f"Standard Deduction: ${standard_deduction:,.2f}",
            _format_taxpayer_characteristics(taxpayer),
            _format_dependent_credits(taxpayer, tax_year),
            f"Documents Processed: {document_result['document_summary']['paystubs']} paystub(s)",
            "Duplicate Handling: For same employer+employee, only most recent paystub used",
            "Income Aggregation: All unique paystubs annualized separately then summed",
            "Tax Calculation: IRS Publication 17, Line 16 worksheet",
            "Deductions: Standard deduction only (no itemized deductions)",
            "State/Local Taxes: Not included",
            "Additional Income: Not included (only W-2 wage income)",
        ],

        "disclaimer": "This is a projection based on current paystub data. Actual tax liability may differ based on additional income, deductions, credits, and life changes throughout the year. Consult a tax professional for personalized advice."
    }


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


def _format_taxpayer_characteristics(taxpayer: Taxpayer) -> str:
    """
    Format taxpayer characteristics for display in assumptions.

    Args:
        taxpayer: Taxpayer object

    Returns:
        Formatted string describing taxpayer characteristics
    """
    characteristics = []

    if taxpayer.primary_age_65_or_older:
        characteristics.append("Primary taxpayer is 65 or older")
    if taxpayer.primary_blind:
        characteristics.append("Primary taxpayer is blind")

    if taxpayer.filing_status == "married_joint":
        if taxpayer.spouse_age_65_or_older:
            characteristics.append("Spouse is 65 or older")
        if taxpayer.spouse_blind:
            characteristics.append("Spouse is blind")

    if characteristics:
        return "Taxpayer Characteristics: " + ", ".join(characteristics)
    else:
        return "Taxpayer Characteristics: None (using standard deduction only)"


def _format_dependent_credits(taxpayer: Taxpayer, year: int) -> str:
    """
    Format dependent tax credits for display in assumptions.

    Args:
        taxpayer: Taxpayer object
        year: Tax year

    Returns:
        Formatted string describing dependent tax credits
    """
    from profit.tax.data.federal_brackets import TAX_DATA

    tax_data = TAX_DATA.get(year, {})
    credits = tax_data.get("tax_credits", {})

    child_credit = credits.get("child_tax_credit", 0)
    other_credit = credits.get("other_dependent_credit", 0)

    parts = []
    if taxpayer.qualifying_children > 0:
        parts.append(
            f"{taxpayer.qualifying_children} qualifying child(ren) × ${child_credit:,.0f} = ${taxpayer.qualifying_children * child_credit:,.0f}")
    if taxpayer.other_dependents > 0:
        parts.append(
            f"{taxpayer.other_dependents} other dependent(s) × ${other_credit:,.0f} = ${taxpayer.other_dependents * other_credit:,.0f}")

    if parts:
        return "Tax Credits: " + ", ".join(parts)
    else:
        return "Tax Credits: None claimed"
