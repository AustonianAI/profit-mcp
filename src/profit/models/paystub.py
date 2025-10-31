"""
Paystub document models for the Profit financial analysis server.
"""

from pydantic import Field, model_validator
from typing import Literal
from profit.models.document import Document


class PaystubDocument(Document):
    """
    Paystub document containing income and withholding information.

    This document type represents a single pay period's earnings and tax withholdings.
    Multiple paystubs can be submitted; if they're from the same employer to the same
    employee, only the most recent will be used. Otherwise, all paystubs are aggregated.
    """
    document_type: Literal["paystub"] = Field(
        default="paystub",
        description="Document type identifier"
    )

    employer_name: str = Field(
        ...,
        description="Employer or company name (used to identify duplicate paystubs)",
        examples=["Acme Corporation"]
    )

    employee_name: str = Field(
        ...,
        description="Employee or payee name (used to identify duplicate paystubs)",
        examples=["John Doe"]
    )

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

    @model_validator(mode='after')
    def set_document_date(self) -> 'PaystubDocument':
        """Automatically set document_date from pay_period_end."""
        if not self.document_date:
            self.document_date = self.pay_period_end
        return self

    class Config:
        json_schema_extra = {
            "example": {
                "document_type": "paystub",
                "employer_name": "Acme Corporation",
                "employee_name": "John Doe",
                "gross_pay": 3000.00,
                "federal_tax_withheld": 450.00,
                "pay_period_start": "2024-10-01",
                "pay_period_end": "2024-10-15",
                "pay_frequency": "biweekly"
            }
        }


# Backward compatibility alias (will be deprecated)
PaystubData = PaystubDocument
