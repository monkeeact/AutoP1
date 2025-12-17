"""Product Management Service"""

from typing import List, Dict, Any, Optional
from datetime import datetime
from loguru import logger

from ..knowledge_graph import KnowledgeGraph, Product, Relationship, RelationshipType


class ProductService:
    """Service for managing products"""

    def __init__(self, knowledge_graph: KnowledgeGraph):
        self.kg = knowledge_graph

    def create_product(self, product_data: Dict[str, Any]) -> Product:
        """Create a new product"""
        product = Product(**product_data)
        product_id = self.kg.add_product(product)
        product.id = product_id
        logger.info(f"Created product: {product.name} ({product_id})")
        return product

    def get_product(self, product_id: str) -> Optional[Dict[str, Any]]:
        """Get product by ID"""
        return self.kg.get_node(product_id)

    def list_products(
        self,
        category: Optional[str] = None,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
    ) -> List[Dict[str, Any]]:
        """List products with optional filters"""
        from ..knowledge_graph.schema import NodeType

        products = self.kg.get_nodes_by_type(NodeType.PRODUCT)

        # Apply filters
        if category:
            products = [
                p for p in products
                if p["properties"].get("category") == category
            ]

        if min_price is not None:
            products = [
                p for p in products
                if p["properties"].get("current_price", 0) >= min_price
            ]

        if max_price is not None:
            products = [
                p for p in products
                if p["properties"].get("current_price", float('inf')) <= max_price
            ]

        return products

    def update_product(
        self,
        product_id: str,
        updates: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        """Update product information"""
        product = self.kg.get_node(product_id)
        if not product:
            return None

        # Update properties
        product["properties"].update(updates)
        product["updated_at"] = datetime.utcnow()

        logger.info(f"Updated product: {product_id}")
        return product

    def update_product_price(
        self,
        product_id: str,
        new_price: float
    ) -> bool:
        """Update product price"""
        product = self.kg.get_node(product_id)
        if not product:
            return False

        old_price = product["properties"].get("current_price")
        product["properties"]["current_price"] = new_price
        product["updated_at"] = datetime.utcnow()

        logger.info(
            f"Updated price for product {product_id}: {old_price} -> {new_price}"
        )
        return True

    def link_product_to_supplier(
        self,
        product_id: str,
        supplier_id: str,
        price: Optional[float] = None
    ) -> str:
        """Create a SUPPLIES relationship between supplier and product"""
        properties = {}
        if price is not None:
            properties["supplier_price"] = price

        relationship = Relationship(
            relationship_type=RelationshipType.SUPPLIES,
            source_id=supplier_id,
            target_id=product_id,
            properties=properties,
        )

        rel_id = self.kg.add_relationship(relationship)
        logger.info(
            f"Linked supplier {supplier_id} to product {product_id}"
        )
        return rel_id

    def get_suppliers_for_product(
        self,
        product_id: str
    ) -> List[Dict[str, Any]]:
        """Get all suppliers that supply a product"""
        return self.kg.find_suppliers_for_product(product_id)

    def get_products_by_supplier(
        self,
        supplier_id: str
    ) -> List[Dict[str, Any]]:
        """Get all products supplied by a supplier"""
        return self.kg.find_products_by_supplier(supplier_id)

    def search_products(
        self,
        query: str
    ) -> List[Dict[str, Any]]:
        """Search products by name or description"""
        from ..knowledge_graph.schema import NodeType

        products = self.kg.get_nodes_by_type(NodeType.PRODUCT)

        query_lower = query.lower()
        results = []

        for product in products:
            name = product["properties"].get("name", "").lower()
            description = product["properties"].get("description", "").lower()
            sku = product["properties"].get("sku", "").lower()

            if (query_lower in name or
                query_lower in description or
                query_lower in sku):
                results.append(product)

        return results

    def mark_products_as_substitutes(
        self,
        product_id_1: str,
        product_id_2: str
    ) -> str:
        """Mark two products as substitutable"""
        relationship = Relationship(
            relationship_type=RelationshipType.SUBSTITUTABLE_WITH,
            source_id=product_id_1,
            target_id=product_id_2,
        )

        rel_id = self.kg.add_relationship(relationship)
        logger.info(
            f"Marked products {product_id_1} and {product_id_2} as substitutes"
        )
        return rel_id
