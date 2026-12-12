"""
SentinelAI - Defensive Mitigation Routes
Provides control for viewing, blocking, unblocking, and whitelisting IP endpoints.
"""

from typing import Dict, Any, Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.models.models import MitigationAction
from mitigation.firewall_manager import firewall, INVIOLABLE_WHITELIST

router = APIRouter(prefix="/mitigation", tags=["Defensive Mitigation"])

class BlockRequest(BaseModel):
    ip: str = Field(..., description="Target IP address to block")
    reason: str = Field(default="Manual SOC operator mitigation", description="Reason for block")
    risk_tier: str = Field(default="HIGH", description="Risk tier: LOW, MEDIUM, or HIGH")
    duration_minutes: Optional[int] = Field(default=None, description="Optional temporary quarantine duration")
    operator: str = Field(default="OPERATOR", description="Operator identity")

class UnblockRequest(BaseModel):
    ip: str = Field(..., description="Target IP address to unblock")
    reason: str = Field(default="Verified legitimate traffic", description="Reason for unblock")
    operator: str = Field(default="OPERATOR", description="Operator identity")

class WhitelistRequest(BaseModel):
    ip: str = Field(..., description="Target IP address to whitelist")
    reason: str = Field(default="Trusted core infrastructure", description="Reason for whitelisting")
    operator: str = Field(default="OPERATOR", description="Operator identity")

@router.get("/blocks")
def get_active_blocks():
    """Returns all currently active blocked and quarantined IP addresses."""
    active = firewall.get_active_blocks()
    return {
        "count": len(active),
        "inviolable_whitelist": list(INVIOLABLE_WHITELIST),
        "active_blocks": active
    }

@router.post("/block")
def block_ip(req: BlockRequest, db: Session = Depends(get_db)):
    res = firewall.block_ip(
        ip=req.ip,
        reason=req.reason,
        risk_tier=req.risk_tier,
        duration_minutes=req.duration_minutes,
        operator=req.operator
    )
    if not res.get("success"):
        raise HTTPException(status_code=400, detail=res.get("message"))

    # Log to DB
    action = MitigationAction(
        ip_address=req.ip,
        action_type="QUARANTINE" if req.duration_minutes else "BLOCK",
        operator=req.operator,
        reason=req.reason,
        duration_minutes=req.duration_minutes
    )
    db.add(action)
    db.commit()

    return res

@router.post("/unblock")
def unblock_ip(req: UnblockRequest, db: Session = Depends(get_db)):
    res = firewall.unblock_ip(ip=req.ip, reason=req.reason, operator=req.operator)
    if not res.get("success"):
        raise HTTPException(status_code=404, detail=res.get("message"))

    action = MitigationAction(
        ip_address=req.ip,
        action_type="UNBLOCK",
        operator=req.operator,
        reason=req.reason
    )
    db.add(action)
    db.commit()

    return res

@router.post("/whitelist")
def whitelist_ip(req: WhitelistRequest, db: Session = Depends(get_db)):
    res = firewall.whitelist_ip(ip=req.ip, reason=req.reason, operator=req.operator)

    action = MitigationAction(
        ip_address=req.ip,
        action_type="WHITELIST",
        operator=req.operator,
        reason=req.reason
    )
    db.add(action)
    db.commit()

    return res

@router.get("/history")
def get_mitigation_history(limit: int = 50, db: Session = Depends(get_db)):
    """Returns recent mitigation audit trail."""
    db_records = db.query(MitigationAction).order_by(MitigationAction.timestamp.desc()).limit(limit).all()
    if db_records:
        return {
            "count": len(db_records),
            "history": [
                {
                    "id": r.id,
                    "timestamp": r.timestamp.isoformat(),
                    "ip_address": r.ip_address,
                    "action_type": r.action_type,
                    "operator": r.operator,
                    "reason": r.reason,
                    "duration_minutes": r.duration_minutes
                }
                for r in db_records
            ]
        }
    return {
        "count": len(firewall.get_action_history(limit)),
        "history": firewall.get_action_history(limit)
    }
