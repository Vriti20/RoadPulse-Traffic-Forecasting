# RoadPulse: Comprehensive Automated Test Suite
"""
Verifies network geometry, ML model inference, dynamic routing,
and all Flask REST endpoints.
"""

import sys
import json
from data.amritsar_network import JUNCTIONS, ROAD_SEGMENTS, get_network_geojson
from model.predictor import TrafficPredictor
from model.router import AmritsarTrafficRouter
from server.app import app

def run_tests():
    print("==================================================")
    print("           RUNNING ROADPULSE TEST SUITE           ")
    print("==================================================")

    # 1. Network Test
    print("[1/4] Testing Amritsar Network Definition...")
    assert len(JUNCTIONS) >= 15, f"Expected at least 15 junctions, found {len(JUNCTIONS)}"
    assert len(ROAD_SEGMENTS) >= 20, f"Expected at least 20 segments, found {len(ROAD_SEGMENTS)}"
    geojson = get_network_geojson()
    assert geojson["type"] == "FeatureCollection"
    print(f"      [OK] Verified {len(JUNCTIONS)} junctions and {len(ROAD_SEGMENTS)} road segments.")

    # 2. ML Predictor Test
    print("[2/4] Testing ML Predictor (PyTorch ST-Net + GBM)...")
    predictor = TrafficPredictor(model_dir="artifacts_model")
    loaded = predictor.load()
    assert loaded, "Failed to load model weights from artifacts_model"
    
    # Predict for +3 hours
    preds = predictor.predict_network(target_hour=18, target_dow=2, is_festival=False, weather="Clear")
    assert len(preds) == len(ROAD_SEGMENTS)
    for seg_id, p in preds.items():
        assert 0.0 <= p["congestion_index"] <= 1.0
        assert p["predicted_speed_kmh"] > 0
        assert p["congestion_level"] in ["Normal", "Moderate", "Heavy", "Severe"]
    print(f"      [OK] Successfully predicted traffic across all {len(preds)} segments.")

    # 3. Dynamic Router Test
    print("[3/4] Testing Dynamic Traffic Router...")
    router = AmritsarTrafficRouter()
    route = router.find_route("railway_station", "golden_temple", preds)
    assert route is not None
    rec = route["recommended_route"]
    assert rec["distance_km"] > 0
    assert rec["predicted_time_mins"] > 0
    print(f"      [OK] Route Station -> Golden Temple: {rec['distance_km']} km, {rec['predicted_time_mins']} mins (Delay: +{rec['delay_mins']} mins).")

    # 4. Flask REST API Test
    print("[4/4] Testing Flask Endpoints...")
    client = app.test_client()

    # Index page
    res_index = client.get("/")
    assert res_index.status_code == 200, f"Expected 200, got {res_index.status_code}"

    # Network endpoint
    res_net = client.get("/api/network")
    assert res_net.status_code == 200
    assert res_net.json["status"] == "success"

    # Prediction endpoint
    res_pred = client.get("/api/predict?horizon=4&weather=Rain&festival=true")
    assert res_pred.status_code == 200
    data_pred = res_pred.json
    assert data_pred["status"] == "success"
    assert "network_kpi" in data_pred
    assert "hotspots" in data_pred
    assert len(data_pred["hotspots"]) > 0

    # Route endpoint
    res_route = client.post("/api/route", json={
        "origin": "airport_road_chowk",
        "destination": "golden_temple",
        "horizon": 2,
        "weather": "Clear"
    })
    assert res_route.status_code == 200
    assert res_route.json["status"] == "success"

    # Analytics 24h endpoint
    res_analytics = client.get("/api/analytics/24h")
    assert res_analytics.status_code == 200
    assert len(res_analytics.json["timeline"]) == 24

    print("      [OK] All 5 API endpoints passed with status code 200.")
    print("==================================================")
    print("     ALL ROADPULSE TESTS PASSED SUCCESSFULLY!    ")
    print("==================================================")

if __name__ == "__main__":
    run_tests()
