"""Tests for AI Decision Engine"""

import pytest
from datetime import datetime, timedelta

from src.ai.decision_engine import DecisionEngine


def test_decision_engine_initialization():
    """Test decision engine initialization"""
    engine = DecisionEngine()
    assert engine is not None
    assert "price" in engine.criteria_weights


def test_evaluate_supplier():
    """Test supplier evaluation"""
    engine = DecisionEngine()

    supplier = {
        "rating": 4.5,
        "reliability_score": 0.85,
        "lead_time_days": 5,
        "minimum_order_value": 100,
        "certifications": ["ISO 9001", "ISO 14001"],
    }

    requirement = {
        "budget": 1000,
        "required_by": datetime.utcnow() + timedelta(days=30),
    }

    result = engine.evaluate_supplier(supplier, requirement)

    assert "total_score" in result
    assert "criteria_scores" in result
    assert "recommendation" in result
    assert 0 <= result["total_score"] <= 1


def test_rank_suppliers():
    """Test ranking multiple suppliers"""
    engine = DecisionEngine()

    suppliers = [
        {
            "id": "1",
            "rating": 4.5,
            "reliability_score": 0.85,
            "lead_time_days": 5,
            "certifications": ["ISO 9001"],
        },
        {
            "id": "2",
            "rating": 3.5,
            "reliability_score": 0.65,
            "lead_time_days": 10,
            "certifications": [],
        },
        {
            "id": "3",
            "rating": 5.0,
            "reliability_score": 0.95,
            "lead_time_days": 3,
            "certifications": ["ISO 9001", "ISO 14001"],
        },
    ]

    requirement = {
        "budget": 1000,
        "required_by": datetime.utcnow() + timedelta(days=30),
    }

    ranked = engine.rank_suppliers(suppliers, requirement, top_n=3)

    assert len(ranked) == 3
    # Best supplier should be first
    assert ranked[0]["supplier"]["id"] == "3"
    # Scores should be descending
    assert (
        ranked[0]["evaluation"]["total_score"]
        >= ranked[1]["evaluation"]["total_score"]
    )


def test_optimize_order_quantity():
    """Test EOQ calculation"""
    engine = DecisionEngine()

    result = engine.optimize_order_quantity(
        demand=1000,
        unit_price=10,
        holding_cost=0.2,
        ordering_cost=50,
    )

    assert "economic_order_quantity" in result
    assert "reorder_point" in result
    assert result["economic_order_quantity"] > 0


def test_predict_price_trend():
    """Test price trend prediction"""
    engine = DecisionEngine()

    historical_prices = [100, 105, 103, 108, 110]

    result = engine.predict_price_trend(historical_prices, periods_ahead=3)

    assert "predictions" in result
    assert "trend" in result
    assert len(result["predictions"]) == 3


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
