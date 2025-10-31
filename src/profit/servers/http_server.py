"""
FastAPI HTTP Server for Profit Financial Analysis.
Provides REST API endpoints for financial analysis and tax projections.
"""

from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from models import PaystubData
from finance import calculate_tax_refund_projection
import uvicorn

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
async def project_tax_refund_endpoint(paystub: PaystubData):
    """
    Calculate tax refund projection based on paystub data.

    This endpoint accepts paystub information and returns a tax refund projection
    including annualized income calculations and effective tax rates.

    Args:
        paystub: PaystubData model containing paystub information

    Returns:
        JSON response with tax refund projection analysis

    Raises:
        HTTPException: If there's an error processing the paystub data

    Example:
        POST /api/project-tax-refund
        {
            "gross_pay": 3000.00,
            "federal_tax_withheld": 450.00,
            "pay_period_start": "2024-10-01",
            "pay_period_end": "2024-10-15",
            "pay_frequency": "biweekly"
        }
    """
    try:
        # Call the shared business logic
        result = calculate_tax_refund_projection(paystub)
        return JSONResponse(content=result, status_code=200)

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid paystub data: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing paystub data: {str(e)}"
        )


def main():
    """
    Run the FastAPI server with uvicorn.
    """
    uvicorn.run(
        "api:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )


if __name__ == "__main__":
    main()
