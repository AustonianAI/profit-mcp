"""
Profit MCP Server - Financial analysis tools for Claude Desktop.
Provides tax refund projections and other financial analysis capabilities via MCP.
"""

import json
from typing import Dict, Any, List
from mcp.server.fastmcp import FastMCP
from profit.models.document import Document
from profit.models.paystub import PaystubDocument
from profit.models.taxpayer import Taxpayer, TaxRefundRequest
from profit.finance.projections import calculate_tax_refund_projection

# Initialize FastMCP server
mcp = FastMCP("profit")


@mcp.tool()
async def project_tax_refund(
    taxpayer: Dict[str, Any],
    documents: List[Dict[str, Any]]
) -> str:
    """
    Project potential tax refund based on financial documents and taxpayer characteristics.

    This tool helps estimate tax refunds by analyzing financial documents (paystubs, W-2s, etc.)
    and taxpayer characteristics. It includes additional standard deductions for taxpayers who 
    are 65 or older or blind.

    Supports multiple documents with intelligent processing:
    - Multiple paystubs from different employers/employees are summed
    - Multiple paystubs from same employer+employee use only the most recent

    Args:
        taxpayer: Dictionary containing taxpayer information with the following keys:
            - filing_status (str): One of "single", "married_joint", "married_separate", "head_of_household"
            - primary_age_65_or_older (bool, optional): Whether primary taxpayer is 65+ (default: False)
            - primary_blind (bool, optional): Whether primary taxpayer is legally blind (default: False)
            - spouse_age_65_or_older (bool, optional): Whether spouse is 65+ (only for married_joint, default: False)
            - spouse_blind (bool, optional): Whether spouse is legally blind (only for married_joint, default: False)
            - qualifying_children (int, optional): Number of children under 17 qualifying for child tax credit (default: 0)
            - other_dependents (int, optional): Number of other dependents (default: 0)

        documents: List of document dictionaries. Each paystub document should contain:
            - document_type (str): "paystub"
            - employer_name (str): Employer or company name
            - employee_name (str): Employee or payee name
            - gross_pay (float): Gross income for the pay period (must be positive)
            - federal_tax_withheld (float): Federal tax withheld (0 or positive)
            - pay_period_start (str): Start date in YYYY-MM-DD format (e.g., "2024-10-01")
            - pay_period_end (str): End date in YYYY-MM-DD format (e.g., "2024-10-15")
            - pay_frequency (str): One of "weekly", "biweekly", "semi-monthly", "monthly"

    Returns:
        A formatted string containing the complete tax refund projection analysis

    Example:
        User says: "I got my paystub from Acme Corp. Gross pay is $5000, federal tax withheld is $750,
                    pay period is Oct 1-15, 2024, and I'm paid biweekly. I'm married filing jointly,
                    both my spouse and I are over 65 and blind, and we have 2 young children."

        You should extract the information and call:
        project_tax_refund(
            taxpayer={
                "filing_status": "married_joint",
                "primary_age_65_or_older": true,
                "primary_blind": true,
                "spouse_age_65_or_older": true,
                "spouse_blind": true,
                "qualifying_children": 2,
                "other_dependents": 0
            },
            documents=[{
                "document_type": "paystub",
                "employer_name": "Acme Corp",
                "employee_name": "John Doe",  # Extract from context or ask user
                "gross_pay": 5000.00,
                "federal_tax_withheld": 750.00,
                "pay_period_start": "2024-10-01",
                "pay_period_end": "2024-10-15",
                "pay_frequency": "biweekly"
            }]
        )

        If user doesn't mention characteristics, omit those fields (they default to False).
        If user says "married" without specifying, assume "married_joint".
        Spouse characteristics only apply when filing_status is "married_joint".
        For multiple paystubs, include all in the documents list.
    """
    try:
        # Parse documents into appropriate Document types
        parsed_documents = []
        for doc_dict in documents:
            doc_type = doc_dict.get("document_type", "paystub")
            if doc_type == "paystub":
                parsed_documents.append(PaystubDocument(**doc_dict))
            # Future: Add other document types here
            # elif doc_type == "w2":
            #     parsed_documents.append(W2Document(**doc_dict))

        # Create TaxRefundRequest model
        request = TaxRefundRequest(
            taxpayer=Taxpayer(**taxpayer),
            documents=parsed_documents
        )

        # Call the shared business logic
        result = calculate_tax_refund_projection(request.documents, request.taxpayer)

        # Format the result as a readable string for Claude to present
        tax_year = result['assumptions'][0].split(': ')[1]  # Extract year from assumptions
        output = f"""
Tax Refund Projection Analysis ({tax_year})
{'=' * 60}

DOCUMENT PROCESSING:
- Documents Submitted: {result['document_processing']['total_documents_submitted']}
- Paystubs Processed: {result['document_processing']['paystubs_processed']}
- Paystubs Discarded: {result['document_processing']['paystubs_discarded']}
"""

        # Add paystub details if available
        if result['document_processing']['paystub_details']:
            output += "\nPAYSTUB DETAILS:\n"
            for detail in result['document_processing']['paystub_details']:
                output += f"- {detail['employee']} at {detail['employer']}\n"
                output += f"  Period Pay: ${
                    detail['gross_pay']: ,.2f}, Withheld: ${
                    detail['federal_tax_withheld']: ,.2f} \n"
                output += f"  Annualized: ${
                    detail['annualized_gross']: ,.2f}  gross, ${
                    detail['annualized_withheld']: ,.2f}  withheld\n"

        output += f"""
TAXPAYER INFORMATION:
- Filing Status: {result['taxpayer_info']['filing_status'].replace('_', ' ').title()}
- Primary Age 65+: {'Yes' if result['taxpayer_info']['primary_age_65_or_older'] else 'No'}
- Primary Blind: {'Yes' if result['taxpayer_info']['primary_blind'] else 'No'}"""

        # Add spouse information if applicable
        if result['taxpayer_info']['filing_status'] == 'married_joint':
            output += f"""
- Spouse Age 65+: {'Yes' if result['taxpayer_info']['spouse_age_65_or_older'] else 'No'}
- Spouse Blind: {'Yes' if result['taxpayer_info']['spouse_blind'] else 'No'}"""

        # Add dependent information
        taxpayer_obj = Taxpayer(**result['taxpayer_info'])
        if taxpayer_obj.qualifying_children > 0 or taxpayer_obj.other_dependents > 0:
            output += f"""
- Qualifying Children: {taxpayer_obj.qualifying_children}
- Other Dependents: {taxpayer_obj.other_dependents}"""

        output += f"""

INCOME SUMMARY:
- Total Annualized Gross: ${result['income_summary']['total_annualized_gross']:,.2f}
- Total Annualized Withholding: ${result['income_summary']['total_annualized_withholding']:,.2f}

TAX CALCULATION ({tax_year} IRS):
- Standard Deduction: ${result['tax_calculation']['standard_deduction']:,.2f}
- Taxable Income: ${result['tax_calculation']['taxable_income']:,.2f}
- Tax Before Credits: ${result['tax_calculation']['tax_before_credits']:,.2f}

💰 TAX CREDITS APPLIED:
- Child Tax Credit: ${result['tax_calculation']['tax_credits']['child_tax_credit']:,.2f}
- Other Dependent Credit: ${result['tax_calculation']['tax_credits']['other_dependent_credit']:,.2f}
- Total Credits: ${result['tax_calculation']['tax_credits']['total_credits']:,.2f}

- Federal Tax Owed (After Credits): ${result['tax_calculation']['federal_tax_owed']:,.2f}
- Tax Bracket: {result['tax_calculation']['tax_bracket_range']}
- Marginal Tax Rate: {result['tax_calculation']['marginal_tax_bracket']}
- Effective Tax Rate: {result['tax_calculation']['effective_tax_rate_percent']:.2f}%

{'=' * 60}
{result['projection']['status']}: {result['projection']['amount']}
{'=' * 60}

ASSUMPTIONS:
"""
        for assumption in result['assumptions']:
            output += f"• {assumption}\n"

        output += f"\nDISCLAIMER:\n{result['disclaimer']}"

        return output.strip()

    except ValueError as e:
        return f"Invalid input data: {str(e)}"
    except Exception as e:
        return f"Error processing paystub data: {str(e)}"


def main():
    """
    Run the MCP server using stdio transport for Claude Desktop integration.
    """
    mcp.run(transport='stdio')


if __name__ == "__main__":
    main()
