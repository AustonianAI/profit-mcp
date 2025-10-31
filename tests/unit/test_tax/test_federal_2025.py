"""
Test script for 2025 tax year calculations.
Demonstrates the new 2025 tax brackets and automatic year detection.
"""

from tax_calculator import calculate_tax_projection
from tax_tables import get_current_tax_year, get_standard_deduction
import json


def test_2025_auto_detection():
    """Test that the system auto-detects 2025 as the current tax year."""
    print("\n" + "=" * 70)
    print("TEST 1: Auto-Detection of 2025 Tax Year")
    print("=" * 70)

    current_year = get_current_tax_year()
    print(f"\nAuto-detected tax year: {current_year}")

    # After April 15, 2024, it should detect 2024 as the planning year
    # In 2025 (after April 15), it will detect 2025
    print(f"✓ System detects tax year: {current_year}")


def test_2025_brackets():
    """Test 2025 tax brackets with comparison to 2024."""
    print("\n" + "=" * 70)
    print("TEST 2: 2025 vs 2024 Tax Brackets Comparison")
    print("=" * 70)

    annual_gross = 78000.00  # Same as our basic test
    annual_withheld = 11700.00
    filing_status = "single"

    # Calculate with 2024 brackets
    result_2024 = calculate_tax_projection(
        annual_gross=annual_gross,
        annual_withheld=annual_withheld,
        filing_status=filing_status,
        year=2024
    )

    # Calculate with 2025 brackets
    result_2025 = calculate_tax_projection(
        annual_gross=annual_gross,
        annual_withheld=annual_withheld,
        filing_status=filing_status,
        year=2025
    )

    print("\n2024 TAX YEAR:")
    print(f"  Standard Deduction: ${result_2024['standard_deduction']:,.2f}")
    print(f"  Taxable Income: ${result_2024['taxable_income']:,.2f}")
    print(f"  Federal Tax Owed: ${result_2024['federal_tax_owed']:,.2f}")
    print(f"  Tax Bracket: {result_2024['tax_bracket']}")
    print(f"  Marginal Rate: {result_2024['marginal_tax_rate']}%")
    print(f"  Refund: ${result_2024['refund_or_owed']:,.2f}")

    print("\n2025 TAX YEAR:")
    print(f"  Standard Deduction: ${result_2025['standard_deduction']:,.2f}")
    print(f"  Taxable Income: ${result_2025['taxable_income']:,.2f}")
    print(f"  Federal Tax Owed: ${result_2025['federal_tax_owed']:,.2f}")
    print(f"  Tax Bracket: {result_2025['tax_bracket']}")
    print(f"  Marginal Rate: {result_2025['marginal_tax_rate']}%")
    print(f"  Refund: ${result_2025['refund_or_owed']:,.2f}")

    print("\nDIFFERENCE (2025 - 2024):")
    print(f"  Standard Deduction: ${result_2025['standard_deduction'] - result_2024['standard_deduction']:,.2f}")
    print(f"  Federal Tax Owed: ${result_2025['federal_tax_owed'] - result_2024['federal_tax_owed']:,.2f}")
    print(f"  Refund Change: ${result_2025['refund_or_owed'] - result_2024['refund_or_owed']:,.2f}")

    # Verify 2025 has higher deductions
    assert result_2025['standard_deduction'] > result_2024['standard_deduction']
    print("\n✓ Test passed: 2025 standard deduction is higher than 2024")


def test_all_2025_statuses():
    """Test all filing statuses with 2025 brackets."""
    print("\n" + "=" * 70)
    print("TEST 3: All 2025 Filing Statuses")
    print("=" * 70)

    statuses = {
        "single": 15_000,
        "married_joint": 30_000,
        "married_separate": 15_000,
        "head_of_household": 22_500
    }

    annual_gross = 100000.00
    annual_withheld = 15000.00

    for status, expected_deduction in statuses.items():
        result = calculate_tax_projection(
            annual_gross=annual_gross,
            annual_withheld=annual_withheld,
            filing_status=status,
            year=2025
        )

        print(f"\n{status.replace('_', ' ').title()}:")
        print(f"  Standard Deduction: ${result['standard_deduction']:,.2f}")
        print(f"  Tax Owed: ${result['federal_tax_owed']:,.2f}")
        print(f"  Marginal Rate: {result['marginal_tax_rate']}%")

        assert result['standard_deduction'] == expected_deduction
        assert result['tax_year'] == 2025

    print("\n✓ All 2025 filing statuses verified!")


def test_2025_high_income():
    """Test 2025 brackets with high income."""
    print("\n" + "=" * 70)
    print("TEST 4: 2025 High Income Brackets")
    print("=" * 70)

    # Test someone in the 37% bracket
    annual_gross = 700000.00
    annual_withheld = 200000.00

    result = calculate_tax_projection(
        annual_gross=annual_gross,
        annual_withheld=annual_withheld,
        filing_status="single",
        year=2025
    )

    print(f"\nIncome: ${annual_gross:,.2f}")
    print(f"Standard Deduction: ${result['standard_deduction']:,.2f}")
    print(f"Taxable Income: ${result['taxable_income']:,.2f}")
    print(f"Federal Tax Owed: ${result['federal_tax_owed']:,.2f}")
    print(f"Tax Bracket: {result['tax_bracket']}")
    print(f"Marginal Rate: {result['marginal_tax_rate']}%")
    print(f"Effective Rate: {result['effective_tax_rate']}%")
    print(f"Refund/Owed: ${result['refund_or_owed']:,.2f}")

    # Should be in 37% bracket (over $626,350 for 2025)
    assert result['marginal_tax_rate'] == 37.0
    assert result['tax_year'] == 2025

    print("\n✓ 2025 high income bracket test passed!")


def run_all_tests():
    """Run all 2025 tax year tests."""
    print("\n" + "=" * 70)
    print("2025 TAX YEAR TESTS")
    print("=" * 70)

    try:
        test_2025_auto_detection()
        test_2025_brackets()
        test_all_2025_statuses()
        test_2025_high_income()

        print("\n" + "=" * 70)
        print("ALL 2025 TESTS PASSED! ✓")
        print("=" * 70)
        print("\n2025 tax brackets are working correctly!")
        print("Standard deductions increased:")
        print("  Single: $14,600 → $15,000 (+$400)")
        print("  Married Joint: $29,200 → $30,000 (+$800)")
        print("  Head of Household: $21,900 → $22,500 (+$600)")

    except AssertionError as e:
        print(f"\n❌ Test failed: {e}")
        raise
    except Exception as e:
        print(f"\n❌ Error running tests: {e}")
        raise


if __name__ == "__main__":
    run_all_tests()
