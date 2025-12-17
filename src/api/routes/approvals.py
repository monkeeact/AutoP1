"""Approval Workflow API Routes"""

from typing import Optional
from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel

from ...services.approval_service import ApprovalStatus, ApprovalPriority

router = APIRouter()


class ApproveRequest(BaseModel):
    approver: str
    comment: Optional[str] = None


class RejectRequest(BaseModel):
    rejector: str
    feedback: str


@router.get("/")
async def list_approvals(
    request: Request,
    status: Optional[ApprovalStatus] = None,
    priority: Optional[ApprovalPriority] = None,
):
    """List all approval requests with optional filters"""
    approval_service = request.app.state.approval_service
    approvals = approval_service.list_approvals(status=status, priority=priority)

    return {
        "count": len(approvals),
        "approvals": approvals,
    }


@router.get("/{approval_id}")
async def get_approval(approval_id: str, request: Request):
    """Get a specific approval request"""
    approval_service = request.app.state.approval_service
    approval = approval_service.get_approval(approval_id)

    if not approval:
        raise HTTPException(status_code=404, detail="Approval request not found")

    return approval


@router.post("/{approval_id}/approve")
async def approve_request(
    approval_id: str,
    approve_req: ApproveRequest,
    request: Request
):
    """Approve a pending request"""
    approval_service = request.app.state.approval_service

    try:
        approval = await approval_service.approve(
            approval_id,
            approve_req.approver,
            approve_req.comment
        )

        return {
            "message": "Request approved successfully",
            "approval": approval,
        }

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/{approval_id}/reject")
async def reject_request(
    approval_id: str,
    reject_req: RejectRequest,
    request: Request
):
    """Reject a pending request with feedback"""
    approval_service = request.app.state.approval_service

    try:
        approval = await approval_service.reject(
            approval_id,
            reject_req.rejector,
            reject_req.feedback
        )

        return {
            "message": "Request rejected successfully",
            "approval": approval,
        }

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/statistics/summary")
async def get_statistics(request: Request):
    """Get approval workflow statistics"""
    approval_service = request.app.state.approval_service
    stats = approval_service.get_statistics()

    return stats
