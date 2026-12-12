"""
SentinelAI - API Integration Tests
Tests all endpoints using FastAPI TestClient:
- Health & Meta
- Auth & Login
- Model Evaluation & Feature Schemas
- Threat Prediction with ML Engine
- Defensive Mitigation Operations
- Telemetry & KPI Stats
"""

import os
import sys
from fastapi.testclient import TestClient

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from backend.main import app
from backend.app.database import SessionLocal, init_db
from backend.services.auth_service import seed_default_admin

init_db()
db = SessionLocal()
seed_default_admin(db)
db.close()

client = TestClient(app)

def test_api_health():
    res = client.get("/")
    assert res.status_code == 200
    assert "SentinelAI" in res.text or "html" in res.text

    health = client.get("/api/health")
    assert health.status_code == 200
    assert health.json()["status"] == "HEALTHY"

def test_model_routes():
    # 1. Classes
    classes_res = client.get("/api/models/classes")
    assert classes_res.status_code == 200
    data = classes_res.json()
    assert len(data["canonical_classes"]) == 15

    # 2. Features
    feats_res = client.get("/api/models/features")
    assert feats_res.status_code == 200
    assert feats_res.json()["count"] == 67

    # 3. Evaluation
    eval_res = client.get("/api/models/evaluation")
    assert eval_res.status_code == 200
    eval_data = eval_res.json()
    assert "models" in eval_data
    assert "xgboost" in eval_data["models"]
    assert eval_data["models"]["xgboost"]["accuracy"] > 0.99

def test_auth_flow():
    # Login with default seeded admin
    login_res = client.post("/api/auth/login", json={
        "username_or_email": "admin",
        "password": "Admin@1234"
    })
    assert login_res.status_code == 200
    token_data = login_res.json()
    assert "access_token" in token_data

    # Profile
    token = token_data["access_token"]
    me_res = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me_res.status_code == 200
    assert me_res.json()["username"] == "admin"

def test_prediction_flow():
    # Get a real sample
    sample_res = client.get("/api/predict/samples?count=1")
    assert sample_res.status_code == 200
    sample = sample_res.json()["samples"][0]

    # Predict
    pred_res = client.post("/api/predict", json={
        "features": sample["features"],
        "source_ip": "192.168.1.188",
        "auto_mitigate": False
    })
    assert pred_res.status_code == 200
    data = pred_res.json()
    assert "predicted_class" in data
    assert "risk_score" in data
    assert "risk_tier" in data
    assert data["risk_tier"] in ["LOW", "MEDIUM", "HIGH"]
    assert "class_probabilities" in data
    assert len(data["class_probabilities"]) == 15
    assert "all_probabilities" in data
    assert len(data["all_probabilities"]) == 15

def test_presets_and_simulation():
    presets_res = client.get("/api/predict/presets")
    assert presets_res.status_code == 200
    presets_data = presets_res.json()
    assert presets_data["count"] == 15
    assert len(presets_data["presets"]) == 15

    # Test simulating an attack
    sim_res = client.post("/api/predict/simulate", json={
        "class_name": "DDoS",
        "mode": "auto",
        "auto_mitigate": False
    })
    assert sim_res.status_code == 200
    sim_data = sim_res.json()
    assert "predicted_class" in sim_data
    assert len(sim_data["class_probabilities"]) == 15

def test_mitigation_flow():
    # Whitelist test
    wl_res = client.post("/api/mitigation/whitelist", json={
        "ip": "10.0.0.1",
        "reason": "Test Gateway Whitelist"
    })
    assert wl_res.status_code == 200

    # Block attempt on whitelisted IP must fail safely
    block_fail = client.post("/api/mitigation/block", json={
        "ip": "10.0.0.1",
        "reason": "Invalid block"
    })
    assert block_fail.status_code == 400

    # Block normal IP
    block_ok = client.post("/api/mitigation/block", json={
        "ip": "203.0.113.15",
        "reason": "Suspicious PortScan activity",
        "risk_tier": "HIGH"
    })
    assert block_ok.status_code == 200

    # Unblock
    unblock = client.post("/api/mitigation/unblock", json={
        "ip": "203.0.113.15",
        "reason": "Operator cleared"
    })
    assert unblock.status_code == 200

def test_telemetry_stats():
    res = client.get("/api/telemetry/stats")
    assert res.status_code == 200
    stats = res.json()
    assert "kpi" in stats
    assert "risk_tiers" in stats
    assert "attack_distribution" in stats

if __name__ == "__main__":
    print("Running SentinelAI API End-to-End Tests...")
    test_api_health()
    print(" - Health check passed!")
    test_model_routes()
    print(" - Model metadata and evaluation routes passed!")
    test_auth_flow()
    print(" - Authentication and login routes passed!")
    test_prediction_flow()
    print(" - Real-time ML Prediction flow passed!")
    test_presets_and_simulation()
    print(" - 15-Class Presets and Simulation flow passed!")
    test_mitigation_flow()
    print(" - Defensive mitigation routes passed!")
    test_telemetry_stats()
    print(" - Telemetry & SOC stats routes passed!")
    print("ALL API ENDPOINTS TESTED AND VERIFIED SUCCESSFULLY!")
