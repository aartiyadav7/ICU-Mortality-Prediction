import pandas as pd
import numpy as np
import pickle
import os

class MortalityPredictor:
    def __init__(self, model_dir='models/trained_models'):
        self.model_dir = model_dir
        self.model = None
        self.scaler = None
        self.imputer = None
        self._load_artifacts()

    def _load_artifacts(self):
        """Load model, scaler, and imputer from disk."""
        # Load LightGBM Model
        with open(os.path.join(self.model_dir, 'lgb_24hour_model.pkl'), 'rb') as f:
            self.model = pickle.load(f)
        
        # Load Scaler
        with open(os.path.join(self.model_dir, 'scaler_24hour.pkl'), 'rb') as f:
            self.scaler = pickle.load(f)
        
        # Load Imputer (Medians)
        with open(os.path.join(self.model_dir, 'imputer_medians.pkl'), 'rb') as f:
            self.imputer = pickle.load(f)
            
        print("Artifacts loaded successfully.")

    def preprocess(self, data):
        """
        Preprocess input data:
        1. Select numeric features.
        2. Impute missing values using training medians.
        3. Scale features using training scaler.
        """
        # Ensure data is a DataFrame
        if isinstance(data, dict):
            data = pd.DataFrame([data])
            
        # Select numeric features (using keys from imputer to be safe)
        # We align with imputer index to ensure correct columns
        expected_cols = self.imputer.index
        
        # Add missing cols with NaN
        for col in expected_cols:
            if col not in data.columns:
                data[col] = np.nan
        
        # Select only relevant columns in correct order
        data = data[expected_cols]
        
        # Impute
        data_imputed = data.fillna(self.imputer)
        
        # Scale
        data_scaled = self.scaler.transform(data_imputed)
        
        return data_scaled

    def predict(self, data):
        """
        Predict mortality probability.
        Returns:
            prob (float): Probability of mortality (0-1).
            label (int): Predicted class (0 or 1).
        """
        X_processed = self.preprocess(data)
        
        # Predict
        prob = self.model.predict_proba(X_processed)[:, 1][0]
        label = int(prob > 0.5)
        
        return prob, label

if __name__ == "__main__":
    # Test run
    print("Testing MortalityPredictor...")
    predictor = MortalityPredictor()
    
    # Fake sample data
    sample_data = {
        'age': 65,
        'heartrate_mean_24h': 80,
        'map_mean_24h': 70,
        # ... other features would ideally be here
    }
    
    prob, label = predictor.predict(sample_data)
    print(f"Prediction: {label} (Probability: {prob:.4f})")
