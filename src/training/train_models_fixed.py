import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split, cross_val_score, StratifiedKFold
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from lightgbm import LGBMClassifier
from sklearn.metrics import (
    classification_report, confusion_matrix, roc_auc_score, roc_curve,
    f1_score, precision_score, recall_score, accuracy_score
)
import pickle
import warnings
import os

warnings.filterwarnings('ignore')

print("24-Hour ICU Mortality Model Retraining (Fixed Leakage)")
print("="*50)

# 1. Load Data
print("Loading data...")
try:
    data = pd.read_csv('cleaned_data_24hour_mortality.csv')
    print(f"Dataset loaded: {data.shape}")
except FileNotFoundError:
    print("Error: cleaned_data_24hour_mortality.csv not found.")
    exit(1)

# 2. Prepare Features
print("Preparing features...")
# FIX: Explicitly drop 'hospitaldischargestatus' to prevent leakage
X = data.drop(columns=['mortality_24hour', 'patientunitstayid', 'hospitaldischargestatus'], errors='ignore')
X = X.select_dtypes(include=[np.number])

y = data['mortality_24hour']

print(f"Features: {X.shape[1]}")
print(f"Target: {y.shape[0]} samples")

# Handle missing values (Calculate medians on training data later to avoid leakage)
# X = X.fillna(X.median()) # <-- MOVED TO AFTER SPLIT

# 3. Train-Test Split
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

print(f"Training set: {X_train.shape[0]}")
print(f"Test set: {X_test.shape[0]}")

# 4. Handle Missing Values (Imputation)
# Calculate medians on TRAIN set only
imputer_medians = X_train.median()
X_train = X_train.fillna(imputer_medians)
X_test = X_test.fillna(imputer_medians)

# 5. Scaler
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# 4. Train Models

# Logistic Regression
print("\nTraining Logistic Regression...")
lr_model = LogisticRegression(max_iter=1000, random_state=42, class_weight='balanced')
lr_model.fit(X_train_scaled, y_train)

# Random Forest
print("Training Random Forest...")
rf_model = RandomForestClassifier(n_estimators=100, max_depth=15, random_state=42, class_weight='balanced', n_jobs=-1)
rf_model.fit(X_train, y_train)

# LightGBM
print("Training LightGBM...")
lgb_model = LGBMClassifier(n_estimators=100, max_depth=8, learning_rate=0.1, random_state=42, is_unbalance=True, verbose=-1)
lgb_model.fit(X_train, y_train)

# 5. Evaluate LightGBM (Focus)
y_pred_lgb = lgb_model.predict(X_test)
y_pred_proba_lgb = lgb_model.predict_proba(X_test)[:, 1]

acc = accuracy_score(y_test, y_pred_lgb)
roc = roc_auc_score(y_test, y_pred_proba_lgb)

print("\nLightGBM Results (Fixed):")
print(f"  Accuracy: {acc:.4f}")
print(f"  ROC-AUC:  {roc:.4f}")

# 6. Save Models
artifacts_dir = 'models/trained_models'
os.makedirs(artifacts_dir, exist_ok=True)

with open(f'{artifacts_dir}/lr_24hour_model.pkl', 'wb') as f:
    pickle.dump(lr_model, f)
    
with open(f'{artifacts_dir}/rf_24hour_model.pkl', 'wb') as f:
    pickle.dump(rf_model, f)

with open(f'{artifacts_dir}/lgb_24hour_model.pkl', 'wb') as f:
    pickle.dump(lgb_model, f)

with open(f'{artifacts_dir}/scaler_24hour.pkl', 'wb') as f:
    pickle.dump(scaler, f)

with open(f'{artifacts_dir}/imputer_medians.pkl', 'wb') as f:
    pickle.dump(imputer_medians, f)

print(f"\nModels saved to {artifacts_dir}/")
