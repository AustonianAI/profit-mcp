"""
FastAPI HTTP Server for Profit Financial Analysis.
Provides REST API endpoints for financial analysis and tax projections.
"""

from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from profit.models.taxpayer import TaxRefundRequest
from profit.finance.projections import calculate_tax_refund_projection
import uvicorn
import logging

# Configure logging for API server
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI application
app = FastAPI(
    title="Profit Financial API",
    description="REST API for financial analysis, tax projections, and accounting tools",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc"
)


@app.get("/")
async def root():
    """
    Root endpoint providing API information.
    """
    return {
        "name": "Profit Financial API",
        "version": "0.1.0",
        "description": "Financial analysis and tax projection API",
        "endpoints": {
            "POST /api/project-tax-refund": "Calculate tax refund projections from paystub data",
            "GET /health": "Health check endpoint",
            "GET /docs": "Interactive API documentation (Swagger UI)",
            "GET /redoc": "Alternative API documentation (ReDoc)"
        }
    }


@app.get("/health")
async def health_check():
    """
    Health check endpoint for monitoring.
    """
    return {
        "status": "healthy",
        "service": "profit-api"
    }


@app.post("/api/project-tax-refund")
async def project_tax_refund_endpoint(request: TaxRefundRequest):
    """
    Calculate tax refund projection based on financial documents and taxpayer data.

    This endpoint accepts financial documents (paystubs, W-2s, etc.) and taxpayer characteristics,
    then returns a tax refund projection including annualized income calculations,
    effective tax rates, and additional deductions for age/blindness.
    
    Supports multiple documents with intelligent processing:
    - Multiple paystubs from different employers/employees are summed
    - Multiple paystubs from same employer+employee use only the most recent

    Args:
        request: TaxRefundRequest containing taxpayer and documents (list of financial documents)

    Returns:
        JSON response with tax refund projection analysis

    Raises:
        HTTPException: If there's an error processing the request data

    Example:
        POST /api/project-tax-refund
        {
            "taxpayer": {
                "filing_status": "married_joint",
                "primary_age_65_or_older": true,
                "spouse_age_65_or_older": true
            },
            "documents": [{
                "document_type": "paystub",
                "employer_name": "Acme Corp",
                "employee_name": "John Doe",
                "gross_pay": 3000.00,
                "federal_tax_withheld": 450.00,
                "pay_period_start": "2024-10-01",
                "pay_period_end": "2024-10-15",
                "pay_frequency": "biweekly"
            }]
        }
    """
    taxpayer = request.taxpayer
    documents = request.documents
    
    logger.info(
        f"Received tax refund request: {len(documents)} document(s), "
        f"filing_status={taxpayer.filing_status}"
    )
    
    # Log taxpayer characteristics
    primary_count, spouse_count = taxpayer.get_additional_deduction_count()
    if primary_count > 0 or spouse_count > 0:
        logger.info(f"Taxpayer characteristics: primary_qualifications={primary_count}, spouse_qualifications={spouse_count}")
    
    try:
        # Call the shared business logic
        result = calculate_tax_refund_projection(documents, taxpayer)
        logger.info(
            f"Tax refund calculation successful: {result['projection']['status']} "
            f"{result['projection']['amount']} "
            f"({result['document_processing']['paystubs_processed']} paystub(s) processed)"
        )
        return JSONResponse(content=result, status_code=200)

    except ValueError as e:
        logger.error(f"Invalid request data: {str(e)}")
        raise HTTPException(
            status_code=400,
            detail=f"Invalid request data: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Error processing request: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Error processing request: {str(e)}"
        )


def main():
    """
    Run the FastAPI server with uvicorn.
    Uses reload=True for development, set reload=False for production.
    """
    import sys
    import os

    # Ensure we're running from the right directory
    project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    if project_root not in sys.path:
        sys.path.insert(0, project_root)

    logger.info(f"Starting Profit API server from {project_root}")

    uvicorn.run(
        "profit.servers.http_server:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        reload_dirs=[os.path.join(project_root, "src", "profit")],
        log_level="info"
    )


if __name__ == "__main__":
    main()
