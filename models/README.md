# 📊 Models Directory Guide

This directory contains trained machine learning models for patient mortality prediction.

## Directory Structure

```
models/
├── trained_models/           # Individual model implementations
│   ├── 1_Logistic_Regression_Model.ipynb    ✅ Recommended (Clinical)
│   ├── 2_Random_Forest_Model.ipynb           ❌ Not Recommended
│   └── 3_LightGBM_Model.ipynb                ✅ BEST (Production)
├── comparison/               # Analysis & comparison reports
│   └── MODEL_COMPARISON.md   # Full model comparison analysis
├── artifacts/                # Saved model files
│   ├── logistic_regression_model.pkl
│   ├── random_forest_model.pkl
│   └── lightgbm_model.pkl
└── README.md                 # This file
```

---

## Model Performance Summary

| Model | Accuracy | Precision | Recall | ROC-AUC | Status |
|-------|----------|-----------|--------|---------|--------|
| **LightGBM** | 99.60% | 97.62% | 97.62% | 0.9994 | ✅ **DEPLOY** |
| **Logistic Regression** | 96.19% | 89.66% | 61.90% | 0.9499 | ✅ **CLINICAL** |
| **Random Forest** | 93.19% | 100.00% | 19.05% | 0.9665 | ❌ NOT RECOMMENDED |

---

## Model Selection Guidelines

### 🏆 Use LightGBM When:
- **Production deployment needed**
- Maximum accuracy is required
- Real-time predictions needed
- High-volume screening
- Automated alert systems

### 💻 Use Logistic Regression When:
- **Explainability is critical**
- Regulatory/compliance requirements
- Clinical decision support needed
- Risk scores required
- Interpretability more important than accuracy

### ❌ Do NOT Use Random Forest:
- **Dangerously low recall (19%)**
- Misses 81% of at-risk patients
- Not suitable for clinical use
- Kept for reference only

---

## Quick Start

### Load a Model
```python
import pickle

# Load LightGBM (Recommended)
with open('artifacts/lightgbm_model.pkl', 'rb') as f:
    model = pickle.load(f)

# Make predictions
predictions = model.predict(X_test)
probabilities = model.predict_proba(X_test)
```

### Run Model Notebooks
- Open any notebook in `trained_models/`
- Each contains training, validation, and analysis code
- Review performance metrics and cross-validation results

### Compare Models
- See [MODEL_COMPARISON.md](comparison/MODEL_COMPARISON.md) for detailed analysis
- Includes metrics, cross-validation results, and deployment recommendations

---

## Data Requirements

**Input Features**: 58 engineered features  
**Target Variable**: `hospitaldischargestatus` (Binary: Alive/Expired)  
**Dataset**: `cleaned_data_with_features.csv` (2,492 patients)

---

## Performance Notes

- **Training Set**: 1,993 patients (80%)
- **Test Set**: 499 patients (20%)
- **Dropped Records**: 28 patients (unlabeled)
- **Mortality Rate**: 8.5% (208 cases)
- **Cross-Validation**: 5-fold stratified

---

## Deployment Checklist

- ✅ Model trained and validated
- ✅ Cross-validation passed
- ✅ Performance metrics documented
- ✅ Comparison analysis completed
- ✅ Recommendations provided

---

**Last Updated**: February 13, 2026  
**Status**: ✅ READY FOR DEPLOYMENT
