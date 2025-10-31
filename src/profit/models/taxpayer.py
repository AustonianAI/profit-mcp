"""
Taxpayer models for tax calculation.
Represents the tax filing entity with characteristics that affect tax liability.
"""

from profit.models.paystub import PaystubDocument
from profit.models.document import Document
from typing import List, Union
from pydantic import BaseModel, Field, field_validator, model_validator
from typing import Optional, Literal, List, Union, Annotated


class Taxpayer(BaseModel):
    """
    Represents a taxpayer with filing status and characteristics.

    This model captures the essential taxpayer information needed for tax calculations,
    including filing status and characteristics that affect standard deductions
    (age 65+ and blindness for both primary taxpayer and spouse).
    """

    filing_status: Literal["single", "married_joint", "married_separate", "head_of_household"] = Field(
        ...,
        description="Tax filing status",
        examples=["single"]
    )

    primary_age_65_or_older: bool = Field(
        default=False,
        description="Whether the primary taxpayer is 65 or older"
    )

    primary_blind: bool = Field(
        default=False,
        description="Whether the primary taxpayer is legally blind"
    )

    spouse_age_65_or_older: Optional[bool] = Field(
        default=None,
        description="Whether the spouse is 65 or older (only applicable for married_joint)"
    )

    spouse_blind: Optional[bool] = Field(
        default=None,
        description="Whether the spouse is legally blind (only applicable for married_joint)"
    )

    qualifying_children: int = Field(
        default=0,
        description="Number of children under age 17 who qualify for the child tax credit",
        ge=0
    )

    other_dependents: int = Field(
        default=0,
        description="Number of other dependents (not qualifying for child tax credit)",
        ge=0
    )

    @model_validator(mode='after')
    def validate_spouse_fields(self) -> 'Taxpayer':
        """
        Validate that spouse fields are only provided for married_joint filing status.
        Clear spouse fields if filing status is not married_joint.
        """
        if self.filing_status != "married_joint":
            # Clear spouse fields for non-joint filers
            if self.spouse_age_65_or_older is not None or self.spouse_blind is not None:
                # Set to None rather than raising error for better UX
                self.spouse_age_65_or_older = None
                self.spouse_blind = None

        return self

    def get_additional_deduction_count(self) -> tuple[int, int]:
        """
        Calculate the number of additional standard deduction qualifications.

        Returns:
            Tuple of (primary_count, spouse_count) where each count represents
            the number of qualifying characteristics (age 65+ or blind)
        """
        primary_count = 0
        if self.primary_age_65_or_older:
            primary_count += 1
        if self.primary_blind:
            primary_count += 1

        spouse_count = 0
        if self.filing_status == "married_joint":
            if self.spouse_age_65_or_older:
                spouse_count += 1
            if self.spouse_blind:
                spouse_count += 1

        return primary_count, spouse_count

    class Config:
        json_schema_extra = {
            "examples": [
                {
                    "filing_status": "single",
                    "primary_age_65_or_older": False,
                    "primary_blind": False,
                    "qualifying_children": 0,
                    "other_dependents": 0
                },
                {
                    "filing_status": "married_joint",
                    "primary_age_65_or_older": True,
                    "primary_blind": False,
                    "spouse_age_65_or_older": True,
                    "spouse_blind": False,
                    "qualifying_children": 2,
                    "other_dependents": 0
                },
                {
                    "filing_status": "head_of_household",
                    "primary_age_65_or_older": False,
                    "primary_blind": True,
                    "qualifying_children": 1,
                    "other_dependents": 1
                }
            ]
        }


class TaxRefundRequest(BaseModel):
    """
    Request model for tax refund projection combining taxpayer and financial documents.

    This model serves as the input for tax refund calculations. It accepts multiple
    financial documents (e.g., paystubs, W-2s) and processes them according to the
    document type. For paystubs from the same employer/employee, only the most recent
    is used. Otherwise, all documents are aggregated.
    """

    taxpayer: Taxpayer = Field(
        ...,
        description="Taxpayer information including filing status and characteristics"
    )

    documents: List[Annotated[Union['PaystubDocument'], Field(discriminator='document_type')]] = Field(
        ...,
        description="List of financial documents (paystubs, W-2s, etc.)",
        min_length=1
    )

    class Config:
        json_schema_extra = {
            "examples": [
                {
                    "taxpayer": {
                        "filing_status": "single",
                        "primary_age_65_or_older": False,
                        "primary_blind": False
                    },
                    "documents": [
                        {
                            "document_type": "paystub",
                            "employer_name": "Acme Corporation",
                            "employee_name": "John Doe",
                            "gross_pay": 3000.00,
                            "federal_tax_withheld": 450.00,
                            "pay_period_start": "2024-10-01",
                            "pay_period_end": "2024-10-15",
                            "pay_frequency": "biweekly"
                        }
                    ]
                },
                {
                    "taxpayer": {
                        "filing_status": "married_joint",
                        "primary_age_65_or_older": True,
                        "spouse_age_65_or_older": True
                    },
                    "documents": [
                        {
                            "document_type": "paystub",
                            "employer_name": "Company A",
                            "employee_name": "Jane Smith",
                            "gross_pay": 2500.00,
                            "federal_tax_withheld": 375.00,
                            "pay_period_start": "2024-10-01",
                            "pay_period_end": "2024-10-15",
                            "pay_frequency": "biweekly"
                        },
                        {
                            "document_type": "paystub",
                            "employer_name": "Company B",
                            "employee_name": "John Smith",
                            "gross_pay": 3500.00,
                            "federal_tax_withheld": 525.00,
                            "pay_period_start": "2024-10-01",
                            "pay_period_end": "2024-10-15",
                            "pay_frequency": "biweekly"
                        }
                    ]
                }
            ]
        }


# Import for type hints

# Rebuild model to resolve forward references
TaxRefundRequest.model_rebuild()
