# RoadPulse: Machine Learning Predictor Module
"""
Feature engineering, deep learning (PyTorch Spatio-Temporal Network),
and gradient boosting models for predicting road congestion in Amritsar.
"""

import os
import joblib
import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import torch.optim as optim
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.preprocessing import StandardScaler

from data.amritsar_network import ROAD_SEGMENTS, JUNCTIONS

class RoadPulseSTNet(nn.Module):
    """
    PyTorch Spatio-Temporal Residual Neural Network for Traffic Prediction.
    Combines segment spatial embeddings with cyclic temporal features
    and residual dense layers to model non-linear traffic dynamics.
    """
    def __init__(self, num_segments: int, feature_dim: int, embedding_dim: int = 16, hidden_dim: int = 64):
        super(RoadPulseSTNet, self).__init__()
        self.segment_embed = nn.Embedding(num_segments, embedding_dim)
        
        # Combined input dimension
        in_dim = feature_dim + embedding_dim
        
        self.fc_in = nn.Sequential(
            nn.Linear(in_dim, hidden_dim),
            nn.LayerNorm(hidden_dim),
            nn.ReLU(),
            nn.Dropout(0.15)
        )
        
        # Residual Block 1
        self.res1 = nn.Sequential(
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, hidden_dim)
        )
        self.relu1 = nn.ReLU()
        self.norm1 = nn.LayerNorm(hidden_dim)
        
        # Residual Block 2
        self.res2 = nn.Sequential(
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, hidden_dim)
        )
        self.relu2 = nn.ReLU()
        self.norm2 = nn.LayerNorm(hidden_dim)
        
        # Dual prediction heads:
        # 1. Congestion Index (0.0 to 1.0 via Sigmoid)
        self.head_congestion = nn.Sequential(
            nn.Linear(hidden_dim, 32),
            nn.ReLU(),
            nn.Linear(32, 1),
            nn.Sigmoid()
        )
        
        # 2. Predicted Speed (km/h)
        self.head_speed = nn.Sequential(
            nn.Linear(hidden_dim, 32),
            nn.ReLU(),
            nn.Linear(32, 1)
        )

    def forward(self, x_features, segment_indices):
        seg_emb = self.segment_embed(segment_indices)
        x = torch.cat([x_features, seg_emb], dim=1)
        h = self.fc_in(x)
        
        # ResBlock 1 with skip connection
        res = self.res1(h)
        h = self.norm1(self.relu1(h + res))
        
        # ResBlock 2 with skip connection
        res = self.res2(h)
        h = self.norm2(self.relu2(h + res))
        
        cong_idx = self.head_congestion(h)
        speed = self.head_speed(h)
        return cong_idx, speed


