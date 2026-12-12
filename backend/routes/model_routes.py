"""
SentinelAI - Model Metadata & Benchmark Routes
Exposes verified evaluation metrics, class catalogs, and model switching.
"""

import os
import json
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from backend.app.config import settings
from backend.routes.prediction_routes import active_predictor

router = APIRouter(prefix="/models", tags=["Model Management"])

class SwitchModelRequest(BaseModel):
    model_name: str # 'xgboost' or 'random_forest'

@router.get("/evaluation")
def get_model_evaluation():
    """Returns the verified empirical evaluation results comparing Random Forest and XGBoost."""
    eval_file = os.path.join(settings.BASE_DIR, "ml", "evaluation", "evaluation_results.json")
    if not os.path.exists(eval_file):
        raise HTTPException(status_code=404, detail="Evaluation results not found.")
    with open(eval_file, "r", encoding="utf-8") as f:
        return json.load(f)

@router.get("/classes")
def get_supported_classes():
    """Returns the 15 ground-truth attack classes supported by SentinelAI."""
    map_file = os.path.join(settings.SAVED_MODELS_DIR, "label_mapping.json")
    if not os.path.exists(map_file):
        raise HTTPException(status_code=404, detail="Label mapping not found.")
    with open(map_file, "r", encoding="utf-8") as f:
        return json.load(f)

@router.get("/features")
def get_feature_schema():
    """Returns the 67 input features utilized by the model pipeline."""
    feat_file = os.path.join(settings.SAVED_MODELS_DIR, "feature_columns.json")
    if not os.path.exists(feat_file):
        raise HTTPException(status_code=404, detail="Feature schema not found.")
    with open(feat_file, "r", encoding="utf-8") as f:
        return json.load(f)

@router.post("/switch")
def switch_active_model(req: SwitchModelRequest):
    """Allows dynamic switching between Random Forest and XGBoost classifiers."""
    model_key = req.model_name.lower().strip()
    if model_key not in ["xgboost", "random_forest"]:
        raise HTTPException(status_code=400, detail="Invalid model. Choose 'xgboost' or 'random_forest'.")

    try:
        active_predictor.model_name = model_key
        active_predictor.load_artifacts()
        return {
            "success": True,
            "active_model": active_predictor.model_name,
            "message": f"Successfully switched active classifier to '{model_key}'."
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to switch model: {str(e)}")
