"""Human-in-the-Loop Approval Workflow Service"""

from typing import Dict, Any, List, Optional
from datetime import datetime
from enum import Enum
from uuid import uuid4
from loguru import logger

from ..knowledge_graph import KnowledgeGraph


class ApprovalStatus(str, Enum):
    """Approval request status"""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    AUTO_APPROVED = "auto_approved"


class ApprovalPriority(str, Enum):
    """Approval priority level"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class ApprovalService:
    """
    Service for managing human approval workflows.

    Implements guardrails and human-in-the-loop patterns for autonomous agents.
    """

    def __init__(self, knowledge_graph: KnowledgeGraph):
        self.kg = knowledge_graph
        # In-memory storage (use database in production)
        self.approvals: Dict[str, Dict[str, Any]] = {}
        logger.info("Approval service initialized")

    async def request_approval(
        self,
        po_id: str,
        agent_reasoning: Dict[str, Any],
        risk_assessment: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Request approval for a purchase order.

        Implements approval rules:
        - Low risk + value < $10k = Auto-approve
        - High risk or value >= $10k = Require human approval

        Args:
            po_id: Purchase order ID
            agent_reasoning: Agent's decision reasoning
            risk_assessment: Risk assessment results

        Returns:
            Approval request with status
        """
        po = self.kg.get_node(po_id)
        if not po:
            raise ValueError(f"Purchase order {po_id} not found")

        po_props = po["properties"]
        total_amount = po_props.get("total_amount", 0)
        supplier_id = po_props.get("supplier_id")

        # Get supplier for additional context
        supplier = self.kg.get_node(supplier_id)
        supplier_name = supplier["properties"].get("name") if supplier else "Unknown"

        # Determine approval requirement
        risk_level = risk_assessment.get("overall_risk_level", "medium") if risk_assessment else "medium"

        # Auto-approval rules
        should_auto_approve = (
            total_amount < 10000 and
            risk_level == "low"
        )

        approval_id = str(uuid4())

        if should_auto_approve:
            approval = {
                "id": approval_id,
                "po_id": po_id,
                "po_number": po_props.get("po_number"),
                "supplier_id": supplier_id,
                "supplier_name": supplier_name,
                "total_amount": total_amount,
                "status": ApprovalStatus.AUTO_APPROVED,
                "priority": ApprovalPriority.LOW,
                "reason": f"Auto-approved: Low risk (${total_amount:,.2f} < $10,000)",
                "agent_reasoning": agent_reasoning,
                "risk_assessment": risk_assessment,
                "created_at": datetime.utcnow(),
                "decided_at": datetime.utcnow(),
                "decided_by": "system",
            }

            logger.info(f"Auto-approved PO {po_props.get('po_number')} - Low risk, under threshold")
        else:
            # Determine priority
            if total_amount > 100000 or risk_level == "high":
                priority = ApprovalPriority.URGENT
            elif total_amount > 50000:
                priority = ApprovalPriority.HIGH
            else:
                priority = ApprovalPriority.MEDIUM

            approval = {
                "id": approval_id,
                "po_id": po_id,
                "po_number": po_props.get("po_number"),
                "supplier_id": supplier_id,
                "supplier_name": supplier_name,
                "total_amount": total_amount,
                "status": ApprovalStatus.PENDING,
                "priority": priority,
                "reason": self._generate_approval_reason(total_amount, risk_level),
                "agent_reasoning": agent_reasoning,
                "risk_assessment": risk_assessment,
                "created_at": datetime.utcnow(),
                "requires_approval_from": self._determine_approver(total_amount, priority),
                "estimated_response_time": self._estimate_response_time(priority),
            }

            logger.info(
                f"Approval requested for PO {po_props.get('po_number')} - "
                f"${total_amount:,.2f}, Risk: {risk_level}, Priority: {priority}"
            )

        self.approvals[approval_id] = approval
        return approval

    async def approve(
        self,
        approval_id: str,
        approver: str,
        comment: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Approve a pending request.

        Args:
            approval_id: Approval request ID
            approver: User who approved
            comment: Optional approval comment

        Returns:
            Updated approval record
        """
        if approval_id not in self.approvals:
            raise ValueError(f"Approval {approval_id} not found")

        approval = self.approvals[approval_id]

        if approval["status"] != ApprovalStatus.PENDING:
            raise ValueError(f"Approval {approval_id} is not pending (status: {approval['status']})")

        approval["status"] = ApprovalStatus.APPROVED
        approval["decided_at"] = datetime.utcnow()
        approval["decided_by"] = approver
        approval["approver_comment"] = comment

        # Update PO status
        po = self.kg.get_node(approval["po_id"])
        if po:
            po["properties"]["status"] = "approved"
            po["properties"]["approved_at"] = datetime.utcnow()
            po["properties"]["approved_by"] = approver

        logger.info(
            f"Approval {approval_id} approved by {approver} - "
            f"PO {approval['po_number']}"
        )

        return approval

    async def reject(
        self,
        approval_id: str,
        rejector: str,
        feedback: str
    ) -> Dict[str, Any]:
        """
        Reject a pending request with feedback.

        Args:
            approval_id: Approval request ID
            rejector: User who rejected
            feedback: Reason for rejection

        Returns:
            Updated approval record with rejection details
        """
        if approval_id not in self.approvals:
            raise ValueError(f"Approval {approval_id} not found")

        approval = self.approvals[approval_id]

        if approval["status"] != ApprovalStatus.PENDING:
            raise ValueError(f"Approval {approval_id} is not pending")

        approval["status"] = ApprovalStatus.REJECTED
        approval["decided_at"] = datetime.utcnow()
        approval["decided_by"] = rejector
        approval["rejection_feedback"] = feedback

        # Update PO status
        po = self.kg.get_node(approval["po_id"])
        if po:
            po["properties"]["status"] = "rejected"
            po["properties"]["rejected_at"] = datetime.utcnow()
            po["properties"]["rejected_by"] = rejector
            po["properties"]["rejection_reason"] = feedback

        logger.info(
            f"Approval {approval_id} rejected by {rejector} - "
            f"PO {approval['po_number']}: {feedback}"
        )

        return approval

    def list_approvals(
        self,
        status: Optional[ApprovalStatus] = None,
        priority: Optional[ApprovalPriority] = None,
    ) -> List[Dict[str, Any]]:
        """
        List approval requests with optional filters.

        Args:
            status: Filter by status
            priority: Filter by priority

        Returns:
            List of approval requests
        """
        approvals = list(self.approvals.values())

        if status:
            approvals = [a for a in approvals if a["status"] == status]

        if priority:
            approvals = [a for a in approvals if a.get("priority") == priority]

        # Sort by priority and creation date
        priority_order = {
            ApprovalPriority.URGENT: 0,
            ApprovalPriority.HIGH: 1,
            ApprovalPriority.MEDIUM: 2,
            ApprovalPriority.LOW: 3,
        }

        approvals.sort(
            key=lambda x: (
                priority_order.get(x.get("priority", ApprovalPriority.MEDIUM), 4),
                x.get("created_at", datetime.utcnow())
            )
        )

        return approvals

    def get_approval(self, approval_id: str) -> Optional[Dict[str, Any]]:
        """Get a specific approval request"""
        return self.approvals.get(approval_id)

    def get_statistics(self) -> Dict[str, Any]:
        """Get approval workflow statistics"""
        approvals = list(self.approvals.values())

        stats = {
            "total": len(approvals),
            "by_status": {},
            "by_priority": {},
            "pending_value": 0,
            "approved_value": 0,
            "rejected_value": 0,
        }

        for approval in approvals:
            status = approval["status"]
            priority = approval.get("priority", "unknown")
            amount = approval.get("total_amount", 0)

            stats["by_status"][status] = stats["by_status"].get(status, 0) + 1
            stats["by_priority"][priority] = stats["by_priority"].get(priority, 0) + 1

            if status == ApprovalStatus.PENDING:
                stats["pending_value"] += amount
            elif status in [ApprovalStatus.APPROVED, ApprovalStatus.AUTO_APPROVED]:
                stats["approved_value"] += amount
            elif status == ApprovalStatus.REJECTED:
                stats["rejected_value"] += amount

        return stats

    def _generate_approval_reason(self, amount: float, risk_level: str) -> str:
        """Generate human-readable approval reason"""
        reasons = []

        if amount >= 100000:
            reasons.append(f"High value purchase (${amount:,.2f})")
        elif amount >= 10000:
            reasons.append(f"Purchase requires approval (${amount:,.2f})")

        if risk_level == "high":
            reasons.append("High risk supplier")
        elif risk_level == "medium":
            reasons.append("Medium risk supplier")

        return " | ".join(reasons) if reasons else "Requires manual review"

    def _determine_approver(self, amount: float, priority: ApprovalPriority) -> str:
        """Determine who should approve based on amount and priority"""
        if amount > 100000 or priority == ApprovalPriority.URGENT:
            return "senior_procurement_manager"
        elif amount > 50000:
            return "procurement_manager"
        else:
            return "procurement_analyst"

    def _estimate_response_time(self, priority: ApprovalPriority) -> str:
        """Estimate response time based on priority"""
        if priority == ApprovalPriority.URGENT:
            return "1 hour"
        elif priority == ApprovalPriority.HIGH:
            return "4 hours"
        elif priority == ApprovalPriority.MEDIUM:
            return "1 business day"
        else:
            return "2 business days"
