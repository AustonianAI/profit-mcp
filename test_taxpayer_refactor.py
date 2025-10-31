"""
Quick test to verify the Taxpayer refactoring works correctly.
"""

from profit.models.taxpayer import Taxpayer, TaxRefundRequest
from profit.models.paystub import PaystubData
from profit.finance.projections import calculate_tax_refund_projection

def test_basic_single_taxpayer():
    """Test basic single taxpayer with no special characteristics."""
    print("\n=== Test 1: Basic Single Taxpayer ===")
    
    taxpayer = Taxpayer(filing_status="single")
    paystub = PaystubData(
        gross_pay=3000.00,
        federal_tax_withheld=450.00,
        pay_period_start="2024-10-01",
        pay_period_end="2024-10-15",
        pay_frequency="biweekly"
    )
    
    result = calculate_tax_refund_projection(paystub, taxpayer)
    
    print(f"Filing Status: {result['taxpayer_info']['filing_status']}")
    print(f"Standard Deduction: ${result['tax_calculation']['standard_deduction']:,.2f}")
    print(f"Projection: {result['projection']['status']} {result['projection']['amount']}")
    print("✓ Test passed")


def test_senior_blind_taxpayer():
    """Test single taxpayer who is 65+ and blind."""
    print("\n=== Test 2: Single Taxpayer (65+ and Blind) ===")
    
    taxpayer = Taxpayer(
        filing_status="single",
        primary_age_65_or_older=True,
        primary_blind=True
    )
    paystub = PaystubData(
        gross_pay=3000.00,
        federal_tax_withheld=450.00,
        pay_period_start="2024-10-01",
        pay_period_end="2024-10-15",
        pay_frequency="biweekly"
    )
    
    result = calculate_tax_refund_projection(paystub, taxpayer)
    
    print(f"Filing Status: {result['taxpayer_info']['filing_status']}")
    print(f"Primary Age 65+: {result['taxpayer_info']['primary_age_65_or_older']}")
    print(f"Primary Blind: {result['taxpayer_info']['primary_blind']}")
    print(f"Standard Deduction: ${result['tax_calculation']['standard_deduction']:,.2f}")
    print(f"Projection: {result['projection']['status']} {result['projection']['amount']}")
    
    # For 2025: base $15,000 + 2 characteristics × $2,000 = $19,000
    expected_deduction = 19_000
    actual_deduction = result['tax_calculation']['standard_deduction']
    assert actual_deduction == expected_deduction, f"Expected ${expected_deduction:,.2f}, got ${actual_deduction:,.2f}"
    print("✓ Test passed - Additional deductions calculated correctly")


def test_married_joint_senior_couple():
    """Test married filing jointly with both spouses 65+."""
    print("\n=== Test 3: Married Filing Jointly (Both 65+) ===")
    
    taxpayer = Taxpayer(
        filing_status="married_joint",
        primary_age_65_or_older=True,
        spouse_age_65_or_older=True
    )
    paystub = PaystubData(
        gross_pay=5000.00,
        federal_tax_withheld=750.00,
        pay_period_start="2024-10-01",
        pay_period_end="2024-10-15",
        pay_frequency="biweekly"
    )
    
    result = calculate_tax_refund_projection(paystub, taxpayer)
    
    print(f"Filing Status: {result['taxpayer_info']['filing_status']}")
    print(f"Primary Age 65+: {result['taxpayer_info']['primary_age_65_or_older']}")
    print(f"Spouse Age 65+: {result['taxpayer_info']['spouse_age_65_or_older']}")
    print(f"Standard Deduction: ${result['tax_calculation']['standard_deduction']:,.2f}")
    print(f"Projection: {result['projection']['status']} {result['projection']['amount']}")
    
    # For 2025: base $31,500 + 2 characteristics × $1,600 = $34,700
    expected_deduction = 34_700
    actual_deduction = result['tax_calculation']['standard_deduction']
    assert actual_deduction == expected_deduction, f"Expected ${expected_deduction:,.2f}, got ${actual_deduction:,.2f}"
    print("✓ Test passed - Spouse characteristics included in deduction")


def test_tax_refund_request_model():
    """Test the TaxRefundRequest model."""
    print("\n=== Test 4: TaxRefundRequest Model ===")
    
    request = TaxRefundRequest(
        taxpayer=Taxpayer(
            filing_status="head_of_household",
            primary_age_65_or_older=True
        ),
        paystub=PaystubData(
            gross_pay=4000.00,
            federal_tax_withheld=600.00,
            pay_period_start="2024-10-01",
            pay_period_end="2024-10-15",
            pay_frequency="biweekly"
        )
    )
    
    result = calculate_tax_refund_projection(request.paystub, request.taxpayer)
    
    print(f"Filing Status: {result['taxpayer_info']['filing_status']}")
    print(f"Standard Deduction: ${result['tax_calculation']['standard_deduction']:,.2f}")
    print(f"Projection: {result['projection']['status']} {result['projection']['amount']}")
    
    # For 2025: base $22,500 + 1 characteristic × $2,000 = $24,500
    expected_deduction = 24_500
    actual_deduction = result['tax_calculation']['standard_deduction']
    assert actual_deduction == expected_deduction, f"Expected ${expected_deduction:,.2f}, got ${actual_deduction:,.2f}"
    print("✓ Test passed - TaxRefundRequest model works correctly")


def test_spouse_fields_cleared_for_single():
    """Test that spouse fields are automatically cleared for non-joint filers."""
    print("\n=== Test 5: Spouse Fields Auto-Cleared ===")
    
    # Try to create a single taxpayer with spouse characteristics (should be cleared)
    taxpayer = Taxpayer(
        filing_status="single",
        primary_age_65_or_older=True,
        spouse_age_65_or_older=True,  # Should be cleared
        spouse_blind=True  # Should be cleared
    )
    
    assert taxpayer.spouse_age_65_or_older is None, "Spouse age should be cleared for single filers"
    assert taxpayer.spouse_blind is None, "Spouse blind should be cleared for single filers"
    print("✓ Test passed - Spouse fields correctly cleared for single filer")


if __name__ == "__main__":
    print("\n" + "=" * 70)
    print("TAXPAYER MODEL REFACTORING - VERIFICATION TESTS")
    print("=" * 70)
    
    try:
        test_basic_single_taxpayer()
        test_senior_blind_taxpayer()
        test_married_joint_senior_couple()
        test_tax_refund_request_model()
        test_spouse_fields_cleared_for_single()
        
        print("\n" + "=" * 70)
        print("✅ ALL TESTS PASSED - Taxpayer refactoring successful!")
        print("=" * 70)
        
    except Exception as e:
        print(f"\n❌ TEST FAILED: {e}")
        import traceback
        traceback.print_exc()

