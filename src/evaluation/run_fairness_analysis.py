import pandas as pd
import numpy as np
import pickle
from sklearn.metrics import roc_auc_score, accuracy_score, confusion_matrix
import warnings

warnings.filterwarnings('ignore')

print("Starting Fairness Analysis...")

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
# Must drop non-numerics AND 'hospitaldischargestatus'
X_model = data.drop(columns=['mortality_24hour', 'patientunitstayid', 'hospitaldischargestatus'], errors='ignore')
X_model = X_model.select_dtypes(include=[np.number])
X_model = X_model.fillna(X_model.median())

y_true = data['mortality_24hour']

# 4. Generate Predictions
print("Generating predictions...")
y_pred_proba = model.predict_proba(X_model)[:, 1]
y_pred = model.predict(X_model)

# 5. Define Demographic Groups
print("\n--- DEMOGRAPHIC GROUPS ---")

# Gender Map (0=Female, 1=Male)
data['gender_label'] = data['gender'].map({0: 'Female', 1: 'Male'})

# Age Bins
data['age_group_bin'] = pd.cut(data['age'], bins=[0, 65, 80, 120], labels=['<65', '65-80', '>80'])

# Ethnicity - Top groups only, others as 'Other'
top_ethnicities = data['ethnicity'].value_counts().nlargest(4).index
data['ethnicity_group'] = data['ethnicity'].apply(lambda x: x if x in top_ethnicities else 'Other')

# 6. Evaluation Function
def evaluate_subgroup(group_name, group_mask):
    if sum(group_mask) == 0:
        return
    
    y_sub = y_true[group_mask]
    pred_sub = y_pred[group_mask]
    prob_sub = y_pred_proba[group_mask]
    
    if len(y_sub.unique()) < 2:
        auc = "N/A"
    else:
        auc = f"{roc_auc_score(y_sub, prob_sub):.4f}"
        
    acc = accuracy_score(y_sub, pred_sub)
    
    # Confusion Matrix for False Negative Rate (Critical for Mortality)
    tn, fp, fn, tp = confusion_matrix(y_sub, pred_sub, labels=[0,1]).ravel()
    fnr = fn / (fn + tp) if (fn + tp) > 0 else 0
    fpr = fp / (fp + tn) if (fp + tn) > 0 else 0
    
    print(f"{group_name.ljust(20)} | N={str(sum(group_mask)).ljust(5)} | AUC: {auc} | Acc: {acc:.4f} | FNR (Missed Deaths): {fnr:.2f}")

# 7. Run Analysis
print("\n" + "="*80)
print(f"{'Subgroup'.ljust(20)} | {'Size'.ljust(5)}  | {'AUC'.ljust(10)} | {'Accuracy'.ljust(10)} | {'FNR'.ljust(20)}")
print("="*80)

# Overall
evaluate_subgroup("Overall", [True]*len(data))
print("-" * 80)

# Gender
for g in sorted(data['gender_label'].dropna().unique()):
    evaluate_subgroup(f"Gender: {g}", data['gender_label'] == g)
print("-" * 80)

# Age
for a in sorted(data['age_group_bin'].dropna().unique()):
    evaluate_subgroup(f"Age: {a}", data['age_group_bin'] == a)
print("-" * 80)

# Ethnicity
for e in sorted(data['ethnicity_group'].dropna().unique()):
    evaluate_subgroup(f"Race: {e}", data['ethnicity_group'] == e)

print("="*80)
