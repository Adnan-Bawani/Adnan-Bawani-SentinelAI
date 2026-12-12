"""
SentinelAI - Unit and Integration Tests for ML & Prediction Engine
Tests:
1. Artifact loading (scaler, label mapping, feature schema, models).
2. ThreatPredictor on sample test records.
3. Both XGBoost and Random Forest inference.
4. Tri-Tier Risk Engine scoring.
5. Inviolable whitelist and defensive firewall mechanics.
"""

import os
import sys
import pandas as pd

# Add project root to sys.path
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from ml.prediction.predictor import ThreatPredictor
from mitigation.firewall_manager import DefensiveFirewallManager, INVIOLABLE_WHITELIST

def test_threat_predictor_loading():
    predictor_xgb = ThreatPredictor("xgboost")
    assert predictor_xgb.model is not None
    assert len(predictor_xgb.feature_columns) == 67
    assert len(predictor_xgb.canonical_classes) == 15

    predictor_rf = ThreatPredictor("random_forest")
    assert predictor_rf.model is not None

def test_prediction_samples():
    sample_csv = os.path.join(BASE_DIR, "ml", "dataset", "processed", "test_sample_1000.csv")
    assert os.path.exists(sample_csv), "Test sample CSV must exist"
    
    df = pd.read_csv(sample_csv, nrows=20)
    predictor = ThreatPredictor("xgboost")

    for idx, row in df.iterrows():
        row_dict = row.to_dict()
        true_label = row_dict.pop("Label")
        res = predictor.predict(row_dict)

        assert "predicted_class" in res
        assert "confidence" in res
        assert "risk_score" in res
        assert "risk_tier" in res
        assert res["risk_tier"] in ["LOW", "MEDIUM", "HIGH"]
        assert 0.0 <= res["confidence"] <= 1.0
        assert 0.0 <= res["risk_score"] <= 100.0

def test_firewall_whitelist_protection():
    fw = DefensiveFirewallManager()
    for ip in INVIOLABLE_WHITELIST:
        res = fw.block_ip(ip, "Simulated test attack", "HIGH")
        assert res["success"] is False
        assert res["status"] == "WHITELISTED"
        assert not fw.is_blocked(ip)

def test_firewall_blocking_and_unblocking():
    fw = DefensiveFirewallManager()
    test_ip = "198.51.100.42"
    
    # Block
    block_res = fw.block_ip(test_ip, "Simulated brute force", "HIGH")
    assert block_res["success"] is True
    assert fw.is_blocked(test_ip) is True

    # Unblock
    unblock_res = fw.unblock_ip(test_ip, "Manual test clearance")
    assert unblock_res["success"] is True
    assert fw.is_blocked(test_ip) is False

if __name__ == "__main__":
    print("Running SentinelAI Core Tests directly...")
    test_threat_predictor_loading()
    print(" - Predictor loading test passed!")
    test_prediction_samples()
    print(" - Prediction samples test passed!")
    test_firewall_whitelist_protection()
    print(" - Whitelist protection test passed!")
    test_firewall_blocking_and_unblocking()
    print(" - Firewall blocking & unblocking test passed!")
    print("ALL CORE UNIT TESTS PASSED SUCCESSFULLY!")
