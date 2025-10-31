"""
Base document models for the Profit financial analysis server.
Provides a flexible architecture for different financial document types.
"""

from pydantic import BaseModel, Field, ConfigDict
from typing import Literal, Optional


class Document(BaseModel):
    """
    Base class for all financial documents.

    All document types should inherit from this base class to ensure
    consistent structure and enable polymorphic document processing.
    """
    model_config = ConfigDict(use_enum_values=True)

    document_type: str = Field(
        ...,
        description="Type of document (e.g., 'paystub', 'w2', '1099')"
    )
    document_date: Optional[str] = Field(
        None,
        description="Date of document in YYYY-MM-DD format",
        pattern=r"^\d{4}-\d{2}-\d{2}$"
    )
