# 🏥 ICU 24-Hour Mortality Prediction System

A production-ready machine learning system for predicting 24-hour mortality risk in ICU patients using LightGBM.

## 🎯 Features

- **High Performance**: AUC 0.90 on test set
- **Production Ready**: Includes inference pipeline, imputation handling, and model artifacts
- **Web Interface**: Interactive Streamlit UI for real-time predictions
- **Explainable AI**: SHAP analysis for model interpretability
- **Fairness Analysis**: Demographic bias assessment
- **Calibration**: Well-calibrated probability estimates

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone (https://github.com/aartiyadav7/ICU-Mortality-Prediction)
cd Team2_DataCleaning_FeatureEngineering

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Run the Web App

```bash
streamlit run app.py
```

Open your browser at `http://localhost:8501`

### CLI Predictions

```bash
# Predict for a specific patient
python src/inference/predict.py --patient_id 141764

# Batch predictions
python src/inference/predict.py --input_file patients.csv
```

## 📁 Project Structure

```
├── app.py                          # Streamlit web interface
├── src/
│   ├── training/                   # Model training scripts
│   ├── evaluation/                 # Analysis scripts (SHAP, fairness, calibration)
│   ├── inference/                  # Production inference pipeline
│   └── data_prep/                  # Data preprocessing
├── models/trained_models/          # Saved model artifacts
├── data/                           # Raw data files
├── notebooks/                      # Jupyter notebooks (EDA, analysis)
├── results/                        # Plots and analysis outputs
└── docs/                           # Documentation

```

## 🔧 Model Training

```bash
python src/training/train_models_fixed.py
```

## 📊 Model Performance

- **AUC-ROC**: 0.90
- **Accuracy**: 98.4%
- **Brier Score**: Well-calibrated
- **Top Features**: Age, GCS scores, vital signs, lab values

## 🐳 Docker Deployment

```bash
docker build -t icu-mortality-app .
docker run -p 8501:8501 icu-mortality-app
```

## 📝 License

MIT License

## 👥 Contributors

Team 2 - Data Cleaning & Feature Engineering
