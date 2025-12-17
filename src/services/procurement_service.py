"""Procurement Workflow Service"""

from typing import Dict, Any, Optional, List
from datetime import datetime
from loguru import logger

from ..knowledge_graph import (
    KnowledgeGraph,
    Requirement,
    PurchaseOrder,
    Contract,
)
from ..agents import (
    BuyerAgent,
    NegotiationAgent,
    MarketIntelligenceAgent,
    RiskAssessmentAgent,
    AgentConfig,
)


class ProcurementService:
    """Service for managing procurement workflows"""

    def __init__(self, knowledge_graph: KnowledgeGraph):
        self.kg = knowledge_graph

        # Initialize agents
        self.buyer_agent = BuyerAgent(
            AgentConfig(name="buyer_agent"),
            knowledge_graph
        )
        self.negotiation_agent = NegotiationAgent(
            AgentConfig(name="negotiation_agent"),
            knowledge_graph
        )
        self.market_agent = MarketIntelligenceAgent(
            AgentConfig(name="market_intelligence_agent"),
            knowledge_graph
        )
        self.risk_agent = RiskAssessmentAgent(
            AgentConfig(name="risk_assessment_agent"),
            knowledge_graph
        )

    async def create_requirement(
        self,
        requirement_data: Dict[str, Any]
    ) -> Requirement:
        """Create a new procurement requirement"""
        requirement = Requirement(**requirement_data)
        req_id = self.kg.add_requirement(requirement)
        requirement.id = req_id
        logger.info(f"Created requirement: {requirement.title} ({req_id})")
        return requirement

    async def process_requirement(
        self,
        requirement_id: str,
        auto_approve: bool = False
    ) -> Dict[str, Any]:
        """
        Process a requirement through the autonomous procurement workflow.

        Steps:
        1. Market Intelligence - analyze market
        2. Risk Assessment - evaluate risks
        3. Buyer Agent - select supplier and create PO
        4. Negotiation Agent - negotiate terms (if needed)
        """
        requirement_node = self.kg.get_node(requirement_id)
        if not requirement_node:
            return {"error": "Requirement not found"}

        requirement = requirement_node["properties"]
        requirement["id"] = requirement_id

        workflow_result = {
            "requirement_id": requirement_id,
            "started_at": datetime.utcnow(),
            "steps": [],
        }

        try:
            # Step 1: Market Intelligence
            logger.info("Step 1: Running market intelligence analysis")
            market_context = {
                "category": requirement.get("category"),
            }
            market_result = await self.market_agent.run(market_context)
            workflow_result["steps"].append({
                "step": "market_intelligence",
                "result": market_result,
            })

            # Step 2: Buyer Agent - Select Supplier and Create PO
            logger.info("Step 2: Running buyer agent for supplier selection")
            buyer_context = {
                "requirement": requirement,
                "requirement_id": requirement_id,
            }
            buyer_result = await self.buyer_agent.run(buyer_context)
            workflow_result["steps"].append({
                "step": "buyer_selection",
                "result": buyer_result,
            })

            if buyer_result.get("status") != "success":
                workflow_result["status"] = "failed"
                workflow_result["error"] = "Buyer agent failed to create PO"
                return workflow_result

            po_id = buyer_result.get("purchase_order_id")
            supplier_id = buyer_result.get("purchase_order", {}).get("supplier_id")

            # Step 3: Risk Assessment
            logger.info("Step 3: Running risk assessment")
            risk_context = {
                "supplier_id": supplier_id,
                "assessment_type": "procurement",
            }
            risk_result = await self.risk_agent.run(risk_context)
            workflow_result["steps"].append({
                "step": "risk_assessment",
                "result": risk_result,
            })

            # Step 4: Negotiation (if budget allows and risk is acceptable)
            risk_level = (
                risk_result.get("report", {})
                .get("risk_assessment", {})
                .get("overall_risk_level", "medium")
            )

            if risk_level != "high":
                logger.info("Step 4: Running negotiation agent")
                negotiation_context = {
                    "supplier_id": supplier_id,
                    "target_price": requirement.get("budget", 0),
                    "quantity": requirement.get("quantity", 1),
                }
                negotiation_result = await self.negotiation_agent.run(
                    negotiation_context
                )
                workflow_result["steps"].append({
                    "step": "negotiation",
                    "result": negotiation_result,
                })

                # Update PO with negotiated price
                if negotiation_result.get("status") == "success":
                    negotiated_price = (
                        negotiation_result
                        .get("negotiation_result", {})
                        .get("final_price", 0)
                    )
                    po_node = self.kg.get_node(po_id)
                    if po_node:
                        po_node["properties"]["total_amount"] = negotiated_price
            else:
                logger.warning(
                    "Skipping negotiation due to high risk - requiring manual review"
                )
                workflow_result["steps"].append({
                    "step": "negotiation",
                    "result": {"status": "skipped", "reason": "high_risk_supplier"},
                })

            workflow_result["status"] = "completed"
            workflow_result["completed_at"] = datetime.utcnow()
            workflow_result["purchase_order_id"] = po_id

            logger.info(
                f"Procurement workflow completed for requirement {requirement_id}"
            )

        except Exception as e:
            logger.error(f"Procurement workflow failed: {e}")
            workflow_result["status"] = "failed"
            workflow_result["error"] = str(e)

        return workflow_result

    async def get_market_intelligence(
        self,
        category: str
    ) -> Dict[str, Any]:
        """Get market intelligence for a category"""
        context = {"category": category}
        result = await self.market_agent.run(context)
        return result

    async def assess_supplier_risk(
        self,
        supplier_id: str
    ) -> Dict[str, Any]:
        """Assess risk for a specific supplier"""
        context = {"supplier_id": supplier_id}
        result = await self.risk_agent.run(context)
        return result

    async def negotiate_with_supplier(
        self,
        supplier_id: str,
        target_price: float,
        quantity: int
    ) -> Dict[str, Any]:
        """Run negotiation with a supplier"""
        context = {
            "supplier_id": supplier_id,
            "target_price": target_price,
            "quantity": quantity,
        }
        result = await self.negotiation_agent.run(context)
        return result

    def get_requirement(self, requirement_id: str) -> Optional[Dict[str, Any]]:
        """Get a requirement by ID"""
        return self.kg.get_node(requirement_id)

    def list_requirements(
        self,
        status: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """List all requirements"""
        from ..knowledge_graph.schema import NodeType

        requirements = self.kg.get_nodes_by_type(NodeType.REQUIREMENT)

        if status:
            requirements = [
                r for r in requirements
                if r["properties"].get("status") == status
            ]

        return requirements

    def get_purchase_order(self, po_id: str) -> Optional[Dict[str, Any]]:
        """Get a purchase order by ID"""
        return self.kg.get_node(po_id)

    def list_purchase_orders(
        self,
        supplier_id: Optional[str] = None,
        status: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """List purchase orders"""
        from ..knowledge_graph.schema import NodeType

        pos = self.kg.get_nodes_by_type(NodeType.PURCHASE_ORDER)

        if supplier_id:
            pos = [
                po for po in pos
                if po["properties"].get("supplier_id") == supplier_id
            ]

        if status:
            pos = [
                po for po in pos
                if po["properties"].get("status") == status
            ]

        return pos
