"""
Test script for tax calculations.
Validates tax calculations across different filing statuses and income brackets.

Note: Tests use 2024 tax year explicitly for consistency.
For 2025 testing, see test_tax_calculations_2025.py
"""

from models import PaystubData
from tax_calculator import calculate_tax_projection
import json


def test_basic_calculation():
    """Test basic tax calculation with single filing status (2024 tax year)."""
    print("\n" + "=" * 70)
    print("TEST 1: Basic Calculation - Single, Biweekly, $3000 gross (2024)")
    print("=" * 70)

    # Direct calculation with explicit year
    annual_gross = 3000.00 * 26  # biweekly
    annual_withheld = 450.00 * 26

    result = calculate_tax_projection(
        annual_gross=annual_gross,
        annual_withheld=annual_withheld,
        filing_status="single",
        year=2024
    )
    print(json.dumps(result, indent=2))

    # Verify calculations
    assert result['annual_gross_income'] == 78000.00
    assert result['standard_deduction'] == 14600.00
    assert result['tax_year'] == 2024
    print("\n✓ Test 1 passed!")


def test_married_joint():
    """Test with married filing jointly status (2024 tax year)."""
    print("\n" + "=" * 70)
    print("TEST 2: Married Filing Jointly - Monthly, $8000 gross (2024)")
    print("=" * 70)

    annual_gross = 8000.00 * 12  # monthly
    annual_withheld = 1200.00 * 12

    result = calculate_tax_projection(
        annual_gross=annual_gross,
        annual_withheld=annual_withheld,
        filing_status="married_joint",
        year=2024
    )

    print(f"\nAnnual Gross: ${result['annual_gross_income']:,.2f}")
    print(f"Standard Deduction: ${result['standard_deduction']:,.2f}")
    print(f"Taxable Income: ${result['taxable_income']:,.2f}")
    print(f"Federal Tax Owed: ${result['federal_tax_owed']:,.2f}")
    print(f"Total Withheld: ${result['total_withheld']:,.2f}")
    print(f"\nRefund/Owed: ${result['refund_or_owed']:,.2f}")

    # Verify higher standard deduction for married filing jointly (2024)
    assert result['standard_deduction'] == 29200.00
    assert result['tax_year'] == 2024
    print("\n✓ Test 2 passed!")


def test_head_of_household():
    """Test with head of household status (2024 tax year)."""
    print("\n" + "=" * 70)
    print("TEST 3: Head of Household - Weekly, $1200 gross (2024)")
    print("=" * 70)

    annual_gross = 1200.00 * 52  # weekly
    annual_withheld = 180.00 * 52

    result = calculate_tax_projection(
        annual_gross=annual_gross,
        annual_withheld=annual_withheld,
        filing_status="head_of_household",
        year=2024
    )

    print(f"\nAnnual Gross: ${result['annual_gross_income']:,.2f}")
    print(f"Standard Deduction: ${result['standard_deduction']:,.2f}")
    print(f"Taxable Income: ${result['taxable_income']:,.2f}")
    print(f"Federal Tax Owed: ${result['federal_tax_owed']:,.2f}")
    print(f"Marginal Rate: {result['marginal_tax_rate']}%")
    print(f"Tax Bracket: {result['tax_bracket']}")
    print(f"\nRefund/Owed: ${result['refund_or_owed']:,.2f}")

    # Verify standard deduction for head of household (2024)
    assert result['standard_deduction'] == 21900.00
    assert result['tax_year'] == 2024
    print("\n✓ Test 3 passed!")


