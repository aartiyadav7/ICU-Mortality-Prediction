"""
Setup script for Streamlit Cloud deployment.
This script checks if model artifacts exist, and if not, trains the model.
"""
import os
import subprocess
import sys

def check_models_exist():
    """Check if required model files exist."""
    required_files = [
        'models/trained_models/lgb_24hour_model.pkl',
        'models/trained_models/scaler_24hour.pkl',
        'models/trained_models/imputer_medians.pkl'
    ]
    return all(os.path.exists(f) for f in required_files)

def train_models():
    """Train models if they don't exist."""
    print("Model artifacts not found. Training models...")
    result = subprocess.run(
        [sys.executable, 'src/training/train_models_fixed.py'],
        capture_output=True,
        text=True
    )
    if result.returncode == 0:
        print("✅ Models trained successfully!")
    else:
        print("❌ Model training failed:")
        print(result.stderr)
        sys.exit(1)

if __name__ == "__main__":
    if not check_models_exist():
        train_models()
    else:
        print("✅ Model artifacts found. Skipping training.")
