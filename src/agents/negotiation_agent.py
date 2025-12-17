"""Autonomous Negotiation Agent"""

from typing import Dict, Any, List, Optional
from datetime import datetime
from loguru import logger

from .base_agent import BaseAgent, AgentConfig


class NegotiationAgent(BaseAgent):
    """
    Autonomous Negotiation Agent that handles price negotiations and contract terms.

    Responsibilities:
    - Analyze market prices and trends
    - Propose negotiation strategies
    - Simulate negotiation rounds
    - Optimize contract terms
    - Track negotiation history
    """

    async def perceive(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Perceive negotiation context including supplier info, market prices, and history.
        """
        supplier_id = context.get("supplier_id")
        target_price = context.get("target_price")
        quantity = context.get("quantity", 1)

        observations = {
            "supplier_id": supplier_id,
            "target_price": target_price,
            "quantity": quantity,
            "timestamp": datetime.utcnow(),
        }

        if supplier_id:
            # Get supplier information
            supplier = self.knowledge_graph.get_node(supplier_id)
            observations["supplier"] = supplier

            # Get historical performance
            performance = self.knowledge_graph.get_supplier_performance(supplier_id)
            observations["supplier_performance"] = performance

            # Get past purchase orders to understand pricing history
            # This would be expanded with actual historical data
            observations["price_history"] = []

            logger.info(
                f"Negotiation agent perceived supplier {supplier_id} "
                f"for target price {target_price}"
            )

        return observations

    async def reason(self, observations: Dict[str, Any]) -> Dict[str, Any]:
        """
        Reason about negotiation strategy and tactics.
        """
        supplier = observations.get("supplier", {})
        target_price = observations.get("target_price", 0)
        quantity = observations.get("quantity", 1)

        if not supplier:
            return {
                "should_stop": True,
                "decision": "no_supplier_data",
                "message": "Insufficient supplier data for negotiation",
            }

        supplier_props = supplier.get("properties", {})

        # Calculate negotiation strategy
        strategy = self._calculate_negotiation_strategy(
            supplier_props=supplier_props,
            target_price=target_price,
            quantity=quantity,
            performance=observations.get("supplier_performance", {}),
        )

        reasoning = {
            "should_stop": False,
            "decision": "propose_terms",
            "strategy": strategy,
            "actions": {
                "type": "negotiate",
                "initial_offer": strategy["initial_offer"],
                "walk_away_price": strategy["walk_away_price"],
                "concessions": strategy["concessions"],
            }
        }

        logger.info(
            f"Negotiation agent prepared strategy with initial offer: "
            f"{strategy['initial_offer']}"
        )

        return reasoning

    async def act(self, actions: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute negotiation actions.
        """
        action_type = actions.get("type")

        if action_type == "negotiate":
            initial_offer = actions.get("initial_offer")
            walk_away_price = actions.get("walk_away_price")

            # Simulate negotiation rounds
            negotiation_result = self._simulate_negotiation(
                initial_offer=initial_offer,
                walk_away_price=walk_away_price,
                concessions=actions.get("concessions", []),
            )

            logger.info(
                f"Negotiation completed with final price: "
                f"{negotiation_result['final_price']}"
            )

            return {
                "task_complete": True,
                "negotiation_result": negotiation_result,
                "status": "success",
            }

        return {
            "task_complete": False,
            "status": "unknown_action",
        }

    def _calculate_negotiation_strategy(
        self,
        supplier_props: Dict[str, Any],
        target_price: float,
        quantity: int,
        performance: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Calculate optimal negotiation strategy using game theory principles.
        """
        # Get supplier's flexibility based on their rating and history
        supplier_rating = supplier_props.get("rating", 3.0)
        reliability = supplier_props.get("reliability_score", 0.5)

        # Calculate initial offer (start lower than target)
        discount_factor = 0.85  # Start at 85% of target
        initial_offer = target_price * discount_factor

        # Calculate walk-away price (maximum we're willing to pay)
        walk_away_price = target_price * 1.1  # 10% above target

        # Determine concession strategy
        concessions = []
        num_rounds = 3
        increment = (walk_away_price - initial_offer) / num_rounds

        for i in range(num_rounds):
            concessions.append({
                "round": i + 1,
                "offer": initial_offer + (increment * i),
                "concession_type": "price",
            })

        # Add volume discount leverage
        if quantity > 100:
            concessions.append({
                "round": "any",
                "type": "volume_discount",
                "message": f"Requesting {quantity} units - volume discount expected",
            })

        strategy = {
            "initial_offer": initial_offer,
            "walk_away_price": walk_away_price,
            "concessions": concessions,
            "leverage_points": self._identify_leverage_points(
                supplier_props, performance
            ),
            "supplier_flexibility_score": (supplier_rating / 5.0 + reliability) / 2,
        }

        return strategy

    def _identify_leverage_points(
        self,
        supplier_props: Dict[str, Any],
        performance: Dict[str, Any],
    ) -> List[str]:
        """Identify points of leverage in negotiation"""
        leverage = []

        # Volume leverage
        total_orders = performance.get("total_orders", 0)
        if total_orders > 10:
            leverage.append("long_term_relationship")

        # Market competition
        # This would be expanded with actual market data
        leverage.append("competitive_market")

        # Payment terms
        payment_terms = supplier_props.get("payment_terms", "")
        if "net30" in payment_terms.lower():
            leverage.append("flexible_payment_terms")

        return leverage

    def _simulate_negotiation(
        self,
        initial_offer: float,
        walk_away_price: float,
        concessions: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """
        Simulate a negotiation process.
        In production, this would interact with actual suppliers or humans.
        """
        import random

        rounds = []
        current_offer = initial_offer

        for i, concession in enumerate(concessions[:3]):  # Max 3 rounds
            # Simulate supplier counter-offer (random acceptance probability)
            acceptance_probability = (current_offer / walk_away_price) * 0.7

            if random.random() < acceptance_probability:
                rounds.append({
                    "round": i + 1,
                    "our_offer": current_offer,
                    "supplier_response": "accepted",
                })
                return {
                    "success": True,
                    "final_price": current_offer,
                    "rounds": rounds,
                    "savings": walk_away_price - current_offer,
                }

            # Supplier counter-offers
            supplier_counter = current_offer * 1.08  # 8% higher
            rounds.append({
                "round": i + 1,
                "our_offer": current_offer,
                "supplier_response": "counter_offer",
                "supplier_counter": supplier_counter,
            })

            # Move to next concession
            current_offer = concession.get("offer", current_offer)

        # Final round - meet in the middle
        final_price = (current_offer + walk_away_price) / 2

        rounds.append({
            "round": len(rounds) + 1,
            "our_offer": final_price,
            "supplier_response": "accepted",
        })

        return {
            "success": True,
            "final_price": final_price,
            "rounds": rounds,
            "savings": walk_away_price - final_price,
        }
