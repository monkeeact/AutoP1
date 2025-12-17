"""Procurement API Routes"""

from typing import Optional, Dict, Any
from datetime import datetime
from fastapi import APIRouter, HTTPException, Request, BackgroundTasks
from pydantic import BaseModel

from ...knowledge_graph.schema import RequirementPriority

router = APIRouter()


class RequirementCreate(BaseModel):
    title: str
    description: str
    priority: RequirementPriority = RequirementPriority.MEDIUM
    quantity: float
    budget: float
    required_by: datetime
    category: str
    specifications: Dict[str, Any] = {}


class NegotiationRequest(BaseModel):
    supplier_id: str
    target_price: float
    quantity: int


@router.post("/requirements")
async def create_requirement(req: RequirementCreate, request: Request):
    """Create a new procurement requirement"""
    service = request.app.state.procurement_service
    result = await service.create_requirement(req.model_dump())

    return {
        "id": result.id,
        "message": "Requirement created successfully",
        "requirement": result.model_dump(),
    }


@router.get("/requirements/{requirement_id}")
async def get_requirement(requirement_id: str, request: Request):
    """Get a requirement by ID"""
    service = request.app.state.procurement_service
    requirement = service.get_requirement(requirement_id)

    if not requirement:
        raise HTTPException(status_code=404, detail="Requirement not found")

    return requirement


@router.get("/requirements")
async def list_requirements(
    request: Request,
    status: Optional[str] = None
):
    """List all requirements"""
    service = request.app.state.procurement_service
    requirements = service.list_requirements(status=status)

    return {
        "count": len(requirements),
        "requirements": requirements,
    }


@router.post("/requirements/{requirement_id}/process")
async def process_requirement(
    requirement_id: str,
    request: Request,
    background_tasks: BackgroundTasks,
    auto_approve: bool = False
):
    """
    Process a requirement through the autonomous procurement workflow.
    This triggers the AI agents to analyze, select suppliers, and create purchase orders.
    """
    service = request.app.state.procurement_service

    # Verify requirement exists
    requirement = service.get_requirement(requirement_id)
    if not requirement:
        raise HTTPException(status_code=404, detail="Requirement not found")

    # Process the requirement
    result = await service.process_requirement(requirement_id, auto_approve)

    return {
        "message": "Requirement processed successfully",
        "workflow": result,
    }


@router.get("/purchase-orders/{po_id}")
async def get_purchase_order(po_id: str, request: Request):
    """Get a purchase order by ID"""
    service = request.app.state.procurement_service
    po = service.get_purchase_order(po_id)

    if not po:
        raise HTTPException(status_code=404, detail="Purchase order not found")

    return po


@router.get("/purchase-orders")
async def list_purchase_orders(
    request: Request,
    supplier_id: Optional[str] = None,
    status: Optional[str] = None
):
    """List all purchase orders"""
    service = request.app.state.procurement_service
    pos = service.list_purchase_orders(supplier_id=supplier_id, status=status)

    return {
        "count": len(pos),
        "purchase_orders": pos,
    }


@router.post("/market-intelligence/{category}")
async def get_market_intelligence(category: str, request: Request):
    """Get market intelligence for a category"""
    service = request.app.state.procurement_service
    result = await service.get_market_intelligence(category)

    return {
        "category": category,
        "intelligence": result,
    }


@router.post("/risk-assessment/{supplier_id}")
async def assess_supplier_risk(supplier_id: str, request: Request):
    """Assess risk for a specific supplier"""
    service = request.app.state.procurement_service

    # Verify supplier exists
    supplier_service = request.app.state.supplier_service
    supplier = supplier_service.get_supplier(supplier_id)
    if not supplier:
        raise HTTPException(status_code=404, detail="Supplier not found")

    result = await service.assess_supplier_risk(supplier_id)

    return {
        "supplier_id": supplier_id,
        "assessment": result,
    }


@router.post("/negotiate")
async def negotiate_with_supplier(neg_req: NegotiationRequest, request: Request):
    """Negotiate with a supplier"""
    service = request.app.state.procurement_service

    # Verify supplier exists
    supplier_service = request.app.state.supplier_service
    supplier = supplier_service.get_supplier(neg_req.supplier_id)
    if not supplier:
        raise HTTPException(status_code=404, detail="Supplier not found")

    result = await service.negotiate_with_supplier(
        neg_req.supplier_id,
        neg_req.target_price,
        neg_req.quantity
    )

    return {
        "negotiation": result,
    }
