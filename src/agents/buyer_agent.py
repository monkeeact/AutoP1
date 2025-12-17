"""Autonomous Buyer Agent"""

from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from loguru import logger

from .base_agent import BaseAgent, AgentConfig
from ..knowledge_graph.schema import (
    Requirement,
    PurchaseOrder,
    PurchaseOrderStatus,
    RequirementPriority,
)


class BuyerAgent(BaseAgent):
    """
    Autonomous Buyer Agent that analyzes requirements and makes purchasing decisions.

    Responsibilities:
    - Analyze procurement requirements
    - Find suitable suppliers
    - Evaluate supplier options
    - Create purchase orders
    - Optimize for cost, quality, and delivery time
    """

    async def perceive(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Perceive the procurement environment.
        Gather information about requirements, suppliers, and market conditions.
        """
        requirement_id = context.get("requirement_id")
        requirement = context.get("requirement")

        observations = {
            "requirement": requirement,
            "timestamp": datetime.utcnow(),
        }

        if requirement:
            # Get relevant suppliers
            category = requirement.get("category")
            suppliers = self.knowledge_graph.get_nodes_by_type(
                from ..knowledge_graph.schema import NodeType
                NodeType.SUPPLIER
            )

            # Filter suppliers by category and status
            relevant_suppliers = []
            for supplier in suppliers:
                props = supplier["properties"]
                if (
                    category in props.get("tags", []) and
                    props.get("status") == "active"
                ):
                    relevant_suppliers.append(supplier)

            observations["available_suppliers"] = relevant_suppliers
            observations["supplier_count"] = len(relevant_suppliers)

            # Get products in the category
            products = self.knowledge_graph.get_nodes_by_type(
                NodeType.PRODUCT
            )
            relevant_products = [
                p for p in products
                if p["properties"].get("category") == category
            ]
            observations["available_products"] = relevant_products

            logger.info(
                f"Buyer agent perceived {len(relevant_suppliers)} suppliers "
                f"and {len(relevant_products)} products for requirement"
            )

        return observations

    async def reason(self, observations: Dict[str, Any]) -> Dict[str, Any]:
        """
        Reason about the best procurement decision.
        Apply multi-criteria decision analysis.
        """
        requirement = observations.get("requirement", {})
        suppliers = observations.get("available_suppliers", [])

        if not suppliers:
            return {
                "should_stop": True,
                "decision": "no_suppliers_found",
                "message": "No suitable suppliers found for this requirement",
            }

        # Score each supplier
        supplier_scores = []
        for supplier in suppliers:
            props = supplier["properties"]

            # Calculate composite score
            score = self._calculate_supplier_score(
                supplier=props,
                requirement=requirement,
            )

            supplier_scores.append({
                "supplier_id": supplier["id"],
                "supplier_name": props.get("name"),
                "score": score,
                "details": {
                    "rating": props.get("rating", 0),
                    "reliability_score": props.get("reliability_score", 0),
                    "lead_time_days": props.get("lead_time_days", 0),
                }
            })

        # Sort by score (descending)
        supplier_scores.sort(key=lambda x: x["score"], reverse=True)

        # Select best supplier
        best_supplier = supplier_scores[0] if supplier_scores else None

        reasoning = {
            "should_stop": False,
            "decision": "create_purchase_order",
            "selected_supplier": best_supplier,
            "all_evaluations": supplier_scores,
            "reasoning": self._generate_reasoning_explanation(
                best_supplier, supplier_scores
            ),
            "actions": {
                "type": "create_po",
                "supplier_id": best_supplier["supplier_id"] if best_supplier else None,
                "requirement": requirement,
            }
        }

        logger.info(
            f"Buyer agent selected supplier: {best_supplier['supplier_name']} "
            f"with score {best_supplier['score']:.2f}"
        )

        return reasoning

    async def act(self, actions: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the purchase order creation.
        """
        action_type = actions.get("type")

        if action_type == "create_po":
            supplier_id = actions.get("supplier_id")
            requirement = actions.get("requirement", {})

            # Create purchase order
            po = PurchaseOrder(
                po_number=f"PO-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}",
                supplier_id=supplier_id,
                status=PurchaseOrderStatus.DRAFT,
                total_amount=requirement.get("budget", 0),
                items=[
                    {
                        "description": requirement.get("description"),
                        "quantity": requirement.get("quantity", 1),
                        "unit_price": requirement.get("budget", 0) / requirement.get("quantity", 1),
                    }
                ],
                expected_delivery_date=datetime.utcnow() + timedelta(days=7),
            )

            # Add to knowledge graph
            po_id = self.knowledge_graph.add_purchase_order(po)

            logger.info(f"Buyer agent created purchase order: {po.po_number}")

            return {
                "task_complete": True,
                "purchase_order_id": po_id,
                "purchase_order": po.model_dump(),
                "status": "success",
            }

        return {
            "task_complete": False,
            "status": "unknown_action",
        }

    def _calculate_supplier_score(
        self,
        supplier: Dict[str, Any],
        requirement: Dict[str, Any],
    ) -> float:
        """
        Calculate a composite score for a supplier based on multiple criteria.
        Uses weighted multi-criteria decision analysis (MCDA).
        """
        # Weights for different criteria
        weights = {
            "rating": 0.3,
            "reliability": 0.3,
            "lead_time": 0.2,
            "price": 0.2,
        }

        # Normalize and score each criterion (0-1 scale)
        rating_score = supplier.get("rating", 0) / 5.0
        reliability_score = supplier.get("reliability_score", 0.5)

        # Lead time score (inverse - shorter is better)
        lead_time = supplier.get("lead_time_days", 7)
        required_by_days = (
            requirement.get("required_by", datetime.utcnow() + timedelta(days=30))
            - datetime.utcnow()
        ).days
        lead_time_score = min(1.0, (required_by_days - lead_time) / required_by_days) if required_by_days > 0 else 0

        # Price score (placeholder - would need actual price data)
        price_score = 0.7  # Default moderate score

        # Calculate weighted sum
        total_score = (
            weights["rating"] * rating_score +
            weights["reliability"] * reliability_score +
            weights["lead_time"] * lead_time_score +
            weights["price"] * price_score
        )

        return total_score

    def _generate_reasoning_explanation(
        self,
        selected_supplier: Optional[Dict[str, Any]],
        all_suppliers: List[Dict[str, Any]],
    ) -> str:
        """Generate human-readable explanation of the decision"""
        if not selected_supplier:
            return "No suitable supplier found."

        explanation = (
            f"Selected {selected_supplier['supplier_name']} based on:\n"
            f"- Overall score: {selected_supplier['score']:.2f}\n"
            f"- Rating: {selected_supplier['details']['rating']}/5.0\n"
            f"- Reliability: {selected_supplier['details']['reliability_score']:.2f}\n"
            f"- Lead time: {selected_supplier['details']['lead_time_days']} days\n"
        )

        if len(all_suppliers) > 1:
            explanation += f"\nConsidered {len(all_suppliers)} suppliers total."

        return explanation