def test_high_income_bracket():
    """Test high income in top tax bracket (2024 tax year)."""
    print("\n" + "=" * 70)
    print("TEST 4: High Income - Single, Semi-monthly, $25000 gross (2024)")
    print("=" * 70)

    annual_gross = 25000.00 * 24  # semi-monthly
    annual_withheld = 7000.00 * 24

    result = calculate_tax_projection(
        annual_gross=annual_gross,
        annual_withheld=annual_withheld,
        filing_status="single",
        year=2024
    )

    print(f"\nAnnual Gross: ${result['annual_gross_income']:,.2f}")
    print(f"Taxable Income: ${result['taxable_income']:,.2f}")
    print(f"Federal Tax Owed: ${result['federal_tax_owed']:,.2f}")
    print(f"Marginal Rate: {result['marginal_tax_rate']}%")
    print(f"Effective Rate: {result['effective_tax_rate']:.2f}%")
    print(f"Tax Bracket: {result['tax_bracket']}")
    print(f"\nRefund/Owed: ${result['refund_or_owed']:,.2f}")

    # Should be in 35% bracket ($243,725 - $609,350) since income is $600,000
    assert result['marginal_tax_rate'] == 35.0
    assert result['tax_year'] == 2024
    print("\n✓ Test 4 passed!")


def test_low_income_no_tax():
    """Test low income below standard deduction (2024 tax year)."""
    print("\n" + "=" * 70)
    print("TEST 5: Low Income - Single, Biweekly, $500 gross (2024)")
    print("=" * 70)

    annual_gross = 500.00 * 26  # biweekly
    annual_withheld = 50.00 * 26

    result = calculate_tax_projection(
        annual_gross=annual_gross,
        annual_withheld=annual_withheld,
        filing_status="single",
        year=2024
    )

    print(f"\nAnnual Gross: ${result['annual_gross_income']:,.2f}")
    print(f"Standard Deduction: ${result['standard_deduction']:,.2f}")
    print(f"Taxable Income: ${result['taxable_income']:,.2f}")
    print(f"Federal Tax Owed: ${result['federal_tax_owed']:,.2f}")
    print(f"\nRefund: ${result['refund_or_owed']:,.2f}")

    # Income below standard deduction - no tax owed
    assert result['taxable_income'] == 0.0
    assert result['federal_tax_owed'] == 0.0
    # Should get full refund of withheld amount
    assert result['refund_or_owed'] == 1300.00  # 50 * 26
    assert result['tax_year'] == 2024
    print("\n✓ Test 5 passed!")


def test_all_filing_statuses():
    """Test that all filing statuses work correctly (2024 tax year)."""
    print("\n" + "=" * 70)
    print("TEST 6: All Filing Statuses - $4000 gross biweekly (2024)")
    print("=" * 70)

    statuses = ["single", "married_joint", "married_separate", "head_of_household"]

    annual_gross = 4000.00 * 26  # biweekly
    annual_withheld = 600.00 * 26

    for status in statuses:
        print(f"\n--- Testing {status.replace('_', ' ').title()} ---")

        result = calculate_tax_projection(
            annual_gross=annual_gross,
            annual_withheld=annual_withheld,
            filing_status=status,
            year=2024
        )

        print(f"Standard Deduction: ${result['standard_deduction']:,.2f}")
        print(f"Taxable Income: ${result['taxable_income']:,.2f}")
        print(f"Federal Tax: ${result['federal_tax_owed']:,.2f}")
        print(f"Marginal Rate: {result['marginal_tax_rate']}%")
        print(f"Refund/Owed: ${result['refund_or_owed']:,.2f}")

        assert result['tax_year'] == 2024

    print("\n✓ Test 6 passed!")


def run_all_tests():
    """Run all test cases."""
    print("\n" + "=" * 70)
    print("RUNNING TAX CALCULATION TESTS")
    print("=" * 70)

    try:
        test_basic_calculation()
        test_married_joint()
        test_head_of_household()
        test_high_income_bracket()
        test_low_income_no_tax()
        test_all_filing_statuses()

        print("\n" + "=" * 70)
        print("ALL TESTS PASSED! ✓")
        print("=" * 70)

    except AssertionError as e:
        print(f"\n❌ Test failed: {e}")
        raise
    except Exception as e:
        print(f"\n❌ Error running tests: {e}")
        raise


if __name__ == "__main__":
    run_all_tests()
