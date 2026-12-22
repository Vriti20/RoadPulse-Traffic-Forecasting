# RoadPulse: Flask Web Application & REST API
"""
Web server providing interactive Leaflet map interface, ML congestion predictions,
dynamic route planning, junction bottleneck alerts, and 24-hour horizon simulations.
"""

import os
from datetime import datetime, timedelta
from flask import Flask, jsonify, render_template, request

from data.amritsar_network import JUNCTIONS, ROAD_SEGMENTS, get_network_geojson
from model.predictor import TrafficPredictor
from model.router import AmritsarTrafficRouter

app = Flask(__name__, template_folder="../templates", static_folder="../static")

# Initialize models and router
predictor = TrafficPredictor(model_dir="artifacts_model")
router = AmritsarTrafficRouter()

# Auto-train or load on startup
if not predictor.load():
    print("[*] Model weights not found. Running initial training pipeline...")
    from train import run_training_pipeline
    run_training_pipeline(days=40, epochs=25)
    predictor.load()

@app.route("/")
def index():
    """Main interactive map and traffic control center."""
    return render_template(
        "index.html",
        junctions=JUNCTIONS,
        segments=ROAD_SEGMENTS,
        metrics=predictor.metrics
    )

@app.route("/api/network", methods=["GET"])
def get_network():
    """Returns Amritsar road network and landmarks as GeoJSON."""
    return jsonify({
        "status": "success",
        "data": get_network_geojson(),
        "junctions": JUNCTIONS,
        "segments": ROAD_SEGMENTS
    })

@app.route("/api/predict", methods=["GET", "POST"])
def predict_traffic():
    """
    Predicts traffic conditions across Amritsar for upcoming hours.
    Query parameters:
      horizon: int (1 to 24 hours into the future, default: 1)
      weather: str ('Clear', 'Rain', 'Fog', default: 'Clear')
      festival: bool (simulate pilgrim/festival rush)
      base_time: optional ISO string for custom reference time
    """
    if request.method == "POST":
        payload = request.get_json(silent=True) or {}
        horizon = int(payload.get("horizon", 1))
        weather = payload.get("weather", "Clear")
        festival = bool(payload.get("festival", False))
        base_time_str = payload.get("base_time")
    else:
        horizon = int(request.args.get("horizon", 1))
        weather = request.args.get("weather", "Clear")
        festival = request.args.get("festival", "false").lower() in ["true", "1", "yes"]
        base_time_str = request.args.get("base_time")

    if base_time_str:
        try:
            current_dt = datetime.fromisoformat(base_time_str)
        except Exception:
            current_dt = datetime.now()
    else:
        current_dt = datetime.now()

    target_dt = current_dt + timedelta(hours=horizon)
    target_hour = target_dt.hour
    target_dow = target_dt.weekday()

    # Run ML prediction
    predictions = predictor.predict_network(
        target_hour=target_hour,
        target_dow=target_dow,
        is_festival=festival,
        weather=weather
    )

    # Compute network-wide KPIs
    speeds = [p["predicted_speed_kmh"] for p in predictions.values()]
    congestion_indices = [p["congestion_index"] for p in predictions.values()]
    delays = [p["delay_minutes"] for p in predictions.values()]

    avg_speed = round(sum(speeds) / len(speeds), 1) if speeds else 0.0
    avg_congestion = round(sum(congestion_indices) / len(congestion_indices), 3) if congestion_indices else 0.0
    total_delay = round(sum(delays), 1) if delays else 0.0

    # Count congestion levels
    level_counts = {"Normal": 0, "Moderate": 0, "Heavy": 0, "Severe": 0}
    for p in predictions.values():
        level_counts[p["congestion_level"]] = level_counts.get(p["congestion_level"], 0) + 1

    # Identify top bottleneck hotspots
    hotspots = router.analyze_junction_hotspots(predictions)

    return jsonify({
        "status": "success",
        "query": {
            "reference_time": current_dt.strftime("%Y-%m-%d %H:%M"),
            "target_time": target_dt.strftime("%Y-%m-%d %H:%M"),
            "horizon_hours": horizon,
            "target_hour": target_hour,
            "day_name": target_dt.strftime("%A"),
            "weather": weather,
            "festival_rush": festival
        },
        "network_kpi": {
            "avg_speed_kmh": avg_speed,
            "avg_congestion_index": avg_congestion,
            "total_delay_minutes": total_delay,
            "level_counts": level_counts,
            "bottlenecks_count": level_counts["Severe"] + level_counts["Heavy"]
        },
        "predictions": predictions,
        "hotspots": hotspots[:6]  # Top 6 critical junctions
    })

@app.route("/api/route", methods=["POST"])
def calculate_route():
    """
    Computes optimal congestion-aware route between any two Amritsar landmarks.
    Payload:
      origin: junction ID
      destination: junction ID
      horizon: forecast hour (default 1)
      weather: weather scenario
      festival: festival rush flag
    """
    data = request.get_json(force=True)
    origin = data.get("origin", "railway_station")
    destination = data.get("destination", "golden_temple")
    horizon = int(data.get("horizon", 1))
    weather = data.get("weather", "Clear")
    festival = bool(data.get("festival", False))

    target_dt = datetime.now() + timedelta(hours=horizon)
    target_hour = target_dt.hour
    target_dow = target_dt.weekday()

    # Predict segment conditions
    predictions = predictor.predict_network(
        target_hour=target_hour,
        target_dow=target_dow,
        is_festival=festival,
        weather=weather
    )

    route_result = router.find_route(origin, destination, predictions)
    if not route_result:
        return jsonify({"status": "error", "message": "No valid route found between chosen points"}), 404

    return jsonify({
        "status": "success",
        "route": route_result,
        "horizon_hours": horizon,
        "target_time": target_dt.strftime("%H:%M, %A")
    })

@app.route("/api/analytics/24h", methods=["GET"])
def get_24h_analytics():
    """
    Generates a full 24-hour predictive congestion timeline for Amritsar.
    """
    weather = request.args.get("weather", "Clear")
    festival = request.args.get("festival", "false").lower() in ["true", "1", "yes"]
    now = datetime.now()

    timeline = []
    for h_offset in range(1, 25):
        target_dt = now + timedelta(hours=h_offset)
        preds = predictor.predict_network(
            target_hour=target_dt.hour,
            target_dow=target_dt.weekday(),
            is_festival=festival,
            weather=weather
        )
        speeds = [p["predicted_speed_kmh"] for p in preds.values()]
        congs = [p["congestion_index"] for p in preds.values()]
        
        timeline.append({
            "horizon_hours": h_offset,
            "time_label": target_dt.strftime("%I %p"),
            "full_time": target_dt.strftime("%Y-%m-%d %H:00"),
            "hour": target_dt.hour,
            "avg_speed": round(sum(speeds) / len(speeds), 1),
            "avg_congestion": round(sum(congs) / len(congs), 3),
            "severe_segments": sum(1 for p in preds.values() if p["congestion_level"] == "Severe")
        })

    return jsonify({
        "status": "success",
        "timeline": timeline,
        "model_metrics": predictor.metrics
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
