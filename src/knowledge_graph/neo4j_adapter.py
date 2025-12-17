"""Neo4j Graph Database Adapter for Production Use"""

from typing import Dict, Any, List, Optional
from datetime import datetime
from loguru import logger

try:
    from neo4j import GraphDatabase, Driver
    NEO4J_AVAILABLE = True
except ImportError:
    NEO4J_AVAILABLE = False
    logger.warning("Neo4j driver not available. Install with: pip install neo4j")

from .graph_db import KnowledgeGraph
from .schema import Supplier, Product, Contract, PurchaseOrder, Requirement, NodeType


class Neo4jKnowledgeGraph(KnowledgeGraph):
    """
    Production-grade Knowledge Graph implementation using Neo4j.

    Provides persistent storage, advanced querying, and scalability.
    """

    def __init__(
        self,
        uri: str = "bolt://localhost:7687",
        user: str = "neo4j",
        password: str = "password"
    ):
        if not NEO4J_AVAILABLE:
            raise RuntimeError("Neo4j driver not installed")

        self.driver: Driver = GraphDatabase.driver(uri, auth=(user, password))
        self._nodes: Dict[str, Dict[str, Any]] = {}  # Cache for compatibility
        self._relationships: Dict[str, Dict[str, Any]] = {}

        # Test connection
        try:
            with self.driver.session() as session:
                session.run("RETURN 1")
            logger.info(f"Connected to Neo4j at {uri}")
        except Exception as e:
            logger.error(f"Failed to connect to Neo4j: {e}")
            raise

    def close(self):
        """Close Neo4j connection"""
        self.driver.close()
        logger.info("Neo4j connection closed")

    def add_supplier(self, supplier: Supplier) -> str:
        """Add a supplier to Neo4j"""
        with self.driver.session() as session:
            result = session.run("""
                CREATE (s:Supplier {
                    id: $id,
                    name: $name,
                    location: $location,
                    contact_email: $contact_email,
                    rating: $rating,
                    reliability_score: $reliability_score,
                    lead_time_days: $lead_time_days,
                    status: $status,
                    tags: $tags,
                    certifications: $certifications,
                    created_at: datetime($created_at),
                    updated_at: datetime($updated_at)
                })
                RETURN s.id as id
            """, **supplier.model_dump())

            supplier_id = result.single()["id"]
            logger.info(f"Added supplier to Neo4j: {supplier.name}")
            return supplier_id

    def add_product(self, product: Product) -> str:
        """Add a product to Neo4j"""
        with self.driver.session() as session:
            result = session.run("""
                CREATE (p:Product {
                    id: $id,
                    sku: $sku,
                    name: $name,
                    description: $description,
                    category: $category,
                    current_price: $current_price,
                    unit_of_measure: $unit_of_measure,
                    created_at: datetime($created_at),
                    updated_at: datetime($updated_at)
                })
                RETURN p.id as id
            """, **product.model_dump())

            product_id = result.single()["id"]
            logger.info(f"Added product to Neo4j: {product.name}")
            return product_id

    def find_suppliers_for_product(self, product_id: str) -> List[Dict[str, Any]]:
        """Find all suppliers that supply a specific product"""
        with self.driver.session() as session:
            result = session.run("""
                MATCH (s:Supplier)-[:SUPPLIES]->(p:Product {id: $product_id})
                RETURN s
            """, product_id=product_id)

            suppliers = []
            for record in result:
                supplier_node = record["s"]
                suppliers.append({
                    "id": supplier_node["id"],
                    "properties": dict(supplier_node)
                })

            return suppliers

    def find_products_by_supplier(self, supplier_id: str) -> List[Dict[str, Any]]:
        """Find all products supplied by a specific supplier"""
        with self.driver.session() as session:
            result = session.run("""
                MATCH (s:Supplier {id: $supplier_id})-[:SUPPLIES]->(p:Product)
                RETURN p
            """, supplier_id=supplier_id)

            products = []
            for record in result:
                product_node = record["p"]
                products.append({
                    "id": product_node["id"],
                    "properties": dict(product_node)
                })

            return products

    def get_supplier_performance(self, supplier_id: str) -> Dict[str, Any]:
        """Get performance metrics for a supplier using Cypher queries"""
        with self.driver.session() as session:
            result = session.run("""
                MATCH (s:Supplier {id: $supplier_id})
                OPTIONAL MATCH (po:PurchaseOrder)-[:ORDERS]->(s)
                RETURN
                    s.id as supplier_id,
                    s.name as supplier_name,
                    count(po) as total_orders,
                    sum(po.total_amount) as total_value,
                    s.rating as rating,
                    s.reliability_score as reliability_score,
                    s.lead_time_days as lead_time_days
            """, supplier_id=supplier_id)

            record = result.single()
            if not record:
                return {}

            return {
                "supplier_id": record["supplier_id"],
                "supplier_name": record["supplier_name"],
                "total_orders": record["total_orders"] or 0,
                "total_value": record["total_value"] or 0.0,
                "rating": record["rating"],
                "reliability_score": record["reliability_score"],
                "lead_time_days": record["lead_time_days"],
            }

    def find_shortest_path(
        self,
        start_node_id: str,
        end_node_id: str,
        max_hops: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Find shortest path between two nodes in the graph.
        Useful for supply chain path analysis.
        """
        with self.driver.session() as session:
            result = session.run("""
                MATCH path = shortestPath(
                    (start {id: $start_id})-[*..{max_hops}]-(end {id: $end_id})
                )
                RETURN path
            """, start_id=start_node_id, end_id=end_node_id, max_hops=max_hops)

            paths = []
            for record in result:
                paths.append({
                    "nodes": [dict(node) for node in record["path"].nodes],
                    "relationships": [dict(rel) for rel in record["path"].relationships]
                })

            return paths

    def execute_cypher(self, query: str, parameters: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """
        Execute custom Cypher query.
        Allows for advanced graph analytics.
        """
        with self.driver.session() as session:
            result = session.run(query, parameters or {})
            return [dict(record) for record in result]

    def clear(self):
        """Clear all data from Neo4j database"""
        with self.driver.session() as session:
            session.run("MATCH (n) DETACH DELETE n")
        logger.warning("Cleared all data from Neo4j")

    def get_statistics(self) -> Dict[str, Any]:
        """Get graph statistics from Neo4j"""
        with self.driver.session() as session:
            result = session.run("""
                MATCH (n)
                OPTIONAL MATCH ()-[r]->()
                RETURN
                    count(DISTINCT n) as total_nodes,
                    count(DISTINCT r) as total_relationships,
                    labels(n) as node_labels
            """)

            stats = {
                "total_nodes": 0,
                "total_relationships": 0,
                "node_types": {},
            }

            for record in result:
                stats["total_nodes"] += record["total_nodes"] or 0
                stats["total_relationships"] += record["total_relationships"] or 0

            return stats


# Factory function to create the appropriate graph implementation
def create_knowledge_graph(use_neo4j: bool = False, **neo4j_config) -> KnowledgeGraph:
    """
    Factory function to create Knowledge Graph instance.

    Args:
        use_neo4j: Whether to use Neo4j (production) or NetworkX (development)
        neo4j_config: Configuration for Neo4j connection

    Returns:
        KnowledgeGraph instance
    """
    if use_neo4j:
        if not NEO4J_AVAILABLE:
            logger.warning("Neo4j not available, falling back to NetworkX")
            return KnowledgeGraph()

        return Neo4jKnowledgeGraph(**neo4j_config)
    else:
        return KnowledgeGraph()
