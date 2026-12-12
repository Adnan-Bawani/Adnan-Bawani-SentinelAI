"""
SentinelAI - Multi-Vector Traffic Generator Tests
Validates all 15 attack classes, presets, synthetic generation, and dataset exemplar replay.
"""

from engine.traffic_generator import traffic_generator, CANONICAL_CLASSES

def test_canonical_classes_count():
    classes = traffic_generator.get_supported_classes()
    assert len(classes) == 15
    assert set(classes) == set(CANONICAL_CLASSES)

def test_all_15_presets():
    presets = traffic_generator.get_all_presets()
    assert len(presets) == 15
    class_names = [p["class_name"] for p in presets]
    for c in CANONICAL_CLASSES:
        assert c in class_names

def test_generate_flow_all_classes():
    for c in CANONICAL_CLASSES:
        flow = traffic_generator.generate_flow(c, mode="auto")
        assert flow["class_name"] == c
        assert "features" in flow
        assert len(flow["features"]) == 67
        assert "Destination Port" in flow["features"]
        assert flow["generation_mode"] in ("DATASET_REPLAY", "SYNTHETIC_SIGNATURE")

def test_synthetic_signature_generation():
    for c in CANONICAL_CLASSES:
        flow = traffic_generator.generate_flow(c, mode="synthetic")
        assert flow["generation_mode"] == "SYNTHETIC_SIGNATURE"
        assert len(flow["features"]) == 67
