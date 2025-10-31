"""
Federal Income Tax Tables and Brackets.
Year-based structure for easy replication across tax years.

Based on IRS Publication 17 and Form 1040 instructions.
"""

from typing import Dict, List, Any, TYPE_CHECKING
from datetime import datetime
import logging

if TYPE_CHECKING:
    from profit.models.taxpayer import Taxpayer

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')


def calculate_bracket_subtraction(brackets_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Calculate subtraction amounts for tax brackets to ensure continuity.
    Uses cumulative tax method to compute the subtraction for Line 16 formula.

    Args:
        brackets_data: List of brackets with min, max, and rate (without subtraction)

    Returns:
        List of brackets with subtraction amounts calculated
    """
    result = []
    cumulative_tax = 0

    for i, bracket in enumerate(brackets_data):
        if i == 0:
            # First bracket has no subtraction
            subtraction = 0
        else:
            # Subtraction = (bracket_min × rate) - cumulative_tax_at_previous_bracket_end
            subtraction = bracket["min"] * bracket["rate"] - cumulative_tax

        result.append({
            "min": bracket["min"],
            "max": bracket["max"],
            "rate": bracket["rate"],
            "subtraction": round(subtraction, 2)
        })

        # Update cumulative tax for next iteration
        if bracket["max"] != float("inf"):
            bracket_width = bracket["max"] - bracket["min"]
            cumulative_tax += bracket_width * bracket["rate"]

    return result


# Year-based tax data structure for easy updates
TAX_DATA: Dict[int, Dict[str, Any]] = {
    2024: {
        "standard_deductions": {
            "single": 14_600,
            "married_joint": 29_200,
            "married_separate": 14_600,
            "head_of_household": 21_900,
        },
        "brackets": {
            # Section A - Single
            # Complete 2024 IRS tax brackets for single filers
            "single": [
                {
                    "min": 0,
                    "max": 11_600,
                    "rate": 0.10,
                    "subtraction": 0,
                },
                {
                    "min": 11_600,
                    "max": 47_150,
                    "rate": 0.12,
                    "subtraction": 232.00,
                },
                {
                    "min": 47_150,
                    "max": 100_525,
                    "rate": 0.22,
                    "subtraction": 4_947.00,
                },
                {
                    "min": 100_525,
                    "max": 191_950,
                    "rate": 0.24,
                    "subtraction": 6_957.50,
                },
                {
                    "min": 191_950,
                    "max": 243_725,
                    "rate": 0.32,
                    "subtraction": 22_313.50,
                },
                {
                    "min": 243_725,
                    "max": 609_350,
                    "rate": 0.35,
                    "subtraction": 29_625.25,
                },
                {
                    "min": 609_350,
                    "max": float("inf"),
                    "rate": 0.37,
                    "subtraction": 41_812.25,
                },
            ],
            # Section B - Married Filing Jointly or Qualifying Surviving Spouse
            "married_joint": [
                {
                    "min": 0,
                    "max": 23_200,
                    "rate": 0.10,
                    "subtraction": 0,
                },
                {
                    "min": 23_200,
                    "max": 94_300,
                    "rate": 0.12,
                    "subtraction": 464.00,
                },
                {
                    "min": 94_300,
                    "max": 201_050,
                    "rate": 0.22,
                    "subtraction": 9_894.00,
                },
                {
                    "min": 201_050,
                    "max": 383_900,
                    "rate": 0.24,
                    "subtraction": 13_915.00,
                },
                {
                    "min": 383_900,
                    "max": 487_450,
                    "rate": 0.32,
                    "subtraction": 44_627.00,
                },
                {
                    "min": 487_450,
                    "max": 731_200,
                    "rate": 0.35,
                    "subtraction": 59_250.50,
                },
                {
                    "min": 731_200,
                    "max": float("inf"),
                    "rate": 0.37,
                    "subtraction": 73_874.50,
                },
            ],
            # Section C - Married Filing Separately
            "married_separate": [
                {
                    "min": 0,
                    "max": 11_600,
                    "rate": 0.10,
                    "subtraction": 0,
                },
                {
                    "min": 11_600,
                    "max": 47_150,
                    "rate": 0.12,
                    "subtraction": 232.00,
                },
                {
                    "min": 47_150,
                    "max": 100_525,
                    "rate": 0.22,
                    "subtraction": 4_947.00,
                },
                {
                    "min": 100_525,
                    "max": 191_950,
                    "rate": 0.24,
                    "subtraction": 6_957.50,
                },
                {
                    "min": 191_950,
                    "max": 243_725,
                    "rate": 0.32,
                    "subtraction": 22_313.50,
                },
                {
                    "min": 243_725,
                    "max": 365_600,
                    "rate": 0.35,
                    "subtraction": 29_625.25,
                },
                {
                    "min": 365_600,
                    "max": float("inf"),
                    "rate": 0.37,
                    "subtraction": 36_937.25,
                },
            ],
            # Section D - Head of Household
            "head_of_household": [
                {
                    "min": 0,
                    "max": 16_550,
                    "rate": 0.10,
                    "subtraction": 0,
                },
                {
                    "min": 16_550,
                    "max": 63_100,
                    "rate": 0.12,
                    "subtraction": 331.00,
                },
                {
                    "min": 63_100,
                    "max": 100_500,
                    "rate": 0.22,
                    "subtraction": 6_641.00,
                },
                {
                    "min": 100_500,
                    "max": 191_950,
                    "rate": 0.24,
                    "subtraction": 8_651.00,
                },
                {
                    "min": 191_950,
                    "max": 243_700,
                    "rate": 0.32,
                    "subtraction": 24_007.00,
                },
                {
                    "min": 243_700,
                    "max": 609_350,
                    "rate": 0.35,
                    "subtraction": 31_318.00,
                },
                {
                    "min": 609_350,
                    "max": float("inf"),
                    "rate": 0.37,
                    "subtraction": 43_505.00,
                },
            ],
        },
        "additional_standard_deduction": {
            "age_or_blind_single": 1_950,  # Per characteristic for single/head_of_household
            "age_or_blind_married": 1_550,  # Per person per characteristic for married
        },
    },
    2025: {
        "standard_deductions": {
            "single": 15_000,
            "married_joint": 31_500,
            "married_separate": 15_000,
            "head_of_household": 22_500,
        },
        "brackets": {
            # Section A - Single (2025)
            "single": calculate_bracket_subtraction([
                {"min": 0, "max": 11_925, "rate": 0.10},
                {"min": 11_925, "max": 48_475, "rate": 0.12},
                {"min": 48_475, "max": 103_350, "rate": 0.22},
                {"min": 103_350, "max": 197_300, "rate": 0.24},
                {"min": 197_300, "max": 250_525, "rate": 0.32},
                {"min": 250_525, "max": 626_350, "rate": 0.35},
                {"min": 626_350, "max": float("inf"), "rate": 0.37},
            ]),
            # Section B - Married Filing Jointly (2025)
            "married_joint": calculate_bracket_subtraction([
                {"min": 0, "max": 23_850, "rate": 0.10},
                {"min": 23_850, "max": 96_950, "rate": 0.12},
                {"min": 96_950, "max": 206_700, "rate": 0.22},
                {"min": 206_700, "max": 394_600, "rate": 0.24},
                {"min": 394_600, "max": 501_050, "rate": 0.32},
                {"min": 501_050, "max": 751_600, "rate": 0.35},
                {"min": 751_600, "max": float("inf"), "rate": 0.37},
            ]),
            # Section C - Married Filing Separately (2025)
            "married_separate": calculate_bracket_subtraction([
                {"min": 0, "max": 11_925, "rate": 0.10},
                {"min": 11_925, "max": 48_475, "rate": 0.12},
                {"min": 48_475, "max": 103_350, "rate": 0.22},
                {"min": 103_350, "max": 197_300, "rate": 0.24},
                {"min": 197_300, "max": 250_525, "rate": 0.32},
                {"min": 250_525, "max": 375_800, "rate": 0.35},
                {"min": 375_800, "max": float("inf"), "rate": 0.37},
            ]),
            # Section D - Head of Household (2025)
            "head_of_household": calculate_bracket_subtraction([
                {"min": 0, "max": 17_000, "rate": 0.10},
                {"min": 17_000, "max": 64_850, "rate": 0.12},
                {"min": 64_850, "max": 103_350, "rate": 0.22},
                {"min": 103_350, "max": 197_300, "rate": 0.24},
                {"min": 197_300, "max": 250_500, "rate": 0.32},
                {"min": 250_500, "max": 626_350, "rate": 0.35},
                {"min": 626_350, "max": float("inf"), "rate": 0.37},
            ]),
        },
        "additional_standard_deduction": {
            "age_or_blind_single": 2_000,  # Per characteristic for single/head_of_household
            "age_or_blind_married": 1_600,  # Per person per characteristic for married
        },
        "tax_credits": {
            "child_tax_credit": 2_200,  # Per qualifying child under 17
            "other_dependent_credit": 500,  # Per other dependent
        },
    },
    2026: {
        "standard_deductions": {
            "single": 15_400,
            "married_joint": 30_800,
            "married_separate": 15_400,
            "head_of_household": 23_100,
        },
        "brackets": {
            # Section A - Single (2026)
            "single": calculate_bracket_subtraction([
                {"min": 0, "max": 12_400, "rate": 0.10},
                {"min": 12_400, "max": 50_400, "rate": 0.12},
                {"min": 50_400, "max": 105_700, "rate": 0.22},
                {"min": 105_700, "max": 201_775, "rate": 0.24},
                {"min": 201_775, "max": 256_225, "rate": 0.32},
                {"min": 256_225, "max": 640_600, "rate": 0.35},
                {"min": 640_600, "max": float("inf"), "rate": 0.37},
            ]),
            # Section B - Married Filing Jointly (2026)
            "married_joint": calculate_bracket_subtraction([
                {"min": 0, "max": 24_800, "rate": 0.10},
                {"min": 24_800, "max": 100_800, "rate": 0.12},
                {"min": 100_800, "max": 211_400, "rate": 0.22},
                {"min": 211_400, "max": 403_550, "rate": 0.24},
                {"min": 403_550, "max": 512_450, "rate": 0.32},
                {"min": 512_450, "max": 768_700, "rate": 0.35},
                {"min": 768_700, "max": float("inf"), "rate": 0.37},
            ]),
            # Section C - Married Filing Separately (2026)
            "married_separate": calculate_bracket_subtraction([
                {"min": 0, "max": 12_400, "rate": 0.10},
                {"min": 12_400, "max": 50_400, "rate": 0.12},
                {"min": 50_400, "max": 105_700, "rate": 0.22},
                {"min": 105_700, "max": 201_775, "rate": 0.24},
                {"min": 201_775, "max": 256_225, "rate": 0.32},
                {"min": 256_225, "max": 384_350, "rate": 0.35},
                {"min": 384_350, "max": float("inf"), "rate": 0.37},
            ]),
            # Section D - Head of Household (2026)
            "head_of_household": calculate_bracket_subtraction([
                {"min": 0, "max": 17_700, "rate": 0.10},
                {"min": 17_700, "max": 67_450, "rate": 0.12},
                {"min": 67_450, "max": 105_700, "rate": 0.22},
                {"min": 105_700, "max": 201_750, "rate": 0.24},
                {"min": 201_750, "max": 256_200, "rate": 0.32},
                {"min": 256_200, "max": 640_600, "rate": 0.35},
                {"min": 640_600, "max": float("inf"), "rate": 0.37},
            ]),
        },
        "additional_standard_deduction": {
            "age_or_blind_single": 2_000,  # Per characteristic for single/head_of_household
            "age_or_blind_married": 1_600,  # Per person per characteristic for married
        },
    }
}

# Default to current year (2025 for tax year 2025)
CURRENT_TAX_YEAR = 2025


def get_current_tax_year() -> int:
    """
    Determine the current tax year based on the date.

    Returns tax year (not calendar year). For example:
    - January 1 - April 15: Previous year (filing for previous tax year)
    - April 16 - December 31: Current year (planning for current tax year)

    Returns:
        The applicable tax year
    """
    now = datetime.now()
    current_year = now.year

    # Before April 15, people are typically filing for the previous year
    # After April 15, they're planning for the current year
    if now.month < 4 or (now.month == 4 and now.day <= 15):
        # Still filing/working on previous year
        return current_year - 1
    else:
        # Planning for current year
        return current_year


def get_tax_brackets(filing_status: str, year: int = None) -> List[Dict[str, Any]]:
    """
    Get tax brackets for a specific filing status and year.

    Args:
        filing_status: One of "single", "married_joint", "married_separate", "head_of_household"
        year: Tax year (default: auto-detect based on current date)

    Returns:
        List of tax bracket dictionaries

    Raises:
        ValueError: If year or filing status not found
    """
    if year is None:
        year = get_current_tax_year()

    if year not in TAX_DATA:
        # Fall back to most recent year available
        available_years = sorted(TAX_DATA.keys())
        if year > available_years[-1]:
            year = available_years[-1]
            print(f"Warning: Tax data for {year} not available, using {available_years[-1]}")
        else:
            raise ValueError(f"Tax data not available for year {year}")

    if filing_status not in TAX_DATA[year]["brackets"]:
        raise ValueError(f"Invalid filing status: {filing_status}")

    return TAX_DATA[year]["brackets"][filing_status]


def get_standard_deduction(taxpayer: 'Taxpayer', year: int = None) -> float:
    """
    Get standard deduction for a taxpayer, including additional amounts for age and blindness.

    Calculates the total standard deduction by:
    1. Getting the base standard deduction for filing status
    2. Adding additional deduction amounts for taxpayer characteristics:
       - Age 65 or older
       - Legally blind
       - Applies to both primary taxpayer and spouse (if married_joint)

    Args:
        taxpayer: Taxpayer object containing filing status and characteristics
        year: Tax year (default: auto-detect based on current date)

    Returns:
        Total standard deduction amount

    Raises:
        ValueError: If year or filing status not found
    """
    if year is None:
        year = get_current_tax_year()
        logger.info(f"Standard Deduction Lookup: Year not provided, auto-detected year: {year}")
    else:
        logger.info(f"Standard Deduction Lookup: Using provided year: {year}")

    if year not in TAX_DATA:
        # Fall back to most recent year available
        available_years = sorted(TAX_DATA.keys())
        if year > available_years[-1]:
            year = available_years[-1]
            logger.warning(f"Tax data for requested year not available, using {year}")
        else:
            raise ValueError(f"Tax data not available for year {year}")

    filing_status = taxpayer.filing_status
    if filing_status not in TAX_DATA[year]["standard_deductions"]:
        logger.error(f"Invalid filing status: {filing_status}")
        raise ValueError(f"Invalid filing status: {filing_status}")

    # Get base standard deduction
    base_deduction = TAX_DATA[year]["standard_deductions"][filing_status]
    logger.debug(f"Base standard deduction for {filing_status}: ${base_deduction:,.2f}")

    # Calculate additional deductions for age/blindness
    additional_deduction = 0
    primary_count, spouse_count = taxpayer.get_additional_deduction_count()

    # Determine which rate to use based on filing status
    if filing_status in ["single", "head_of_household"]:
        rate_key = "age_or_blind_single"
        additional_per_characteristic = TAX_DATA[year]["additional_standard_deduction"][rate_key]
        additional_deduction = primary_count * additional_per_characteristic
        logger.debug(
            f"Single/HoH additional deduction: {primary_count} characteristics × ${additional_per_characteristic:,.2f} = ${additional_deduction:,.2f}")
    elif filing_status in ["married_joint", "married_separate"]:
        rate_key = "age_or_blind_married"
        additional_per_characteristic = TAX_DATA[year]["additional_standard_deduction"][rate_key]

        if filing_status == "married_joint":
            # For joint filers, add for both primary and spouse
            total_count = primary_count + spouse_count
            additional_deduction = total_count * additional_per_characteristic
            logger.debug(
                f"Married joint additional deduction: {total_count} total characteristics (primary: {primary_count}, spouse: {spouse_count}) × ${additional_per_characteristic:,.2f} = ${additional_deduction:,.2f}")
        else:
            # For married filing separately, only count primary
            additional_deduction = primary_count * additional_per_characteristic
            logger.debug(
                f"Married separate additional deduction: {primary_count} characteristics × ${additional_per_characteristic:,.2f} = ${additional_deduction:,.2f}")

    total_deduction = base_deduction + additional_deduction
    logger.info(
        f"Total standard deduction: ${base_deduction:,.2f} (base) + ${additional_deduction:,.2f} (additional) = ${total_deduction:,.2f}")

    return total_deduction


def get_available_years() -> List[int]:
    """
    Get list of years for which tax data is available.

    Returns:
        List of available tax years
    """
    return sorted(TAX_DATA.keys())


def get_filing_statuses(year: int = None) -> List[str]:
    """
    Get list of valid filing statuses for a given year.

    Args:
        year: Tax year (default: auto-detect based on current date)

    Returns:
        List of filing status strings
    """
    if year is None:
        year = get_current_tax_year()

    if year not in TAX_DATA:
        available_years = sorted(TAX_DATA.keys())
        year = available_years[-1]

    return list(TAX_DATA[year]["standard_deductions"].keys())
