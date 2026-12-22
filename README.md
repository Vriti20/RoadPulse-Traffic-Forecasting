# RoadPulse — Amritsar Traffic AI Forecasting & Dynamic Map

RoadPulse is a machine-learning-based spatio-temporal traffic prediction and visualization platform tailored to the road network and bottleneck corridors of **Amritsar, Punjab, India**.

It forecasts upcoming hourly traffic congestion (from +1 to +24 hours into the future), visualizes road conditions on an interactive dark-mode map, ranks critical junction bottlenecks, and provides congestion-aware detour routing.

---

## 🌟 Key Features

1. **Amritsar Road Network & Key Landmarks**:
   - Covers critical corridors: Golden Temple (Heritage Street), Hall Gate, Bhandari Bridge overbridge, Crystal Chowk, Lawrence Road (Novelty Chowk), Mall Road (Kachehri Chowk), GT Road (ISBT Bus Stand), Railway Station, Ranjit Avenue, and Raja Sansi Airport Road.
2. **Deep Learning & Gradient Boosting ML Model**:
   - **PyTorch Spatio-Temporal Residual Network (`RoadPulseSTNet`)**: Learns spatial corridor cross-attention and cyclic temporal dynamics (hour, day of week, pilgrim surges, commute rush).
   - **Histogram Gradient Boosting Regressors**: Predicts road segment speeds and bounded congestion indices.
   - Dual ensemble ensures high accuracy: **$R^2 = 0.964$**, Speed **$\text{MAE} = 1.67\text{ km/h}$**, and **$83.9\%$** congestion level classification accuracy.
3. **Interactive Leaflet Map & 24h Timeline**:
   - Color-coded road conditions:
     - 🟢 **Normal / Free Flow** ($<28\%$ congestion)
     - 🟡 **Moderate Flow** ($28-55\%$)
     - 🟠 **Heavy Congestion** ($55-78\%$)
     - 🔴 **Severe Bottleneck / Gridlock** ($>78\%$)
   - Interactive timeline slider (+1h to +24h) with automated play/pause animation loop.
   - Scenario toggles for **Monsoon Rain**, **Winter Fog**, and **Golden Temple Pilgrim Rush** (e.g. Gurpurab / Amrit Vela / Weekend rush).
4. **Dynamic Congestion-Aware Routing Engine**:
   - Graph routing via NetworkX using ML-predicted travel times.
   - Automatically detects severe bottlenecks (e.g. Bhandari Bridge) and offers intelligent detours.
5. **Junction Hotspot Analyzer & 24h Analytics**:
   - Real-time ranking of junction stress scores.
   - Interactive Chart.js timeline modal displaying network speed and congestion curves.

---

## 🚀 Quickstart

### 1. Requirements
Ensure Python 3.10+ is installed with the following packages:
```bash
pip install flask torch torchvision scikit-learn pandas numpy networkx
```

### 2. Train Models (Optional - auto-trains on first launch)
```bash
python train.py
```

### 3. Launch the Application
```bash
python run.py
```
Open your browser at **[http://127.0.0.1:5000](http://127.0.0.1:5000)**.

---

## 📁 Project Structure

```
roadpulse/
├── data/
│   ├── amritsar_network.py        # Real-world Amritsar junctions, corridors & GeoJSON exporter
│   ├── traffic_generator.py       # Spatio-temporal traffic observation simulator
│   └── amritsar_traffic_history.csv # 45-day realistic traffic dataset (21,600 samples)
├── model/
│   ├── predictor.py               # PyTorch ST-Net + Gradient Boosting ML pipeline
│   └── router.py                  # Congestion-aware Dijkstra router & hotspot analyzer
├── server/
│   └── app.py                     # Flask REST API and web application
├── static/
│   ├── css/
│   │   └── style.css              # Dark theme styling, glassmorphism, responsive layout
│   └── js/
│       └── app.js                 # Leaflet map rendering, timeline slider, route planner
├── templates/
│   └── index.html                 # Main interactive web dashboard
├── artifacts_model/               # Saved PyTorch weights and joblib scalers/models
├── train.py                       # Model training and evaluation script
├── run.py                         # Application launcher
└── README.md
```
