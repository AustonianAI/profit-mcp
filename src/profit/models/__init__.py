"""
Data models for the Profit financial analysis server.
"""

from .document import Document
from .paystub import PaystubDocument, PaystubData  # PaystubData is backward compat alias
from .taxpayer import Taxpayer, TaxRefundRequest

__all__ = [
    "Document",
    "PaystubDocument",
    "PaystubData",  # Backward compatibility
    "Taxpayer",
    "TaxRefundRequest",
]
