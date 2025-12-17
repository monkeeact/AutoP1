"""Supplier Management Service"""

from typing import List, Dict, Any, Optional
from datetime import datetime
from loguru import logger

from ..knowledge_graph import KnowledgeGraph, Supplier, SupplierStatus


class SupplierService:
    """Service for managing suppliers"""

    def __init__(self, knowledge_graph: KnowledgeGraph):
        self.kg = knowledge_graph

    def create_supplier(self, supplier_data: Dict[str, Any]) -> Supplier:
        """Create a new supplier"""
        supplier = Supplier(**supplier_data)
        supplier_id = self.kg.add_supplier(supplier)
        supplier.id = supplier_id
        logger.info(f"Created supplier: {supplier.name} ({supplier_id})")
        return supplier

    def get_supplier(self, supplier_id: str) -> Optional[Dict[str, Any]]:
        """Get supplier by ID"""
        return self.kg.get_node(supplier_id)

    def list_suppliers(
        self,
        status: Optional[SupplierStatus] = None,
        category: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """List suppliers with optional filters"""
        from ..knowledge_graph.schema import NodeType

        suppliers = self.kg.get_nodes_by_type(NodeType.SUPPLIER)

        # Apply filters
        if status:
            suppliers = [
                s for s in suppliers
                if s["properties"].get("status") == status.value
            ]

        if category:
            suppliers = [
                s for s in suppliers
                if category in s["properties"].get("tags", [])
            ]

        return suppliers

    def update_supplier(
        self,
        supplier_id: str,
        updates: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        """Update supplier information"""
        supplier = self.kg.get_node(supplier_id)
        if not supplier:
            return None

        # Update properties
        supplier["properties"].update(updates)
        supplier["updated_at"] = datetime.utcnow()

        logger.info(f"Updated supplier: {supplier_id}")
        return supplier

    def get_supplier_performance(
        self,
        supplier_id: str
    ) -> Dict[str, Any]:
        """Get supplier performance metrics"""
        return self.kg.get_supplier_performance(supplier_id)

    def find_suppliers_by_category(
        self,
        category: str
    ) -> List[Dict[str, Any]]:
        """Find suppliers that serve a specific category"""
        return self.list_suppliers(category=category)

    def add_supplier_certification(
        self,
        supplier_id: str,
        certification: str
    ) -> bool:
        """Add a certification to a supplier"""
        supplier = self.kg.get_node(supplier_id)
        if not supplier:
            return False

        certs = supplier["properties"].get("certifications", [])
        if certification not in certs:
            certs.append(certification)
            supplier["properties"]["certifications"] = certs
            logger.info(f"Added certification {certification} to supplier {supplier_id}")

        return True

    def rate_supplier(
        self,
        supplier_id: str,
        rating: float,
        reliability_score: Optional[float] = None
    ) -> bool:
        """Update supplier rating and reliability"""
        supplier = self.kg.get_node(supplier_id)
        if not supplier:
            return False

        supplier["properties"]["rating"] = min(5.0, max(0.0, rating))

        if reliability_score is not None:
            supplier["properties"]["reliability_score"] = min(1.0, max(0.0, reliability_score))

        supplier["updated_at"] = datetime.utcnow()
        logger.info(f"Updated rating for supplier {supplier_id}: {rating}")

        return True
