import sys
import os
import argparse
import pandas as pd

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from src.inference.predictor import MortalityPredictor

def main():
    parser = argparse.ArgumentParser(description="Run 24-Hour ICU Mortality Prediction")
    parser.add_argument('--input_file', type=str, help="Path to input CSV file")
    parser.add_argument('--patient_id', type=int, help="Patient ID to predict from loaded dataset")
    parser.add_argument('--data_path', type=str, default='cleaned_data_24hour_mortality.csv', help="Path to main dataset (for ID lookup)")
    
    args = parser.parse_args()
    
    # Initialize Predictor
    predictor = MortalityPredictor()

    data_to_predict = None

    # Scenario 1: Predict from CSV
    if args.input_file:
        if not os.path.exists(args.input_file):
            print(f"Error: Input file {args.input_file} not found.")
            return
        data_to_predict = pd.read_csv(args.input_file)
        print(f"Loaded {len(data_to_predict)} samples from {args.input_file}")

    # Scenario 2: Predict Single Patient by ID
    elif args.patient_id:
        if not os.path.exists(args.data_path):
            print(f"Error: Main dataset {args.data_path} not found.")
            return
        
        df = pd.read_csv(args.data_path)
        patient_data = df[df['patientunitstayid'] == args.patient_id]
        
        if patient_data.empty:
            print(f"Error: Patient ID {args.patient_id} not found.")
            return
        
        data_to_predict = patient_data
        print(f"Loaded data for Patient {args.patient_id}")
        
        # Show actual outcome if available
        if 'mortality_24hour' in patient_data.columns:
            actual = patient_data['mortality_24hour'].values[0]
            print(f"Actual Outcome: {'Died' if actual==1 else 'Survived'}")

    else:
        print("Error: Please provide --input_file or --patient_id")
        return

    # Run Prediction
    if data_to_predict is not None:
        print("\nPredictions:")
        print("-" * 30)
        
        for idx, row in data_to_predict.iterrows():
            prob, label = predictor.predict(row.to_frame().T)
            pid = row.get('patientunitstayid', f'Row_{idx}')
            print(f"Patient {pid}: Risk={prob:.4f} -> {'HIGH RISK' if label==1 else 'Low Risk'}")

if __name__ == "__main__":
    main()