class TrafficPredictor:
    """
    End-to-end Machine Learning pipeline for RoadPulse:
    - Preprocessing & spatio-temporal feature engineering
    - PyTorch Deep ST-Net training
    - High-performance Gradient Boosting ensemble
    - Multi-horizon inference (1h to 24h ahead)
    """
    def __init__(self, model_dir: str = "artifacts_model"):
        self.model_dir = model_dir
        os.makedirs(self.model_dir, exist_ok=True)
        
        self.segment_ids = [seg["id"] for seg in ROAD_SEGMENTS]
        self.seg_to_idx = {seg_id: i for i, seg_id in enumerate(self.segment_ids)}
        self.idx_to_seg = {i: seg_id for i, seg_id in enumerate(self.segment_ids)}
        self.seg_metadata = {seg["id"]: seg for seg in ROAD_SEGMENTS}
        
        self.scaler = StandardScaler()
        self.pytorch_model = None
        self.gbm_speed = None
        self.gbm_congestion = None
        self.metrics = {}

    def extract_features(self, df: pd.DataFrame, is_training: bool = False):
        """
        Engineers cyclic temporal, spatial, capacity, and environmental features.
        """
        hours = df["hour"].values
        dows = df["day_of_week"].values
        
        # Cyclic hour features
        sin_hour = np.sin(2 * np.pi * hours / 24.0)
        cos_hour = np.cos(2 * np.pi * hours / 24.0)
        
        # Cyclic day of week features
        sin_dow = np.sin(2 * np.pi * dows / 7.0)
        cos_dow = np.cos(2 * np.pi * dows / 7.0)
        
        is_weekend = df["is_weekend"].values.astype(float)
        is_festival = df["is_festival"].values.astype(float) if "is_festival" in df.columns else np.zeros(len(df))
        weather_penalty = df["weather_penalty"].values.astype(float) if "weather_penalty" in df.columns else np.zeros(len(df))
        
        # Domain-specific rush indicators
        pilgrim_peak = np.array([1.0 if (4 <= h <= 6 or 18 <= h <= 21) else 0.0 for h in hours])
        commute_peak = np.array([1.0 if (8 <= h <= 10 or 17 <= h <= 20) else 0.0 for h in hours])
        
        # Segment characteristics
        free_flow = np.array([self.seg_metadata[s]["free_flow_speed"] for s in df["segment_id"]])
        capacity = np.array([self.seg_metadata[s]["capacity_score"] for s in df["segment_id"]])
        dist_km = np.array([self.seg_metadata[s]["distance_km"] for s in df["segment_id"]])
        
        feature_matrix = np.column_stack([
            sin_hour, cos_hour,
            sin_dow, cos_dow,
            is_weekend, is_festival,
            pilgrim_peak, commute_peak,
            free_flow, capacity, dist_km,
            weather_penalty
        ])
        
        seg_indices = np.array([self.seg_to_idx[s] for s in df["segment_id"]])
        
        if is_training:
            features_scaled = self.scaler.fit_transform(feature_matrix)
        else:
            features_scaled = self.scaler.transform(feature_matrix)
            
        return features_scaled, seg_indices

    def train(self, df: pd.DataFrame, epochs: int = 35, lr: float = 0.003, batch_size: int = 256):
        """
        Trains both the PyTorch Spatio-Temporal Residual Network and
        Gradient Boosting models on historical traffic data.
        """
        print("Training RoadPulse Traffic Prediction Models...")
        
        # Temporal train/test split (80% train, 20% test chronologically)
        unique_steps = df["step"].max()
        split_step = int(unique_steps * 0.8)
        
        train_df = df[df["step"] <= split_step].copy()
        test_df = df[df["step"] > split_step].copy()
        
        X_train, seg_train = self.extract_features(train_df, is_training=True)
        X_test, seg_test = self.extract_features(test_df, is_training=False)
        
        y_speed_train = train_df["speed_kmh"].values
        y_speed_test = test_df["speed_kmh"].values
        
        y_cong_train = train_df["congestion_index"].values
        y_cong_test = test_df["congestion_index"].values
        
        # 1. Train Gradient Boosting Regressor (Speed and Congestion)
        print("-> Training Gradient Boosting Regressors...")
        # Include segment indices as feature for GBM
        X_gbm_train = np.column_stack([X_train, seg_train])
        X_gbm_test = np.column_stack([X_test, seg_test])
        
        self.gbm_speed = HistGradientBoostingRegressor(max_iter=120, random_state=42)
        self.gbm_speed.fit(X_gbm_train, y_speed_train)
        
        self.gbm_congestion = HistGradientBoostingRegressor(max_iter=120, random_state=42)
        self.gbm_congestion.fit(X_gbm_train, y_cong_train)
        
        gbm_pred_speed = self.gbm_speed.predict(X_gbm_test)
        gbm_pred_cong = np.clip(self.gbm_congestion.predict(X_gbm_test), 0.0, 1.0)
        
        # 2. Train PyTorch Deep ST-Net
        print("-> Training PyTorch Spatio-Temporal Deep Network...")
        num_segments = len(self.segment_ids)
        feature_dim = X_train.shape[1]
        
        self.pytorch_model = RoadPulseSTNet(num_segments=num_segments, feature_dim=feature_dim)
        criterion_cong = nn.MSELoss()
        criterion_speed = nn.L1Loss()
        optimizer = optim.AdamW(self.pytorch_model.parameters(), lr=lr, weight_decay=1e-4)
        
        # Convert to Tensors
        t_X_train = torch.tensor(X_train, dtype=torch.float32)
        t_seg_train = torch.tensor(seg_train, dtype=torch.long)
        t_cong_train = torch.tensor(y_cong_train, dtype=torch.float32).unsqueeze(1)
        t_speed_train = torch.tensor(y_speed_train, dtype=torch.float32).unsqueeze(1)
        
        dataset = torch.utils.data.TensorDataset(t_X_train, t_seg_train, t_cong_train, t_speed_train)
        loader = torch.utils.data.DataLoader(dataset, batch_size=batch_size, shuffle=True)
        
        self.pytorch_model.train()
        for epoch in range(epochs):
            total_loss = 0.0
            for bx, bseg, bcong, bspeed in loader:
                optimizer.zero_grad()
                pred_cong, pred_speed = self.pytorch_model(bx, bseg)
                loss_c = criterion_cong(pred_cong, bcong)
                loss_s = criterion_speed(pred_speed, bspeed)
                loss = loss_c * 10.0 + loss_s  # Weighted multi-task loss
                loss.backward()
                optimizer.step()
                total_loss += loss.item()
            
            if (epoch + 1) % 10 == 0 or epoch == epochs - 1:
                print(f"   Epoch [{epoch+1}/{epochs}] - Loss: {total_loss / len(loader):.4f}")
                
        # PyTorch Evaluation
        self.pytorch_model.eval()
        with torch.no_grad():
            t_X_test = torch.tensor(X_test, dtype=torch.float32)
            t_seg_test = torch.tensor(seg_test, dtype=torch.long)
            torch_pred_cong, torch_pred_speed = self.pytorch_model(t_X_test, t_seg_test)
            torch_pred_cong = torch_pred_cong.numpy().squeeze()
            torch_pred_speed = torch_pred_speed.numpy().squeeze()
            
        # Ensemble predictions for ultimate robustness & stability
        final_speed = 0.5 * gbm_pred_speed + 0.5 * torch_pred_speed
        final_cong = 0.5 * gbm_pred_cong + 0.5 * torch_pred_cong
        final_cong = np.clip(final_cong, 0.0, 1.0)
        
        # Calculate evaluation metrics
        mae_speed = mean_absolute_error(y_speed_test, final_speed)
        rmse_speed = np.sqrt(mean_squared_error(y_speed_test, final_speed))
        r2_speed = r2_score(y_speed_test, final_speed)
        
        mae_cong = mean_absolute_error(y_cong_test, final_cong)
        r2_cong = r2_score(y_cong_test, final_cong)
        
        # Classification accuracy into 4 levels
        def to_level(c):
            if c < 0.28: return "Normal"
            if c < 0.55: return "Moderate"
            if c < 0.78: return "Heavy"
            return "Severe"
            
        y_true_levels = [to_level(c) for c in y_cong_test]
        y_pred_levels = [to_level(c) for c in final_cong]
        acc_levels = np.mean(np.array(y_true_levels) == np.array(y_pred_levels)) * 100.0
        
        self.metrics = {
            "speed_mae_kmh": round(float(mae_speed), 2),
            "speed_rmse_kmh": round(float(rmse_speed), 2),
            "speed_r2": round(float(r2_speed), 3),
            "congestion_index_mae": round(float(mae_cong), 3),
            "congestion_index_r2": round(float(r2_cong), 3),
            "congestion_level_accuracy_pct": round(float(acc_levels), 2),
            "trained_samples": len(train_df),
            "tested_samples": len(test_df)
        }
        
        print("Training Complete! Performance Metrics:")
        print(f" - Speed MAE: {self.metrics['speed_mae_kmh']} km/h (RMSE: {self.metrics['speed_rmse_kmh']} km/h, R2: {self.metrics['speed_r2']})")
        print(f" - Congestion Level Accuracy: {self.metrics['congestion_level_accuracy_pct']}%")
        
        # Save models and preprocessors
        self.save()
        return self.metrics

    def save(self):
        """Saves models, scaler, and metadata to disk."""
        joblib.dump(self.scaler, os.path.join(self.model_dir, "scaler.joblib"))
        joblib.dump(self.gbm_speed, os.path.join(self.model_dir, "gbm_speed.joblib"))
        joblib.dump(self.gbm_congestion, os.path.join(self.model_dir, "gbm_congestion.joblib"))
        joblib.dump(self.metrics, os.path.join(self.model_dir, "metrics.joblib"))
        
        if self.pytorch_model is not None:
            torch.save(self.pytorch_model.state_dict(), os.path.join(self.model_dir, "pytorch_stnet.pt"))
        print(f"All model artifacts successfully saved to {self.model_dir}/")

    def load(self):
        """Loads trained models from disk."""
        scaler_path = os.path.join(self.model_dir, "scaler.joblib")
        gbm_s_path = os.path.join(self.model_dir, "gbm_speed.joblib")
        gbm_c_path = os.path.join(self.model_dir, "gbm_congestion.joblib")
        pt_path = os.path.join(self.model_dir, "pytorch_stnet.pt")
        metrics_path = os.path.join(self.model_dir, "metrics.joblib")
        
        if not (os.path.exists(scaler_path) and os.path.exists(gbm_s_path)):
            return False
            
        self.scaler = joblib.load(scaler_path)
        self.gbm_speed = joblib.load(gbm_s_path)
        self.gbm_congestion = joblib.load(gbm_c_path)
        
        if os.path.exists(metrics_path):
            self.metrics = joblib.load(metrics_path)
            
        if os.path.exists(pt_path):
            num_segments = len(self.segment_ids)
            feature_dim = 12  # feature matrix dimension
            self.pytorch_model = RoadPulseSTNet(num_segments=num_segments, feature_dim=feature_dim)
            self.pytorch_model.load_state_dict(torch.load(pt_path, weights_only=True))
            self.pytorch_model.eval()
            
        return True

    def predict_network(self, target_hour: int, target_dow: int, is_festival: bool = False, weather: str = "Clear"):
        """
        Predicts traffic conditions across all Amritsar road network segments
        for a given hour of day, day of week, weather condition, and festival rush.
        """
        is_weekend = int(target_dow in [5, 6])
        
        weather_penalty = 0.0
        if weather.lower() == "rain" or "monsoon" in weather.lower():
            weather_penalty = 0.25
        elif weather.lower() == "fog":
            weather_penalty = 0.15
            
        # Build inference rows for all segments
        rows = []
        for seg_id in self.segment_ids:
            rows.append({
                "segment_id": seg_id,
                "hour": target_hour,
                "day_of_week": target_dow,
                "is_weekend": is_weekend,
                "is_festival": int(is_festival),
                "weather_penalty": weather_penalty
            })
            
        df_inf = pd.DataFrame(rows)
        X_inf, seg_inf = self.extract_features(df_inf, is_training=False)
        
        # 1. GBM predictions
        X_gbm_inf = np.column_stack([X_inf, seg_inf])
        gbm_speed = self.gbm_speed.predict(X_gbm_inf)
        gbm_cong = np.clip(self.gbm_congestion.predict(X_gbm_inf), 0.0, 1.0)
        
        # 2. PyTorch ST-Net predictions
        if self.pytorch_model is not None:
            with torch.no_grad():
                t_X = torch.tensor(X_inf, dtype=torch.float32)
                t_seg = torch.tensor(seg_inf, dtype=torch.long)
                pt_cong, pt_speed = self.pytorch_model(t_X, t_seg)
                pt_cong = pt_cong.numpy().squeeze()
                pt_speed = pt_speed.numpy().squeeze()
            speed_preds = 0.5 * gbm_speed + 0.5 * pt_speed
            cong_preds = 0.5 * gbm_cong + 0.5 * pt_cong
        else:
            speed_preds = gbm_speed
            cong_preds = gbm_cong
            
        # Format results per segment
        results = {}
        for i, seg_id in enumerate(self.segment_ids):
            seg_info = self.seg_metadata[seg_id]
            free_flow = seg_info["free_flow_speed"]
            dist_km = seg_info["distance_km"]
            
            raw_speed = float(speed_preds[i])
            # Bound speed
            speed = max(4.0, min(free_flow, raw_speed))
            
            # Recalibrate congestion index smoothly
            cong_idx = round(float(np.clip(1.0 - (speed / free_flow), 0.0, 1.0)), 3)
            
            if cong_idx < 0.28:
                cong_level = "Normal"
                color = "#10b981"  # Emerald Green
            elif cong_idx < 0.55:
                cong_level = "Moderate"
                color = "#f59e0b"  # Amber
            elif cong_idx < 0.78:
                cong_level = "Heavy"
                color = "#f97316"  # Orange
            else:
                cong_level = "Severe"
                color = "#ef4444"  # Red
                
            free_time_m = (dist_km / free_flow) * 60.0
            actual_time_m = (dist_km / speed) * 60.0
            delay_m = round(max(0.0, actual_time_m - free_time_m), 1)
            
            results[seg_id] = {
                "id": seg_id,
                "name": seg_info["name"],
                "from_junction": seg_info["from"],
                "to_junction": seg_info["to"],
                "distance_km": dist_km,
                "free_flow_speed": free_flow,
                "predicted_speed_kmh": round(speed, 1),
                "congestion_index": cong_idx,
                "congestion_level": cong_level,
                "color": color,
                "travel_time_minutes": round(actual_time_m, 1),
                "delay_minutes": delay_m,
                "coordinates": seg_info["coordinates"]
            }
            
        return results
