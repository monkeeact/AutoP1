"""Knowledge Graph Database Implementation"""

import networkx as nx
from typing import List, Dict, Optional, Any, Set
from datetime import datetime
from loguru import logger

from .schema import (
    Node,
    Relationship,
    NodeType,
    RelationshipType,
    Supplier,
    Product,
    Contract,
    PurchaseOrder,
    Requirement,
)


class KnowledgeGraph:
    """
    In-memory Knowledge Graph implementation using NetworkX.
    For production, this should be replaced with Neo4j or similar graph database.
    """

    def __init__(self):
        self.graph = nx.MultiDiGraph()
        self._nodes: Dict[str, Dict[str, Any]] = {}
        self._relationships: Dict[str, Dict[str, Any]] = {}
        logger.info("Knowledge Graph initialized")

    def add_node(self, node: Node) -> str:
        """Add a node to the knowledge graph"""
        node_data = {
            "id": node.id,
            "type": node.node_type.value,
            "properties": node.properties,
            "created_at": node.created_at,
            "updated_at": node.updated_at,
        }

        self.graph.add_node(node.id, **node_data)
        self._nodes[node.id] = node_data
        logger.info(f"Added node {node.id} of type {node.node_type.value}")
        return node.id

    def add_supplier(self, supplier: Supplier) -> str:
        """Add a supplier to the knowledge graph"""
        node = Node(
            id=supplier.id,
            node_type=NodeType.SUPPLIER,
            properties=supplier.model_dump(exclude={"id", "created_at", "updated_at"}),
        )
        return self.add_node(node)

    def add_product(self, product: Product) -> str:
        """Add a product to the knowledge graph"""
        node = Node(
            id=product.id,
            node_type=NodeType.PRODUCT,
            properties=product.model_dump(exclude={"id", "created_at", "updated_at"}),
        )
        return self.add_node(node)

    def add_contract(self, contract: Contract) -> str:
        """Add a contract to the knowledge graph"""
        node = Node(
            id=contract.id,
            node_type=NodeType.CONTRACT,
            properties=contract.model_dump(exclude={"id", "created_at", "updated_at"}),
        )
        node_id = self.add_node(node)

        # Create relationship to supplier
        self.add_relationship(
            Relationship(
                relationship_type=RelationshipType.HAS_CONTRACT,
                source_id=contract.supplier_id,
                target_id=node_id,
                properties={"start_date": contract.start_date, "end_date": contract.end_date},
            )
        )

        return node_id

    def add_purchase_order(self, po: PurchaseOrder) -> str:
        """Add a purchase order to the knowledge graph"""
        node = Node(
            id=po.id,
            node_type=NodeType.PURCHASE_ORDER,
            properties=po.model_dump(exclude={"id", "created_at", "updated_at"}),
        )
        node_id = self.add_node(node)

        # Create relationship to supplier
        self.add_relationship(
            Relationship(
                relationship_type=RelationshipType.ORDERS,
                source_id=node_id,
                target_id=po.supplier_id,
                properties={"order_date": po.order_date, "total_amount": po.total_amount},
            )
        )

        return node_id

    def add_requirement(self, requirement: Requirement) -> str:
        """Add a requirement to the knowledge graph"""
        node = Node(
            id=requirement.id,
            node_type=NodeType.REQUIREMENT,
            properties=requirement.model_dump(exclude={"id", "created_at", "updated_at"}),
        )
        return self.add_node(node)

    def add_relationship(self, relationship: Relationship) -> str:
        """Add a relationship between nodes"""
        if relationship.source_id not in self._nodes:
            raise ValueError(f"Source node {relationship.source_id} not found")
        if relationship.target_id not in self._nodes:
            raise ValueError(f"Target node {relationship.target_id} not found")

        rel_data = {
            "id": relationship.id,
            "type": relationship.relationship_type.value,
            "properties": relationship.properties,
            "created_at": relationship.created_at,
        }

        self.graph.add_edge(
            relationship.source_id,
            relationship.target_id,
            key=relationship.id,
            **rel_data,
        )
        self._relationships[relationship.id] = rel_data
        logger.info(
            f"Added relationship {relationship.relationship_type.value} "
            f"from {relationship.source_id} to {relationship.target_id}"
        )
        return relationship.id

    def get_node(self, node_id: str) -> Optional[Dict[str, Any]]:
        """Get a node by ID"""
        return self._nodes.get(node_id)

    def get_nodes_by_type(self, node_type: NodeType) -> List[Dict[str, Any]]:
        """Get all nodes of a specific type"""
        return [
            node for node in self._nodes.values()
            if node["type"] == node_type.value
        ]

    def find_suppliers_for_product(self, product_id: str) -> List[Dict[str, Any]]:
        """Find all suppliers that supply a specific product"""
        suppliers = []

        for edge in self.graph.in_edges(product_id, keys=True, data=True):
            source_id, _, _, edge_data = edge
            if edge_data.get("type") == RelationshipType.SUPPLIES.value:
                supplier = self.get_node(source_id)
                if supplier:
                    suppliers.append(supplier)

        return suppliers

    def find_products_by_supplier(self, supplier_id: str) -> List[Dict[str, Any]]:
        """Find all products supplied by a specific supplier"""
        products = []

        for edge in self.graph.out_edges(supplier_id, keys=True, data=True):
            _, target_id, _, edge_data = edge
            if edge_data.get("type") == RelationshipType.SUPPLIES.value:
                product = self.get_node(target_id)
                if product:
                    products.append(product)

        return products

    def find_preferred_suppliers(self, category: Optional[str] = None) -> List[Dict[str, Any]]:
        """Find preferred suppliers, optionally filtered by category"""
        preferred_suppliers = []

        for node_id, node_data in self._nodes.items():
            if node_data["type"] == NodeType.SUPPLIER.value:
                # Check for preferred supplier relationships
                for edge in self.graph.in_edges(node_id, keys=True, data=True):
                    _, _, _, edge_data = edge
                    if edge_data.get("type") == RelationshipType.PREFERRED_SUPPLIER.value:
                        if category is None or node_data["properties"].get("tags", []).count(category) > 0:
                            preferred_suppliers.append(node_data)
                            break

        return preferred_suppliers

    def find_alternative_suppliers(self, supplier_id: str) -> List[Dict[str, Any]]:
        """Find competitor/alternative suppliers"""
        alternatives = []

        for edge in self.graph.out_edges(supplier_id, keys=True, data=True):
            _, target_id, _, edge_data = edge
            if edge_data.get("type") == RelationshipType.COMPETITOR_OF.value:
                supplier = self.get_node(target_id)
                if supplier:
                    alternatives.append(supplier)

        return alternatives

    def get_supplier_performance(self, supplier_id: str) -> Dict[str, Any]:
        """Get performance metrics for a supplier"""
        supplier = self.get_node(supplier_id)
        if not supplier:
            return {}

        # Find all purchase orders for this supplier
        purchase_orders = []
        for edge in self.graph.in_edges(supplier_id, keys=True, data=True):
            source_id, _, _, edge_data = edge
            if edge_data.get("type") == RelationshipType.ORDERS.value:
                po = self.get_node(source_id)
                if po:
                    purchase_orders.append(po)

        total_orders = len(purchase_orders)
        total_value = sum(po["properties"].get("total_amount", 0) for po in purchase_orders)

        return {
            "supplier_id": supplier_id,
            "supplier_name": supplier["properties"].get("name"),
            "total_orders": total_orders,
            "total_value": total_value,
            "rating": supplier["properties"].get("rating", 0),
            "reliability_score": supplier["properties"].get("reliability_score", 0),
            "lead_time_days": supplier["properties"].get("lead_time_days", 0),
        }

    def query_graph(self, cypher_like_query: str) -> List[Dict[str, Any]]:
        """
        Execute a graph query (simplified Cypher-like syntax).
        This is a placeholder for more complex query capabilities.
        """
        # This would be implemented with actual graph query language
        # For now, return empty list
        logger.warning("Complex queries not yet implemented")
        return []

    def get_statistics(self) -> Dict[str, Any]:
        """Get knowledge graph statistics"""
        stats = {
            "total_nodes": len(self._nodes),
            "total_relationships": len(self._relationships),
            "node_types": {},
            "relationship_types": {},
        }

        for node in self._nodes.values():
            node_type = node["type"]
            stats["node_types"][node_type] = stats["node_types"].get(node_type, 0) + 1

        for rel in self._relationships.values():
            rel_type = rel["type"]
            stats["relationship_types"][rel_type] = stats["relationship_types"].get(rel_type, 0) + 1

        return stats

    def clear(self):
        """Clear all data from the knowledge graph"""
        self.graph.clear()
        self._nodes.clear()
        self._relationships.clear()
        logger.info("Knowledge Graph cleared")
