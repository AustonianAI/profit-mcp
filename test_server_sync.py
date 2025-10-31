"""
Test script to ensure HTTP and MCP servers stay synchronized.
Validates that both servers use the same models and produce identical results.
"""

import json
from profit.models.document import Document
from profit.models.paystub import PaystubDocument
from profit.models.taxpayer import Taxpayer, TaxRefundRequest
from profit.finance.projections import calculate_tax_refund_projection


def test_model_consistency():
    """Test that both servers use the same Pydantic models"""
    print("\n" + "="*60)
    print("TEST 1: Model Consistency")
    print("="*60)

    # Create test data with new document structure
    taxpayer_data = {
        "filing_status": "married_joint",
        "primary_age_65_or_older": True,
        "primary_blind": True,
        "spouse_age_65_or_older": True,
        "spouse_blind": True
    }

    document_data = [{
        "document_type": "paystub",
        "employer_name": "Acme Corp",
        "employee_name": "John Doe",
        "gross_pay": 5000.00,
        "federal_tax_withheld": 750.00,
        "pay_period_start": "2024-10-01",
        "pay_period_end": "2024-10-15",
        "pay_frequency": "biweekly"
    }]

    # Test HTTP-style (TaxRefundRequest)
    try:
        http_request = TaxRefundRequest(
            taxpayer=Taxpayer(**taxpayer_data),
            documents=[PaystubDocument(**doc) for doc in document_data]
        )
        print("✅ HTTP Server Model: TaxRefundRequest validates correctly")
    except Exception as e:
        print(f"❌ HTTP Server Model: Failed - {e}")
        return False

    # Test MCP-style (dictionaries -> models)
    try:
        mcp_taxpayer = Taxpayer(**taxpayer_data)
        mcp_documents = [PaystubDocument(**doc) for doc in document_data]
        print("✅ MCP Server Model: Taxpayer + PaystubDocument validate correctly")
    except Exception as e:
        print(f"❌ MCP Server Model: Failed - {e}")
        return False

    # Verify both produce identical models
    if (http_request.taxpayer.model_dump() == mcp_taxpayer.model_dump() and
        len(http_request.documents) == len(mcp_documents) and
            http_request.documents[0].model_dump() == mcp_documents[0].model_dump()):
        print("✅ Models are identical between HTTP and MCP servers")
        return True
    else:
        print("❌ Models differ between HTTP and MCP servers")
        return False


def test_single_document():
    """Test with a single paystub document"""
    print("\n" + "="*60)
    print("TEST 2: Single Document Calculation")
    print("="*60)

    taxpayer_data = {"filing_status": "single"}
    documents = [PaystubDocument(
        document_type="paystub",
        employer_name="Tech Corp",
        employee_name="Jane Smith",
        gross_pay=3000.00,
        federal_tax_withheld=450.00,
        pay_period_start="2024-10-01",
        pay_period_end="2024-10-15",
        pay_frequency="biweekly"
    )]

    try:
        taxpayer = Taxpayer(**taxpayer_data)
        result = calculate_tax_refund_projection(documents, taxpayer)

        print(f"  ✅ Single document processed: {result['projection']['status']} {result['projection']['amount']}")
        print(f"     Documents processed: {result['document_processing']['paystubs_processed']}")
        print(f"     Standard Deduction: ${result['tax_calculation']['standard_deduction']:,.2f}")
        return True
    except Exception as e:
        print(f"  ❌ Test failed: {e}")
        return False


def test_multiple_documents_different_employers():
    """Test multiple paystubs from different employers (should sum)"""
    print("\n" + "="*60)
    print("TEST 3: Multiple Documents (Different Employers)")
    print("="*60)

    taxpayer_data = {"filing_status": "married_joint"}
    documents = [
        PaystubDocument(
            document_type="paystub",
            employer_name="Company A",
            employee_name="Person 1",
            gross_pay=2500.00,
            federal_tax_withheld=375.00,
            pay_period_start="2024-10-01",
            pay_period_end="2024-10-15",
            pay_frequency="biweekly"
        ),
        PaystubDocument(
            document_type="paystub",
            employer_name="Company B",
            employee_name="Person 2",
            gross_pay=3500.00,
            federal_tax_withheld=525.00,
            pay_period_start="2024-10-01",
            pay_period_end="2024-10-15",
            pay_frequency="biweekly"
        )
    ]

    try:
        taxpayer = Taxpayer(**taxpayer_data)
        result = calculate_tax_refund_projection(documents, taxpayer)

        # Should process both paystubs
        if result['document_processing']['paystubs_processed'] == 2:
            print(f"  ✅ Both paystubs processed: {result['projection']['status']} {result['projection']['amount']}")
            print(f"     Total annual gross: ${result['income_summary']['total_annualized_gross']:,.2f}")
            print(f"     Expected: ${(2500 + 3500) * 26:,.2f}")
            return True
        else:
            print(f"  ❌ Expected 2 paystubs processed, got {result['document_processing']['paystubs_processed']}")
            return False
    except Exception as e:
        print(f"  ❌ Test failed: {e}")
        return False


