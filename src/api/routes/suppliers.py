"""Supplier API Routes"""

from typing import List, Optional
from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel

from ...knowledge_graph.schema import Supplier, SupplierStatus

router = APIRouter()


class SupplierCreate(BaseModel):
    name: str
    location: str
    contact_email: str
    contact_phone: Optional[str] = None
    rating: float = 0
    reliability_score: float = 0.5
    lead_time_days: int = 7
    minimum_order_value: float = 0
    payment_terms: Optional[str] = None
    certifications: List[str] = []
    tags: List[str] = []


class SupplierUpdate(BaseModel):
    name: Optional[str] = None
    location: Optional[str] = None
    contact_email: Optional[str] = None
    contact_phone: Optional[str] = None
    status: Optional[SupplierStatus] = None
    rating: Optional[float] = None
    reliability_score: Optional[float] = None
    lead_time_days: Optional[int] = None
    payment_terms: Optional[str] = None


@router.post("/", response_model=dict)
async def create_supplier(supplier: SupplierCreate, request: Request):
    """Create a new supplier"""
    service = request.app.state.supplier_service
    result = service.create_supplier(supplier.model_dump())
    return {
        "id": result.id,
        "message": "Supplier created successfully",
        "supplier": result.model_dump(),
    }


@router.get("/{supplier_id}")
async def get_supplier(supplier_id: str, request: Request):
    """Get supplier by ID"""
    service = request.app.state.supplier_service
    supplier = service.get_supplier(supplier_id)

    if not supplier:
        raise HTTPException(status_code=404, detail="Supplier not found")

    return supplier


@router.get("/")
async def list_suppliers(
    request: Request,
    status: Optional[SupplierStatus] = None,
    category: Optional[str] = None,
):
    """List all suppliers with optional filters"""
    service = request.app.state.supplier_service
    suppliers = service.list_suppliers(status=status, category=category)
    return {
        "count": len(suppliers),
        "suppliers": suppliers,
    }


@router.patch("/{supplier_id}")
async def update_supplier(
    supplier_id: str,
    updates: SupplierUpdate,
    request: Request
):
    """Update supplier information"""
    service = request.app.state.supplier_service
    result = service.update_supplier(
        supplier_id,
        updates.model_dump(exclude_unset=True)
    )

    if not result:
        raise HTTPException(status_code=404, detail="Supplier not found")

    return {
        "message": "Supplier updated successfully",
        "supplier": result,
    }


@router.get("/{supplier_id}/performance")
async def get_supplier_performance(supplier_id: str, request: Request):
    """Get supplier performance metrics"""
    service = request.app.state.supplier_service
    performance = service.get_supplier_performance(supplier_id)

    if not performance.get("supplier_id"):
        raise HTTPException(status_code=404, detail="Supplier not found")

    return performance


@router.post("/{supplier_id}/certifications")
async def add_certification(
    supplier_id: str,
    certification: str,
    request: Request
):
    """Add a certification to a supplier"""
    service = request.app.state.supplier_service
    success = service.add_supplier_certification(supplier_id, certification)

    if not success:
        raise HTTPException(status_code=404, detail="Supplier not found")

    return {"message": "Certification added successfully"}


@router.post("/{supplier_id}/rate")
async def rate_supplier(
    supplier_id: str,
    rating: float,
    request: Request,
    reliability_score: Optional[float] = None
):
    """Rate a supplier"""
    service = request.app.state.supplier_service
    success = service.rate_supplier(supplier_id, rating, reliability_score)

    if not success:
        raise HTTPException(status_code=404, detail="Supplier not found")

    return {"message": "Supplier rated successfully"}
