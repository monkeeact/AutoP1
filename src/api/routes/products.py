"""Product API Routes"""

from typing import List, Optional, Dict, Any
from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel

from ...knowledge_graph.schema import Product

router = APIRouter()


class ProductCreate(BaseModel):
    sku: str
    name: str
    description: str
    category: str
    unit_of_measure: str = "piece"
    current_price: float
    specifications: Dict[str, Any] = {}
    tags: List[str] = []


class ProductUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    current_price: Optional[float] = None
    specifications: Optional[Dict[str, Any]] = None


class ProductSupplierLink(BaseModel):
    supplier_id: str
    price: Optional[float] = None


@router.post("/", response_model=dict)
async def create_product(product: ProductCreate, request: Request):
    """Create a new product"""
    service = request.app.state.product_service
    result = service.create_product(product.model_dump())
    return {
        "id": result.id,
        "message": "Product created successfully",
        "product": result.model_dump(),
    }


@router.get("/{product_id}")
async def get_product(product_id: str, request: Request):
    """Get product by ID"""
    service = request.app.state.product_service
    product = service.get_product(product_id)

    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    return product


@router.get("/")
async def list_products(
    request: Request,
    category: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
):
    """List all products with optional filters"""
    service = request.app.state.product_service
    products = service.list_products(
        category=category,
        min_price=min_price,
        max_price=max_price
    )
    return {
        "count": len(products),
        "products": products,
    }


@router.patch("/{product_id}")
async def update_product(
    product_id: str,
    updates: ProductUpdate,
    request: Request
):
    """Update product information"""
    service = request.app.state.product_service
    result = service.update_product(
        product_id,
        updates.model_dump(exclude_unset=True)
    )

    if not result:
        raise HTTPException(status_code=404, detail="Product not found")

    return {
        "message": "Product updated successfully",
        "product": result,
    }


@router.post("/{product_id}/suppliers")
async def link_supplier_to_product(
    product_id: str,
    link: ProductSupplierLink,
    request: Request
):
    """Link a supplier to a product"""
    service = request.app.state.product_service

    # Verify product exists
    product = service.get_product(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    # Verify supplier exists
    supplier_service = request.app.state.supplier_service
    supplier = supplier_service.get_supplier(link.supplier_id)
    if not supplier:
        raise HTTPException(status_code=404, detail="Supplier not found")

    rel_id = service.link_product_to_supplier(
        product_id,
        link.supplier_id,
        link.price
    )

    return {
        "message": "Supplier linked to product successfully",
        "relationship_id": rel_id,
    }


@router.get("/{product_id}/suppliers")
async def get_product_suppliers(product_id: str, request: Request):
    """Get all suppliers for a product"""
    service = request.app.state.product_service
    suppliers = service.get_suppliers_for_product(product_id)

    return {
        "product_id": product_id,
        "count": len(suppliers),
        "suppliers": suppliers,
    }


@router.get("/search/{query}")
async def search_products(query: str, request: Request):
    """Search products by name, description, or SKU"""
    service = request.app.state.product_service
    results = service.search_products(query)

    return {
        "query": query,
        "count": len(results),
        "results": results,
    }
