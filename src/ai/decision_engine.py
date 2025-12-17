"""AI Decision Engine for Procurement Optimization"""

from typing import Dict, Any, List, Optional
import numpy as np
from loguru import logger


class DecisionEngine:
    """
    AI-powered decision engine for procurement optimization.
    Uses multi-criteria decision analysis (MCDA) and machine learning.
    """

    def __init__(self):
        self.criteria_weights = {
            "price": 0.30,
            "quality": 0.25,
            "delivery_time": 0.20,
            "reliability": 0.15,
            "sustainability": 0.10,
        }

    def evaluate_supplier(
        self,
        supplier: Dict[str, Any],
        requirement: Dict[str, Any],
        criteria_weights: Optional[Dict[str, float]] = None
    ) -> Dict[str, Any]:
        """
        Evaluate a supplier against a requirement using MCDA.

        Args:
            supplier: Supplier information
            requirement: Procurement requirement
            criteria_weights: Optional custom weights for criteria

        Returns:
            Evaluation result with score and breakdown
        """
        weights = criteria_weights or self.criteria_weights

        # Normalize criteria (0-1 scale)
        criteria_scores = {
            "price": self._score_price(supplier, requirement),
            "quality": self._score_quality(supplier),
            "delivery_time": self._score_delivery_time(supplier, requirement),
            "reliability": self._score_reliability(supplier),
            "sustainability": self._score_sustainability(supplier),
        }

        # Calculate weighted score
        total_score = sum(
            weights[criterion] * score
            for criterion, score in criteria_scores.items()
        )

        return {
            "total_score": round(total_score, 3),
            "criteria_scores": criteria_scores,
            "weights_used": weights,
            "recommendation": self._generate_recommendation(total_score),
        }

    def _score_price(
        self,
        supplier: Dict[str, Any],
        requirement: Dict[str, Any]
    ) -> float:
        """Score price competitiveness (lower is better, normalized to 0-1)"""
        # In production, this would compare against market prices
        # For now, use a simplified model
        budget = requirement.get("budget", 1000)
        min_order = supplier.get("minimum_order_value", 0)

        if min_order > budget:
            return 0.0  # Can't meet minimum order

        # Score based on how well it fits the budget
        # Assume competitive price is 80-90% of budget
        ideal_price = budget * 0.85
        price_ratio = min(1.0, ideal_price / budget)

        return price_ratio

    def _score_quality(self, supplier: Dict[str, Any]) -> float:
        """Score quality based on rating and certifications"""
        rating = supplier.get("rating", 0) / 5.0
        certifications = len(supplier.get("certifications", []))

        # Weight: 70% rating, 30% certifications
        cert_score = min(1.0, certifications / 3)
        quality_score = (0.7 * rating) + (0.3 * cert_score)

        return quality_score

    def _score_delivery_time(
        self,
        supplier: Dict[str, Any],
        requirement: Dict[str, Any]
    ) -> float:
        """Score delivery time against requirement"""
        from datetime import datetime

        lead_time = supplier.get("lead_time_days", 7)
        required_by = requirement.get("required_by", datetime.utcnow())

        # Calculate available days
        days_available = (required_by - datetime.utcnow()).days

        if days_available <= 0:
            return 0.0

        if lead_time > days_available:
            return 0.0  # Can't meet deadline

        # Better score for faster delivery
        time_score = 1.0 - (lead_time / max(days_available, 1))
        return max(0.0, min(1.0, time_score))

    def _score_reliability(self, supplier: Dict[str, Any]) -> float:
        """Score reliability based on historical performance"""
        return supplier.get("reliability_score", 0.5)

    def _score_sustainability(self, supplier: Dict[str, Any]) -> float:
        """Score sustainability based on certifications and practices"""
        certifications = supplier.get("certifications", [])

        # Check for sustainability-related certifications
        sustainability_certs = [
            "ISO 14001", "ISO 50001", "LEED", "Carbon Neutral"
        ]

        matching_certs = sum(
            1 for cert in certifications
            if any(s_cert in cert for s_cert in sustainability_certs)
        )

        return min(1.0, matching_certs / 2)

    def _generate_recommendation(self, score: float) -> str:
        """Generate recommendation based on score"""
        if score >= 0.8:
            return "highly_recommended"
        elif score >= 0.6:
            return "recommended"
        elif score >= 0.4:
            return "acceptable"
        else:
            return "not_recommended"

    def rank_suppliers(
        self,
        suppliers: List[Dict[str, Any]],
        requirement: Dict[str, Any],
        top_n: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Rank multiple suppliers for a requirement.

        Args:
            suppliers: List of suppliers to evaluate
            requirement: Procurement requirement
            top_n: Number of top suppliers to return

        Returns:
            Ranked list of suppliers with scores
        """
        evaluations = []

        for supplier in suppliers:
            evaluation = self.evaluate_supplier(supplier, requirement)
            evaluations.append({
                "supplier": supplier,
                "evaluation": evaluation,
            })

        # Sort by total score (descending)
        evaluations.sort(
            key=lambda x: x["evaluation"]["total_score"],
            reverse=True
        )

        return evaluations[:top_n]

    def optimize_order_quantity(
        self,
        demand: float,
        unit_price: float,
        holding_cost: float,
        ordering_cost: float
    ) -> Dict[str, Any]:
        """
        Calculate Economic Order Quantity (EOQ) for optimal ordering.

        Args:
            demand: Annual demand
            unit_price: Cost per unit
            holding_cost: Annual holding cost per unit (as fraction of unit price)
            ordering_cost: Fixed cost per order

        Returns:
            Optimal order quantity and analysis
        """
        # Economic Order Quantity formula
        eoq = np.sqrt((2 * demand * ordering_cost) / (unit_price * holding_cost))

        # Calculate total cost at EOQ
        annual_ordering_cost = (demand / eoq) * ordering_cost
        annual_holding_cost = (eoq / 2) * unit_price * holding_cost
        total_cost = annual_ordering_cost + annual_holding_cost

        # Calculate reorder point (simplified)
        reorder_point = demand / 365 * 7  # Assuming 7 day lead time

        return {
            "economic_order_quantity": round(eoq, 2),
            "reorder_point": round(reorder_point, 2),
            "number_of_orders_per_year": round(demand / eoq, 2),
            "annual_ordering_cost": round(annual_ordering_cost, 2),
            "annual_holding_cost": round(annual_holding_cost, 2),
            "total_annual_cost": round(total_cost, 2),
        }

    def predict_price_trend(
        self,
        historical_prices: List[float],
        periods_ahead: int = 3
    ) -> Dict[str, Any]:
        """
        Predict future price trends using simple moving average.
        In production, this would use more sophisticated ML models.

        Args:
            historical_prices: List of historical prices
            periods_ahead: Number of periods to predict

        Returns:
            Price predictions and trend analysis
        """
        if len(historical_prices) < 2:
            return {
                "predictions": [],
                "trend": "insufficient_data",
            }

        # Calculate simple moving average
        window = min(3, len(historical_prices))
        recent_avg = np.mean(historical_prices[-window:])

        # Calculate trend
        if len(historical_prices) >= 2:
            trend_slope = historical_prices[-1] - historical_prices[0]
            trend_direction = "increasing" if trend_slope > 0 else "decreasing" if trend_slope < 0 else "stable"
        else:
            trend_direction = "stable"

        # Generate predictions
        predictions = []
        last_price = historical_prices[-1]

        for i in range(periods_ahead):
            # Simple linear extrapolation
            if len(historical_prices) >= 2:
                avg_change = (historical_prices[-1] - historical_prices[0]) / len(historical_prices)
                prediction = last_price + (avg_change * (i + 1))
            else:
                prediction = last_price

            predictions.append(round(prediction, 2))

        return {
            "predictions": predictions,
            "trend": trend_direction,
            "current_price": historical_prices[-1],
            "average_price": round(recent_avg, 2),
        }
