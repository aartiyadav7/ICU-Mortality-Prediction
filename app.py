import streamlit as st
import pandas as pd
import numpy as np
import sys
import os

# Add project root to path for imports
sys.path.append(os.path.abspath(os.path.dirname(__file__)))

from src.inference.predictor import MortalityPredictor

# Page Config
st.set_page_config(
    page_title="ICU Mortality Predictor",
    page_icon="🏥",
    layout="wide"
)

# Initialize Predictor (Cached to avoid reloading on every interaction)
@st.cache_resource
def get_predictor():
    return MortalityPredictor()

try:
    predictor = get_predictor()
except Exception as e:
    st.error(f"Error loading model artifacts: {e}")
    st.stop()

# Title and Description
st.title("🏥 24-Hour ICU Mortality Risk Predictor")
st.markdown("""
This tool predicts the risk of mortality within the first 24 hours of ICU admission based on patient vitals and labs.
**Note:** This is a decision support tool (AUC 0.90), not a replacement for clinical judgment.
""")

# Sidebar Inputs (Top Features)
st.sidebar.header("Patient Vitals & Demographics")

def user_input_features():
    # Group: Demographics
    age = st.sidebar.slider("Age", 18, 100, 65)
    
    # Group: GCS (Neurological) - High impact feature
    st.sidebar.subheader("Neurological (GCS)")
    gcs_eyes = st.sidebar.selectbox("GCS Eyes", [1, 2, 3, 4], index=3, 
                                    help="1: None, 2: Pain, 3: Speech, 4: Spontaneous")
    gcs_motor = st.sidebar.selectbox("GCS Motor", [1, 2, 3, 4, 5, 6], index=5,
                                     help="1: None, 6: Obeys Commands")
    gcs_verbal = st.sidebar.selectbox("GCS Verbal", [1, 2, 3, 4, 5], index=4,
                                      help="1: None, 5: Oriented")
    
    # Group: Vitals (Mean 24h)
    st.sidebar.subheader("Vitals (24h Mean)")
    heartrate = st.sidebar.number_input("Heart Rate (bpm)", 30, 200, 80)
    map_val = st.sidebar.number_input("Mean Arterial Pressure (mmHg)", 30, 150, 75)
    resp_rate = st.sidebar.number_input("Respiratory Rate (bpm)", 5, 60, 18)
    o2_sat = st.sidebar.number_input("O2 Saturation (%)", 50, 100, 98)
    
    # Group: Labs (Min/Max/Mean usually roughly correlated, asking for single value for simplicity)
    st.sidebar.subheader("Labs (Latest)")
    bun = st.sidebar.number_input("BUN (mg/dL)", 5.0, 150.0, 20.0)
    creatinine = st.sidebar.number_input("Creatinine (mg/dL)", 0.1, 15.0, 1.0)
    wbc = st.sidebar.number_input("WBC (x1000)", 0.1, 50.0, 8.0)
    glucose = st.sidebar.number_input("Glucose (mg/dL)", 20.0, 500.0, 120.0)

    # derived/related inputs map to model features
    # Note: Model expects specific feature names. 
    # We will map these inputs to the most relevant features (e.g. _mean or _min/_max)
    # Since the predictor imputes missing values with median, we only need to provide what we have.
    
    features = {
        'age': age,
        'gcsverballatest': gcs_verbal,
        'gcsmotorlatest': gcs_motor,
        'gcseyeslatest': gcs_eyes,
        'heartrate_mean_24h': heartrate,
        'map_mean_24h': map_val,
        'respiratoryrate_mean_24h': resp_rate,
        'o2saturation_mean_24h': o2_sat,
        'bun_mean_24h': bun, # Simplification
        'creatinine_mean_24h': creatinine,
        'wbc_mean_24h': wbc,
        'glucose_mean_24h': glucose
    }
    return pd.DataFrame([features])

input_df = user_input_features()

# Display Input
with st.expander("View Patient Data"):
    st.dataframe(input_df)

# Predict Button
if st.button("Predict Risk", type="primary"):
    with st.spinner("Calculating Risk..."):
        prob, label = predictor.predict(input_df)
    
    # Display Results
    col1, col2 = st.columns(2)
    
    with col1:
        st.metric("Mortality Probability", f"{prob:.1%}")
    
    with col2:
        if label == 1:
            st.error("Risk Level: HIGH")
            st.warning("⚠️ This patient shows signs consistent with high mortality risk.")
        else:
            st.success("Risk Level: LOW")
            st.info("✅ Patient profile suggests lower immediate risk.")

    # Interpretation (Simple logic based on probability)
    st.subheader("Analysis")
    st.progress(prob)
    if prob > 0.5:
        st.write(f"The model predicts a **{prob:.1%}** chance of mortality. Immediate clinical attention recommended.")
    else:
        st.write(f"The model predicts a **{prob:.1%}** chance of mortality.")

st.markdown("---")
st.caption("24-Hour ICU Mortality Prediction System | Model: LightGBM")
