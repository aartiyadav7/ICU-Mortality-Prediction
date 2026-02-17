import pandas as pd
import numpy as np
import os
import pickle
import warnings

warnings.filterwarnings('ignore')

print("Starting LSTM Data Preparation...")

# 1. Load Cohort (Target Patients)
print("Loading patient cohort...")
try:
    cohort = pd.read_csv('cleaned_data_24hour_mortality.csv')
    patient_ids = cohort['patientunitstayid'].unique()
    y_cohort = cohort[['patientunitstayid', 'mortality_24hour']].set_index('patientunitstayid')
    print(f"Cohort size: {len(patient_ids)} patients")
except FileNotFoundError:
    print("Error: cleaned_data_24hour_mortality.csv not found.")
    exit(1)

# 2. Define Features to Extract
VITAL_COLS = ['heartrate', 'sao2', 'respiration', 'systemicsystolic', 'systemicdiastolic', 'systemicmean', 'temperature']
LAB_NAMES_MAP = {
    'bedside glucose': 'glucose', 
    'glucose': 'glucose',
    'creatinine': 'creatinine',
    'potassium': 'potassium',
    'sodium': 'sodium',
    'Hgb': 'hemoglobin',
    'platelets x 1000': 'platelets',
    'WBC x 1000': 'wbc',
    'BUN': 'bun'
}
LAB_COLS = sorted(list(set(LAB_NAMES_MAP.values())))

ALL_FEATURES = VITAL_COLS + LAB_COLS
print(f"Tracking {len(ALL_FEATURES)} features: {ALL_FEATURES}")

# 3. Initialize Data Structure (Patients x 24 Hours x Features)
# Dict mapping: patient_id -> DataFrame (24 rows, len(features) cols)
patient_data = {pid: pd.DataFrame(np.nan, index=range(24), columns=ALL_FEATURES) for pid in patient_ids}

# 4. Process Vitals
print("Processing Vitals (vitalPeriodic.csv)...")
vital_path = os.path.join('data', 'vitalPeriodic.csv')
if os.path.exists(vital_path):
    # Load efficiently
    chunksize = 100000
    for chunk in pd.read_csv(vital_path, usecols=['patientunitstayid', 'observationoffset'] + VITAL_COLS, chunksize=chunksize):
        # Filter for our patients and time window (0-24 hours)
        chunk = chunk[chunk['patientunitstayid'].isin(patient_ids)]
        chunk = chunk[(chunk['observationoffset'] >= 0) & (chunk['observationoffset'] <= 1440)]
        
        if chunk.empty:
            continue
            
        # Create Hourly Bins (0-23)
        chunk['hour_bin'] = np.floor(chunk['observationoffset'] / 60).astype(int)
        chunk['hour_bin'] = chunk['hour_bin'].clip(0, 23)
        
        # Aggregate (Mean per patient per hour)
        grouped = chunk.groupby(['patientunitstayid', 'hour_bin'])[VITAL_COLS].mean().reset_index()
        
        # Fill into patient_data
        for _, row in grouped.iterrows():
            pid = int(row['patientunitstayid'])
            hour = int(row['hour_bin'])
            for col in VITAL_COLS:
                patient_data[pid].at[hour, col] = row[col]
else:
    print("❌ vitalPeriodic.csv NOT FOUND")

# 5. Process Labs
print("Processing Labs (lab.csv)...")
lab_path = os.path.join('data', 'lab.csv')
if os.path.exists(lab_path):
    chunks = pd.read_csv(lab_path, usecols=['patientunitstayid', 'labresultoffset', 'labname', 'labresult'], chunksize=50000)
    for chunk in chunks:
        # Filter patients and time
        chunk = chunk[chunk['patientunitstayid'].isin(patient_ids)]
        chunk = chunk[(chunk['labresultoffset'] >= 0) & (chunk['labresultoffset'] <= 1440)]
        
        # Map lab names
        chunk['feature_name'] = chunk['labname'].map(LAB_NAMES_MAP)
        chunk = chunk.dropna(subset=['feature_name']) # Drop unknown labs
        
        if chunk.empty:
            continue
            
        chunk['hour_bin'] = np.floor(chunk['labresultoffset'] / 60).astype(int)
        chunk['hour_bin'] = chunk['hour_bin'].clip(0, 23)
        
        # Aggregate (Mean)
        grouped = chunk.groupby(['patientunitstayid', 'hour_bin', 'feature_name'])['labresult'].mean().reset_index()
        
        # Fill
        for _, row in grouped.iterrows():
            pid = int(row['patientunitstayid'])
            hour = int(row['hour_bin'])
            feat = row['feature_name']
            patient_data[pid].at[hour, feat] = row['labresult']
else:
    print("❌ lab.csv NOT FOUND")

# 6. Imputation & Formatting
print("Imputing missing values...")
X_list = []
y_list = []
valid_pids = []

# Calculate population medians for fallback
all_values = pd.concat(patient_data.values())
pop_medians = all_values.median()

for pid in patient_ids:
    df = patient_data[pid]
    
    # Forward Fill (carry forward)
    df = df.ffill()
    
    # Backward Fill (carry backward)
    df = df.bfill()
    
    # Median Fill (if entire sequence missing)
    df = df.fillna(pop_medians)
    
    # Final check: fill remaining NaNs with 0 (should be rare)
    df = df.fillna(0)
    
    X_list.append(df.values) # (24, N_feats)
    y_list.append(y_cohort.loc[pid, 'mortality_24hour'])
    valid_pids.append(pid)

X_lstm = np.array(X_list)
y_lstm = np.array(y_list)

print(f"\nFinal X shape: {X_lstm.shape}")
print(f"Final y shape: {y_lstm.shape}")

# 7. Save Processed Data
print("Saving processed data...")
output_dir = 'data/lstm_processed'
os.makedirs(output_dir, exist_ok=True)

np.save(os.path.join(output_dir, 'X_lstm.npy'), X_lstm)
np.save(os.path.join(output_dir, 'y_lstm.npy'), y_lstm)
with open(os.path.join(output_dir, 'lstm_features.json'), 'wb') as f:
    pickle.dump(ALL_FEATURES, f)

print(f"Data saved to {output_dir}/")
