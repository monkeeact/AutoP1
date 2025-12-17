"""Analytics and Monitoring API Routes"""

from typing import Optional
from fastapi import APIRouter, Request
from datetime import datetime, timedelta

router = APIRouter()


@router.get("/dashboard")
async def get_dashboard(request: Request):
    """Get overall dashboard statistics"""
    kg = request.app.state.kg

    # Get knowledge graph statistics
    stats = kg.get_statistics()

    # Calculate additional metrics
    from ...knowledge_graph.schema import NodeType

    suppliers = kg.get_nodes_by_type(NodeType.SUPPLIER)
    active_suppliers = [
        s for s in suppliers
        if s["properties"].get("status") == "active"
    ]

    products = kg.get_nodes_by_type(NodeType.PRODUCT)

    pos = kg.get_nodes_by_type(NodeType.PURCHASE_ORDER)
    total_po_value = sum(
        po["properties"].get("total_amount", 0) for po in pos
    )

    requirements = kg.get_nodes_by_type(NodeType.REQUIREMENT)
    open_requirements = [
        r for r in requirements
        if r["properties"].get("status") == "open"
    ]

    return {
        "knowledge_graph": stats,
        "suppliers": {
            "total": len(suppliers),
            "active": len(active_suppliers),
        },
        "products": {
            "total": len(products),
        },
        "purchase_orders": {
            "total": len(pos),
            "total_value": total_po_value,
        },
        "requirements": {
            "total": len(requirements),
            "open": len(open_requirements),
        },
        "timestamp": datetime.utcnow(),
    }


@router.get("/suppliers/performance")
async def get_suppliers_performance(request: Request):
    """Get performance metrics for all suppliers"""
    kg = request.app.state.kg
    supplier_service = request.app.state.supplier_service

    from ...knowledge_graph.schema import NodeType

    suppliers = kg.get_nodes_by_type(NodeType.SUPPLIER)

    performance_data = []
    for supplier in suppliers:
        perf = supplier_service.get_supplier_performance(supplier["id"])
        performance_data.append(perf)

    # Sort by total value
    performance_data.sort(
        key=lambda x: x.get("total_value", 0),
        reverse=True
    )

    return {
        "count": len(performance_data),
        "suppliers": performance_data,
    }


@router.get("/spending/by-category")
async def get_spending_by_category(request: Request):
    """Get spending analysis by category"""
    kg = request.app.state.kg

    from ...knowledge_graph.schema import NodeType

    pos = kg.get_nodes_by_type(NodeType.PURCHASE_ORDER)
    requirements = kg.get_nodes_by_type(NodeType.REQUIREMENT)

    # Aggregate by category
    category_spending = {}
    for req in requirements:
        category = req["properties"].get("category", "uncategorized")
        budget = req["properties"].get("budget", 0)

        if category not in category_spending:
            category_spending[category] = {
                "category": category,
                "total_budget": 0,
                "requirement_count": 0,
            }

        category_spending[category]["total_budget"] += budget
        category_spending[category]["requirement_count"] += 1

    return {
        "categories": list(category_spending.values()),
        "total_categories": len(category_spending),
    }


@router.get("/trends/pricing")
async def get_pricing_trends(
    request: Request,
    category: Optional[str] = None
):
    """Get pricing trends (simulated for demo)"""
    import random

    # In production, this would analyze historical pricing data
    # For now, generate realistic trend data

    if category:
        categories = [category]
    else:
        categories = ["Electronics", "Office Supplies", "Raw Materials", "Services"]

    trends = []
    for cat in categories:
        trend_direction = random.choice(["increasing", "stable", "decreasing"])
        change = random.uniform(-10, 10)

        trends.append({
            "category": cat,
            "trend": trend_direction,
            "change_percent": round(change, 2),
            "confidence": random.uniform(0.6, 0.95),
        })

    return {
        "trends": trends,
        "generated_at": datetime.utcnow(),
    }


@router.get("/health")
async def get_system_health(request: Request):
    """Get system health and status"""
    kg = request.app.state.kg

    stats = kg.get_statistics()

    return {
        "status": "healthy",
        "timestamp": datetime.utcnow(),
        "knowledge_graph": {
            "status": "operational",
            "nodes": stats["total_nodes"],
            "relationships": stats["total_relationships"],
        },
        "agents": {
            "buyer_agent": "ready",
            "negotiation_agent": "ready",
            "market_intelligence_agent": "ready",
            "risk_assessment_agent": "ready",
        }
    }
