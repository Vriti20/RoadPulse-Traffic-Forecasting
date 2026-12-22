# RoadPulse: Offline / Automated Training Pipeline
"""
Executes dataset generation and trains PyTorch Spatio-Temporal Net
and Gradient Boosting models on Amritsar traffic data.
"""

import os
import sys
from datetime import datetime

from data.traffic_generator import generate_traffic_dataset
from model.predictor import TrafficPredictor

def run_training_pipeline(days: int = 45, epochs: int = 30):
    print("==================================================")
    print("       ROADPULSE: AMRITSAR ML TRAINING PIPELINE   ")
    print("==================================================")
    
    data_dir = "data"
    os.makedirs(data_dir, exist_ok=True)
    csv_path = os.path.join(data_dir, "amritsar_traffic_history.csv")
    
    if not os.path.exists(csv_path):
        print(f"[*] Generating {days} days of realistic traffic observations for Amritsar...")
        df = generate_traffic_dataset(days=days, start_date="2026-08-01 00:00:00")
        df.to_csv(csv_path, index=False)
        print(f"[OK] Saved {len(df)} records to {csv_path}")
    else:
        print(f"[*] Loading existing dataset from {csv_path}...")
        import pandas as pd
        df = pd.read_csv(csv_path)
        print(f"[OK] Loaded {len(df)} records.")
        
    predictor = TrafficPredictor(model_dir="artifacts_model")
    metrics = predictor.train(df, epochs=epochs)
    
    print("\n[OK] Training pipeline successfully completed!")
    print(f"    Speed MAE: {metrics['speed_mae_kmh']} km/h")
    print(f"    Speed RMSE: {metrics['speed_rmse_kmh']} km/h")
    print(f"    Speed R2: {metrics['speed_r2']}")
    print(f"    Congestion Level Accuracy: {metrics['congestion_level_accuracy_pct']}%")
    print("==================================================")
    return metrics

if __name__ == "__main__":
    run_training_pipeline()
