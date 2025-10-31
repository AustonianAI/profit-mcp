"""
Profit MCP Server - Financial analysis tools for Claude Desktop.
Provides tax refund projections and other financial analysis capabilities via MCP.
"""

import json
from mcp.server.fastmcp import FastMCP
from profit.models.paystub import PaystubData
from profit.finance.projections import calculate_tax_refund_projection

# Initialize FastMCP server
mcp = FastMCP("profit")


@mcp.tool()
async def project_tax_refund(
    gross_pay: float,
    federal_tax_withheld: float,
    pay_period_start: str,
    pay_period_end: str,
    pay_frequency: str,
    filing_status: str = "single"
) -> str:
    """
    Project potential tax refund based on paystub information using 2024 IRS tax brackets.

    This tool helps estimate tax refunds by analyzing paystub data. When the user
    provides paystub information (from a PDF, image, or manual entry), use this tool
    to calculate federal income tax projections.

    Args:
        gross_pay: Gross income for the pay period (must be positive)
        federal_tax_withheld: Federal tax withheld for the pay period (0 or positive)
        pay_period_start: Start date of pay period in YYYY-MM-DD format (e.g., "2024-10-01")
        pay_period_end: End date of pay period in YYYY-MM-DD format (e.g., "2024-10-15")
        pay_frequency: How often paid - one of: "weekly", "biweekly", "semi-monthly", "monthly"
        filing_status: Tax filing status - one of: "single", "married_joint", "married_separate", "head_of_household" (default: "single")

    Returns:
        A formatted string containing the complete tax refund projection analysis

    Example:
        User says: "I got my paystub. Gross pay is $3000, federal tax withheld is $450,
                    pay period is Oct 1-15, 2024, and I'm paid biweekly. I'm single."

        You should extract the information and call:
        project_tax_refund(
            gross_pay=3000.00,
            federal_tax_withheld=450.00,
            pay_period_start="2024-10-01",
            pay_period_end="2024-10-15",
            pay_frequency="biweekly",
            filing_status="single"
        )

        If user doesn't mention filing status, default to "single".
        If user says "married" without specifying, assume "married_joint".
    """
    try:
        # Create PaystubData model from the parameters
        paystub_data = PaystubData(
            gross_pay=gross_pay,
            federal_tax_withheld=federal_tax_withheld,
            pay_period_start=pay_period_start,
            pay_period_end=pay_period_end,
            pay_frequency=pay_frequency,
            filing_status=filing_status
        )

        # Call the shared business logic
        result = calculate_tax_refund_projection(paystub_data)

        # Format the result as a readable string for Claude to present
        tax_year = result['assumptions'][0].split(': ')[1]  # Extract year from assumptions
        output = f"""
Tax Refund Projection Analysis ({tax_year})
{'=' * 60}

PAYSTUB DATA:
- Gross Pay: ${result['received_data']['gross_pay']:,.2f}
- Federal Tax Withheld: ${result['received_data']['federal_tax_withheld']:,.2f}
- Pay Period: {result['received_data']['pay_period_start']} to {result['received_data']['pay_period_end']} ({result['annualization']['pay_period_days']} days)
- Pay Frequency: {result['received_data']['pay_frequency'].title()}
- Filing Status: {result['received_data']['filing_status'].replace('_', ' ').title()}

ANNUALIZED PROJECTIONS:
- Pay Periods Per Year: {result['annualization']['periods_per_year']}
- Annualized Gross Income: ${result['annualization']['annualized_gross_income']:,.2f}
- Annualized Federal Withholding: ${result['annualization']['annualized_federal_withholding']:,.2f}
- Current Withholding Rate: {result['annualization']['effective_withholding_rate_percent']:.2f}%

TAX CALCULATION (2024 IRS):
- Standard Deduction: ${result['tax_calculation']['standard_deduction']:,.2f}
- Taxable Income: ${result['tax_calculation']['taxable_income']:,.2f}
- Federal Tax Owed: ${result['tax_calculation']['federal_tax_owed']:,.2f}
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
