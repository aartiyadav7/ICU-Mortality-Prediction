import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import pickle
import shap
import lime
import lime.lime_tabular
from sklearn.model_selection import train_test_split
import warnings
import os

warnings.filterwarnings('ignore')
sns.set_style('whitegrid')

print("Starting Explainability Analysis...")

# 1. Load Data
print("Loading data...")
try:
    data = pd.read_csv('cleaned_data_24hour_mortality.csv')
    print(f"Dataset loaded: {data.shape}")
except FileNotFoundError:
    print("Error: cleaned_data_24hour_mortality.csv not found.")
    exit(1)

# Prepare Features (X) and Target (y)
X = data.drop(columns=['mortality_24hour', 'patientunitstayid', 'hospitaldischargestatus'], errors='ignore')
X = X.select_dtypes(include=[np.number]) # Ensure numeric only
y = data['mortality_24hour']
X = X.fillna(X.median())

# Split Data
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# 2. Load Model
print("Loading model...")
model_path = 'models/trained_models/lgb_24hour_model.pkl'
try:
    with open(model_path, 'rb') as f:
        model = pickle.load(f)
    print(f"Model loaded from: {model_path}")
except FileNotFoundError:
    print(f"Error: Model not found at {model_path}")
    exit(1)

# 3. SHAP Analysis
print("Running SHAP analysis...")
try:
    explainer = shap.TreeExplainer(model)
    shap_values = explainer.shap_values(X_test)
    
    # Handle binary classification
    if isinstance(shap_values, list):
        shap_values = shap_values[1]
    
    print(f"SHAP values calculated: {shap_values.shape}")
    
    # Summary Plot
    plt.figure(figsize=(10, 8))
    shap.summary_plot(shap_values, X_test, show=False)
    plt.title("SHAP Summary Plot: Top Features Impacting Mortality Risk")
    plt.tight_layout()
    plt.savefig('shap_summary_plot.png')
    print("Saved shap_summary_plot.png")
    
    # Top Features
    feature_importance = np.sum(np.abs(shap_values), axis=0)
    feature_order = np.argsort(feature_importance)[::-1]
    top_features = X_test.columns[feature_order[:5]].tolist()
    print(f"Top 5 Most Important Features: {top_features}")
    
    # Dependence Plots for Top 2
    for i, feature in enumerate(top_features[:2]):
        shap.dependence_plot(feature, shap_values, X_test, show=False)
        plt.title(f"SHAP Dependence Plot: {feature}")
        plt.tight_layout()
        plt.savefig(f'shap_dependence_plot_{i+1}.png')
        print(f"Saved shap_dependence_plot_{i+1}.png")
        
except Exception as e:
    print(f"SHAP Analysis Failed: {e}")

# 4. LIME Analysis
print("Running LIME analysis...")
try:
    explainer_lime = lime.lime_tabular.LimeTabularExplainer(
        training_data=np.array(X_train),
        feature_names=X_train.columns,
        class_names=['Survived', 'Expired'],
        mode='classification'
    )
    
    y_pred = model.predict(X_test)
    
    # True Positive Case
    tp_indices = np.where((y_test == 1) & (y_pred == 1))[0]
    if len(tp_indices) > 0:
        idx_tp = tp_indices[0]
        print(f"Explaining True Positive Case (Index {idx_tp})...")
        exp = explainer_lime.explain_instance(
            data_row=X_test.iloc[idx_tp],
            predict_fn=model.predict_proba,
            num_features=10
        )
        exp.save_to_file('lime_explanation_tp.html')
        print("Saved lime_explanation_tp.html")
        print("\nTrue Positive Explanation (Top Factors):")
        for feature, weight in exp.as_list():
            print(f"  {feature}: {weight:.4f}")
    
    # False Negative Case
    fn_indices = np.where((y_test == 1) & (y_pred == 0))[0]
    if len(fn_indices) > 0:
        idx_fn = fn_indices[0]
        print(f"\nExplaining False Negative Case (Index {idx_fn})...")
        exp = explainer_lime.explain_instance(
            data_row=X_test.iloc[idx_fn],
            predict_fn=model.predict_proba,
            num_features=10
        )
        exp.save_to_file('lime_explanation_fn.html')
        print("Saved lime_explanation_fn.html")
        print("\nFalse Negative Explanation (Top Factors):")
        for feature, weight in exp.as_list():
            print(f"  {feature}: {weight:.4f}")
            
except Exception as e:
    print(f"LIME Analysis Failed: {e}")

print("\nAnalysis Complete!")
