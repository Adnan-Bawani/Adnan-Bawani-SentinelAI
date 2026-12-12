"""
SentinelAI - Telemetry & Event Monitoring Routes
Provides SOC statistics, attack distribution analytics, and event feeds.
"""

from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func

from backend.app.database import get_db
from backend.models.models import DetectionEvent
from mitigation.firewall_manager import firewall

router = APIRouter(prefix="/telemetry", tags=["Telemetry & SOC Monitoring"])

@router.get("/stats")
def get_soc_statistics(db: Session = Depends(get_db)):
    """Computes real-time threat KPIs, attack distribution, and risk tiers."""
    total_events = db.query(func.count(DetectionEvent.incident_id)).scalar() or 0
    threat_events = db.query(func.count(DetectionEvent.incident_id)).filter(DetectionEvent.is_threat == True).scalar() or 0
    safe_events = total_events - threat_events

    # Tier counts
    high_tier = db.query(func.count(DetectionEvent.incident_id)).filter(DetectionEvent.risk_tier == "HIGH").scalar() or 0
    med_tier = db.query(func.count(DetectionEvent.incident_id)).filter(DetectionEvent.risk_tier == "MEDIUM").scalar() or 0
    low_tier = db.query(func.count(DetectionEvent.incident_id)).filter(DetectionEvent.risk_tier == "LOW").scalar() or 0

    # Class distribution
    dist_query = db.query(
        DetectionEvent.predicted_class,
        func.count(DetectionEvent.incident_id)
    ).group_by(DetectionEvent.predicted_class).all()

    class_distribution = {cls: count for cls, count in dist_query}

    active_blocks = len(firewall.get_active_blocks())

    return {
        "kpi": {
            "total_analyzed_events": total_events,
            "threats_detected": threat_events,
            "benign_events": safe_events,
            "active_blocked_ips": active_blocks,
            "threat_percentage": round((threat_events / total_events * 100) if total_events > 0 else 0.0, 2)
        },
        "risk_tiers": {
            "high": high_tier,
            "medium": med_tier,
            "low": low_tier
        },
        "attack_distribution": class_distribution
    }

@router.get("/events")
def get_detection_events(
    limit: int = Query(default=50, ge=1, le=500),
    tier: Optional[str] = None,
    is_threat: Optional[bool] = None,
    db: Session = Depends(get_db)
):
    """Retrieves paginated detection events with optional filtering."""
    query = db.query(DetectionEvent).order_by(DetectionEvent.timestamp.desc())

    if tier:
        query = query.filter(DetectionEvent.risk_tier == tier.upper())
    if is_threat is not None:
        query = query.filter(DetectionEvent.is_threat == is_threat)

    events = query.limit(limit).all()

    return {
        "count": len(events),
        "events": [
            {
                "incident_id": e.incident_id,
                "timestamp": e.timestamp.isoformat(),
                "source_ip": e.source_ip,
                "destination_ip": e.destination_ip,
                "destination_port": e.destination_port,
                "protocol": e.protocol,
                "predicted_class": e.predicted_class,
                "is_threat": e.is_threat,
                "confidence": round(e.confidence, 4),
                "risk_score": round(e.risk_score, 1),
                "risk_tier": e.risk_tier,
                "action_taken": e.action_taken,
                "explanation": e.explanation
            }
            for e in events
        ]
    }
