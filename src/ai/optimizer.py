"""Procurement Optimization Engine"""

from typing import Dict, Any, List, Optional
import numpy as np
from loguru import logger


class ProcurementOptimizer:
    """
    Advanced optimization engine for procurement decisions.
    Implements various optimization algorithms for cost, risk, and efficiency.
    """

    def optimize_supplier_portfolio(
        self,
        suppliers: List[Dict[str, Any]],
        constraints: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Optimize supplier portfolio allocation using portfolio theory.

        Args:
            suppliers: List of available suppliers
            constraints: Optimization constraints (min/max allocations, etc.)

        Returns:
            Optimal allocation across suppliers
        """
        n_suppliers = len(suppliers)

        if n_suppliers == 0:
            return {"allocation": [], "total_risk": 0}

        # Extract risk and return metrics
        returns = np.array([
            s.get("reliability_score", 0.5) for s in suppliers
        ])
        risks = np.array([
            1.0 - s.get("reliability_score", 0.5) for s in suppliers
        ])

        # Simple diversification strategy
        # In production, this would use Mean-Variance Optimization
        if n_suppliers == 1:
            allocation = [1.0]
        elif n_suppliers == 2:
            # 60-40 split favoring better supplier
            best_idx = np.argmax(returns)
            allocation = [0.4, 0.6] if best_idx == 1 else [0.6, 0.4]
        else:
            # Diversify across top suppliers
            # Allocate more to higher reliability suppliers
            weights = returns / returns.sum()
            allocation = weights.tolist()

        # Create allocation result
        allocations = []
        for i, supplier in enumerate(suppliers):
            allocations.append({
                "supplier_id": supplier["id"],
                "supplier_name": supplier.get("properties", {}).get("name", "Unknown"),
                "allocation_percent": round(allocation[i] * 100, 2),
                "risk_score": round(risks[i], 3),
            })

        # Calculate portfolio metrics
        portfolio_risk = np.dot(allocation, risks)
        portfolio_return = np.dot(allocation, returns)

        return {
            "allocations": allocations,
            "portfolio_risk": round(portfolio_risk, 3),
            "portfolio_return": round(portfolio_return, 3),
            "diversification_score": round(self._calculate_diversification(allocation), 3),
        }

    def _calculate_diversification(self, allocation: List[float]) -> float:
        """Calculate diversification score (Herfindahl index)"""
        return 1.0 - sum(a ** 2 for a in allocation)

    def optimize_order_timing(
        self,
        demand_forecast: List[float],
        price_forecast: List[float],
        holding_cost_rate: float = 0.2
    ) -> Dict[str, Any]:
        """
        Optimize order timing based on demand and price forecasts.

        Args:
            demand_forecast: Forecasted demand for future periods
            price_forecast: Forecasted prices for future periods
            holding_cost_rate: Annual holding cost rate

        Returns:
            Optimal ordering schedule
        """
        periods = len(demand_forecast)
        schedule = []

        for i in range(periods):
            demand = demand_forecast[i]
            price = price_forecast[i]

            # Simple heuristic: order now if price is expected to rise
            if i < periods - 1 and price_forecast[i + 1] > price:
                # Order for current and next period
                order_quantity = demand + demand_forecast[i + 1]
                recommendation = "order_now"
            else:
                order_quantity = demand
                recommendation = "order_as_needed"

            schedule.append({
                "period": i + 1,
                "forecasted_demand": round(demand, 2),
                "forecasted_price": round(price, 2),
                "recommended_order_quantity": round(order_quantity, 2),
                "recommendation": recommendation,
            })

        return {
            "schedule": schedule,
            "total_cost_estimate": sum(
                s["forecasted_price"] * s["recommended_order_quantity"]
                for s in schedule
            ),
        }

    def calculate_total_cost_ownership(
        self,
        purchase_price: float,
        quantity: int,
        additional_costs: Dict[str, float]
    ) -> Dict[str, Any]:
        """
        Calculate Total Cost of Ownership (TCO).

        Args:
            purchase_price: Unit purchase price
            quantity: Order quantity
            additional_costs: Dict of additional costs (shipping, handling, etc.)

        Returns:
            TCO breakdown and analysis
        """
        base_cost = purchase_price * quantity

        cost_breakdown = {
            "base_purchase_cost": base_cost,
            **additional_costs,
        }

        total_cost = sum(cost_breakdown.values())
        tco_per_unit = total_cost / quantity if quantity > 0 else 0

        return {
            "total_cost_ownership": round(total_cost, 2),
            "tco_per_unit": round(tco_per_unit, 2),
            "cost_breakdown": {
                k: round(v, 2) for k, v in cost_breakdown.items()
            },
            "additional_cost_percentage": round(
                (total_cost - base_cost) / base_cost * 100, 2
            ) if base_cost > 0 else 0,
        }

    def optimize_contract_terms(
        self,
        volume: float,
        base_price: float,
        supplier_flexibility: float = 0.5
    ) -> Dict[str, Any]:
        """
        Suggest optimal contract terms for negotiation.

        Args:
            volume: Expected order volume
            base_price: Base unit price
            supplier_flexibility: Supplier's flexibility score (0-1)

        Returns:
            Recommended contract terms
        """
        # Volume discount tiers
        volume_discounts = []

        if volume >= 100:
            volume_discounts.append({
                "tier": "100-500 units",
                "discount_percent": round(2 * supplier_flexibility, 2),
            })

        if volume >= 500:
            volume_discounts.append({
                "tier": "500-1000 units",
                "discount_percent": round(5 * supplier_flexibility, 2),
            })

        if volume >= 1000:
            volume_discounts.append({
                "tier": "1000+ units",
                "discount_percent": round(8 * supplier_flexibility, 2),
            })

        # Payment terms
        payment_terms = []

        if supplier_flexibility > 0.3:
            payment_terms.append("Net 30")

        if supplier_flexibility > 0.6:
            payment_terms.extend(["Net 45", "Net 60"])

        # Calculate potential savings
        best_discount = volume_discounts[-1]["discount_percent"] if volume_discounts else 0
        potential_savings = (base_price * volume) * (best_discount / 100)

        return {
            "recommended_volume_discounts": volume_discounts,
            "recommended_payment_terms": payment_terms,
            "contract_duration_months": 12 if volume >= 500 else 6,
            "potential_annual_savings": round(potential_savings, 2),
            "negotiation_leverage": "high" if supplier_flexibility > 0.6 else "medium" if supplier_flexibility > 0.3 else "low",
        }

    def suggest_alternative_strategies(
        self,
        requirement: Dict[str, Any],
        market_conditions: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Suggest alternative procurement strategies.

        Args:
            requirement: Procurement requirement
            market_conditions: Current market conditions

        Returns:
            List of alternative strategies with pros/cons
        """
        strategies = []

        budget = requirement.get("budget", 0)
        urgency = requirement.get("priority", "medium")

        # Strategy 1: Bulk buying
        if budget > 10000:
            strategies.append({
                "strategy": "bulk_buying",
                "description": "Purchase larger quantity for volume discount",
                "pros": ["Lower unit cost", "Reduce procurement frequency"],
                "cons": ["Higher upfront cost", "Increased holding cost"],
                "estimated_savings_percent": 10,
            })

        # Strategy 2: Just-in-time
        if urgency != "urgent":
            strategies.append({
                "strategy": "just_in_time",
                "description": "Order only when needed to minimize inventory",
                "pros": ["Lower holding cost", "Reduced waste"],
                "cons": ["Higher risk of stockouts", "More frequent orders"],
                "estimated_savings_percent": 5,
            })

        # Strategy 3: Multi-sourcing
        strategies.append({
            "strategy": "multi_sourcing",
            "description": "Split orders across multiple suppliers",
            "pros": ["Risk diversification", "Better negotiation leverage"],
            "cons": ["More complex management", "Potentially higher admin cost"],
            "estimated_savings_percent": 7,
        })

        # Strategy 4: Long-term contract
        if budget > 5000:
            strategies.append({
                "strategy": "long_term_contract",
                "description": "Lock in pricing with long-term agreement",
                "pros": ["Price stability", "Volume discounts"],
                "cons": ["Less flexibility", "Commitment risk"],
                "estimated_savings_percent": 15,
            })

        return strategies
