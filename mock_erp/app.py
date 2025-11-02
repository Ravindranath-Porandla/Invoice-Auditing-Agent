"""
mock_erp/app.py
---------------
A mock ERP REST API built using FastAPI.

This provides sample endpoints for:
 - Vendors
 - Products
 - Invoices

The BusinessValidationAgent calls this API to cross-check
invoice fields (vendor, SKU, etc.) for verification.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict

app = FastAPI(
    title="Mock ERP API",
    description="Simulated ERP system for invoice validation.",
    version="1.0.0",
)

# --- Mock ERP Database (in-memory) ---

VENDORS = {
    "ACME Corp": {"id": 1, "country": "USA", "currency": "USD"},
    "Globex Ltd": {"id": 2, "country": "UK", "currency": "GBP"},
    "Innova Pvt Ltd": {"id": 3, "country": "India", "currency": "INR"},
}

PRODUCTS = {
    "SKU-101": {"name": "Wireless Mouse", "price": 25.5, "stock": 200},
    "SKU-102": {"name": "Keyboard", "price": 45.0, "stock": 150},
    "SKU-103": {"name": "HD Monitor", "price": 180.0, "stock": 80},
}


class ERPVendor(BaseModel):
    id: int
    country: str
    currency: str


class ERPProduct(BaseModel):
    name: str
    price: float
    stock: int


# --- Routes ---

@app.get("/api/erp/vendors/{vendor_name}", response_model=ERPVendor)
def get_vendor(vendor_name: str):
    """Fetch vendor details by name."""
    vendor = VENDORS.get(vendor_name)
    if not vendor:
        raise HTTPException(status_code=404, detail="Vendor not found")
    return vendor


@app.get("/api/erp/products/{sku}", response_model=ERPProduct)
def get_product(sku: str):
    """Fetch product details by SKU."""
    product = PRODUCTS.get(sku)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@app.get("/api/erp/health")
def health_check():
    """Simple health check."""
    return {"status": "ERP API running successfully"}


@app.get("/")
def root():
    """Root endpoint."""
    return {
        "message": "Welcome to Mock ERP API!",
        "endpoints": [
            "/api/erp/vendors/{vendor_name}",
            "/api/erp/products/{sku}",
            "/api/erp/health",
        ],
    }
