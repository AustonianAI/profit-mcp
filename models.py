"""
Data models for the Profit financial analysis server.
"""

from pydantic import BaseModel, Field
from typing import Literal


class PaystubData(BaseModel):
    """
    Minimal paystub data required for tax refund projection.
    """
    gross_pay: float = Field(
        ...,
        description="Gross income for the pay period",
        gt=0,
        examples=[3000.00]
    )
    federal_tax_withheld: float = Field(
        ...,
        description="Federal tax withheld for the pay period",
        ge=0,
        examples=[450.00]
    )
    pay_period_start: str = Field(
        ...,
        description="Start date of pay period (YYYY-MM-DD format)",
        pattern=r"^\d{4}-\d{2}-\d{2}$",
        examples=["2024-10-01"]
    )
    pay_period_end: str = Field(
        ...,
        description="End date of pay period (YYYY-MM-DD format)",
        pattern=r"^\d{4}-\d{2}-\d{2}$",
        examples=["2024-10-15"]
    )
    pay_frequency: Literal["weekly", "biweekly", "semi-monthly", "monthly"] = Field(
        ...,
        description="How often the employee is paid",
        examples=["biweekly"]
    )
    filing_status: Literal["single", "married_joint", "married_separate", "head_of_household"] = Field(
        default="single",
        description="Tax filing status for calculating federal income tax",
        examples=["single"]
    )

    class Config:
        json_schema_extra = {
            "example": {
                "gross_pay": 3000.00,
                "federal_tax_withheld": 450.00,
                "pay_period_start": "2024-10-01",
                "pay_period_end": "2024-10-15",
                "pay_frequency": "biweekly",
                "filing_status": "single"
            }
        }
