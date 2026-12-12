"""
SentinelAI - Prediction & Threat Classification Routes
Endpoints for single and batch flow prediction, sample retrieval, and automatic defensive mitigation dispatch.
"""

import os
import sys
import json
import random
import uuid
import pandas as pd
from typing import Dict, Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.models.models import DetectionEvent
from ml.prediction.predictor import ThreatPredictor
from mitigation.firewall_manager import firewall
from backend.app.config import settings

router = APIRouter(prefix="/predict", tags=["Prediction Engine"])

# Initialize singleton threat predictor
active_predictor = ThreatPredictor(model_name=settings.DEFAULT_MODEL)

class PredictionRequest(BaseModel):
    features: Dict[str, float] = Field(..., description="Dictionary of 67 network flow features")
    source_ip: str = Field(default="192.168.1.105", description="Source IP address of packet stream")
    destination_ip: str = Field(default="192.168.1.1", description="Destination IP address")
    source_port: Optional[int] = Field(default=None, description="Source port")
    destination_port: Optional[int] = Field(default=None, description="Destination port")
    protocol: Optional[str] = Field(default="TCP", description="Protocol")
    asset_criticality: Optional[float] = Field(default=0.5, description="Target asset criticality index (0.0 to 1.0)")
    auto_mitigate: Optional[bool] = Field(default=True, description="Whether to trigger automated mitigation on High Risk")

class BatchPredictionRequest(BaseModel):
    flows: List[PredictionRequest]

@router.post("", response_model=Dict[str, Any])
def predict_single_flow(req: PredictionRequest, db: Session = Depends(get_db)):
    try:
        pred_res = active_predictor.predict(
            raw_input=req.features,
            asset_criticality=req.asset_criticality or 0.5
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Prediction error: {str(e)}")

    incident_id = str(uuid.uuid4())
    action_taken = "LOGGED"

    # Autonomous Defensive Mitigation on High Risk
    if req.auto_mitigate and pred_res["risk_tier"] == "HIGH" and pred_res["is_threat"]:
        mit_res = firewall.block_ip(
            ip=req.source_ip,
            reason=f"Autonomous block: {pred_res['predicted_class']} detected ({pred_res['confidence']*100:.1f}% confidence)",
            risk_tier="HIGH",
            operator="SYSTEM_AUTONOMOUS"
        )
        action_taken = "AUTO_BLOCKED" if mit_res.get("success") else mit_res.get("status", "LOGGED")
    elif pred_res["risk_tier"] == "MEDIUM":
        action_taken = "SOFT_QUARANTINE"

    # Persist detection event to database
    try:
        event = DetectionEvent(
            incident_id=incident_id,
            source_ip=req.source_ip,
            destination_ip=req.destination_ip,
            source_port=req.source_port or int(req.features.get("Destination Port", 80)),
            destination_port=req.destination_port or int(req.features.get("Destination Port", 80)),
            protocol=req.protocol or "TCP",
            predicted_class=pred_res["predicted_class"],
            is_threat=pred_res["is_threat"],
            confidence=pred_res["confidence"],
            risk_score=pred_res["risk_score"],
            risk_tier=pred_res["risk_tier"],
            action_taken=action_taken,
            explanation=pred_res["explanation"]
        )
        db.add(event)
        db.commit()
    except Exception as db_err:
        db.rollback()

    pred_res["incident_id"] = incident_id
    pred_res["action_taken"] = action_taken
    pred_res["source_ip"] = req.source_ip
    pred_res["destination_ip"] = req.destination_ip
    return pred_res

@router.post("/batch")
def predict_batch_flows(batch_req: BatchPredictionRequest, db: Session = Depends(get_db)):
    results = []
    for flow in batch_req.flows:
        res = predict_single_flow(flow, db)
        results.append(res)
    return {
        "count": len(results),
        "results": results
    }

class SimulateTrafficRequest(BaseModel):
    class_name: str = Field(default="DDoS", description="Target attack class from the 15 supported categories")
    mode: str = Field(default="auto", description="Generation mode: 'auto' (replay if available), 'replay', or 'synthetic'")
    custom_ip: Optional[str] = Field(default=None, description="Optional custom source IP override")
    auto_mitigate: Optional[bool] = Field(default=True, description="Whether to trigger mitigation if High Risk")
    asset_criticality: Optional[float] = Field(default=0.5, description="Target asset criticality index (0.0 to 1.0)")

@router.get("/presets")
def get_attack_presets():
    """Returns detailed presets and metadata for all 15 attack scenarios."""
    from engine.traffic_generator import traffic_generator
    return {
        "count": len(traffic_generator.get_supported_classes()),
        "classes": traffic_generator.get_supported_classes(),
        "presets": traffic_generator.get_all_presets()
    }

@router.post("/simulate")
def simulate_attack_flow(req: SimulateTrafficRequest, db: Session = Depends(get_db)):
    """Generates or replays a real packet flow for any of the 15 classes and evaluates through ML pipeline."""
    from engine.traffic_generator import traffic_generator
    generated = traffic_generator.generate_flow(
        class_name=req.class_name,
        mode=req.mode
    )

    source_ip = req.custom_ip or generated["source_ip"]
    pred_request = PredictionRequest(
        features=generated["features"],
        source_ip=source_ip,
        destination_ip=generated["destination_ip"],
        source_port=random.randint(1024, 65535) if "random" in sys.modules else 49152,
        destination_port=generated["destination_port"],
        protocol=generated["protocol"],
        asset_criticality=req.asset_criticality,
        auto_mitigate=req.auto_mitigate
    )

    pred_res = predict_single_flow(pred_request, db)
    pred_res["generation_mode"] = generated["generation_mode"]
    pred_res["target_class_requested"] = generated["class_name"]
    pred_res["metadata"] = generated["metadata"]
    return pred_res

@router.get("/samples")
def get_sample_flows(count: int = Query(default=15, ge=1, le=50)):
    """Returns sample preprocessed flows covering all 15 genuine attack classes."""
    exemplar_path = os.path.join(settings.DATASET_DIR, "processed", "exemplar_samples_15_classes.json")
    if os.path.exists(exemplar_path):
        try:
            with open(exemplar_path, "r", encoding="utf-8") as f:
                exemplars = json.load(f)
            samples = []
            # Collect from all 15 classes evenly
            classes = list(exemplars.keys())
            for cls in classes:
                if exemplars[cls]:
                    s = random.choice(exemplars[cls])
                    samples.append({
                        "true_label": cls,
                        "features": s["features"]
                    })
            if len(samples) > count:
                samples = random.sample(samples, count)
            return {"samples": samples, "total_classes_represented": len(classes)}
        except Exception:
            pass

    sample_csv = os.path.join(settings.DATASET_DIR, "processed", "test_sample_1000.csv")
    if not os.path.exists(sample_csv):
        raise HTTPException(status_code=404, detail="Sample dataset not found.")

    df = pd.read_csv(sample_csv)
    samples = []
    sampled_rows = df.sample(n=min(count, len(df)), random_state=None)

    for _, row in sampled_rows.iterrows():
        row_dict = row.to_dict()
        true_label = row_dict.pop("Label")
        samples.append({
            "true_label": true_label,
            "features": row_dict
        })

    return {"samples": samples}