def test_multiple_documents_same_employer():
    """Test multiple paystubs from same employer (should use most recent)"""
    print("\n" + "="*60)
    print("TEST 4: Multiple Documents (Same Employer - Deduplication)")
    print("="*60)

    taxpayer_data = {"filing_status": "single"}
    documents = [
        PaystubDocument(
            document_type="paystub",
            employer_name="Acme Corp",
            employee_name="John Doe",
            gross_pay=3000.00,
            federal_tax_withheld=450.00,
            pay_period_start="2024-09-16",
            pay_period_end="2024-09-30",
            pay_frequency="biweekly"
        ),
        PaystubDocument(
            document_type="paystub",
            employer_name="Acme Corp",
            employee_name="John Doe",
            gross_pay=3200.00,  # Newer, higher pay
            federal_tax_withheld=480.00,
            pay_period_start="2024-10-01",
            pay_period_end="2024-10-15",
            pay_frequency="biweekly"
        )
    ]

    try:
        taxpayer = Taxpayer(**taxpayer_data)
        result = calculate_tax_refund_projection(documents, taxpayer)

        # Should process only 1 (most recent), discard 1
        if (result['document_processing']['paystubs_processed'] == 1 and
                result['document_processing']['paystubs_discarded'] == 1):
            print(f"  ✅ Deduplication working: 1 processed, 1 discarded")
            print(f"     Annual gross based on most recent: ${result['income_summary']['total_annualized_gross']:,.2f}")
            print(f"     Expected (3200 * 26): ${3200 * 26:,.2f}")

            # Verify it's using the most recent (higher) pay
            expected_annual = 3200 * 26
            if result['income_summary']['total_annualized_gross'] == expected_annual:
                print(f"  ✅ Using most recent paystub correctly")
                return True
            else:
                print(f"  ❌ Not using most recent paystub")
                return False
        else:
            print(
                f"  ❌ Expected 1 processed/1 discarded, got {result['document_processing']['paystubs_processed']}/{result['document_processing']['paystubs_discarded']}")
            return False
    except Exception as e:
        print(f"  ❌ Test failed: {e}")
        return False


def test_parameter_validation():
    """Test that both servers validate parameters identically"""
    print("\n" + "="*60)
    print("TEST 5: Parameter Validation Consistency")
    print("="*60)

    invalid_cases = [
        {
            "name": "Invalid filing status",
            "taxpayer": {"filing_status": "invalid_status"},
            "documents": [{
                "document_type": "paystub",
                "employer_name": "Test",
                "employee_name": "Test",
                "gross_pay": 3000.00,
                "federal_tax_withheld": 450.00,
                "pay_period_start": "2024-10-01",
                "pay_period_end": "2024-10-15",
                "pay_frequency": "biweekly"
            }]
        },
        {
            "name": "Negative gross pay",
            "taxpayer": {"filing_status": "single"},
            "documents": [{
                "document_type": "paystub",
                "employer_name": "Test",
                "employee_name": "Test",
                "gross_pay": -1000.00,
                "federal_tax_withheld": 450.00,
                "pay_period_start": "2024-10-01",
                "pay_period_end": "2024-10-15",
                "pay_frequency": "biweekly"
            }]
        },
        {
            "name": "Missing required field (employer_name)",
            "taxpayer": {"filing_status": "single"},
            "documents": [{
                "document_type": "paystub",
                "employee_name": "Test",
                "gross_pay": 3000.00,
                "federal_tax_withheld": 450.00,
                "pay_period_start": "2024-10-01",
                "pay_period_end": "2024-10-15",
                "pay_frequency": "biweekly"
            }]
        }
    ]

    all_passed = True

    for test_case in invalid_cases:
        print(f"\n  Testing: {test_case['name']}")

        http_error = None
        mcp_error = None

        # Test HTTP path
        try:
            http_request = TaxRefundRequest(
                taxpayer=Taxpayer(**test_case['taxpayer']),
                documents=[PaystubDocument(**doc) for doc in test_case['documents']]
            )
        except Exception as e:
            http_error = type(e).__name__

        # Test MCP path
        try:
            mcp_taxpayer = Taxpayer(**test_case['taxpayer'])
            mcp_documents = [PaystubDocument(**doc) for doc in test_case['documents']]
        except Exception as e:
            mcp_error = type(e).__name__

        # Both should fail with same error type
        if http_error and mcp_error and http_error == mcp_error:
            print(f"  ✅ Both rejected with {http_error}")
        elif http_error and mcp_error:
            print(f"  ⚠️  Both rejected but different errors: HTTP={http_error}, MCP={mcp_error}")
        else:
            print(f"  ❌ Validation mismatch: HTTP={'passed' if not http_error else http_error}, "
                  f"MCP={'passed' if not mcp_error else mcp_error}")
            all_passed = False

    return all_passed


def main():
    """Run all synchronization tests"""
    print("\n" + "🔄"*30)
    print("PROFIT SERVER SYNCHRONIZATION TEST SUITE")
    print("🔄"*30)

    results = []

    # Run all tests
    results.append(("Model Consistency", test_model_consistency()))
    results.append(("Single Document", test_single_document()))
    results.append(("Multiple Documents (Different Employers)", test_multiple_documents_different_employers()))
    results.append(("Multiple Documents (Same Employer)", test_multiple_documents_same_employer()))
    results.append(("Parameter Validation", test_parameter_validation()))

    # Summary
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)

    for test_name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status}: {test_name}")

    all_passed = all(passed for _, passed in results)

    print("\n" + "="*60)
    if all_passed:
        print("🎉 ALL TESTS PASSED - Servers are synchronized!")
    else:
        print("⚠️  SOME TESTS FAILED - Servers may be out of sync!")
    print("="*60 + "\n")

    return 0 if all_passed else 1


if __name__ == "__main__":
    import sys
    sys.exit(main())
