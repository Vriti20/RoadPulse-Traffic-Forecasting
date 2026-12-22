# RoadPulse: Server Runner Script
"""
Startup script for the RoadPulse Amritsar traffic forecasting application.
Ensures environment and models are verified, then launches the Flask web server.
"""

import os
import sys

def main():
    print("=" * 60)
    print("      ROADPULSE: AMRITSAR TRAFFIC CONGESTION AI SYSTEM       ")
    print("=" * 60)
    
    # Check model artifacts
    artifacts_dir = "artifacts_model"
    model_file = os.path.join(artifacts_dir, "gbm_speed.joblib")
    
    if not os.path.exists(model_file):
        print("[*] Pretrained model artifacts not found. Starting initial training...")
        from train import run_training_pipeline
        run_training_pipeline(days=40, epochs=25)
    else:
        print("[OK] Verified ML model weights in artifacts_model/")

    from server.app import app
    port = int(os.environ.get("PORT", 5000))
    print(f"\n[+] RoadPulse Web Server launching at: http://127.0.0.1:{port}")
    print("[+] Press Ctrl+C to terminate.")
    print("=" * 60)
    app.run(host="127.0.0.1", port=port, debug=False)

if __name__ == "__main__":
    main()
