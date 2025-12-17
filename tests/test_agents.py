"""Tests for Autonomous Agents"""

import pytest
from datetime import datetime, timedelta

from src.agents import BuyerAgent, AgentConfig
from src.knowledge_graph import KnowledgeGraph, Supplier, Product


@pytest.mark.asyncio
async def test_buyer_agent_perceive():
    """Test buyer agent perception"""
    kg = KnowledgeGraph()

    # Add test data
    supplier = Supplier(
        name="Test Supplier",
        location="New York",
        contact_email="test@supplier.com",
        rating=4.5,
        tags=["Electronics"],
    )
    kg.add_supplier(supplier)

    # Create agent
    agent = BuyerAgent(AgentConfig(name="test_buyer"), kg)

    # Test perception
    requirement = {
        "category": "Electronics",
        "quantity": 10,
        "budget": 1000,
    }

    observations = await agent.perceive({"requirement": requirement})

    assert "requirement" in observations
    assert "available_suppliers" in observations
    assert len(observations["available_suppliers"]) == 1


@pytest.mark.asyncio
async def test_buyer_agent_reason():
    """Test buyer agent reasoning"""
    kg = KnowledgeGraph()

    # Add test supplier
    supplier = Supplier(
        name="Test Supplier",
        location="New York",
        contact_email="test@supplier.com",
        rating=4.5,
        reliability_score=0.85,
        tags=["Electronics"],
    )
    supplier_id = kg.add_supplier(supplier)

    # Create agent
    agent = BuyerAgent(AgentConfig(name="test_buyer"), kg)

    # Create observations
    supplier_node = kg.get_node(supplier_id)
    observations = {
        "requirement": {
            "category": "Electronics",
            "quantity": 10,
            "budget": 1000,
            "required_by": datetime.utcnow() + timedelta(days=30),
        },
        "available_suppliers": [supplier_node],
    }

    reasoning = await agent.reason(observations)

    assert "decision" in reasoning
    assert "selected_supplier" in reasoning
    assert reasoning["selected_supplier"] is not None


@pytest.mark.asyncio
async def test_buyer_agent_full_cycle():
    """Test complete buyer agent execution cycle"""
    kg = KnowledgeGraph()

    # Setup test data
    supplier = Supplier(
        name="Test Supplier",
        location="New York",
        contact_email="test@supplier.com",
        rating=4.5,
        reliability_score=0.85,
        lead_time_days=5,
        tags=["Electronics"],
    )
    kg.add_supplier(supplier)

    # Create agent
    agent = BuyerAgent(AgentConfig(name="test_buyer", max_iterations=3), kg)

    # Run agent
    requirement = {
        "category": "Electronics",
        "quantity": 10,
        "budget": 1000,
        "required_by": datetime.utcnow() + timedelta(days=30),
        "description": "Test requirement",
    }

    result = await agent.run({"requirement": requirement})

    assert result is not None
    assert result.get("status") == "success"
    assert "purchase_order_id" in result


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
