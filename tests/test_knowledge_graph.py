"""Tests for Knowledge Graph"""

import pytest
from datetime import datetime, timedelta

from src.knowledge_graph import (
    KnowledgeGraph,
    Supplier,
    Product,
    SupplierStatus,
    Relationship,
    RelationshipType,
)


def test_knowledge_graph_initialization():
    """Test knowledge graph initialization"""
    kg = KnowledgeGraph()
    assert kg is not None
    stats = kg.get_statistics()
    assert stats["total_nodes"] == 0
    assert stats["total_relationships"] == 0


def test_add_supplier():
    """Test adding a supplier to knowledge graph"""
    kg = KnowledgeGraph()

    supplier = Supplier(
        name="Test Supplier",
        location="New York",
        contact_email="test@supplier.com",
        rating=4.5,
        reliability_score=0.85,
    )

    supplier_id = kg.add_supplier(supplier)
    assert supplier_id is not None

    # Verify supplier was added
    retrieved = kg.get_node(supplier_id)
    assert retrieved is not None
    assert retrieved["properties"]["name"] == "Test Supplier"


def test_add_product():
    """Test adding a product to knowledge graph"""
    kg = KnowledgeGraph()

    product = Product(
        sku="TEST-001",
        name="Test Product",
        description="A test product",
        category="Electronics",
        current_price=99.99,
    )

    product_id = kg.add_product(product)
    assert product_id is not None

    # Verify product was added
    retrieved = kg.get_node(product_id)
    assert retrieved is not None
    assert retrieved["properties"]["sku"] == "TEST-001"


def test_supplier_product_relationship():
    """Test creating relationship between supplier and product"""
    kg = KnowledgeGraph()

    # Add supplier
    supplier = Supplier(
        name="Test Supplier",
        location="New York",
        contact_email="test@supplier.com",
    )
    supplier_id = kg.add_supplier(supplier)

    # Add product
    product = Product(
        sku="TEST-001",
        name="Test Product",
        description="A test product",
        category="Electronics",
        current_price=99.99,
    )
    product_id = kg.add_product(product)

    # Create relationship
    relationship = Relationship(
        relationship_type=RelationshipType.SUPPLIES,
        source_id=supplier_id,
        target_id=product_id,
    )
    rel_id = kg.add_relationship(relationship)
    assert rel_id is not None

    # Verify relationship
    suppliers = kg.find_suppliers_for_product(product_id)
    assert len(suppliers) == 1
    assert suppliers[0]["id"] == supplier_id


def test_get_nodes_by_type():
    """Test retrieving nodes by type"""
    kg = KnowledgeGraph()

    # Add multiple suppliers
    for i in range(3):
        supplier = Supplier(
            name=f"Supplier {i}",
            location="Test Location",
            contact_email=f"supplier{i}@test.com",
        )
        kg.add_supplier(supplier)

    # Retrieve all suppliers
    from src.knowledge_graph.schema import NodeType

    suppliers = kg.get_nodes_by_type(NodeType.SUPPLIER)
    assert len(suppliers) == 3


def test_supplier_performance():
    """Test supplier performance metrics"""
    kg = KnowledgeGraph()

    # Add supplier
    supplier = Supplier(
        name="Test Supplier",
        location="New York",
        contact_email="test@supplier.com",
        rating=4.5,
    )
    supplier_id = kg.add_supplier(supplier)

    # Get performance (should be empty initially)
    performance = kg.get_supplier_performance(supplier_id)
    assert performance["supplier_id"] == supplier_id
    assert performance["total_orders"] == 0


if __name__ == "__main__":
    pytest.main([__file__])
