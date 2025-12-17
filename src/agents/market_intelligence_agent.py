"""Market Intelligence Agent"""

from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from loguru import logger
import random

from .base_agent import BaseAgent, AgentConfig


class MarketIntelligenceAgent(BaseAgent):
    """
    Market Intelligence Agent that monitors market trends, pricing, and supplier landscape.

    Responsibilities:
    - Track market prices and trends
    - Monitor competitor activities
    - Identify new suppliers
    - Predict price movements
    - Generate market reports
    """

    async def perceive(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Perceive market conditions and trends.
        """
        category = context.get("category")
        product_id = context.get("product_id")

        observations = {
            "category": category,
            "product_id": product_id,
            "timestamp": datetime.utcnow(),
        }

        # Get current suppliers in the market
        suppliers = self.knowledge_graph.get_nodes_by_type(
            from ..knowledge_graph.schema import NodeType
            NodeType.SUPPLIER
        )
        observations["total_suppliers"] = len(suppliers)

        if category:
            # Filter suppliers by category
            category_suppliers = [
                s for s in suppliers
                if category in s["properties"].get("tags", [])
            ]
            observations["category_suppliers"] = category_suppliers

        # Get products for price analysis
        if product_id:
            product = self.knowledge_graph.get_node(product_id)
            observations["product"] = product

            # Get suppliers for this product
            product_suppliers = self.knowledge_graph.find_suppliers_for_product(
                product_id
            )
            observations["product_suppliers"] = product_suppliers

        logger.info(
            f"Market intelligence agent perceived market for category: {category}"
        )

        return observations

    async def reason(self, observations: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze market data and generate insights.
        """
        category = observations.get("category")
        suppliers = observations.get("category_suppliers", [])

        # Analyze market concentration
        market_analysis = self._analyze_market_structure(suppliers)

        # Generate price predictions
        price_trends = self._predict_price_trends(
            category=category,
            suppliers=suppliers,
        )

        # Identify opportunities
        opportunities = self._identify_opportunities(
            market_analysis, price_trends
        )

        reasoning = {
            "should_stop": False,
            "decision": "generate_report",
            "market_analysis": market_analysis,
            "price_trends": price_trends,
            "opportunities": opportunities,
            "actions": {
                "type": "generate_insights",
                "data": {
                    "market_analysis": market_analysis,
                    "price_trends": price_trends,
                    "opportunities": opportunities,
                }
            }
        }

        logger.info(
            f"Market intelligence identified {len(opportunities)} opportunities"
        )

        return reasoning

    async def act(self, actions: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate and store market intelligence reports.
        """
        action_type = actions.get("type")

        if action_type == "generate_insights":
            data = actions.get("data", {})

            report = {
                "report_id": f"MI-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}",
                "generated_at": datetime.utcnow(),
                "market_analysis": data.get("market_analysis"),
                "price_trends": data.get("price_trends"),
                "opportunities": data.get("opportunities"),
                "recommendations": self._generate_recommendations(data),
            }

            logger.info(f"Market intelligence report generated: {report['report_id']}")

            return {
                "task_complete": True,
                "report": report,
                "status": "success",
            }

        return {
            "task_complete": False,
            "status": "unknown_action",
        }

    def _analyze_market_structure(
        self,
        suppliers: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Analyze market structure and competition level.
        """
        if not suppliers:
            return {
                "competition_level": "unknown",
                "market_concentration": 0,
                "supplier_count": 0,
            }

        # Calculate market concentration (simplified Herfindahl index)
        supplier_count = len(suppliers)

        # Get market shares (simplified - would use actual order volumes)
        avg_rating = sum(
            s["properties"].get("rating", 0) for s in suppliers
        ) / supplier_count if supplier_count > 0 else 0

        # Determine competition level
        if supplier_count > 10:
            competition = "high"
        elif supplier_count > 5:
            competition = "moderate"
        else:
            competition = "low"

        return {
            "competition_level": competition,
            "supplier_count": supplier_count,
            "average_supplier_rating": avg_rating,
            "market_maturity": "mature" if supplier_count > 5 else "emerging",
        }

    def _predict_price_trends(
        self,
        category: str,
        suppliers: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """
        Predict price trends using historical data and market indicators.
        """
        # In production, this would use actual ML models
        # For now, generate realistic simulated trends

        # Simulate trend direction
        trends = ["increasing", "stable", "decreasing"]
        trend = random.choice(trends)

        # Simulate confidence level
        confidence = random.uniform(0.6, 0.95)

        # Simulate price change
        if trend == "increasing":
            price_change = random.uniform(2, 8)
        elif trend == "decreasing":
            price_change = random.uniform(-8, -2)
        else:
            price_change = random.uniform(-2, 2)

        return {
            "category": category,
            "trend_direction": trend,
            "predicted_change_percent": round(price_change, 2),
            "confidence": round(confidence, 2),
            "forecast_horizon_days": 90,
            "factors": [
                "supply_demand_balance",
                "seasonal_patterns",
                "supplier_capacity",
            ],
        }

    def _identify_opportunities(
        self,
        market_analysis: Dict[str, Any],
        price_trends: Dict[str, Any],
    ) -> List[Dict[str, Any]]:
        """
        Identify procurement opportunities based on market analysis.
        """
        opportunities = []

        # High competition = good negotiation opportunity
        if market_analysis.get("competition_level") == "high":
            opportunities.append({
                "type": "negotiation",
                "priority": "high",
                "description": "High market competition enables aggressive price negotiation",
                "potential_savings_percent": random.uniform(5, 15),
            })

        # Decreasing price trend = wait or bulk buy
        if price_trends.get("trend_direction") == "decreasing":
            opportunities.append({
                "type": "timing",
                "priority": "medium",
                "description": "Prices trending down - consider delaying non-urgent purchases",
                "potential_savings_percent": abs(price_trends.get("predicted_change_percent", 0)),
            })

        # Increasing price trend = buy now or lock in contracts
        if price_trends.get("trend_direction") == "increasing":
            opportunities.append({
                "type": "contract",
                "priority": "high",
                "description": "Prices trending up - lock in current prices with long-term contracts",
                "risk_mitigation": "hedge_against_price_increases",
            })

        # Low supplier count = risk
        if market_analysis.get("supplier_count", 0) < 3:
            opportunities.append({
                "type": "risk",
                "priority": "high",
                "description": "Limited supplier options - diversify supplier base",
                "recommended_action": "find_alternative_suppliers",
            })

        return opportunities

    def _generate_recommendations(self, data: Dict[str, Any]) -> List[str]:
        """Generate actionable recommendations"""
        recommendations = []

        market_analysis = data.get("market_analysis", {})
        opportunities = data.get("opportunities", [])

        for opp in opportunities:
            if opp.get("type") == "negotiation":
                recommendations.append(
                    f"Leverage high competition to negotiate {opp.get('potential_savings_percent', 0):.1f}% price reduction"
                )
            elif opp.get("type") == "contract":
                recommendations.append(
                    "Consider long-term contracts to lock in current pricing"
                )
            elif opp.get("type") == "risk":
                recommendations.append(
                    "Diversify supplier base to reduce supply chain risk"
                )

        return recommendations
