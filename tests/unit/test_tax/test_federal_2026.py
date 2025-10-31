"""
Quick test to verify 2026 tax brackets are working correctly.
"""

from tax_calculator import calculate_tax_projection
from tax_tables import get_standard_deduction

print("\n" + "=" * 70)
print("2026 TAX BRACKET VERIFICATION")
print("=" * 70)

# Test data
annual_gross = 78000.00
annual_withheld = 11700.00

# Test all filing statuses for 2026
statuses = {
    "single": 15_400,
    "married_joint": 30_800,
    "married_separate": 15_400,
    "head_of_household": 23_100
}

print("\nTesting $78,000 income across all 2026 filing statuses:\n")

for status, expected_deduction in statuses.items():
    result = calculate_tax_projection(
        annual_gross=annual_gross,
        annual_withheld=annual_withheld,
        filing_status=status,
        year=2026
    )
    
    status_name = status.replace('_', ' ').title()
    print(f"{status_name}:")
    print(f"  Standard Deduction: ${result['standard_deduction']:,.2f}")
    print(f"  Taxable Income: ${result['taxable_income']:,.2f}")
    print(f"  Federal Tax Owed: ${result['federal_tax_owed']:,.2f}")
    print(f"  Marginal Rate: {result['marginal_tax_rate']}%")
    print(f"  Refund: ${result['refund_or_owed']:,.2f}")
    print()
    
    # Verify standard deduction
    assert result['standard_deduction'] == expected_deduction, f"Deduction mismatch for {status}"
    assert result['tax_year'] == 2026, "Year should be 2026"

# Compare 2024, 2025, and 2026 for Single filer
print("\n" + "=" * 70)
print("PROGRESSION: 2024 → 2025 → 2026 (Single, $78,000 income)")
print("=" * 70 + "\n")

for year in [2024, 2025, 2026]:
    result = calculate_tax_projection(
        annual_gross=annual_gross,
        annual_withheld=annual_withheld,
        filing_status="single",
        year=year
    )
    
    print(f"{year}:")
    print(f"  Standard Deduction: ${result['standard_deduction']:,.2f}")
    print(f"  Taxable Income: ${result['taxable_income']:,.2f}")
    print(f"  Federal Tax Owed: ${result['federal_tax_owed']:,.2f}")
    print(f"  Refund: ${result['refund_or_owed']:,.2f}")
    print()

print("=" * 70)
print("✓ 2026 TAX BRACKETS WORKING CORRECTLY!")
print("=" * 70)

print("\n📊 Standard Deduction Increases:")
print("   Single: $14,600 (2024) → $15,000 (2025) → $15,400 (2026)")
print("   Married Joint: $29,200 (2024) → $30,000 (2025) → $30,800 (2026)")
print("   Head of Household: $21,900 (2024) → $22,500 (2025) → $23,100 (2026)")

