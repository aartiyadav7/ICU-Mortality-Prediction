import pandas as pd
import numpy as np
import pickle
import matplotlib.pyplot as plt
from sklearn.calibration import calibration_curve
from sklearn.metrics import brier_score_loss
import warnings

warnings.filterwarnings('ignore')
plt.style.use('seaborn-v0_8-whitegrid')

print("Starting Calibration Analysis...")

# 1. Load Data
try:
    data = pd.read_csv('cleaned_data_24hour_mortality.csv')
    print(f"Dataset loaded: {data.shape}")
except FileNotFoundError:
    print("Error: cleaned_data_24hour_mortality.csv not found.")
    exit(1)

# 2. Load Fixed Model
model_path = 'models/trained_models/lgb_24hour_model.pkl'
try:
    with open(model_path, 'rb') as f:
        model = pickle.load(f)
    print(f"Model loaded: {type(model)}")
except FileNotFoundError:
    print(f"Error: Model not found at {model_path}")
    exit(1)

# 3. Prepare Features exactly as training
X_model = data.drop(columns=['mortality_24hour', 'patientunitstayid', 'hospitaldischargestatus'], errors='ignore')
X_model = X_model.select_dtypes(include=[np.number])
X_model = X_model.fillna(X_model.median())

y_true = data['mortality_24hour']

# 4. Generate Predictions
print("Generating predictions...")
y_prob = model.predict_proba(X_model)[:, 1]

# 5. Calculate Brier Score
brier = brier_score_loss(y_true, y_prob)
print(f"\nBrier Score: {brier:.4f}")
if brier < 0.08:
    print("Calibration Status: GOOD (< 0.08)")
else:
    print("Calibration Status: NEEDS IMPROVEMENT (> 0.08)")

# 6. Plot Calibration Curve
print("\nGenerating Calibration Curve...")
prob_true, prob_pred = calibration_curve(y_true, y_prob, n_bins=10)

plt.figure(figsize=(10, 8))
plt.plot(prob_pred, prob_true, marker='o', linewidth=2, label='LightGBM')
plt.plot([0, 1], [0, 1], linestyle='--', color='gray', label='Perfectly Calibrated')
plt.xlabel('Mean Predicted Probability')
plt.ylabel('Fraction of Positives')
plt.title(f'Calibration Curve (Reliability Diagram)\nBrier Score: {brier:.4f}')
plt.legend()
plt.tight_layout()
plt.savefig('calibration_curve.png')
print("Saved calibration_curve.png")

print("\nAnalysis Complete!")
