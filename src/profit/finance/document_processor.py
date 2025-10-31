"""
Document processing logic for aggregating financial documents.
Handles multiple document types and deduplication strategies.
"""

from typing import List, Dict, Tuple
from profit.models.document import Document
from profit.models.paystub import PaystubDocument
import logging

logger = logging.getLogger(__name__)


def process_paystubs(paystubs: List[PaystubDocument]) -> Dict[str, float]:
    """
    Process multiple paystubs with deduplication and aggregation.
    
    Strategy:
    1. Group paystubs by (employer_name, employee_name)
    2. For each group, keep only the most recent paystub
    3. Annualize each unique paystub separately
    4. Sum all annualized values
    
    Args:
        paystubs: List of PaystubDocument objects
    
    Returns:
        Dictionary containing:
        - total_annual_gross: Total annualized gross income
        - total_annual_withheld: Total annualized federal withholding
        - paystubs_processed: Number of unique paystubs used
        - paystubs_discarded: Number of duplicate paystubs ignored
        - details: List of processed paystub details
    """
    if not paystubs:
        logger.warning("No paystubs provided to process")
        return {
            "total_annual_gross": 0.0,
            "total_annual_withheld": 0.0,
            "paystubs_processed": 0,
            "paystubs_discarded": 0,
            "details": []
        }
    
    logger.info(f"Processing {len(paystubs)} paystub(s)")
    
    # Group by (employer, employee)
    grouped: Dict[Tuple[str, str], List[PaystubDocument]] = {}
    for paystub in paystubs:
        key = (paystub.employer_name, paystub.employee_name)
        if key not in grouped:
            grouped[key] = []
        grouped[key].append(paystub)
    
    # Keep most recent from each group
    unique_paystubs: List[PaystubDocument] = []
    total_discarded = 0
    
    for (employer, employee), stubs in grouped.items():
        if len(stubs) > 1:
            # Sort by pay_period_end and keep the most recent
            stubs_sorted = sorted(stubs, key=lambda p: p.pay_period_end, reverse=True)
            most_recent = stubs_sorted[0]
            unique_paystubs.append(most_recent)
            discarded = len(stubs) - 1
            total_discarded += discarded
            logger.info(
                f"Found {len(stubs)} paystubs for {employee} at {employer}, "
                f"using most recent ({most_recent.pay_period_end}), "
                f"discarding {discarded} older paystub(s)"
            )
        else:
            unique_paystubs.append(stubs[0])
            logger.info(f"Using paystub for {employee} at {employer}")
    
    # Annualize each unique paystub
    periods_per_year = {
        "weekly": 52,
        "biweekly": 26,
        "semi-monthly": 24,
        "monthly": 12
    }
    
    total_annual_gross = 0.0
    total_annual_withheld = 0.0
    details = []
    
    for paystub in unique_paystubs:
        periods = periods_per_year[paystub.pay_frequency]
        annual_gross = paystub.gross_pay * periods
        annual_withheld = paystub.federal_tax_withheld * periods
        
        total_annual_gross += annual_gross
        total_annual_withheld += annual_withheld
        
        details.append({
            "employer": paystub.employer_name,
            "employee": paystub.employee_name,
            "gross_pay": paystub.gross_pay,
            "federal_tax_withheld": paystub.federal_tax_withheld,
            "pay_frequency": paystub.pay_frequency,
            "periods_per_year": periods,
            "annualized_gross": annual_gross,
            "annualized_withheld": annual_withheld,
            "pay_period_end": paystub.pay_period_end
        })
        
        logger.info(
            f"Annualized {employee} at {employer}: "
            f"gross=${annual_gross:,.2f}, withheld=${annual_withheld:,.2f}"
        )
    
    logger.info(
        f"Total aggregated: gross=${total_annual_gross:,.2f}, "
        f"withheld=${total_annual_withheld:,.2f} "
        f"({len(unique_paystubs)} paystub(s) processed, {total_discarded} discarded)"
    )
    
    return {
        "total_annual_gross": round(total_annual_gross, 2),
        "total_annual_withheld": round(total_annual_withheld, 2),
        "paystubs_processed": len(unique_paystubs),
        "paystubs_discarded": total_discarded,
        "details": details
    }


def process_documents(documents: List[Document]) -> Dict[str, any]:
    """
    Process all financial documents and extract income/withholding information.
    
    Currently supports:
    - PaystubDocument: Aggregated with deduplication
    
    Future document types (W-2, 1099, etc.) will be added here.
    
    Args:
        documents: List of Document objects (polymorphic)
    
    Returns:
        Dictionary containing:
        - total_annual_gross: Total annualized gross income
        - total_annual_withheld: Total annualized federal withholding
        - document_summary: Summary of documents processed
        - paystub_details: Detailed paystub processing info (if any paystubs)
    """
    logger.info(f"Processing {len(documents)} document(s)")
    
    # Filter documents by type
    paystubs = [doc for doc in documents if isinstance(doc, PaystubDocument)]
    
    logger.info(
        f"Document breakdown: {len(paystubs)} paystub(s)"
    )
    
    # Process paystubs
    if paystubs:
        paystub_result = process_paystubs(paystubs)
        total_annual_gross = paystub_result["total_annual_gross"]
        total_annual_withheld = paystub_result["total_annual_withheld"]
    else:
        paystub_result = None
        total_annual_gross = 0.0
        total_annual_withheld = 0.0
        logger.warning("No paystubs found in documents")
    
    # Future: Add other document type processing here
    # w2s = [doc for doc in documents if isinstance(doc, W2Document)]
    # if w2s:
    #     w2_result = process_w2s(w2s)
    #     total_annual_gross += w2_result["total_gross"]
    #     ...
    
    return {
        "total_annual_gross": total_annual_gross,
        "total_annual_withheld": total_annual_withheld,
        "document_summary": {
            "total_documents": len(documents),
            "paystubs": len(paystubs),
            # Future document types will be added here
        },
        "paystub_details": paystub_result
    }

